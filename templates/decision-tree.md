# Execution Economy — Decision Tree (One-Page Reference)

```
TASK ARRIVES
    │
    ├── READ-ONLY? (audit, list, read)
    │     └─→ ✅ Go ahead. No gate needed.
    │
    ├── SINGLE-STEP? (user said "go ahead")
    │     └─→ ✅ Execute directly.
    │
    └── MULTI-STEP or CONFIG CHANGE?
          └─→ 🛑 STOP. Run the decision tree below.


DECISION TREE
════════════

1. 🔴 GLOBAL AUDIT GATE
   ┌─────────────────────────────────────┐
   │ Count all related tables/data       │
   │ Check FK match rate (sample 30)     │
   │ Compare against ground truth        │
   │ IF defects >30% → REBUILD (skip 2)  │
   └─────────────────────────────────────┘
                    │
       ┌────────────┴────────────┐
       │                         │
    <30% defects            ≥30% defects
       │                         │
       ▼                         ▼
  Continue ➜             🔴 REBUILD PATH
                            │
2. CLASSIFY LEVEL            ├─ RENAME old (backup)
   ├─ L1: Pure data?         ├─ REBUILD from source
   │   → Script/DB (0 tok)   ├─ REWRITE dependents
   ├─ L2: Data+rules?        └─ DELETE old after verify
   │   → Script+config (~0)
   ├─ L3: Data+judgment?
   │   → Script preps, LLM decides
   └─ L4: Pattern/strategy?
       → LLM as primary engine


LEVEL COMPARISON
════════════════

L1  Pure data move       Script/db          0 tokens
L2  Data + rules         Script + config    ~0 tokens
L3  Data + judgment      Script→LLM call    Minimal LLM
L4  Strategy/pattern     LLM primary        Full LLM


THE 30% RULE
════════════

CONDITION                THRESHOLD   RESPONSE
─────────────────────────────────────────────
Missing records          >30%        Rebuild from source
Duplicate records        >10%        Deduplicate or rebuild
FK match failure         >30%        Fix format or rebuild
Stale versions           >2          Delete all, rebuild one


TOKEN ALLOCATION
════════════════

WASTEFUL                          EFFICIENT
─────────────────────────────────────────────
100x tool calls for batch         1x batch script
LLM sums up a CSV                Python aggregation
LLM agent runs daily cron        cron + script (0 tok)
Read→report→ask→write fields     Single read+process+write


PLAN → CONFIRM → EXECUTE
════════════════════════

STEP 1: AUDIT    Read current state. What's the gap?
STEP 2: FORMULATE Write plan (what, order, risks, verify)
STEP 3: PRESENT  Show user. Wait for confirmation.
STEP 4: EXECUTE  Backup → change → verify → report
