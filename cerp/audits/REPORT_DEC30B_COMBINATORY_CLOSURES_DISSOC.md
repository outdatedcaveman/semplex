# Dec-30b CPU-Only Audit Report: `SKJA` Combinatory Closures & Frozen MLP Memory/Math Dissociation

- **Script:** `cerp/audits/spike_combinatory_closures_dissoc_dec30b.py` (`39.51s` pure Python/NumPy, CPU-only, `<50 MB` RAM)
- **Results JSON:** `cerp/audits/results_combinatory_closures_dissoc_dec30b.json`
- **Tests:** `tests/test_combinatory_closures_dissoc_dec30b.py`
- **Vault Reference Anchors:**
  - Obermeyer (`arXiv:2612.31795v1`, full read `55/55` segs): `reference:420e1450e08bce125bd4f44eec69cb32be2d98713312c831c2d02ec8e2f05669:bc35faf5517a320d4eb0688ad5250b2fef89b6c1737d4e9a90f6106ee834942f`
  - Planeswalkers (`arXiv:2612.17813v1`): `reference:7ef1bd629c8372acb0998ff075a92ef9fc6ffe081366184416acb1c561e531ed:35490aea3048492dbe03e9cf8b94e4a988fc28a79a504e97c136fcb1e00070bf`
  - Fang–Hatami–Hatami–Hosseini (`arXiv:2612.44110v1`, full read `23/23` segs): `reference:d936e731619fc5b7e23e236a213c3721d58e414e235d942686d2b74868f5402b:2c18b33e090ede29a70c3b9fad1be8927441b1a9c9737a23275542a2038c4a61`
  - Gani (`alphaXiv:2612.double-dissociation`): summary-only alphaXiv record (not attached to vault as full PDF).

---

## Part 1 — Obermeyer (`arXiv:2612.31795`): Operational `SKJA` Closure Type Generator

Implemented the call-by-name fresh-name retraction/section head machine (`§4.3 / Eq. III.1`) with forwarding obligations `O_j = Semi(λz_j. N_j[⊤/z_l]) ⊥`.

| Check | Expected | Observed | Pass |
|---|---|---|---|
| `Semi` trichotomy (`Eq. 3.4`: `⊥`, `I`, `η-I`, `K`, `λu.⊤`, non-forwarding) | `⊥, I, I, ⊤, ⊤, ⊤` | `0, 1, 1, -1, -1, -1` | **True** |
| Nullary polynomial type `T_σ` (`Thm. 6`: `m = 0, 1, 2, 3`) | `2, 3, 5, 9` (`2^m+1`) | `2, 3, 5, 9` | **True** |
| Hostile handler-inspecting term raised to `⊤` (`m = 0..3`) | `⊤` | `⊤` (all 4) | **True** |
| `Bool_⊔` closure laws (`I ⊑ T`, idempotence, join preservation) | `True` | `True` | **True** |
| Exact `Bool` disambiguator (`Thm. 10`): `J = K ⊔ F ↦ ⊤` | `4` inhabitants | `4` (`J=3 → ⊤`) | **True** |
| Non-duplicability (`Eq. 4.13`): shared `r(s x)` vs crossed `r₁(s₂ x)` | `1` vs `⊤` | `1` vs `-1 (⊤)` | **True** |
| Negation (`Ex. 11`): `not_exact(J)=⊤`, `not_⊔(J)=J`, `not² = d_Bool` | `True` | `True` | **True** |

**Metric:** `skja_finite_type_exact_match = 1.0`. *(Note: upstream Lean 4 proof in `fritzo/hstar-lean` v4.35.0 was NOT locally replayed.)*

---

## Part 2 — Frozen Weight-Space Memory vs Math Probe (`5` Seeds, Compact Dense MLP)

