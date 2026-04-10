#!/usr/bin/env python3
"""
Scaffold an implementation directory for a paper.
Usage: python scaffold_impl.py <paper-slug>
       python scaffold_impl.py attention-is-all-you-need
"""
from __future__ import annotations
import os
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
IMPL_DIR = ROOT / "implementations"

FILES = {
    "README.md": """\
# {title}

Implementation of [{slug}](https://arxiv.org/search/?searchtype=all&query={slug}).

## Setup

```bash
pip install -r requirements.txt
```

## Train

```bash
python train.py
```

## Evaluate

```bash
python eval.py --checkpoint checkpoints/best.pt
```

## Results

| Metric | Paper | This Impl |
|---|---|---|
| TODO | | |

## Notes

TODO: any deviations from the paper.
""",

    "model.py": """\
\"\"\"
Model architecture for {title}.
Reference: TODO add paper section/equation references.
\"\"\"
from __future__ import annotations
import torch
import torch.nn as nn


class Model(nn.Module):
    \"\"\"TODO: describe the model.\"\"\"

    def __init__(self, config: dict) -> None:
        super().__init__()
        # TODO: define layers based on paper architecture
        pass

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        \"\"\"
        Forward pass.
        
        Args:
            x: Input tensor [batch, ...]
        
        Returns:
            Output tensor [batch, ...]
        \"\"\"
        # TODO: implement forward pass
        raise NotImplementedError
""",

    "data.py": """\
\"\"\"Dataset and data pipeline for {title}.\"\"\"
from __future__ import annotations
from torch.utils.data import Dataset, DataLoader


class PaperDataset(Dataset):
    \"\"\"TODO: describe the dataset.\"\"\"

    def __init__(self, split: str = "train") -> None:
        self.split = split
        # TODO: load data
        self.data: list = []

    def __len__(self) -> int:
        return len(self.data)

    def __getitem__(self, idx: int):
        # TODO: return (input, label) pair
        return self.data[idx]


def get_dataloader(split: str, batch_size: int = 32) -> DataLoader:
    \"\"\"Return a DataLoader for the given split.\"\"\"
    dataset = PaperDataset(split)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=(split == "train"),
        num_workers=4,
        pin_memory=True,
    )
""",

    "train.py": """\
\"\"\"Training loop for {title}.\"\"\"
from __future__ import annotations
import torch
import torch.nn as nn
from pathlib import Path
from model import Model
from data import get_dataloader

# ── Config ────────────────────────────────────────────────────────────────────
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
EPOCHS = 100
BATCH_SIZE = 32
LR = 1e-3
GRAD_CLIP = 1.0
CHECKPOINT_DIR = Path("checkpoints")
CHECKPOINT_DIR.mkdir(exist_ok=True)

config = {
    # TODO: add model hyperparameters from paper
}


def train() -> None:
    model = Model(config).to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)
    criterion = nn.CrossEntropyLoss()  # TODO: change if needed

    train_loader = get_dataloader("train", BATCH_SIZE)
    val_loader = get_dataloader("val", BATCH_SIZE)

    best_val_loss = float("inf")

    for epoch in range(EPOCHS):
        # Train
        model.train()
        total_loss = 0.0
        for batch in train_loader:
            inputs, labels = [x.to(DEVICE) for x in batch]
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), GRAD_CLIP)
            optimizer.step()
            total_loss += loss.item()

        # Validate
        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for batch in val_loader:
                inputs, labels = [x.to(DEVICE) for x in batch]
                outputs = model(inputs)
                val_loss += criterion(outputs, labels).item()

        val_loss /= len(val_loader)
        scheduler.step()

        print(f"Epoch {epoch+1}/{EPOCHS} | "
              f"Train: {total_loss/len(train_loader):.4f} | "
              f"Val: {val_loss:.4f}")

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), CHECKPOINT_DIR / "best.pt")


if __name__ == "__main__":
    train()
""",

    "eval.py": """\
\"\"\"Evaluation script for {title}.\"\"\"
from __future__ import annotations
import argparse
import torch
from model import Model
from data import get_dataloader

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

config = {}  # TODO: same as train.py


def evaluate(checkpoint: str) -> dict:
    model = Model(config).to(DEVICE)
    model.load_state_dict(torch.load(checkpoint, map_location=DEVICE))
    model.eval()

    test_loader = get_dataloader("test")
    correct = total = 0

    with torch.no_grad():
        for batch in test_loader:
            inputs, labels = [x.to(DEVICE) for x in batch]
            outputs = model(inputs)
            preds = outputs.argmax(dim=-1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

    metrics = {"accuracy": correct / total}
    print(f"Test accuracy: {metrics['accuracy']:.4f}")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", default="checkpoints/best.pt")
    args = parser.parse_args()
    evaluate(args.checkpoint)
""",

    "utils.py": """\
\"\"\"Shared utilities for {title}.\"\"\"
from __future__ import annotations
import torch
import random
import numpy as np


def set_seed(seed: int = 42) -> None:
    \"\"\"Set all random seeds for reproducibility.\"\"\"
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def count_parameters(model: torch.nn.Module) -> int:
    \"\"\"Count trainable parameters in a model.\"\"\"
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
""",

    "tests/test_model.py": """\
\"\"\"Unit tests for model components.\"\"\"
import pytest
import torch
from model import Model


@pytest.fixture
def config():
    return {}  # TODO: minimal test config


@pytest.fixture
def model(config):
    return Model(config)


def test_model_forward_shape(model):
    \"\"\"Model output shape should match expected.\"\"\"
    x = torch.randn(2, 10)  # TODO: adjust input shape
    out = model(x)
    assert out.shape == (2, 10), f"Unexpected shape: {out.shape}"  # TODO: adjust


def test_model_no_nan(model):
    \"\"\"Model output should not contain NaN or Inf.\"\"\"
    x = torch.randn(2, 10)
    out = model(x)
    assert not torch.isnan(out).any(), "NaN in output"
    assert not torch.isinf(out).any(), "Inf in output"


def test_gradient_flow(model):
    \"\"\"All parameters should receive gradients.\"\"\"
    x = torch.randn(2, 10)
    out = model(x)
    out.sum().backward()
    for name, p in model.named_parameters():
        assert p.grad is not None, f"No gradient for: {name}"
""",

    "requirements.txt": """\
torch>=2.0.0
numpy>=1.24.0
# TODO: add paper-specific dependencies
""",
}


def scaffold(slug: str) -> None:
    title = slug.replace("-", " ").title()
    impl_path = IMPL_DIR / slug

    if impl_path.exists():
        print(f"⚠️  Implementation already exists: {impl_path}")
        sys.exit(1)

    (impl_path / "tests").mkdir(parents=True, exist_ok=True)
    (impl_path / "checkpoints").mkdir(exist_ok=True)

    for filename, template in FILES.items():
        fpath = impl_path / filename
        fpath.parent.mkdir(parents=True, exist_ok=True)
        fpath.write_text(template.format(slug=slug, title=title))

    # gitkeep for checkpoints
    (impl_path / "checkpoints" / ".gitkeep").touch()

    print(f"✅ Scaffolded implementation: {impl_path}")
    print(f"   Files created: {', '.join(FILES.keys())}")
    print(f"\n→ Next: fill in model.py, data.py following impl-checklist.md")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("slug", help="Paper slug, e.g. attention-is-all-you-need")
    args = parser.parse_args()
    scaffold(args.slug)


if __name__ == "__main__":
    main()