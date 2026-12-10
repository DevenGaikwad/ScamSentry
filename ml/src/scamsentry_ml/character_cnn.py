"""Optional CPU-only character CNN for offline research. No pretrained weights."""
import numpy as np
import torch
from torch import nn

from .contracts import normalize


class CharacterCNN(nn.Module):
    def __init__(self, alphabet, config):
        super().__init__()
        self.alphabet = alphabet
        self.length = config["length"]
        width = config["embedding"]
        channels = config["channels"]
        self.embedding = nn.Embedding(len(alphabet) + 2, width, padding_idx=0)
        self.convolutions = nn.ModuleList(
            nn.Conv1d(width, channels, kernel) for kernel in config["kernels"]
        )
        self.classifier = nn.Linear(channels * len(self.convolutions), 3)

    def encode(self, texts):
        ids = torch.zeros((len(texts), self.length), dtype=torch.long)
        for i, text in enumerate(texts):
            codes = [self.alphabet.get(char, 1) for char in normalize(text)[:self.length]]
            ids[i, :len(codes)] = torch.tensor(codes, dtype=torch.long)
        return ids

    def forward(self, ids):
        lengths = ids.ne(0).sum(dim=1)
        embedded = self.embedding(ids).transpose(1, 2)
        pooled = []
        for conv in self.convolutions:
            features = torch.relu(conv(embedded))
            ends = torch.arange(features.size(2)) + conv.kernel_size[0]
            invalid = ends[None, :] > lengths[:, None]
            pooled.append(features.masked_fill(invalid[:, None, :], 0).amax(dim=2))
        return self.classifier(torch.cat(pooled, dim=1))

    @torch.no_grad()
    def scores(self, texts):
        self.eval()
        batches = self.encode(texts).split(128)
        return torch.cat([self(batch) for batch in batches]).numpy().astype(float)


def fit_cnn(texts, labels, config, seed, epochs, validation=None):
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    chars = sorted({char for text in texts for char in normalize(text)[:config["length"]]})
    model = CharacterCNN({char: i for i, char in enumerate(chars, 2)}, config)
    inputs = model.encode(texts)
    target = torch.tensor(labels, dtype=torch.long)
    weights = torch.tensor(len(labels) / (3 * np.bincount(labels)), dtype=torch.float32)
    loss = nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.Adam(model.parameters(), lr=config["learning_rate"])
    trajectory = []
    for _ in range(epochs):
        model.train()
        for indices in torch.randperm(len(target)).split(config["batch_size"]):
            optimizer.zero_grad(set_to_none=True)
            value = loss(model(inputs[indices]), target[indices])
            if not torch.isfinite(value):
                raise ValueError("Non-finite CNN loss")
            value.backward()
            optimizer.step()
        if validation is not None:
            trajectory.append(model.scores(validation))
    return model, trajectory
