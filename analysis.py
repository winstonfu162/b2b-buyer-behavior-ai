"""Recomputes the results in the paper and its supplement from Supplementary File 1.

Usage:  python analysis.py "Supplementary File 1.xlsx"
Needs:  numpy, scipy, openpyxl
"""
import sys
import numpy as np
from openpyxl import load_workbook
from scipy import stats

Z = stats.norm.ppf(0.975)
TRUST = "Trust AI content always or very often"


def wilson(p, n):
    centre = (p + Z**2 / (2 * n)) / (1 + Z**2 / n)
    half = Z * np.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2)) / (1 + Z**2 / n)
    return centre - half, centre + half


def expit(x):
    return 1 / (1 + np.exp(-x))


def pool(p, n):
    """Supplement only. Random-effects mean on the log-odds scale (DerSimonian-Laird, Hartung-Knapp interval)."""
    y, v, k = np.log(p / (1 - p)), 1 / (n * p * (1 - p)), len(p)
    w = 1 / v
    q = (w * (y - (w * y).sum() / w.sum()) ** 2).sum()
    tau2 = max(0, (q - (k - 1)) / (w.sum() - (w**2).sum() / w.sum()))
    ws = 1 / (v + tau2)
    mean = (ws * y).sum() / ws.sum()
    se = np.sqrt((ws * (y - mean) ** 2).sum() / ((k - 1) * ws.sum()))
    ci = stats.t.ppf(0.975, k - 1) * se
    pi = stats.t.ppf(0.975, k - 2) * np.sqrt(tau2 + se**2)
    return expit(np.array([mean, mean - ci, mean + ci, mean - pi, mean + pi])), 100 * max(0, (q - (k - 1)) / q)


def everyone_else(pz, pall, nz, total):
    """Equation 1: take Gen Z out of the published figure for all buyers."""
    return (total * pall - nz * pz) / (total - nz)


def p_values(pz, pall, nz, total):
    """Two-proportion z test. The pooled share of the two groups is the published figure for all buyers."""
    gap = pz - everyone_else(pz, pall, nz, total)
    return 2 * stats.norm.sf(np.abs(gap) / np.sqrt(pall * (1 - pall) * (1 / nz + 1 / (total - nz))))


def holm(p):
    adjusted, running = np.empty(len(p)), 0
    for rank, i in enumerate(np.argsort(p)):
        running = max(running, min(1, (len(p) - rank) * p[i]))
        adjusted[i] = running
    return adjusted


def newcombe(pz, rest, nz, others):
    (l1, u1), (l2, u2) = wilson(pz, nz), wilson(rest, others)
    gap = pz - rest
    return gap - np.hypot(pz - l1, u2 - rest), gap + np.hypot(u1 - pz, rest - l2)


def rounding_draws(pz, pall, parts, total, draws=20000, seed=20261223):
    """Share of draws in which each result holds when every published figure, and the 9% share of
    Gen Z, is redrawn from its rounding range. `parts` is how many rounded figures were added up."""
    rng, held = np.random.default_rng(seed), np.zeros(len(pz))
    for _ in range(draws):
        a = pz + rng.uniform(-0.005, 0.005, len(pz))
        b = pall + rng.uniform(-0.005, 0.005, len(pz)) + np.where(parts == 2, rng.uniform(-0.005, 0.005, len(pz)), 0)
        held += holm(p_values(a, b, total * rng.uniform(0.085, 0.095), total)) < 0.05
    return held / draws


def smallest_group(pz, pall, nz, total):
    """Smallest number of Gen Z respondents at which each result still holds, with the percentages fixed."""
    out = []
    for i in range(len(pz)):
        n = nz
        while n > 5 and holm(p_values(pz, pall, n, total))[i] < 0.05:
            n -= 1
        out.append(n + 1 if n < nz else None)
    return out


def main(path):
    book = load_workbook(path, data_only=True)

    s = book["AI use"]
    n = np.array([s.cell(r, 3).value for r in range(5, 12)], float)
    p = np.array([s.cell(r, 4).value for r in range(5, 12)], float)
    print("1. AI use (Figure 2)")
    for r, share, size in zip(range(5, 12), p, n):
        print("   %-20s %3.0f%%  (95%% interval %.0f to %.0f%%)" % (s.cell(r, 1).value, 100 * share, *(100 * x for x in wilson(share, size))))
    est, i2 = pool(p, n)
    print("   Supplement: pooled mean %.0f%%, 95%% interval %.0f to %.0f%%, prediction interval %.0f to %.0f%%, I2 %.1f%%" % (*(100 * est), i2))
    print("   Supplement: I2 with one survey left out, lowest %.1f%%" % min(pool(np.delete(p, i), np.delete(n, i))[1] for i in range(len(p))))

    s = book["Gen Z gaps"]
    rows = [r for r in range(5, s.max_row + 1) if isinstance(s.cell(r, 3).value, (int, float)) and s.cell(r, 2).value]
    items = [s.cell(r, 1).value for r in rows]
    pz = np.array([s.cell(r, 3).value for r in rows], float)
    pall = np.array([s.cell(r, 4).value for r in rows], float)
    total = 2058
    nz = round(0.09 * total)
    rest = everyone_else(pz, pall, nz, total)
    raw = p_values(pz, pall, nz, total)
    adjusted = holm(raw)
    low, high = newcombe(pz, rest, nz, total - nz)
    parts = np.where(np.array(items) == TRUST, 2, 1)
    held, smallest = rounding_draws(pz, pall, parts, total), smallest_group(pz, pall, nz, total)
    print("\n2. Gen Z against all other buyers (Figure 3a): %d comparisons, %d hold" % (len(items), (adjusted < 0.05).sum()))
    for i in np.argsort(raw):
        print("   %-42s gap %+5.1f [%+5.1f, %+5.1f]  p %.5f  Holm p %.4f  holds in %5.1f%% of draws%s" % (
            items[i], 100 * (pz[i] - rest[i]), 100 * low[i], 100 * high[i], raw[i], adjusted[i], 100 * held[i],
            "  HOLDS, down to %d Gen Z buyers" % smallest[i] if adjusted[i] < 0.05 else ""))
    other = pall.copy()
    other[items.index(TRUST)] = 0.20
    print("   Trust in AI with the 20%% in the report's text instead of the 22%% in its chart: Holm p %.4f" % holm(p_values(pz, other, nz, total))[items.index(TRUST)])

    s = book["Other age gaps"]
    print("\n3. Age gaps published without group sizes (Table 4)")
    for r in range(5, 13):
        a, b = s.cell(r, 4).value, s.cell(r, 5).value
        print("   %-42s %-28s gap %+3.0f  h %+.2f" % (s.cell(r, 1).value, s.cell(r, 3).value, 100 * (a - b), 2 * np.arcsin(np.sqrt(a)) - 2 * np.arcsin(np.sqrt(b))))

    s = book["Familiarity"]
    new, same, n = (s.cell(r, 2).value for r in (5, 7, 8))
    worst = np.sqrt((new * (1 - new) + same * (1 - same) + 2 * np.sqrt(new * (1 - new) * same * (1 - same))) / n)
    done, stalled = s["B14"].value, s["B15"].value
    print("\n4. Familiarity")
    print("   New against identical repeat: gap %.0f points, 95%% interval %.0f to %.0f" % (100 * (new - same), 100 * (new - same - Z * worst), 100 * (new - same + Z * worst)))
    print("   Prior category purchases: %.2f completed, %.2f stalled or abandoned, %.0f%% fewer (p < .0001 as reported by 6sense)" % (done, stalled, 100 * (done - stalled) / done))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Supplementary File 1.xlsx")
