---
name: execution-economy
description: Framework for choosing the right execution approach per task complexity — L1(script/db) to L4(LLM-deep reasoning). Minimizes token waste without sacrificing capability.
version: 1.0.0
author: Hermes Skills
---

# Execution Economy

A framework for deciding **how much LLM to use per task**.

Every AI agent faces the same problem: LLM tokens are finite, but task complexity varies wildly. Using a $50/hour reasoning model to sort a CSV is waste. Using a shell script to diagnose a market shift is just as wrong.

This framework gives you a **repeatable decision tree**:

- **L1-L2** → Zero tokens. Scripts and databases.
- **L3** → Minimal tokens. Script preps, LLM judges.
- **L4** → Full tokens. LLM as primary reasoning engine.

---

## L1-L4 Complexity Scale

| Level | Characteristic | Tool | Token Cost | Example Tasks |
|:-----:|:--------------|:----:|:----------:|:-------------|
| **L1** | Pure data movement | Script / DB | **0** | CSV import, record transfer, aggregation, format conversion |
| **L2** | Data + deterministic rules | Script + config | **~0** | Group-by, threshold check, field mapping, template fill |
| **L3** | Data + judgment needed | LLM inference + script prep | **LLM only on final call** | Trend summary, anomaly classification, cross-table correlation |
| **L4** | Pattern recognition + strategy | LLM as primary engine | **Full LLM, worth the cost** | Competitive analysis, root cause diagnosis, strategic recommendation |

### The Wrong Instinct

Don't default to "script first, LLM second." The correct default is:

```
1. Classify the task: L1 / L2 / L3 / L4
2. L1-L2 → script (0 tokens). No debate.
3. L3 → script prepares data, LLM does the final 1-2 judgment calls.
4. L4 → LLM as primary engine. Don't cheap out.
```

**Pure scripts have high automation rate but lose competitiveness at higher complexity levels.** The distinction is NOT script vs LLM. It's L1-L2 vs L3-L4. Use the right tool for the level.

---

## The 30% Rule — Rebuild vs Patch

When working with an existing system that has data quality issues, the most expensive mistake is **incremental patching on a broken foundation**.

### Degenerate Case Detection

If any of these is true, **delete and rebuild** from ground truth:

| Condition | Threshold | Real-World Example |
|:----------|:---------:|:------------------|
| Missing data rate | >30% of records missing | 700/4,000 records loaded (83% missing) |
| Duplicate rate | >10% of records are duplicates | 200/700 record keys duplicated |
| Foreign key match rate | <50% of FK references resolve | 0/12K references matched (type mismatch) |
| Multiple stale versions | >2 competing versions of same data | Three competing tables with same purpose |

**The Mistake:** Trying to fix incrementally (delete duplicates + add missing + match keys) leads to 5x more API calls, 3x more context tokens, and a frustrated user.

**The Correct Approach:**

```
1. RENAME old table (free up name, keep as backup)
2. REBUILD from source (ground truth)
3. RE-WRITE all associated tables from clean data
4. DELETE old backup after verification
```

**Token comparison from a real case:**
- Incremental fix: ~5K tokens across 6 iterations, still broken
- Delete & rebuild: ~3K tokens in 2 iterations, clean result

**When NOT to rebuild:** If modifying <100 records, or the data is manually curated with no source backup, incremental is fine.

---

## Decision Tree

```
Task arrives
  │
  ├─ 🔴 GLOBAL AUDIT — run pre-flight check
  │    (count records, check key match rate, compare vs source)
  │    If defects >30% → jump to REBUILD
  │
  ├─ Pure data work? (move/aggregate/format/convert)
  │    └─ L1 → Script or DB query. 0 tokens.
  │
  ├─ Data + deterministic rules? (if-then, group-by, threshold)
  │    └─ L2 → Script + config. ~0 tokens.
  │
  ├─ Data + judgment? (what's notable? is this abnormal?)
  │    └─ L3 → Script prepares data → LLM makes 1-2 calls.
  │            Script does the heavy lifting. LLM does the thinking.
  │
  ├─ Pattern/strategy? (why is this happening? what should we do?)
  │    └─ L4 → LLM as primary engine. Script prepares inputs.
  │            Worth the cost. Don't cheap out here.
  │
  └─ 🔴 REBUILD PATH — for systems failing the 30% rule
       └─ Rename old → Create fresh from source → Rewrite dependent data
           (NOT: delete duplicates + patch missing + fix FKs one by one)
```

---

## Pre-Flight Checks

### Audit Gate — Before ANY system operation

```python
# 1. Count ALL related tables/data sources, not just the one you're fixing
# 2. For each source: total records, unique count, null-key count
# 3. For key relationships: sample 30 records and test match rate
# 4. Compare against ground-truth source (CSV, API, database)
# 5. If any source has >30% missing/duplicate/invalid → REBUILD, don't patch
```

### Data Quality Gate — Before ANY bulk write (>50 records)

```python
# BEFORE writing, ALWAYS:
# 1. Sample data quality
sample = fetch_first_n_records(source, 50)
for record in sample:
    check: are key fields populated?
    check: do foreign keys match target tables?
    check: are numeric fields actually numeric? (not 'N/A', 'TBD', '')
    check: are date fields parseable?

# 2. Count true positives (not total records)
total = count_all(source)
valid = count_with_valid_keys(source, target)
print(f"Total={total}, Valid={valid}, Invalid={total-valid}")

# 3. If invalid > 10% of total → STOP. Investigate format mismatch.
#    Common causes: type mismatch (int vs str), different encoding,
#    whitespace issues, closed/archived records in source
```

