# Clean-Room CPU Audit Spikes — Remaining 5 `TRIAL` Items (2026-12-23 Batch)

Pure NumPy, zero external repo clones, `< 60 MB` RAM, 5 seeds (`0..4`). Together with `REPORT_DEC23_BATCH_SPIKES.md`, all **13/13** `TRIAL` items from the 2026-12-23 53-link batch are now evaluated empirically (or triaged).

## 1. `#44` CORTEX Paper XIII — 4-Bit Snap-Back, 1-ULP Signal-Lock & SwiGLU Re-Scattering
- **Script:** `spike_quant_surgery_and_int4_exact.py` (`72.6s` total)
- **Data:** `results_quant_surgery_and_int4_exact.json`

| Hidden width `d` | Naive 4-bit retention | 1-ULP Signal-Lock retention | 1-ULP flips |
|---:|---:|---:|---:|
| `256` | `0.179` (`82.1%` erased) | **`1.000`** | `2.84%` |
| `512` | `0.169` (`83.1%` erased) | **`1.000`** | `2.83%` |
| `1024` | `0.177` (`82.3%` erased) | **`1.000`** | `2.86%` |
| `2048` | `0.180` (`82.0%` erased) | **`1.000`** | `2.85%` |

- **Honest note on width scaling:** Because both `W ~ N(0, 1/d)` (hence block scale `s_b ~ 1/sqrt(d)`) and entrywise rank-1 edit `|ΔW| ~ α/sqrt(d·d_out)` scaled as `1/sqrt(d)` at fixed `d_out = 512`, naive retention stayed flat at `16.9–18.0%` rather than decaying further (decay occurs when block scale is held fixed relative to `1/sqrt(d)`). Even so, naive 4-bit rounding erased `~82–83%` of the edit while data-free `1-ULP Signal-Lock` (`0` scale changes) recovered **`100.0%`** with `< 2.9%` flips.
- **Single-MLP re-scattering cliff:** exact nullspace leak at linear output **`D0 = 0.000000`** → after ONE SwiGLU MLP **`D1_SwiGLU = 0.3002`** (`30.0%` of output energy re-scattered into the protected subspace).

## 2. `#25` `allint4_kit` (`arXiv:2612.34098`) — Bijective Radix-16 Q32 & Walsh-Hadamard `τ*(K)`
- **Bitwise determinism:** `float32` sequential vs reversed accumulation showed **`100%` bit-diff rate** (`f32_max_abs_drift = 1.025e-3`); Bijective Radix-16 `int64` Q32 superaccumulation had **`0` bit diffs** across all 5 seeds and all 3 reduction orders.
- **Outlier collapse via `H_{128}` (`τ*(128, 127) = 0.01416`):**
  - `S=1` slice: `0.3535 → 0.1222` (**`2.89×`** error reduction)
  - `S=2` slices: `0.0482 → 0.0087` (**`5.58×`**, drops **below** `τ*`)
  - `S=3` slices: `0.0034 → 0.00062` (**`5.55×`** error reduction)

## 3. `#01` Cale `VECMATH` — Zero-SGD Closed-Form Neuron Deletion Repair
- **Script:** `spike_vecmath_deletion_xray_rosetta.py` (`37.7s` total)
- **Data:** `results_vecmath_deletion_xray_rosetta.json`

| Method | `KL_all` | `KL_top10` ("D fired most") | `KL_bot50` ("D barely fired") | Acc |
|---|---:|---:|---:|---:|
| `naive` delete | `0.02947` | `0.06780` | `0.01091` | `0.9965` |
| `V-known` (ridge rebuild) | `0.00042` (`70×↓`) | `9.90e-5` (`685×↓`) | `0.00060` | **`1.000`** |
| `V-KL` (Fisher-weighted) | `0.00042` (`70×↓`) | **`9.78e-5`** (`693×↓`) | `0.00061` | **`1.000`** |

## 4. `#14` `aktor-lab/weight-xray` — Paired SwiGLU Forensics & Pruning
- **Detection across 5/5 seeds:** `100%` recall/precision on exact-dead, paired near-zero, unpaired near-zero traps, and extreme-energy outlier channels.
- **Pruning error:** lossless exact-dead = **`0.0`** max diff; paired near-zero = **`7.14e-6`** max diff; naive unpaired near-zero = **`1.973`** (**`273,844×`** safety margin!).

## 5. `#43` Rosetta Neurons — Sublinear Scaling & Selectivity Polarization

| Width `W` | Rosetta count | Rosetta % of `W` | `Sel(Rosetta)` | `Sel(Non-Rosetta)` | Polarization gap |
|---:|---:|---:|---:|---:|---:|
| `16` | `8.4` | `52.5%` | `0.784` | `0.516` | `+0.268` |
| `32` | `10.0` | `31.2%` | `0.778` | `0.489` | `+0.288` |
| `64` | `13.2` | `20.6%` | `0.761` | `0.459` | `+0.302` |
| `128` | `14.0` | `10.9%` | `0.754` | `0.421` | **`+0.333`** |

- Clearly confirms both **sublinear Rosetta scaling** (`52.5% → 10.9%`) and **widening monosemantic selectivity polarization** (`+0.268 → +0.333`) under superposition.
