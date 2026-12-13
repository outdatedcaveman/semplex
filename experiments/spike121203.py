"""Symmetry-reduced follow-up. See SPIKE_121203_REPORT.md."""
from itertools import permutations

from experiments.spike121201 import run, save, tasks


def selected_tasks():
    used = set()
    selected = []
    for row in tasks():
        _, table, a, b = row
        if a == b or table in used or sum((table >> i) & 1 for i in (1, 2, 4, 8)) != 2:
            continue
        selected.append(row)
        for perm in permutations(range(4)):
            transformed = 0
            for i in range(1, 16):
                j = sum(((i >> k) & 1) << perm[k] for k in range(4))
                transformed |= ((table >> i) & 1) << j
            used.update((transformed, transformed ^ 65534))
        if len(selected) == 48:
            break
    return selected


if __name__ == "__main__":
    result = run(selected_tasks(), 121203, 12)
    fractions = []
    for row in result["tasks"]:
        count, _, gp = row["probabilities"]
        if row["fit"] >= 16 and (count-.5) * (gp-.5) < 0:
            share = row["ones"] / row["fit"]
            fractions.append(share if count > .5 else 1-share)
    average = sum(fractions) / len(fractions) if fractions else None
    result.update(opposed=len(fractions), count_share=average)
    outcome = "NO VERDICT"
    if len(fractions) >= 8 and result["eligible"] >= 12:
        outcome = "HELD" if average >= .60 else "BROKEN" if average <= .50 else "NEITHER"
    result["verdicts"].append(outcome)
    save(result, 121203)
