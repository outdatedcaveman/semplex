"""Equal-weight-count protection of Pythia MLP blocks. See SPIKE_121202_REPORT.md."""
import json
from pathlib import Path
import tempfile
from urllib.request import urlretrieve

import torch
from tokenizers import Tokenizer
from transformers import GPTNeoXForCausalLM

REV = "cf967c0a9a04383db6f7b1108d86b2962634b4ac"


def load_checkpoint():
    root = Path(tempfile.gettempdir()) / ("dec12-pythia-" + REV[:7])
    root.mkdir(exist_ok=True)
    for name in ["config.json", "tokenizer.json", "model.safetensors"]:
        if not (root / name).exists():
            url = f"https://huggingface.co/EleutherAI/pythia-14m/resolve/{REV}/{name}"
            urlretrieve(url, root / name)
    tokenizer = Tokenizer.from_file(str(root / "tokenizer.json"))
    model = GPTNeoXForCausalLM.from_pretrained(root, local_files_only=True).float().eval()
    return tokenizer, model


@torch.inference_mode()
def main():
    torch.set_num_threads(1)
    tok, model = load_checkpoint()
    blocks = [layer.mlp.dense_4h_to_h.weight for layer in model.base_model.layers]
    assert len({w.numel() for w in blocks}) == 1
    clean = [w.clone() for w in blocks]
    deltas = []
    for w in clean:
        scale = w.abs().amax(1, keepdim=True).clamp_min(1e-8) / 3
        deltas.append((w / scale).round().clamp(-3, 3) * scale - w)
    prompts, diffs = [], []
    for i in range(80):
        prefix = " ".join(map(str, range(i, i+5)))
        prompts.append([model.config.bos_token_id] + tok.encode(prefix).ids)
        pos, neg = [tok.encode(" " + str(j)).ids for j in (i+5, i+6)]
        assert len(pos) == len(neg) == 1
        diffs.append(model.get_output_embeddings().weight[pos[0]] - model.get_output_embeddings().weight[neg[0]])
    tokens = torch.tensor(prompts)
    heads = torch.stack(diffs)

    def margins(rows, amounts):
        for block, w, d, alpha in zip(blocks, clean, deltas, amounts, strict=True):
            block.copy_(w + alpha * d)
        h = model.base_model(tokens[rows], use_cache=False).last_hidden_state[:, -1]
        return (h * heads[rows]).sum(-1)

    size = len(blocks)
    base = margins(slice(16), [0] * size)
    ranks = {"gamma": [], "sensitivity": [], "frob": []}
    for i, delta in enumerate(deltas):
        direction = [float(i == j) for j in range(size)]
        plus, minus = [margins(slice(16), [eps*v for v in direction]) for eps in (.01, -.01)]
        deriv = (plus - minus).abs() / .02
        ranks["gamma"].append((deriv / base.abs().clamp_min(1e-4)).mean().item())
        ranks["sensitivity"].append(deriv.mean().item())
        ranks["frob"].append(delta.norm().item())
    protected = {name: sorted(range(size), key=lambda j: -scores[j])[:2]
                 for name, scores in ranks.items()}
    protected.update(clean=list(range(size)), int3=[])
    results = {}
    for name, keep in protected.items():
        m = margins(slice(16, None), [int(j not in keep) for j in range(size)])
        results[name] = dict(accuracy=(m > 0).float().mean().item(), margins=m.tolist())
    baseline = torch.tensor(results["clean"]["margins"]) > 0
    for row in results.values():
        row["flips"] = ((torch.tensor(row["margins"]) > 0) != baseline).float().mean().item()
    controls = [results["sensitivity"], results["frob"]]
    acc = results["gamma"]["accuracy"] - max(row["accuracy"] for row in controls)
    flips = results["gamma"]["flips"] - min(row["flips"] for row in controls)
    verdicts = ["HELD" if acc >= .03 else "BROKEN" if acc <= 0 else "NEITHER",
                "HELD" if flips <= -.03 else "BROKEN" if flips >= 0 else "NEITHER"]
    result = dict(revision=REV, protected=protected, ranks=ranks, delta_accuracy=acc,
                  delta_flips=flips, verdicts=verdicts, weights_per_block=blocks[0].numel())
    print(result)
    print({k: (v["accuracy"], v["flips"]) for k,v in results.items()})
    Path(__file__).with_name("results").joinpath("spike121202.json").write_text(
        json.dumps(dict(result, results=results), indent=1, allow_nan=False) + "\n",
        encoding="utf8")


if __name__ == "__main__":
    main()
