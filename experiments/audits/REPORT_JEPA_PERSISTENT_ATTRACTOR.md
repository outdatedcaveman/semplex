# Spike Report: JEPA Persistent-Attractor Collapse (Clean-Room, arXiv:2612.26987)

Pure-NumPy clean-room replication of the persistent-background failure mode in next-step latent prediction (5 seeds, bottleneck `d=3`, chance = `0.250`).

| Objective | Nerode Task Acc | Background Acc | Effective Rank | Task Subspace Energy | Bg Subspace Energy |
|---|---:|---:|---:|---:|---:|
| (A) NextLat / LeJEPA-style | 0.255 | 1.000 | 2.92 | 0.005 | 0.947 |
| (B) Separated Fixed-Target Residual | 1.000 | 0.257 | 3.00 | 0.999 | 0.000 |

- **Nerode task accuracy gain (B - A):** `+0.745`
- **Background leakage drop (A - B):** `0.743`

Hypothesis check: NextLat/LeJEPA allocates its `d=3` bottleneck to the slow persistent background (high `bg_acc`, near-chance `task_acc`), while removing the lag-1 persistent subspace restores full Nerode task recovery.
