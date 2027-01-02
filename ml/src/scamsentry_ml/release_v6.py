"""Build and measure the public browser derivative of locked V6 arm D."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import tarfile
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from threadpoolctl import threadpool_limits

from .blocks_v2 import FEATURE_KEYS, PortableBlocks, char_features, export_blocks, feature_key, word_features
from .common import ROOT, digest, read_json, write_json
from .contracts import PortableModel, URL_PATTERN
from .optimize_v2 import features
from .reliability_metrics import fit_temperature, paired_comparison
from .research_v4 import MODEL, load_partitions, view
from .research_v5 import fit_sparse
from .research_v6 import development_result, group_representatives, training_folds

MODEL_ID = "ss-web-v6-d"
PROTOCOL_ID = "ss-v6-web-development-v1"
ARM_D_SHA256 = "15d6ba32ff953ad1b24d80efe993927b9bba88f5ed3fb3ea6bb2634edea707e1"
SCOWL_SHA256 = "5587667caa20c4891390c2d42dbb4d5c4c3f41bee77af1457ece3ba23fb859cc"
MIN_GROUPS = 2
IDENTIFIER_BOUNDARY = "\0"
PLACEHOLDERS = {"emailtoken", "numbertoken", "urltoken"}
SMS_TERMS = set("""
    atm cc cvv emi faq fyi gb gst id imho kyc mb mms msg otp pdf pin pls pu puk
    qr ref rs sim sms asap temp thx tmrw txn upi usd vpa wifi wfh
""".split())


def common_words(archive, level):
    if digest(archive) != SCOWL_SHA256:
        raise ValueError("Expected the pinned SCOWL 2020.12.07 archive")
    lexicon = set(PLACEHOLDERS)
    member_pattern = r"scowl-2020\.12\.07/final/(english|american|british|canadian)-words\.([0-9]+)"
    with tarfile.open(archive) as scowl:
        for file in scowl.getmembers():
            match = re.fullmatch(member_pattern, file.name)
            if file.isfile() and match and int(match[2]) <= level:
                with scowl.extractfile(file) as source:
                    for line in source:
                        word = line.decode("latin-1").strip()
                        if re.fullmatch(r"[a-z]+(?:'[a-z]+)?", word):
                            lexicon.add(word)
    return lexicon


def proper_names(archive):
    names = set()
    with tarfile.open(archive) as scowl:
        for file in scowl.getmembers():
            if file.isfile() and re.fullmatch(r"scowl-2020\.12\.07/final/english-proper-names\.[0-9]+", file.name):
                with scowl.extractfile(file) as source:
                    names.update(line.decode("latin-1").strip().lower() for line in source)
    return names


def suppress_identifiers(text, names):
    """Remove likely names and bare contact destinations before counting group support."""
    text = URL_PATTERN.sub(IDENTIFIER_BOUNDARY, text)
    text = re.sub(r"(?<!\w)@[\w.-]+", IDENTIFIER_BOUNDARY, text)
    text = re.sub(r"(?i)\b(?:mr|mrs|ms|miss|dr)\.? +[a-z]+(?: +[a-z]{2,})?", IDENTIFIER_BOUNDARY, text)

    def name_pair(match):
        first, second = match.group().split()
        return IDENTIFIER_BOUNDARY if first.lower() in names or second.lower() in names else match.group()

    text = re.sub(r"\b[A-Z][a-z]+ +[A-Z][a-z]+\b", name_pair, text)
    return re.sub(r"\b[A-Za-z]{2,}\b",
                  lambda word: IDENTIFIER_BOUNDARY if word.group().lower() in names else word.group(), text)


def restricted_vocabulary(block, texts, lexicon):
    kind = block["kind"]
    terms = char_features if kind == "char" else word_features
    # Each text is the sole representative of a distinct training group.
    support = Counter(
        term for text in texts
        for term in {feature for segment in text.split(IDENTIFIER_BOUNDARY) for feature in terms(segment)}
    )
    vocabulary = []
    for term in block["vocabulary"]:
        if support[term] < MIN_GROUPS:
            continue
        if kind == "char":
            if not re.fullmatch(r"[ -~]{3,5}", term) or re.search(r"[@0-9]", term):
                continue
        elif lexicon is not None and not all(word in lexicon for word in term.split()):
            continue
        vocabulary.append(term)
    if not vocabulary:
        raise ValueError("An eligible feature block is empty")
    return {term: index for index, term in enumerate(vocabulary)}


def restrict(original, recipe, reviewed_texts, lexicon):
    vectorizer = features(recipe)
    for block, (kind, transformer) in zip(original["blocks"], vectorizer.transformer_list, strict=True):
        if block["kind"] != kind:
            raise ValueError("V6 feature order changed")
        transformer.set_params(vocabulary=restricted_vocabulary(block, reviewed_texts, lexicon))
    return vectorizer


def fit_restricted(vectorizer, train, labels, recipe, seed):
    matrix = vectorizer.fit_transform(train)
    return LogisticRegression(
        C=recipe["C"], class_weight="balanced", max_iter=450, random_state=seed,
    ).fit(matrix, labels)


def project(original, vectorizer):
    """Keep D's numeric parameters in only the eligible, ordered columns."""
    bundle = {**original, "model_id": MODEL_ID, "blocks": []}
    offset = 0
    columns = []
    for block, (_, transformer) in zip(original["blocks"], vectorizer.transformer_list, strict=True):
        allowed = transformer.vocabulary
        indices = [index for index, term in enumerate(block["vocabulary"]) if term in allowed]
        columns.extend(offset + index for index in indices)
        bundle["blocks"].append({
            **block, "vocabulary": [block["vocabulary"][i] for i in indices],
            "idf": [block["idf"][i] for i in indices],
        })
        offset += len(block["vocabulary"])
    bundle["coefficients"] = [[row[i] for i in columns] for row in original["coefficients"]]
    return bundle


