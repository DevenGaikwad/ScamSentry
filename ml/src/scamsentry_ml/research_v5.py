"""Reproduce the preregistered offline comparison. Only the summary is publishable."""
import argparse
import platform
import time
from pathlib import Path

import numpy as np
import sklearn
from scipy import sparse
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from .analysis_v2 import analyze
from .blocks_v2 import PortableBlocks, export_blocks
from .bundle import validate
from .common import ROOT, digest, read_json, write_json
from .contracts import PortableModel, normalize
from .metrics_v2 import classification
from .optimize_v2 import features
from .reliability_metrics import fit_temperature, model_metrics, paired_comparison, policy_metrics
from .research_v4 import MODEL, RAW, SPLITS, load_partitions, view

CONFIG = ROOT / "configs/reliability_v5.json"
PLAN = ROOT.parent / "docs/ML_V5_PROTOCOL.md"


def verified_inputs(cfg):
    for key, path in [("csv", RAW), ("split", SPLITS), ("champion", MODEL)]:
        if digest(path) != cfg[key + "_sha256"]:
            raise ValueError(f"Unregistered {key} input")
    # The existing loader checks the source registry and identities, and skips test rows.
    partitions = load_partitions()
    seen = set()
    support = {}
    for role, rows in partitions.items():
        _, y, groups = view(rows)
        parents = set(groups)
        if seen & parents or set(y) != {0, 1, 2}:
            raise ValueError("Invalid class support or overlapping groups")
        seen.update(parents)
        support[role] = dict(records=len(rows), groups=len(parents), classes=np.bincount(y).tolist())
    return partitions, support


def fit_sparse(setting, texts, labels, seed, soft_targets=None):
    vectorizer = features(setting)
    x = vectorizer.fit_transform(texts)
    if setting["loss"] == "svm":
        estimator = LinearSVC(C=setting["C"], class_weight="balanced", random_state=seed,
                              max_iter=3000)
    else:
        estimator = LogisticRegression(C=setting["C"], class_weight="balanced",
                                       random_state=seed, max_iter=450)
    if soft_targets is None:
        estimator.fit(x, labels)
    else:
        # Fractional cross entropy using three weighted labels per original row.
        if (soft_targets.shape != (len(labels), 3) or (soft_targets < 0).any()
                or not np.allclose(soft_targets.sum(axis=1), 1)):
            raise ValueError("Invalid teacher targets")
        weights = len(labels) / (3 * np.bincount(labels))
        estimator.set_params(class_weight=None)
        estimator.fit(sparse.vstack([x] * 3), np.repeat(np.arange(3), len(labels)),
                      sample_weight=(soft_targets * weights).T.ravel())
    return vectorizer, estimator


def sparse_export(folder, name, vectorizer, estimator, temperature):
    model_id = "ss-offline-v5-" + name
    blocks = export_blocks(vectorizer, estimator, temperature, model_id)
    path = folder / name / "model.json"
    if len(blocks["blocks"]) == 1 and isinstance(estimator, LogisticRegression):
        char = blocks["blocks"][0]
        bundle = read_json(MODEL)
        bundle.update(model_id=model_id, vocabulary=char["vocabulary"], idf=char["idf"],
                      coefficients=blocks["coefficients"], intercept=blocks["intercept"],
                      temperature=temperature, scope="Offline research only")
        write_json(path, bundle)
        write_json(path.with_name("manifest.json"), dict(
            schema_version=1, model_id=model_id, format="utf8-json-float64",
            byte_size=path.stat().st_size, model_sha256=digest(path), promotion_status="research_only"))
        return PortableModel(validate(path.parent)), path
    write_json(path, blocks)
    return PortableBlocks(read_json(path)), path


def overview(y, logits, folds):
    def summarize(index):
        scores = classification(y[index], logits[index].argmax(axis=1))
        positive = scores["one_vs_rest"]["smishing-like"]
        return dict(records=len(index), macro_f1=scores["macro_f1"], recall=positive["recall"],
                    ordinary_false_positives=scores["confusion_matrix"][0][2],
                    confusion_matrix=scores["confusion_matrix"])
    return dict(pooled=summarize(np.arange(len(y))), folds=[summarize(held) for _, held in folds])


def pick_leader(cv):
    return min(cv, key=lambda name: (-cv[name]["pooled"]["macro_f1"],
                                     cv[name]["pooled"]["ordinary_false_positives"], name))


