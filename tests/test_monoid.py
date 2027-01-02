from cerp.monoid import classify, minimise


def test_known_languages():
    # contains an 'a': R-trivial
    assert classify([[1, 1], [0, 1]], [0, 1])["verdict"] == "IN"
    # last letter is b (flip-flop U2): aperiodic but outside R^omega
    c = classify([[0, 0], [1, 1]], [0, 1]); assert c["aperiodic"] and not c["r_omega"] and c["verdict"] == "OUT"
    # parity: not aperiodic
    c = classify([[1, 0], [0, 1]], [0, 1]); assert not c["aperiodic"] and c["verdict"] == "OUT"
    # (ab)* = Dyck depth 1: in C-RASP, not R-trivial; the cheap test must not call it OUT
    c = classify([[1, 2, 2], [2, 0, 2]], [1, 0, 0]); assert c["r_omega"] and not c["r_trivial"] and c["verdict"] == "UNDECIDED"
    # Yang et al. Thm 13 discussion: (ab+aabb)* is aperiodic with two idempotents in one R-class
    # states: 0 start/accept, 1 after a, 2 after aa, 3 after aab, 4 dead
    c = classify([[1, 2, 4, 4, 4], [4, 0, 3, 0, 4]], [1, 0, 0, 0, 0]); assert c["aperiodic"] and not c["r_omega"]


def test_minimise_merges():
    D, O, s = minimise([[1, 2, 1], [0, 1, 2]], [0, 1, 1], 0); assert len(O) == 2