Trained a shared-trunk 3-hidden-layer ReLU MLP (`41 → 64 → 64 → 64 → 63`, `192` hidden neurons, full-batch Adam `700` steps, `lr=0.015`, `wd=5e-4`) jointly on **4-bit binary addition** (`180` train / `76` held-out pairs) and **32 arbitrary memorized random facts** (`seeds = [11, 23, 37, 41, 53]`). Selected disjoint `6.25%` (`12`-neuron) circuits by leave-one-out selectivity (`Δ_target − Δ_other`) and compared against `5` size- and layer-matched random draws per seed.

| Metric (5-seed mean) | Value | Comparison |
|---|---|---|
| Baseline held-out math accuracy | `0.8579` | Generalizes well above chance (`1/31`) |
| Baseline memorized fact accuracy | `1.0000` | Exact memorization of all `32` facts |
| Ablate math circuit → math drop | **`0.7026`** | vs `0.1979` layer-matched random (**3.55×**) |
| Ablate math circuit → mem drop (collateral) | `0.5938` | **High entanglement** (not preserved!) |
| Ablate mem circuit → mem drop | **`0.1750`** | vs `0.0500` layer-matched random (**3.50×**) |
| Ablate mem circuit → math drop (collateral) | `0.2368` | **High entanglement** (not preserved!) |
| Layer distribution (math circuit, 60 total slots) | `[15, 11, 34]` | `56.7%` in deep layer 3 |
| Layer distribution (mem circuit, 60 total slots) | `[47, 7, 6]` | `78.3%` in early layer 1 |

### Honest Assessment
- **Partially supports Gani:** Targeted selectivity strongly beats size- and layer-matched random ablations (`3.55×` math, `3.50×` mem) and exhibits clear layer-depth specialization (`layer 1` for lookup keys vs `layer 3` for carry/sum composition).
- **Refutes clean double dissociation in small dense MLPs:** Collateral damage is severe (`59.4%` mem loss from math ablation, `23.7%` math loss from mem ablation), contrasting with Gani's reported `≤ 3.5`-point collateral loss in large frozen Transformers (7B–14B, gated off this 8 GB box). Dense narrow trunks share superposed features heavily; testing residual/attention modularity on a tiny GPT requires a follow-up spike.
- **Note on earlier failed encoding:** Initial one-hot `(a, b) → (a+b) mod 11` baseline failed to generalize (`math = 0.0194` in `360` steps) and was replaced by 4-bit binary addition before evaluating ablations.

### Per-Seed Breakdown

| Seed | Base Math | Base Mem | Math→Math (Rand) | Math→Mem | Mem→Mem (Rand) | Mem→Math | Layers M / F |
|---|---|---|---|---|---|---|---|
| `11` | `0.8289` | `1.0` | `0.7500` (`0.1895`) | `0.5625` | `0.4062` (`0.0375`) | `0.4342` | `[3,3,6]` / `[1,6,5]` |
| `23` | `0.8158` | `1.0` | `0.7237` (`0.1921`) | `0.4375` | `0.0938` (`0.0688`) | `0.1184` | `[1,3,8]` / `[11,1,0]` |
| `37` | `0.9737` | `1.0` | `0.6842` (`0.2237`) | `0.6250` | `0.1562` (`0.0500`) | `0.2895` | `[2,2,8]` / `[12,0,0]` |
| `41` | `0.8421` | `1.0` | `0.6842` (`0.3053`) | `0.6250` | `0.2188` (`0.0063`) | `0.2368` | `[2,2,8]` / `[12,0,0]` |
| `53` | `0.8289` | `1.0` | `0.6711` (`0.0789`) | `0.7188` | **`0.0000`** (`0.0875`) | `0.1053` | `[7,1,4]` / `[11,0,1]` |

*(Seed `53` illustrates single-neuron leave-one-out redundancy on `100%`-memorized lookup facts: `5/5` seeds beat random on math, `4/5` on mem, mean beats random `3.55×` math / `3.50×` mem.)*
