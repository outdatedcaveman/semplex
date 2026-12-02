"""CERP Structural Proof-Kernel Dissimilarity Auditor (after arXiv:2611.31811 & arXiv:2605.22257).

Extracts declaration bodies across proofs/lean/ and proofs/lean-mathlib/ (using comment/string
stripping from cerp.readback_audit), canonicalizes local identifiers to separate alpha-renamed
boilerplate from structurally distinct Lean proofs, and computes normalized 3-shingle Jaccard
dissimilarity calibrated against a cross-module random-pair null baseline.

Run:
  python -m cerp.proof_dissimilarity --check
"""

from __future__ import annotations

import argparse
import json
import pathlib
import random
import re
import sys

try:
    from cerp.readback_audit import DECL_RE, LEAN_DIRS, ROOT, strip_lean_comments_and_strings
except ImportError:
    ROOT = pathlib.Path(__file__).resolve().parent.parent
    LEAN_DIRS = (ROOT / "proofs" / "lean", ROOT / "proofs" / "lean-mathlib")
    DECL_RE = re.compile(
        r"^\s*(?:private\s+|protected\s+|noncomputable\s+|partial\s+|unsafe\s+)*"
        r"(theorem|lemma|def|structure|inductive|abbrev|class|instance)\s+([A-Za-z_][A-Za-z0-9_']*)"
    )

    def strip_lean_comments_and_strings(source: str) -> list[str]:
        """Blank `--`, `/- ... -/` comments and string literals while preserving line count."""
        n = len(source)
        i = 0
        block_depth = 0
        in_string = False
        buf: list[str] = []
        while i < n:
            ch = source[i]
            nxt = source[i + 1] if i + 1 < n else ""
            if in_string:
                if ch == "\\" and i + 1 < n:
                    buf.append("  ")
                    i += 2
                    continue
                if ch == '"':
                    in_string = False
                buf.append("\n" if ch == "\n" else " ")
                i += 1
            elif block_depth > 0:
                if ch == "/" and nxt == "-":
                    block_depth += 1
                    buf.append("  ")
                    i += 2
                elif ch == "-" and nxt == "/":
                    block_depth -= 1
                    buf.append("  ")
                    i += 2
                else:
                    buf.append("\n" if ch == "\n" else " ")
                    i += 1
            elif ch == "/" and nxt == "-":
                block_depth += 1
                buf.append("  ")
                i += 2
            elif ch == "-" and nxt == "-":
                while i < n and source[i] != "\n":
                    buf.append(" ")
                    i += 1
            elif ch == '"':
                in_string = True
                buf.append(" ")
                i += 1
            else:
                buf.append(ch)
                i += 1
        return "".join(buf).splitlines()

LEAN_KEYWORDS = frozenset({
    "theorem", "lemma", "def", "structure", "inductive", "abbrev", "class", "instance",
    "by", "exact", "apply", "refine", "rw", "simp", "simp_all", "dsimp", "intro", "intros",
    "cases", "rcases", "obtain", "induction", "match", "with", "have", "let", "show", "calc",
    "fun", "forall", "exists", "rfl", "trivial", "decide", "omega", "linarith", "nlinarith",
    "ring", "abel", "ac_rfl", "ext", "funext", "congr", "congrArg", "congrFun", "aesop",
    "constructor", "left", "right", "split", "use", "norm_num", "positivity",
    "Type", "Prop", "Sort", "Nat", "Int", "Bool", "Unit", "True", "False", "Fin", "List",
    "Set", "Real", "ENNReal", "NNReal", "Quot", "Quotient", "Subsingleton", "Decidable",
})

TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_']*|[∧∨¬→↔≤≥≠=+\-*/<>⟨⟩:;,]+")


def normalize_lean_tokens(lines: list[str]) -> list[str]:
    """Canonicalize non-keyword identifiers sequentially so alpha-renaming is invariant."""
    id_map: dict[str, str] = {}
    out: list[str] = []
    for line in lines:
        for tok in TOKEN_RE.findall(line):
            if tok[0].isalpha() or tok[0] == "_":
                if tok in LEAN_KEYWORDS or "." in tok:
                    out.append(tok)
                else:
                    if tok not in id_map:
                        id_map[tok] = f"V{len(id_map)}"
                    out.append(id_map[tok])
            else:
                out.append(tok)
    return out


def _shingle_dissim(sa: set[tuple[str, str, str]], sb: set[tuple[str, str, str]]) -> tuple[float, float]:
    union = len(sa | sb)
    sim = float(len(sa & sb) / union) if union else 0.0
    return sim, 1.0 - sim


def alpha_rename_dissimilarity(lines_a: list[str], lines_b: list[str]) -> float:
    """Measure structural dissimilarity between two declarations after alpha-normalization."""
    ta = normalize_lean_tokens(lines_a)
    tb = normalize_lean_tokens(lines_b)
    sa = {(ta[i], ta[i + 1], ta[i + 2]) for i in range(max(0, len(ta) - 2))}
    sb = {(tb[i], tb[i + 1], tb[i + 2]) for i in range(max(0, len(tb) - 2))}
    _, dissim = _shingle_dissim(sa, sb)
    return dissim


