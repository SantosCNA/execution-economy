# Execution Economy

**A framework for deciding how much LLM to spend on each task.**

LLM tokens are the new CPU cycles — but unlike CPU cycles, they're not free and they're not equally good at everything. This skill gives you a repeatable decision tree to allocate tokens where they matter and save them where they don't.

```
Task arrives
  │
  ├─ Pure data work?              → L1  (script/db, 0 tokens)
  ├─ Data + deterministic rules?  → L2  (script + config, ~0 tokens)
  ├─ Data + judgment?             → L3  (script preps, LLM judges)
  ├─ Pattern/strategy?            → L4  (LLM as primary engine)
  └─ System >30% defective?       → 🔴 REBUILD (don't patch)
```

---

## Why This Exists

Everyone building with LLMs faces the same question: *"Should I use the LLM for this, or write a script?"*

The naive answers are both wrong:

- ❌ **"Always use the LLM"** — Your token bill explodes. Simple data tasks that a 10-line script does in 0.1s consume 10K+ tokens and minutes of latency.
- ❌ **"Always script it"** — You lose competitiveness. Strategic analysis, anomaly detection, pattern recognition — these are what LLMs are actually good at. Pure scripts lack judgment.

**Execution Economy is the middle path.** It classifies tasks by complexity, then assigns the right execution method: from zero-token scripts to full LLM reasoning.

---

## The L1-L4 Scale

| Level | Meaning | Execution Method | Token Cost |
|:-----:|:--------|:-----------------|:----------:|
| **L1** | Pure data movement | Script / DB query | **0** |
| **L2** | Data + deterministic rules | Script + config | **~0** |
| **L3** | Data + judgment needed | Script preps → LLM decides | **LLM only for final call** |
| **L4** | Pattern recognition + strategy | LLM as primary engine | **Full LLM, worth it** |

### Examples

- **L1**: Import a CSV, aggregate records, format conversion — *just write the script*
- **L2**: Map fields, apply threshold filters, template filling — *still a script*
- **L3**: "Is this anomaly worth flagging?" "Which of these trends is notable?" — *script preps data, LLM makes the call*
- **L4**: "What's our competitor's strategy?" "Why is this metric dropping?" — *LLM all the way*

---

## The 30% Rule

The most expensive token mistake is **incremental patching on a broken foundation**.

| Condition | Threshold | What It Looks Like |
|:----------|:---------:|:-------------------|
| Missing data | >30% | 700 records loaded out of 4,000 expected |
| Duplicates | >10% | 200 out of 700 records have duplicate keys |
| Key mismatch | >50% of references fail | 0 out of 12K foreign keys match |
| Stale versions | >2 competing versions | Three tables with the same purpose |

**The fix is counterintuitive: delete and rebuild.**

Instead of fixing incrementally (delete duplicates → add missing records → fix key formats → ...), do this:

```
1. RENAME old data (preserve as backup)
2. REBUILD from source (ground truth)
3. REWRITE all dependent data from clean records
4. DELETE old backup after verification
```

**Real benchmark:** Incremental fix took ~5K tokens across 6 iterations and was still broken. Rebuild from source took ~3K tokens in 2 iterations and was clean.

---

## Quick Start

### 1. Classify your task

```python
def classify_task(description):
    """Classify a task into L1-L4."""
    description = description.lower()

    # L1 signals: pure data movement
    if any(w in description for w in ["import", "export", "convert", "move",
                                        "aggregate", "batch", "copy", "upload"]):
        return "L1 — Pure data. Use a script. 0 tokens."

    # L2 signals: data + rules
    if any(w in description for w in ["group", "filter", "map", "validate",
                                        "check", "threshold", "template"]):
        return "L2 — Deterministic rules. Script + config. ~0 tokens."

    # L4 signals: strategy, pattern, analysis
    if any(w in description for w in ["strategy", "why", "root cause", "analyze",
                                        "recommend", "trend", "competitor"]):
        return "L4 — Strategic reasoning. LLM as primary engine. Full tokens."

    # Default to L3: judgment needed
    return "L3 — Needs judgment. Script preps data → LLM makes final call."
```

### 2. Run the pre-flight check

Before modifying an existing system:

```python
# For each data source:
# 1. Count total records
# 2. Count unique keys
# 3. Test foreign key match rate (sample 30)
# 4. Compare against ground truth
# If any dimension exceeds 30% defects → REBUILD
```

### 3. Apply the decision tree

```
1. Read-only task?              → Go ahead, no gate needed.
2. Single-step with no risks?   → Execute directly.
3. Multi-step or config change? → Audit → Plan → Present → Confirm → Execute.
```

---

## Full Documentation

See [SKILL.md](./SKILL.md) for the complete framework, including:

- [x] L1-L4 complexity scale with detailed definitions
- [x] The 30% rule — when to rebuild vs patch
- [x] Decision tree with pre-flight checks
- [x] Token allocation heuristics
- [x] Data quality gate template
- [x] Plan → Confirm → Execute protocol
- [x] Lightweight self-closing loop pattern

---

## License

MIT

---

*Built from real usage — corrected, iterated, and battle-tested across production systems.*