**Real lesson:** 12,000 source records → only 4,500 were valid (63% garbage). The root cause was a type mismatch: foreign key values were stored as text in the source but numeric in the target. A simple `str(key)` mismatch caused zero matches until the actual values were sampled.

---

## Pre-write Verification Template

```python
def verify_before_write(source, target, foreign_key_field):
    """Verify FK integrity before bulk writing"""
    # Load target keys
    target_keys = set()
    for item in fetch_all(target):
        target_keys.add(normalize_key(item[foreign_key_field]))

    # Sample source
    total, valid = 0, 0
    for item in fetch_all(source):
        total += 1
        key = normalize_key(item[foreign_key_field])
        if key in target_keys:
            valid += 1

    ratio = valid / max(total, 1)
    if ratio < 0.5:
        raise RuntimeError(
            f"Only {ratio*100:.0f}% key match rate. Aborting. "
            f"Check format: source key='{sample_key}' vs target key='{sample_key2}'"
        )
    return ratio
```

**Archive mismatched records** — don't silently discard them. Create an `{source}_unmatched` view so the operator can investigate.

---

## Token Allocation Heuristics

| Aspect | Wasteful | Efficient |
|:-------|:---------|:----------|
| Batch data write | 100x individual calls | 1x batch script |
| CSV aggregation | Read into context + LLM sum | Python aggregation |
| Daily data refresh | LLM agent runs every time | cron + script (0 tokens) |
| Field repair | Read → report → ask → write | Single read+process+write script |
| Strategy decision | Hardcoded formula | LLM with full context |
| Anomaly detection | Rules-only (misses outliers) | Script preps → LLM flags notable ones |

### The Batch Rule

For L1/L2 data tasks: use a single script that does the entire job in ONE call. This replaces 10-100 tool calls with 1.

```python
# ❌ Don't: read → inspect → report → write_first → report → write_second → ...
# ✅ Do: one script that reads all → processes → writes all → reports result
```

For L3/L4 judgment tasks: use scripts to PREPARE data (aggregate, filter, format), then pass the prepared data to LLM for reasoning.

---

## When NOT to Optimize

- Single-record operations (1-5 items): direct tool calls are fine
- Tasks that genuinely need per-step LLM judgment: optimizing here sacrifices quality
- The script is more complex to write than running manually: use judgment

The goal is **reasonable** allocation, not maximum script coverage.

---

## Lightweight Self-Closing Loop (for Demo Systems)

When building a demo: go **lightweight, self-contained, one script**.

### Production vs Demo

| Dimension | Production | Demo |
|:----------|:-----------|:-----|
| Goal | Comprehensive coverage | Visible improvement over time |
| Approach | Multi-agent, complex pipelines | One script, self-contained loop |
| External deps | Many APIs, paid subscriptions | Zero or minimal |
| Output | Deep insights, market analysis | Data quality trend, "80%→95%" |

### The Self-Audit Loop

```
Day N-1             Day N                 Day N+1
  │                   │                      │
  ▼                   ▼                      ▼
Data cron → Audit script → Found: 80% complete → Log to audit trail → Compare: 80%→90%↑
                        ↓                                    ↑
                     Suggestion: add 10 more keywords ────────┘
```

### Anti-Patterns

| Pitfall | Symptom | Correction |
|:--------|:--------|:-----------|
| **Benchmarking against pro tools** | "Keepa has this, we need it too" | Your system is a demo, not a competitor |
| **Multi-agent architecture** | "I'll design 7 new agent roles" | Stop — one script, one cron, one table |
| **Fancy visualization** | "Let's build a dashboard" | A simple log + notification is enough |
| **External API chase** | "We should buy API X" | Not unless explicitly requested |
| **Architecture redesign** | "The whole system needs restructuring" | 1 new file, 1 cron change, done |

---

## Plan → Confirm → Execute Protocol

### The Iron Rule

For ANY task that involves:
- Modifying system configuration files
- Executing multi-step operations (>3 steps)
- Making changes that could break something

**Do this FIRST, in order:**

```
STEP 1: AUDIT — Read current state. Map the gap.
STEP 2: FORMULATE — Write the plan (what, order, risks, verification).
STEP 3: PRESENT — Show the user. Wait for confirmation.
STEP 4: EXECUTE — Backup first. Make changes. Verify. Report.
```

### What a Plan Must Include

| Element | Required | Example |
|:--------|:--------:|:--------|
| What's wrong (current state) | ✅ | "Config only has 7 entries, needs 16" |
| What needs to change | ✅ | "Rename 5 variables + add 16 entries" |
| Files that will be modified | ✅ | "app.conf, credentials.env" |
| Order of operations | ✅ | "① backup → ② fix names → ③ add entries → ④ restart service" |
| Risk assessment | ✅ | "Service will restart, ~30s downtime" |
| Options (if tradeoffs exist) | ✅ | "A) Manual reset vs B) Unified account" |
| Recommendation | ✅ | "Option A because..." |

### When to Skip

- Read-only operations (auditing, listing)
- Single-step operations with no side effects
- Urgent fixes the user explicitly said "go ahead" to

## License

MIT — do what you want, attribution appreciated.