def extract_theorem_blocks(
    lean_dirs: tuple[pathlib.Path, ...] = LEAN_DIRS,
    root: pathlib.Path = ROOT,
    min_tokens: int = 16,
) -> list[dict]:
    """Extract normalized theorem/lemma declaration blocks from Lean directories."""
    blocks: list[dict] = []
    for d in lean_dirs:
        if not d.exists():
            continue
        for path in sorted(d.glob("*.lean")):
            rel = path.relative_to(root).as_posix()
            raw = path.read_text(encoding="utf-8", errors="ignore")
            stripped = strip_lean_comments_and_strings(raw)
            headers: list[tuple[int, str, str]] = []
            for idx, line in enumerate(stripped):
                m = DECL_RE.match(line)
                if m:
                    headers.append((idx, m.group(1), m.group(2)))
            for hi, (start_idx, kind, name) in enumerate(headers):
                if kind not in ("theorem", "lemma"):
                    continue
                end_idx = headers[hi + 1][0] if hi + 1 < len(headers) else len(stripped)
                body_lines = stripped[start_idx:end_idx]
                norm_toks = normalize_lean_tokens(body_lines)
                if len(norm_toks) < min_tokens:
                    continue
                shingles = {
                    (norm_toks[i], norm_toks[i + 1], norm_toks[i + 2])
                    for i in range(max(0, len(norm_toks) - 2))
                }
                if len(shingles) < 6:
                    continue
                blocks.append({
                    "file": rel,
                    "line": start_idx + 1,
                    "kind": kind,
                    "name": name,
                    "n_tokens": len(norm_toks),
                    "shingles": shingles,
                })
    return blocks


def compute_module_dissimilarity(
    blocks: list[dict],
    similarity_flag_threshold: float = 0.85,
    null_samples: int = 5000,
    seed: int = 20261202,
) -> dict:
    """Compute within-module pairwise dissimilarity plus cross-module random-pair null baseline."""
    by_file: dict[str, list[dict]] = {}
    for b in blocks:
        by_file.setdefault(b["file"], []).append(b)

    flagged: list[dict] = []
    dissims: list[float] = []
    n_pairs = 0

    for rel, fblocks in sorted(by_file.items()):
        m = len(fblocks)
        for i in range(m):
            sa = fblocks[i]["shingles"]
            for j in range(i + 1, m):
                sb = fblocks[j]["shingles"]
                sim, dissim = _shingle_dissim(sa, sb)
                dissims.append(dissim)
                n_pairs += 1
                if sim >= similarity_flag_threshold:
                    flagged.append({
                        "file": rel,
                        "decl_a": fblocks[i]["name"],
                        "decl_b": fblocks[j]["name"],
                        "jaccard_similarity": sim,
                        "dissimilarity": dissim,
                    })

    flagged.sort(key=lambda r: -r["jaccard_similarity"])

    # Cross-module random-pair null baseline
    rng = random.Random(seed)
    null_dissims: list[float] = []
    n_blocks = len(blocks)
    if len(by_file) >= 2 and n_blocks >= 2:
        attempts = 0
        max_attempts = null_samples * 6
        while len(null_dissims) < null_samples and attempts < max_attempts:
            attempts += 1
            ia = rng.randrange(n_blocks)
            ib = rng.randrange(n_blocks)
            if blocks[ia]["file"] == blocks[ib]["file"]:
                continue
            _, d = _shingle_dissim(blocks[ia]["shingles"], blocks[ib]["shingles"])
            null_dissims.append(d)

    null_sorted = sorted(null_dissims)
    if null_sorted:
        null_med = float(null_sorted[len(null_sorted) // 2])
        null_p05 = float(null_sorted[int(0.05 * (len(null_sorted) - 1))])
        null_p95 = float(null_sorted[int(0.95 * (len(null_sorted) - 1))])
    else:
        null_med = null_p05 = null_p95 = 1.0

    med_dissim = float(sorted(dissims)[len(dissims) // 2]) if dissims else 1.0
    return {
        "n_files_with_theorems": len(by_file),
        "n_nontrivial_theorems": len(blocks),
        "n_within_module_pairs": n_pairs,
        "median_dissimilarity": med_dissim,
        "mean_dissimilarity": float(sum(dissims) / len(dissims)) if dissims else 1.0,
        "null_sample_count": len(null_sorted),
        "null_random_pair_median": null_med,
        "null_random_pair_p05": null_p05,
        "null_random_pair_p95": null_p95,
        "within_vs_null_delta": float(med_dissim - null_med),
        "threshold": similarity_flag_threshold,
        "n_high_similarity_pairs": len(flagged),
        "top_similar_pairs": flagged[:10],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Lean theorem structural proof dissimilarity.")
    parser.add_argument("--check", action="store_true", help="Exit 0 with summary (non-blocking diagnostic).")
    parser.add_argument("--json", action="store_true", help="Print JSON report.")
    parser.add_argument("--threshold", type=float, default=0.85)
    parser.add_argument("--null-samples", type=int, default=5000)
    args = parser.parse_args(argv)

    blocks = extract_theorem_blocks()
    rep = compute_module_dissimilarity(
        blocks, similarity_flag_threshold=args.threshold, null_samples=args.null_samples
    )
    if args.json:
        print(json.dumps(rep, indent=1))
    else:
        print(
            f"proof_dissimilarity: {rep['n_nontrivial_theorems']} theorems in {rep['n_files_with_theorems']} files, "
            f"{rep['n_within_module_pairs']} within-module pairs, median_dissim={rep['median_dissimilarity']:.4f}, "
            f"null_median={rep['null_random_pair_median']:.4f} [p05={rep['null_random_pair_p05']:.4f}, p95={rep['null_random_pair_p95']:.4f}], "
            f"delta={rep['within_vs_null_delta']:+.4f}, high_sim(>={args.threshold:.2f})={rep['n_high_similarity_pairs']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
