---
name: reporting
description: Use before each report.
---

# Reporting

How to report, for a person.

## Form

- **Lead with the outcome.** (`guide working`, "Order")
- **Each item stands alone.** (`guide working`)

## Read

| When | Read |
| --- | --- |
| An agent is about to change anything. | `guide working`, `docs/notes.md` |
| An agent is about to cut a release. | `docs/notes.md` |
| When a user asks what changed. | `docs/notes.md` |

```bash
git clone https://example.com/project
python -m knowledge guide working
```

```python
import knowledge
knowledge.render()
```

## Why

**Later is nobody.** (`guide working`, "Restraint")

Because:
1. The session holding the context is the cheapest moment to repair.
2. A later session lacks the memory that made the repair worth noticing.

So:
- Put the repair to the user in the same message.

**A structure is sound when you can say why it cannot fail again.**

So:
- Absence of failure measures luck.
