#!/usr/bin/env python3
"""
Execution Economy — Task Classifier

Classifies a task description into L1-L4 complexity levels.
Returns the recommended execution method and estimated token cost.

Usage:
    python classify_task.py "Import 10,000 CSV records into the database"
    # → L1 — Pure data. Use a script. 0 tokens.

    python classify_task.py "Why are our Q2 sales declining in Europe?"
    # → L4 — Strategic reasoning. LLM as primary engine. Full tokens.
"""

import re
import sys


def classify_task(description: str) -> str:
    """
    Classify a task description into L1-L4.

    Args:
        description: Natural language description of the task.

    Returns:
        Classification result with level, reasoning, and recommendation.
    """
    desc = description.lower().strip()

    if not desc:
        return "ERROR: Empty task description."

    # ── L1: Pure data movement ──
    # Signals: import, export, convert, move, aggregate, batch, copy, upload
    # Characteristic: no judgment needed, deterministic transformation
    l1_signals = [
        "import", "export", "convert", "convert to", "convert from",
        "move data", "aggregate", "batch", "copy", "upload", "download",
        "etl", "extract", "load data", "transfer", "migrate",
        "csv", "json", "xml", "database dump",
    ]
    if any(s in desc for s in l1_signals):
        return (
            "L1 — Pure data movement\n"
            "Execution: Script or DB query\n"
            "Token cost: 0\n"
            "Recommendation: Write a script. Do not involve an LLM.\n"
            "Example: import_csv.py, pg_dump, pandas aggregation"
        )

    # ── L2: Data + deterministic rules ──
    # Signals: group, filter, map, validate, check, threshold, template
    # Characteristic: rules are known, only execution is needed
    l2_signals = [
        "group", "filter", "map", "validate", "check",
        "threshold", "template", "fill", "populate",
        "categorize", "classify by rule", "lookup",
        "join", "merge", "deduplicate", "normalize",
        "transform", "reformat", "sort", "rank",
    ]
    if any(s in desc for s in l2_signals):
        return (
            "L2 — Data + deterministic rules\n"
            "Execution: Script + config file\n"
            "Token cost: ~0 (config design only)\n"
            "Recommendation: Script handles all logic. Only use LLM for "
            "writing the config/rules if they're complex.\n"
            "Example: threshold_check.py --config rules.yaml"
        )

    # ── L4: Pattern recognition + strategy ──
    # Signals: strategy, why, root cause, analyze, recommend, trend, competitor
    # Characteristic: requires reasoning, no deterministic answer
    l4_signals = [
        "strategy", "strategic", "why", "root cause",
        "analyze", "analysis", "recommend", "recommendation",
        "trend", "competitor", "competitive", "market",
        "diagnose", "predict", "forecast", "scenario",
        "evaluate", "assessment", "framework", "roadmap",
        "synthesize", "insight", "implication",
    ]
    if any(s in desc for s in l4_signals):
        return (
            "L4 — Pattern recognition + strategy\n"
            "Execution: LLM as primary engine\n"
            "Token cost: Full LLM (worth the cost)\n"
            "Recommendation: Use LLM for reasoning. Script preps inputs.\n"
            "Example: Browser scrape market data → LLM writes analysis"
        )

    # ── L3: Data + judgment (default for mixed/unclear) ──
    return (
        "L3 — Data + judgment needed\n"
        "Execution: Script preps data → LLM makes final 1-2 calls\n"
        "Token cost: LLM only for the judgment step\n"
        "Recommendation: Script does heavy lifting (aggregate, filter, "
        "format). LLM only decides what's notable, flags anomalies, "
        "or makes the final classification.\n"
        "Example: Script aggregates daily metrics → LLM flags "
        "deviations >2 standard deviations"
    )


def demo_mode():
    """Run through example classifications."""
    examples = [
        "Import 10,000 CSV records into the database",
        "Extract and transform data from API, load to warehouse",
        "Group sales by region and calculate average",
        "Validate all email addresses in the user table",
        "Classify support tickets into categories based on fixed rules",
        "Summarize this week's top 3 customer complaints",
        "Flag any transactions that look unusual",
        "Why are our Q2 sales declining in Europe?",
        "Analyze competitor pricing strategy and recommend positioning",
        "Build a 3-year market expansion roadmap for Southeast Asia",
        "Normalize all phone numbers to E.164 format",
        "Merge customer records from two CRM exports",
    ]
    print(f"{'='*60}")
    print("  Execution Economy — Demo Classifications")
    print(f"{'='*60}\n")
    for ex in examples:
        result = classify_task(ex)
        lines = result.split("\n")
        print(f"📋 Task: {ex}")
        print(f"   {' | '.join(lines[:2])}")
        print()


def interactive_mode():
    """Read task descriptions from stdin."""
    print("Execution Economy Classifier (Ctrl+D to exit)")
    print("-" * 40)
    for line in sys.stdin:
        line = line.strip()
        if line:
            print("\n" + classify_task(line))
            print("-" * 40)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Classify from command line argument
        print("\n" + classify_task(" ".join(sys.argv[1:])))
    elif not sys.stdin.isatty():
        # Piped input
        interactive_mode()
    else:
        # Demo mode
        demo_mode()
