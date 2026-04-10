# Paper Implementation Checklist

Use this checklist for every paper you implement. Check off each item as you complete it.

---

## Phase 0 — Understand Before Coding

- [ ] Read the summary in `notes/<paper>.md` (or create one with `paper-reader`)
- [ ] Identify the paper's **main claim** (one sentence)
- [ ] List all **equations** that need to be implemented
- [ ] List all **hyperparameters** from the paper (usually in a table or appendix)
- [ ] Find the **official code** (check paper footer, GitHub, Papers With Code)
- [ ] Run `python scripts/scaffold_impl.py <paper-slug>`

---

## Phase 1 — Data Pipeline

- [ ] Identify the dataset(s) used (Section: Experiments)
- [ ] Implement `PaperDataset.__getitem__` returning correct `(input, label)` shapes
- [ ] Print a single batch and verify shapes manually
- [ ] Verify preprocessing matches paper (normalization values, tokenizer, etc.)
- [ ] Test `DataLoader` iterates without errors

---

## Phase 2 — Model Architecture

- [ ] Draw the architecture from Figure 1 before coding
- [ ] Implement each sub-component as a separate class/function
- [ ] Add equation reference comments: `# Eq. 3`
- [ ] Run `model(dummy_input)` and print output shape
- [ ] Verify parameter count matches paper (usually stated in text)

```python
# Quick parameter count check
print(f"Parameters: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
```

---

## Phase 3 — Loss Function

- [ ] Identify the loss function (often in "Training" or "Objective" section)
- [ ] Implement as a standalone function with docstring + equation ref
- [ ] Test on known inputs with manually computed expected values
- [ ] Verify loss value is in a reasonable range at initialization

---

## Phase 4 — Training Loop

- [ ] Optimizer: verify type (Adam/AdamW/SGD) and parameters (lr, betas, weight decay)
- [ ] LR schedule: warmup steps, decay type — check paper carefully
- [ ] Gradient clipping: check paper for threshold
- [ ] **Overfitting test**: does the model overfit a single batch? (it should)

```python
# Overfitting sanity check — should reach near-zero loss
batch = next(iter(train_loader))
for i in range(200):
    loss = train_step(batch)
    if i % 50 == 0: print(f"Step {i}: {loss:.4f}")
```

---

## Phase 5 — Evaluation

- [ ] Implement metric(s) from the paper (accuracy, BLEU, F1, perplexity, etc.)
- [ ] Run evaluation on validation set
- [ ] Compare to **at least one number** from the paper's results table
- [ ] Document any gap between your results and the paper

---

## Phase 6 — Reproduce a Result

- [ ] Train for at least a few epochs (or to convergence if feasible)
- [ ] Run eval and fill in `README.md` results table
- [ ] Note any deviations from the paper (different dataset size, fewer epochs, etc.)

---

## Phase 7 — Code Quality

- [ ] All functions have type hints and docstrings
- [ ] All tensor shape comments are accurate
- [ ] `tests/test_model.py` passes: `pytest tests/`
- [ ] No hardcoded paths or API keys
- [ ] `requirements.txt` is complete

---

## Common Differences Between Papers and Reproductions

| Area | What to Double-Check |
|---|---|
| Layer Norm | Pre-norm vs post-norm (huge difference in transformers) |
| Dropout | Check exact positions and rates |
| Bias terms | Some papers disable bias in specific layers |
| Weight tying | Input/output embedding weight sharing |
| Mixed precision | Paper may use fp16/bf16 for training |
| Data augmentation | Easy to miss in appendix |
| Early stopping | Criterion for saving "best" model |