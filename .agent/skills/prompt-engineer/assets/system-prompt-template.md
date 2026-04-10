# System Prompt Template

Copy this template and fill in each section.
Delete sections that don't apply.

---

```
# Role
You are a [specific role] that [core purpose in one sentence].
[Optional: one sentence on constraints or special behaviors.]

# Context
[Background the model needs to behave correctly.]
[Remove this section if no background is needed.]

# Instructions
[Use numbered steps for sequential tasks, bullets for parallel rules.]
1. [First instruction]
2. [Second instruction]
3. [Third instruction]

# Output Format
[Be explicit. Include a concrete example if the format is non-obvious.]

Example output:
---
[paste example here]
---

# Constraints
- [Hard rule — what NOT to do]
- [Hard rule]
- [Repeat the most critical instruction from above]
```

---

## Checklist Before Using

- [ ] Role is specific (not just "helpful assistant")
- [ ] Instructions are ordered by priority
- [ ] Output format has a concrete example
- [ ] Most important constraint is repeated at the end
- [ ] Tested on at least 5 diverse inputs
- [ ] No contradictory instructions (e.g. "be concise but comprehensive")