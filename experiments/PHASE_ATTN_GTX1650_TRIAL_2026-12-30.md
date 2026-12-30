# PhaseAttn Empirical Trial — GTX 1650 (Vulkan/wgpu) & Qwen3-0.6B Gauge Physics (2026-12-30)

**Target repository:** `jacksonjp0311-gif/phase-attn` (MIT)
**Local workstation:** Windows, 8 GB RAM, `NVIDIA GeForce GTX 1650` (`4096 MiB` VRAM, Turing `sm_75`, driver `610.74`, no Tensor Cores), `torch 2.15.0+cpu`, Rust `stable-x86_64-pc-windows-gnullvm` (`wgpu 24.0.5` Vulkan backend).
**Branch / Receipt scope:** Isolated worktree (`antigravity/phase-attn-trial-20261230`); zero upstream or peer files modified.

---

## 1. Python Reference Suite & Upstream Receipt Verification
- `pytest -v tests/test_phase_attn.py`: **`10 passed, 0 failed`** (`220.60 s`).
- Upstream SHA-256 receipts verified: **`6/6 [VALID]`**.

---

## 2. Bare-Metal Rust / wgpu Vulkan Benchmark on Live GTX 1650 (`sm_75`)
- Unit test `test_gpu_pack_unpack_roundtrip_and_receipt`: **PASSED** (`26.65 s`).
- Full GPU benchmark receipt: [`phase_attn_gtx1650_wgpu_receipt.json`](phase_attn_gtx1650_wgpu_receipt.json)
  - **`receipt_sha256`:** `443f9ce2acf1daef41e6802d15d7aef63e29bb133b4b9e12859a8ed8b2ddfb06` (`[VALID]`)
  - Adapter: `NVIDIA GeForce GTX 1650` (`Vulkan`)

### A. `PhaseAttn-Flash v2.0` (`head_dim=256, rotary_dim=64, 9.85×` KV VRAM cut)
| Context | Heads | Splits | FP16 KV (MB) | PhaseAttn v2 KV (MB) | FP16 (ms) | v2 (ms) | Speedup | Eff. BW (GB/s) | Out Cos |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 32,768 | 2 | 128 | 64.0 | 6.5 | 1.976 | **0.896** | **2.21×** | 74.9 (vs 34.0) | 0.93337 |
| 131,072 | 2 | 256 | 256.0 | 26.0 | 14.739 | **3.457** | **4.26×** | 77.6 (vs 18.2) | 0.93353 |

