"""Python 3, standard library. Run in the supplement directory. All percentages are rounded published data."""
from math import sqrt, hypot, erfc, asin
import csv, random
items = [
    ('AI helpful', 55, 40, 37),
    ('Trust AI often or always', 30, 20, 2),
    ('Frequent AI use', 15, 8, 2),
    ('No AI use', 41, 53, 2),
    ('No impact from AI', 29, 45, 37),
    ('Read reviews', 83, 77, 2),
    ('Talked to users', 57, 54, 2),
    ('Used own experience', 46, 52, 2),
    ('Confidence from reviews', 35, 24, 2),
    ('Existing vendor relationship', 24, 31, 2),
    ('Best price for needs', 69, 66, 2),
    ('Safest option', 34, 33, 2),
    ('Impressive demo', 14, 13, 2),
    ('Peer recommendation', 22, 20, 2),
    ('Transparent prices', 54, 62, 2),
    ('Easier peer access', 43, 43, 2),
    ('No premature contact', 39, 44, 2),
    ('Easier ROI calculation', 37, 33, 2),
    ('Help identifying criteria', 35, 34, 2),
    ('Less sales pressure', 35, 35, 2),
    ('Help organizing research', 24, 18, 2),
    ('Easier group consensus', 13, 12, 2)]

def wil(p, n):
    k = 1.959963984540054
    t = k * k / n
    u = (p + t / 2) / (1 + t)
    v = k * sqrt((p * (1 - p) + t / 4) / n) / (1 + t)
    return (u - v, u + v)

def solve(n, N, draw=False, trust=None):
    """Compute gaps, nominal Newcombe bounds, raw tests and Holm-adjusted p values."""
    r = []
    m = N - n
    for label, x, y, src in items:
        if trust is not None and label == 'Trust AI often or always':
            y = trust
        a = (x + (rng.uniform(-0.5, 0.5) if draw else 0)) / 100
        b = (y + (rng.uniform(-0.5, 0.5) if draw else 0)) / 100
        c = (N * b - n * a) / m
        d = a - c
        p = erfc(abs(d) / sqrt(2 * b * (1 - b) * (1 / n + 1 / m)))
        l, h = wil(a, n)
        L, H = wil(c, m)
        r.append([label, x, y, src, 100 * c, 100 * d, 100 * (d - hypot(a - l, H - c)), 100 * (d + hypot(h - a, c - L)), p])
    q = 0
    for j, i in enumerate(sorted(range(len(r)), key=lambda i: r[i][-1])):
        q = max(q, min(1, r[i][-1] * (len(r) - j)))
        r[i].append(q)
    return r
rng = random.Random(241226)
if __name__ == '__main__':
    r = solve(185, 2058)
    counts = [0] * len(r)
    for _ in range(20000):
        for i, v in enumerate(solve(185, 2058, True)):
            counts[i] += int(v[-1] < 0.05)
    for n, N in [(175, 2058), (195, 2058), (139, 1544), (93, 1029)]:
        z = solve(n, N)
        print(n, N, [v[0] for v in z if v[-1] < 0.05])
        for i, v in enumerate(z):
            r[i].append(v[-1])
    with open('Age comparisons.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Item', 'Gen Z %', 'All %', 'Ref', 'Other %', 'Gap pp', 'Lower pp', 'Upper pp', 'Raw p', 'Holm p', 'Holm 175', 'Holm 195', 'Holm 75%', 'Holm 50%', 'Significant draws'])
        for i, v in enumerate(r):
            w.writerow(v + [counts[i]])
            print(v[0], round(v[5], 2), round(v[9], 5), counts[i])
    rates = [45, 47, 63, 71, 519 / 622 * 95, 82, 94]
    ns = [645, 350, 1862, 1076, 622, 1038, 18000]
    with open('AI surveys.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Source', 'Percent', 'Assumed N', 'Wilson lower %', 'Wilson upper %'])
        for src, x, n in zip([4, 45, 1, 50, 34, 44, 5], rates, ns):
            w.writerow([src, x, n, *[a * 100 for a in wil(x / 100, n)]])
    for a, b in [(78, 16), (68, 16), (90, 71), (83, 65), (18, 3), (14, 8), (13, 9)]:
        print(a, b, round(2 * (asin(sqrt(a / 100)) - asin(sqrt(b / 100))), 2))
    for x in [0.76, 0.5, 0.15]:
        print('McKinsey:', x, wil(x, 1000))
    print('Table 6 score', sum([1, 0.5, 1, 1, 1, 0.5, 1, 0.5, 0, 0.5, 0, 0]))
    for trust in (20, 22):
        alt = solve(185, 2058, trust=trust)
        print(f'All-buyer trust {trust}%: adjusted p = {alt[1][9]:.5f}, {sum((v[9] < 0.05 for v in alt))} of 22 pass')