def screen(cfg, x, y, groups, record_fit):
    from .character_cnn import fit_cnn

    splits = StratifiedGroupKFold(cfg["folds"], shuffle=True, random_state=cfg["seed"])
    folds = list(splits.split(x, y, groups))
    if not np.array_equal(np.sort(np.concatenate([held for _, held in folds])), np.arange(len(y))):
        raise ValueError("Incomplete out-of-fold predictions")
    for train, held in folds:
        if set(groups[train]) & set(groups[held]):
            raise ValueError("Training group crossed a fold")
    scores = {}
    for setting in cfg["sparse"]:
        logits = np.empty((len(y), 3))
        for fold, (train, held) in enumerate(folds):
            start = time.perf_counter()
            vectorizer, estimator = fit_sparse(setting, x[train], y[train], cfg["seed"])
            logits[held] = estimator.decision_function(vectorizer.transform(x[held]))
            record_fit(setting["name"], fold, start)
        scores[setting["name"]] = logits

    cnn = cfg["cnn"]
    history = np.empty((cnn["max_epochs"], len(y), 3))
    for fold, (train, held) in enumerate(folds):
        start = time.perf_counter()
        _, trajectory = fit_cnn(x[train], y[train], cnn, cnn["seeds"][0],
                                cnn["max_epochs"], validation=x[held])
        history[:, held, :] = np.stack(trajectory)
        record_fit("cnn", fold, start)
    epoch_f1 = [float(f1_score(y, logits.argmax(axis=1), average="macro")) for logits in history]
    epoch = next(i for i, value in enumerate(epoch_f1, 1)
                 if value >= max(epoch_f1) - cnn["epoch_tolerance"])
    scores["cnn"] = history[epoch - 1]
    cv = {name: overview(y, logits, folds) for name, logits in scores.items()}
    leader = pick_leader(cv)
    gain = cv[leader]["pooled"]["macro_f1"] - cv["control"]["pooled"]["macro_f1"]
    teacher = None
    targets = None
    if leader != "control" and gain >= cfg["distill"]["minimum_oof_gain"]:
        teacher = leader
        fraction = cfg["distill"]["teacher_fraction"]
        targets = (1 - fraction) * np.eye(3)[y] + fraction * softmax(scores[leader], axis=1)
    decision = dict(cv=cv, leader=leader, teacher=teacher, cnn_epoch=epoch,
                    cnn_epoch_macro_f1=epoch_f1, fold_group_counts=[len(set(groups[h])) for _, h in folds])
    return decision, targets


def classify_development(model, rows):
    probabilities, times, decisions = [], [], []
    for text, _, _, original in rows:
        start = time.perf_counter_ns()
        probabilities.append(model.predict(text)["probabilities"])
        times.append((time.perf_counter_ns() - start) / 1e6)
        decisions.append(analyze(original, model)["risk"])
    _, y, groups = view(rows)
    return np.array(probabilities), policy_metrics(y, groups, decisions), times


def compare(cfg, labels, groups, baseline, probabilities, path, temperature, times):
    predicted = probabilities.argmax(axis=1)
    return {
        "model": model_metrics(labels, probabilities),
        "paired_vs_shipped": paired_comparison(labels, groups, baseline, predicted,
                                               cfg["bootstrap_repetitions"], cfg["seed"]),
        "temperature": float(temperature), "artifact_sha256": digest(path),
        "artifact_bytes": path.stat().st_size,
        "host_single_ms": dict(n=len(times), p50=float(np.median(times)),
                               p95=float(np.quantile(times, .95))),
    }


