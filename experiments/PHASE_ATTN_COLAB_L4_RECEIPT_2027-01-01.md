# PhaseAttn Colab L4 Verification Receipt (2027-01-01)

- **Receipt:** `experiments/phase_attn_colab_l4_receipt.json`
- **Status log:** `experiments/phase_attn_colab_l4_status.json`
- **Canonical payload SHA-256** (excluding `receipt_sha256`, `sort_keys=True, separators=(",", ":")`):
  `97d88e6855b94a838563b3726fa16853805ae338fa4ccc28fdfaed3ab1f5f1c9` — **VERIFIED MATCH**
- **Hardware / Stack:** NVIDIA L4 (`23034 MiB`, compute 8.9), PyTorch `2.14.1+cu130`
- **Run timestamp:** `2026-12-31T14:29:47Z`

## Gauge Physics (Pre-RoPE vs Post-RoPE Key Variance)

| Model | Band | Pair Range | Post-RoPE Var | Pre-RoPE Gauge Var | Var Reduction | Carrier Energy |
|---|---|---:|---:|---:|---:|---:|
| `Qwen/Qwen3-0.6B` | high_freq | `[0, 15]` | `3.0777` | `0.9515` | **3.23×** | `66.99%` |
| `Qwen/Qwen3-0.6B` | mid_freq | `[16, 47]` | `2.4230` | `1.3948` | **1.74×** | `67.36%` |
| `Qwen/Qwen3-0.6B` | low_freq | `[48, 63]` | `12.4033` | `12.3967` | `1.00×` | `70.27%` |
| `Qwen/Qwen3-1.7B` | high_freq | `[0, 15]` | `2.8384` | `0.8855` | **3.21×** | `65.21%` |
| `Qwen/Qwen3-1.7B` | mid_freq | `[16, 47]` | `2.3209` | `1.3430` | **1.73×** | `67.00%` |
| `Qwen/Qwen3-1.7B` | low_freq | `[48, 63]` | `9.4104` | `9.4055` | `1.00×` | `70.45%` |

## WikiText-2 Perplexity (`ctx=1536`, `eval=512`)

### `Qwen/Qwen3-0.6B` (`55.11s`)
| Method | Effective bpe | Compression | WikiText-2 PPL | Δ PPL vs bf16 | Answer NLL |
|---|---:|---:|---:|---:|---:|
| `bf16_oracle` | 16.00b | 1.00× | 26.3945 | +0.0000 | 30.2806 |
| `phase-2bit` | 2.36b | 6.78× | **27.5413** | **+1.1468** | 30.6769 |
| `phase-1.5bit-asym` | 1.87b | 8.57× | 29.2232 | +2.8287 | 30.7738 |
| `phase-1.25bit-asym` | 1.62b | 9.88× | 31.3753 | +4.9808 | 31.3888 |
| `phase-1bit-e8` | 1.37b | 11.65× | 31.6194 | +5.2249 | 33.3556 |
| `kivi_1bit_postrope` | 1.37b | 11.70× | 31.6701 | +5.2756 | 32.6528 |
| `kivi_2bit_postrope` | 2.35b | 6.80× | 33.3123 | +6.9178 | 33.4474 |

### `Qwen/Qwen3-1.7B` (`50.69s`)
| Method | Effective bpe | Compression | WikiText-2 PPL | Δ PPL vs bf16 | Answer NLL |
|---|---:|---:|---:|---:|---:|
| `bf16_oracle` | 16.00b | 1.00× | 18.5110 | +0.0000 | 39.4971 |
| `phase-2bit` | 2.36b | 6.78× | **19.9361** | **+1.4251** | 40.0962 |
| `phase-1.5bit-asym` | 1.87b | 8.57× | 20.9429 | +2.4319 | 39.9564 |
| `phase-1.25bit-asym` | 1.62b | 9.88× | 21.0107 | +2.4997 | 40.2900 |
| `phase-1bit-e8` | 1.37b | 11.65× | 22.3190 | +3.8080 | 39.5736 |
| `kivi_1bit_postrope` | 1.37b | 11.70× | 23.4708 | +4.9598 | 37.6042 |
| `kivi_2bit_postrope` | 2.35b | 6.80× | 25.5430 | +7.0320 | 40.5829 |

## Key Findings & Caveat
- **Valid signal (WikiText-2 PPL):** `phase-2bit` cuts perplexity degradation by **6.0× on Qwen3-0.6B** (`+1.147` vs `+6.918`) and **4.9× on Qwen3-1.7B** (`+1.425` vs `+7.032`) versus matched-rate `kivi_2bit_postrope` (`~6.8×` KV compression). Even `phase-1.5bit-asym` (`8.57×`) beats `kivi_2bit_postrope` (`6.80×`) by >2.4× on both models.
- **Invalid/inconclusive signal (needle retrieval):** ALL rows — **including `bf16_oracle`** — scored `0/10` needles (`answer_nll = 30.28 / 39.50`). Treat needle hits as a prompt/extraction harness defect until fixed and re-run; only WikiText-2 PPL and gauge-variance metrics are usable from this receipt.