def logits_for(bundle, texts):
    model = PortableBlocks(bundle)
    return np.array([model.predict(text)["logits"] for text in texts])


def choose_release_method(recipe, config, texts, labels, groups, lexicons, reviewed):
    original = []
    methods = {(profile, method): [] for profile in lexicons for method in ("project", "refit")}
    truth = []
    for train, validation in training_folds(texts, labels, groups, config):
        train_texts = [texts[i] for i in train]
        holdout = [texts[i] for i in validation]
        vectorizer, d = fit_sparse(recipe, train_texts, labels[train], config["seed"])
        source = export_blocks(vectorizer, d, 1, MODEL_ID)
        original.extend(d.predict(vectorizer.transform(holdout)))
        for profile, lexicon in lexicons.items():
            screened = [reviewed[i] for i in train] if profile == "context" else train_texts
            allowed = restrict(source, recipe, screened, lexicon)
            methods[profile, "project"].extend(logits_for(project(source, allowed), holdout).argmax(axis=1))
            refit = fit_restricted(allowed, train_texts, labels[train], recipe, config["seed"])
            methods[profile, "refit"].extend(refit.predict(allowed.transform(holdout)))
        truth.extend(labels[validation])
    scores = {name: float(f1_score(truth, predictions, average="macro")) for name, predictions in methods.items()}
    selected = max(methods, key=lambda key: (scores[key], key[0] == "common", key[1] == "refit"))
    scores = {"/".join(key): score for key, score in scores.items()}
    scores["unfiltered_arm_d"] = float(f1_score(truth, original, average="macro"))
    return selected, scores


def run(arm_d, scowl, output):
    if digest(arm_d) != ARM_D_SHA256:
        raise ValueError("Expected the exact locked V6 arm D export")
    output.mkdir(parents=True, exist_ok=False)
    original = read_json(arm_d)
    config = read_json(ROOT / "configs/reliability_v6.json")
    recipe = next(item for item in config["challengers"] if item["name"] == "hybrid_word_weighted")
    common = common_words(scowl, 60)
    lexicons = {"common": common, "sms": common_words(scowl, 70) | SMS_TERMS, "context": None}
    names = proper_names(scowl) - common - SMS_TERMS
    parts = load_partitions(("train", "calibration"))
    texts, labels, groups = view(parts["train"])
    representatives = group_representatives(texts, labels, groups)
    train = [texts[index] for index in representatives]
    reviewed = [suppress_identifiers(text, names) for text in train]
    calibration, calibration_labels, calibration_groups = view(parts["calibration"])
    if set(groups) & set(calibration_groups):
        raise ValueError("Training and calibration groups overlap")
    with threadpool_limits(limits=2), warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        (profile, method), scores = choose_release_method(
            recipe, config, train, labels[representatives], groups[representatives], lexicons, reviewed,
        )
        vectorizer = restrict(original, recipe, reviewed if profile == "context" else train, lexicons[profile])
        if method == "refit":
            head = fit_restricted(vectorizer, train, labels[representatives], recipe, config["seed"])
            bundle = export_blocks(vectorizer, head, 1, MODEL_ID)
            calibration_logits = head.decision_function(vectorizer.transform(calibration))
        else:
            bundle = project(original, vectorizer)
            calibration_logits = logits_for(bundle, calibration)
        bundle["temperature"] = fit_temperature(calibration_labels, calibration_logits)
        reference = PortableBlocks(bundle)
        bundle.pop("promotion_status")
        public_bundle = {
            **bundle, "feature_keys": FEATURE_KEYS,
            "blocks": [
                {**block, "vocabulary": [feature_key(term) for term in block["vocabulary"]]}
                for block in bundle["blocks"]
            ],
        }
        model_path = output / "model.json"
        model_path.write_text(json.dumps(public_bundle, ensure_ascii=True, separators=(",", ":")) + "\n", encoding="ascii")
        exported = PortableBlocks(read_json(model_path))
        model_sha = digest(model_path)
        write_json(output / "staged.json", {
            "protocol_id": PROTOCOL_ID, "model_id": MODEL_ID, "model_sha256": model_sha,
            "byte_size": model_path.stat().st_size, "arm_d_sha256": ARM_D_SHA256, "scowl_sha256": SCOWL_SHA256,
            "min_training_groups": MIN_GROUPS, "features": {block["kind"]: len(block["vocabulary"]) for block in bundle["blocks"]},
            "training_groups": len(representatives), "calibration_groups": len(set(calibration_groups)),
            "method": method, "lexicon_profile": profile, "grouped_training_oof_macro_f1": scores,
        })
        development = load_partitions(("development",))["development"]
        dev_texts, dev_labels, dev_groups = view(development)
        if (set(groups) | set(calibration_groups)) & set(dev_groups):
            raise ValueError("Development group overlap")
        expected = np.array([reference.predict(text)["probabilities"] for text in dev_texts])
    released, candidate, _ = development_result(exported, model_path, development, expected)
    baseline, c2, _ = development_result(PortableModel(read_json(MODEL)), MODEL, development)
    summary = {
        **read_json(output / "staged.json"), "development_rows": len(development),
        "development_groups": len(set(dev_groups)), "historical_test_scored": False,
        "independent_cohort": False, "released_model": released, "c2": baseline,
        "paired": paired_comparison(dev_labels, dev_groups, c2, candidate, 10000, config["seed"]),
    }
    write_json(output / "release-evaluation.json", summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm-d", type=Path, required=True)
    parser.add_argument("--scowl", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.arm_d, args.scowl, args.output)


if __name__ == "__main__":
    main()
