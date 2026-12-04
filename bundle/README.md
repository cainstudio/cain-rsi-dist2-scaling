# RSI-DIST-2 — the memory requirement scales with recurring behaviours

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Sweep the number of recurring motifs k in {2,4,8,16,24}; measure the smallest stored-behaviour
library that covers >=90% of a sealed bank drawn from the same motif set.

| k | required stored behaviours |
|---|---|
| 2 | 16 |
| 4 | 16 |
| 8 | 16 |
| 16 | 24 |
| 24 | 32 |
| INDEP | not reached by 56 (0.594) |

**Required ~= max(16, 8 + k).** The extra 8 are the primitives; the k are the recurring
behaviours the substrate actually requires. An independent family never reaches 0.90 in this
range. H1–H4 CONFIRMED; verdict **DISTRIBUTION_SCALING_CONFIRMED**.

The memory requirement is therefore an explicit function of task redundancy, not a constant.

Limit: constructed permutation substrate; the motif set is shared by dev and sealed by
construction (the property under test); 8 worlds; same team; 0 external attestations.

```bash
python3 verify_dist2_offline.py .
```
