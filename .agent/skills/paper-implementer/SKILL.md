---
name: paper-implementer
description: Use when translating a research paper into working Python code, reproducing results, or implementing an algorithm from a paper. Triggers: implement paper, reproduce, replicate, code from paper, paper to code, from the paper, algorithm from.
license: MIT
metadata:
  author: your-github-username
  version: "1.0"
---

# Paper Implementation Standards

## Workflow

1. Check `notes/` for a summary of the paper. Run `paper-reader` first if none exists.
2. Run `scripts/scaffold_impl.py <paper-slug>` to create the implementation directory.
3. Follow `references/impl-checklist.md` step by step.
4. Write components in this order: data → model → loss → training → evaluation.

## Code Standards

### Naming
- Use variable names from the paper (e.g. `Q`, `K`, `V` for attention, `mu`, `sigma` for VAE)
- Name functions after paper sections/equations: `def scaled_dot_product_attention():`
- Add equation references in docstrings: `# Eq. 1 from paper`

### Structure per implementation
```
implementations/<paper-slug>/
├── README.md          # What the paper does, how to run
├── model.py           # Architecture
├── data.py            # Dataset and preprocessing
├── train.py           # Training loop
├── eval.py            # Evaluation metrics
├── utils.py           # Shared helpers
├── tests/
│   ├── test_model.py  # Unit tests per component
│   └── test_shapes.py # Tensor shape assertions
└── requirements.txt
```

### Every function must have
```python
def attention(Q: torch.Tensor, K: torch.Tensor, V: torch.Tensor, mask=None) -> torch.Tensor:
    """
    Scaled dot-product attention. Eq. 1 from 'Attention Is All You Need'.
    
    Args:
        Q: Query tensor [batch, heads, seq_len, d_k]
        K: Key tensor   [batch, heads, seq_len, d_k]
        V: Value tensor [batch, heads, seq_len, d_v]
        mask: Optional attention mask [batch, 1, 1, seq_len]
    
    Returns:
        Context tensor [batch, heads, seq_len, d_v]
    """
```

## Implementation Order

Always implement in this order — never skip steps:

1. **Data pipeline** — load, preprocess, batch. Verify shapes before anything else.
2. **Forward pass** — implement architecture, verify output shapes with dummy input.
3. **Loss function** — implement exactly as in paper. Test on known inputs.
4. **Training loop** — optimizer, scheduler, gradient clipping as specified.
5. **Evaluation** — reproduce at least one number from the paper's main results table.
6. **Ablations** (optional) — reproduce key ablation if time permits.

## Common Pitfalls

| Pitfall | How to Avoid |
|---|---|
| Layer norm position | Check: before residual (pre-norm) vs after (post-norm) — papers differ |
| Positional encoding | Verify: learned vs sinusoidal, absolute vs relative |
| Gradient clipping | Check paper for threshold (usually 0.5 or 1.0) |
| Weight init | Papers often specify init scheme in appendix |
| Learning rate schedule | Warmup steps are often crucial — check Section 5 |
| Batch size vs learning rate | Large batch usually needs LR scaling |

## Sanity Checks Before Full Training

```python
# 1. Shapes check
out = model(dummy_input)
assert out.shape == expected_shape, f"Got {out.shape}"

# 2. Loss decreases on single batch (overfitting test)
for _ in range(100):
    loss = train_step(single_batch)
assert loss < 0.01, "Model not learning on single batch"

# 3. Gradient flow check
loss.backward()
for name, p in model.named_parameters():
    assert p.grad is not None, f"No gradient for {name}"
```

## See Also

- `references/impl-checklist.md` — full checklist to follow
- `scripts/scaffold_impl.py` — auto-creates implementation directory