def evaluate(cfg, folder, parts, decision, targets, record_fit):
    import torch
    from .character_cnn import CharacterCNN, fit_cnn

    train, cal, dev = (parts[key] for key in ("train", "calibration", "development"))
    x, y, groups = view(train)
    x = np.array(x, dtype=object)
    cx, cy, _ = view(cal)
    dx, dy, dg = view(dev)
    baseline = PortableModel(validate(MODEL.parent))
    probabilities, policy, times = classify_development(baseline, dev)
    reference = probabilities.argmax(axis=1)
    reports = {"shipped": compare(cfg, dy, dg, reference, probabilities, MODEL,
                                  baseline.bundle["temperature"], times)}
    reports["shipped"]["policy"] = policy

    settings = list(cfg["sparse"])
    half, _ = next(StratifiedGroupKFold(2, shuffle=True, random_state=cfg["seed"]).split(x, y, groups))
    settings.append(dict(settings[0], name="half_control"))
    if targets is not None:
        settings.append(dict(settings[0], name="student"))
    for setting in settings:
        name = setting["name"]
        index = half if name == "half_control" else np.arange(len(y))
        start = time.perf_counter()
        vec, estimator = fit_sparse(setting, x[index], y[index], cfg["seed"],
                                    targets if name == "student" else None)
        record_fit(name, "refit", start)
        temperature = fit_temperature(cy, estimator.decision_function(vec.transform(cx)))
        model, path = sparse_export(folder, name, vec, estimator, temperature)
        probabilities, policy, times = classify_development(model, dev)
        expected = softmax(estimator.decision_function(vec.transform(dx)) / temperature, axis=1)
        gap = float(np.max(np.abs(expected - probabilities)))
        if gap > 1e-9 or not np.array_equal(expected.argmax(axis=1), probabilities.argmax(axis=1)):
            raise ValueError("Private serialized sparse model failed replay")
        report = compare(cfg, dy, dg, reference, probabilities, path, temperature, times)
        report.update(policy=policy, export_max_probability_delta=gap,
                      fit_records=len(index), fit_groups=len(set(groups[index])),
                      coefficients=int(estimator.coef_.size + estimator.intercept_.size))
        reports[name] = report

    cnn = cfg["cnn"]
    for seed in cnn["seeds"]:
        name = f"cnn_{seed}"
        start = time.perf_counter()
        network, _ = fit_cnn(x, y, cnn, seed, decision["cnn_epoch"])
        record_fit(name, "refit", start)
        temperature = fit_temperature(cy, network.scores(cx))
        path = folder / (name + ".npz")
        weights = {key: tensor.detach().numpy() for key, tensor in network.state_dict().items()}
        np.savez(path, alphabet=np.array(list(network.alphabet)), temperature=temperature, **weights)
        # Reload arrays without object deserialization. Verify the complete development output.
        with np.load(path, allow_pickle=False) as saved:
            alphabet = {char: i for i, char in enumerate(saved["alphabet"].tolist(), 2)}
            replay = CharacterCNN(alphabet, cnn)
            replay.load_state_dict({k: torch.from_numpy(saved[k]) for k in weights})
            temperature = float(saved["temperature"])
        expected = network.scores(dx)
        if not np.allclose(replay.scores(dx), expected, rtol=1e-6, atol=1e-6):
            raise ValueError("CNN export mismatch")
        times = []
        for text in dx:
            start = time.perf_counter_ns()
            replay.scores([text])
            times.append((time.perf_counter_ns() - start) / 1e6)
        report = compare(cfg, dy, dg, reference, softmax(expected / temperature, axis=1),
                         path, temperature, times)
        report.update(policy=None, parameters=sum(p.numel() for p in network.parameters()),
                      development_truncated=sum(len(normalize(t)) > cnn["length"] for t in dx))
        reports[name] = report
    return reports


def run(run_name):
    import torch
    if not run_name.isascii() or not run_name.replace("-", "").isalnum():
        raise ValueError("Use an ASCII run name with letters, numbers or hyphens")
    folder = ROOT / "artifacts/private/v5" / run_name
    folder.mkdir(parents=True, exist_ok=False, mode=0o700)
    start = time.perf_counter()
    cfg = read_json(CONFIG)
    files = [CONFIG, PLAN, Path(__file__), Path(__file__).with_name("character_cnn.py"),
             Path(__file__).with_name("reliability_metrics.py")]
    report = dict(protocol=cfg["protocol"], hashes={p.name: digest(p) for p in files},
                  python=platform.python_version(), numpy=np.__version__, sklearn=sklearn.__version__,
                  torch=torch.__version__, machine=platform.machine(), threads=cfg["threads"],
                  historical_test_scored=False, independent_evaluation="unavailable",
                  live_model="ss-char-lr-0.1.0", release="HELD_FRONTEND_FREEZE")
    write_json(folder / "start.json", report)
    fits = []

    def record_fit(name, phase, tick):
        fits.append(dict(name=name, phase=phase, seconds=round(time.perf_counter() - tick, 4)))
        write_json(folder / "fits.json", fits)
        print(name, phase, flush=True)

    torch.set_num_threads(cfg["threads"])
    with threadpool_limits(limits=cfg["threads"]):
        parts, report["population"] = verified_inputs(cfg)
        x, y, groups = view(parts["train"])
        decision, targets = screen(cfg, np.array(x, dtype=object), y, groups, record_fit)
        write_json(folder / "selection.json", decision)
        report["selection"] = decision
        report["development"] = evaluate(cfg, folder, parts, decision, targets, record_fit)
    report.update(fits=fits, seconds=round(time.perf_counter() - start, 2))
    write_json(folder / "summary.json", report)
    print("Aggregate results ready for review", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="New private run directory name")
    run(parser.parse_args().run)
