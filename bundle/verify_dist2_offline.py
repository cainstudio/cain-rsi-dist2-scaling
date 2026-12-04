#!/usr/bin/env python3
"""Standalone verifier for RSI-DIST-2 (record-level). Imports no CAIN code."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

CAPS = [8, 16, 24, 32, 48, 56]
KS = [2, 4, 8, 16, 24]


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    fails = []

    def check(name, cond, detail=""):
        print(("PASS  " if cond else "FAIL  ") + name + (f"  [{detail}]" if detail and not cond else ""))
        if not cond:
            fails.append(name)

    pre = json.loads((root / "PREREGISTRATION.json").read_text())
    salts = json.loads((root / "SALTS.json").read_text())
    check("salt commitment", hashlib.sha256(salts["salt"].encode()).hexdigest() == pre["salt_commitment"])
    rows = [json.loads(l) for l in (root / "ROWS.jsonl").read_text().splitlines() if l.strip()]
    ana = json.loads((root / "ANALYSIS.json").read_text())
    cells = {}
    for r in rows:
        cells.setdefault(f"{r['k']}|{r['cap']}", []).append(r["coverage"])
    bad = [k for k in ana["cells"]
           if abs(round(statistics.mean(cells[k]), 4) - ana["cells"][k]["mean"]) > 1e-9]
    check("cells recompute", not bad, str(bad[:3]))

    def req(k):
        for c in CAPS:
            if statistics.mean(cells[f"{k}|{c}"]) >= 0.90:
                return c
        return None
    check("required caps recompute", all(req(k) == ana["required_cap"][str(k)] for k in KS),
          str({k: req(k) for k in KS}))
    check("H1", ana["verdicts"]["H1_required_monotone_in_k"] == "CONFIRMED")
    check("H2", ana["verdicts"]["H2_required_equals_8_plus_k"] == "CONFIRMED")
    check("H3", ana["verdicts"]["H3_step_at_least_8"] == "CONFIRMED")
    check("H4", ana["verdicts"]["H4_independent_below_90_at_56"] == "CONFIRMED")
    check("verdict", ana["verdict"] == "DISTRIBUTION_SCALING_CONFIRMED", ana["verdict"])

    man = json.loads((root / "MANIFEST.json").read_text())
    for f, h in man["files"].items():
        check("manifest " + f, hashlib.sha256((root / f).read_bytes()).hexdigest() == h)
    leaves = [hashlib.sha256((f + ":" + h).encode()).hexdigest() for f, h in sorted(man["files"].items())]
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [hashlib.sha256((leaves[i] + leaves[i + 1]).encode()).hexdigest() for i in range(0, len(leaves), 2)]
    check("merkle root", (root / "MERKLE_ROOT.txt").read_text().strip() == leaves[0])
    print(f"\n{len(fails)} failure(s)\nRESULT:", "PASS" if not fails else "FAIL")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