At 128K context on a 4 GB Turing GPU without Tensor Cores, **`PhaseAttn-Flash v2.0` achieves a `4.26×` wall-clock speedup** vs FP16 (exceeding the upstream AMD Radeon 8060S receipt's `3.32×` speedup at 128K: `1.555 → 0.468 ms`), while holding attention-output cosine similarity at `0.93353` and cutting KV VRAM `9.85×`.

### B. `Qwen4` Partial-RoPE 10-Layer KV Scaling (`hd=256, rotary_dim=64`)
| Context | FP16 10L KV (GB) | Asym 1.5b 10L KV (GB) | VQ4D Cos | E8 Reduct. | FP16 Score (ms) | VQ4D Score (ms) | E8 Score (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32,768 | 0.625 | **0.063** | 0.99586 | 14.22× | 1.990 | 3.932 | 3.909 |
| 131,072 | 2.500 | **0.254** | 0.99701 | 14.22× | 8.392 | 16.230 | 16.129 |

### C. Honest v1 `hd=128` Non-Flash Caveat
Unoptimized non-Flash v1 `hd=128` score kernels (`vq4d_256` `7.11×` / `e8_256` `12.8×` VRAM cut, logit cosine `0.99783–0.99883`, RMSE `0.0827–0.08958`) run **slower than FP16** on GTX 1650:
- `4K × 4H`: FP16 `0.772 ms` vs VQ4D `1.572 ms` / E8 `1.508 ms`
- `16K × 4H`: FP16 `0.897 ms` vs VQ4D `2.016 ms` / E8 `1.992 ms`
- `32K × 4H`: FP16 `3.878 ms` vs VQ4D `4.368 ms` / E8 `4.259 ms`
- `32K × 16H`: FP16 `6.948 ms` vs VQ4D `15.339 ms` / E8 `15.127 ms` (`~2.2×` slower)

**Engineering takeaway:** On Turing `sm_75`, memory savings alone do NOT guarantee decode speedups — the **Flash v2 split RoPE/NoPE Query-LUT + deferred value unmixing** kernel is what converts `9.85×` KV compression into real wall-clock speedups (`2.21×`–`4.26×`).

---

## 3. Real-Weight `Qwen/Qwen3-0.6B` Pre-RoPE Gauge Physics
Measured via `phase_attn.diagnostics.measure_rope_gauge_physics` on actual `Qwen/Qwen3-0.6B` weights (`28` layers, `16` Q heads / `8` KV heads, `head_dim=128`, `rope_theta=1e6`, `sink_tokens=4`). Both runs confirm strong high-frequency Pre-RoPE gauge unwinding:

| Run | Band (pair range) | Post-RoPE Var | Pre-RoPE Gauge Var | Var Cut | Range Cut | Static Carrier Energy |
|---|---|---:|---:|---:|---:|---:|
| `bf16` (`366` tok) | `high_freq [0..15]` | 2.9171 | 0.9572 | **3.05×** | 1.75× | 64.34% |
| `bf16` (`366` tok) | `mid_freq [16..47]` | 1.8433 | 1.3823 | **1.33×** | 1.14× | 64.62% |
| `bf16` (`366` tok) | `low_freq [48..63]` | 13.2792 | 13.2789 | 1.00× | 1.00× | 72.80% |
| `fp32` (`744` tok) | `high_freq [0..15]` | 2.9443 | 0.9381 | **3.14×** | 1.76× | 65.27% |
| `fp32` (`744` tok) | `mid_freq [16..47]` | 2.1634 | 1.3908 | **1.56×** | — | 66.12% |
| `fp32` (`744` tok) | `low_freq [48..63]` | — | — | — | — | 70.88% |

---

## 4. `PhaseAttnCache` Pack / Unpack Receipt (`Qwen3-0.6B` Per-Layer Geometry)
Lightweight synthetic validation receipt stored in [`phase_attn_trial_20261230.json`](phase_attn_trial_20261230.json) (`4` sample layers, `8` KV heads, `hd=128`, `seq_len=512`, `bfloat16`, `rope_theta=1e6`, raw BF16 KV = `8,388,608 B`, including `4` exact BF16 sink tokens + `16` exact BF16 recent tokens):

| Preset | K / V Codebooks | Physical Bytes | Ratio | Eff. bpe (Nominal) | Pack (ms) | Unpack (ms) | Mean K Cos | Mean V Cos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `phase-2bit` | `vq4d_256` / `vq4d_256` | 1,422,848 | **5.896×** | 2.7139 (2.0) | 11,102.48 | 296.43 | **0.99196** | **0.95198** |
| `phase-1.5bit-asym` | `vq4d_256` / `e8_256` | 1,170,944 | **7.164×** | 2.2334 (1.5) | 4,679.18 | 271.33 | **0.99196** | 0.83626 |
| `phase-1bit-e8` | `e8_256` / `e8_256` | 919,040 | **9.128×** | 1.7529 (1.0) | 2,112.42 | 185.98 | 0.97402 | 0.83626 |

At `seq_len=512`, the `20` exact BF16 anchor tokens account for `~0.71–0.75` overhead bpe; as `seq_len` grows to `32K–128K`, physical rate converges toward the nominal payload rate (`2.0 / 1.5 / 1.0` bpe). Notice also the expected asymmetry: keeping `K` at `vq4d_256` preserves `0.99196` key cosine while `e8_256` drops `V` cosine to `0.83626` (isotropic Gaussian synthetic values).

### Honest Hardware Limitation (End-to-End CPU Needle Recall Deferred)
Full end-to-end `Qwen/Qwen3-0.6B` needle-recall decoding via `torch 2.15.0+cpu` (`bfloat16`) reached **`2,286.5 MB` private memory** with only **`123.7 MB` working set** (95% paged out) when host RAM dipped to **`0.02 GB` free / `7.88 GB`**. It was halted cleanly at `300 s` after capturing the real-weight `bf16` Pre-RoPE gauge stats to avoid pagefile thrashing. End-to-end needle recall & WikiText-2 PPL verification should be run on **Colab Pro L4 (`24 GB`)** or via the native `llama.cpp` Vulkan patch on GTX 1650 (no PyTorch CPU overhead).

---

## 5. Semplex Theoretical Connection
Pre-RoPE co-rotating gauge unwinding provides a clean, falsifiable empirical analog to Semplex's **quotient-before-compare / causal-interface invariance** theme:
1. RoPE applies a position-dependent orthogonal gauge action $R_\theta(t) \in SO(2)^{d/2}$ on top of an anisotropic, quasi-stationary signal (`64–73%` static carrier energy in real `Qwen3-0.6B` keys).
2. Comparing or quantizing keys in the *raw rotated frame* conflates dynamical variation with pure positional gauge transport, inflating `high_freq` variance **`3.05×–3.14×`**.
3. Pulling keys back along the known gauge frame (exact inverse rotation + mean subtraction) separates the **invariant carrier** from the **residual fluctuation**, yielding both higher rate-distortion fidelity (`mean_k_cos = 0.99196` at `2` payload bits) and a theorem-backed softmax invariance property for NoPE channels.
4. For Semplex's Spike 99 / PR #12 baseline work, this reinforces the practical lesson: **always measure representation agreement after stripping known structural/gauge drift**, and distinguish genuine memory/geometry wins (Flash v2 `4.26×` @ 128K) from raw representation-only changes (v1 `hd=128` `~2×` slower despite `7.11×` compression).
