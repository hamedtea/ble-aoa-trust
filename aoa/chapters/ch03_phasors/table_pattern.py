"""Table 3: the switching pattern of the 82 samples of a packet, derived from the sample assignment that the
preprocessing actually uses (aoa.preprocess.phasors.sample_table) and the CFO sample pairs (aoa.preprocess.cfo.PAIRS)."""
from aoa.preprocess.phasors import sample_table
from aoa.preprocess.cfo import PAIRS
from aoa.viz import text_tables

POL = "VH"


def pattern():
    """Label of every sample index 0..81: (content, use)."""
    S = sample_table()
    lab = {}
    for p in (0, 1):
        for k in range(8):
            for n in S[p][k]:
                lab[n] = ("used", p, k)
    for n in range(8):
        lab[n] = ("reference", 0, 0)
    pol_of_frame = {}
    for a, b in PAIRS:                      # b: the A1 sample after a frame, taken while the switch settles
        lab.setdefault(b, ("discarded", lab[a][1], 0))
    for n in range(82):
        lab.setdefault(n, ("unused", 0, n - 80))
    return lab


def rows():
    lab = pattern(); out = []; n = 0
    while n < 82:
        use, p, k = lab[n]
        if use == "used":
            ks = [lab[n + j][2] for j in range(8)]
            order = "A1, A2, …, A8" if ks[1] == 1 else "A1, A8, A7, …, A2"
            out.append((f"{n}–{n + 7}", f"{order} ({POL[p]})", "used")); n += 8
        elif use == "reference":
            out.append(("0–7", "A1 (V)", "reference period (not used)")); n = 8
        elif use == "discarded":
            out.append((str(n), f"A1 ({POL[p]})", "discarded from the phasor average; A1 sample paired with sample " + str(n - 8) + " for the CFO, Eq. (10)")); n += 1
        else:
            out.append(("80, 81", "A1, A2 (V)", "unused")); n = 82
    return out


def table3(cfg):
    text_tables.write(cfg, "table03_sample_pattern", "Table 3: Sample pattern of one packet (from the preprocessing code).",
                      ("Samples", "Content", "Use"), rows(), widths=[0.14, 0.36, 0.50])
