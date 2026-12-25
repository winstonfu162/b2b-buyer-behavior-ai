"""Draws Figures 2 and 3 in black, white, and grey from Supplementary File 1.

Usage:  python make_charts.py "Supplementary File 1.xlsx"
Needs:  matplotlib, numpy, openpyxl, and the Liberation Sans, Arial or DejaVu Sans typeface
Writes: ai_use and age_familiarity under figures/workbook or figures/paper, each as .pdf (for LaTeX) and .png (for Word)
"""
import sys
from pathlib import Path
import csv

paper = "--paper" in sys.argv
if paper:
    sys.argv.remove("--paper")
output = Path("figures") / ("paper" if paper else "workbook")
output.mkdir(parents=True, exist_ok=True)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from openpyxl import load_workbook

book = load_workbook(sys.argv[1] if len(sys.argv) > 1 else "Supplementary File 1.xlsx", data_only=True)
INK, SUB, OPEN, SOFT, STEM, GRID = "#000000", "#595959", "#6E6E6E", "#9A9A9A", "#CFCFCF", "#E3E3E3"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"], "font.size": 8,
    "axes.labelsize": 8, "legend.fontsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.linewidth": 0.8, "xtick.major.width": 0.8, "xtick.major.size": 3, "legend.frameon": False,
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03})


def wilson(p, n, z=1.959964):
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (centre - half), 100 * (centre + half)


def save(fig, name):
    fig.savefig(output / f"{name}.pdf")
    fig.savefig(output / f"{name}.png", dpi=400)
    plt.close(fig)


# ---------------- Figure 2: surveys of AI use ----------------
labels = {
    "Gartner": ("Gartner, n = 645", "Used generative AI in a\nrecent purchase"),
    "Responsive": ("Responsive, n = 350", "Use AI in stages such as\nmarket research"),
    "TrustRadius": ("TrustRadius, n = 1,862", "Used AI at some point in\nthe purchase"),
    "G2, AI search": ("G2 (March), n = 1,076", "Rely on chatbots in\nsoftware research"),
    "Semrush": ("Semrush, n = 622", "Use AI to research vendors,\nat least occasionally"),
    "G2, buyer behavior": ("G2 (July), n ≈ 1,000", "Got a chatbot recommendation\nin the past two years"),
    "Forrester": ("Forrester, n ≈ 18,000", "Use AI during the\nbuying process")}
s = book["AI use"]
rows = sorted([[s.cell(r, c).value for c in (1, 4, 5, 6)] for r in range(5, 12)], key=lambda x: x[1])
if paper:
    with open("AI surveys.csv", encoding="utf-8") as stream:
        survey_data = list(csv.DictReader(stream))
    assert len(survey_data) == len(rows)
    rows = [(who, *(float(row[key]) / 100 for key in ("Percent", "Wilson lower %", "Wilson upper %")))
            for (who, *_), row in zip(rows, survey_data)]
    labels["G2, buyer behavior"] = ("G2 (June), n = 1,038", labels["G2, buyer behavior"][1])
fig = plt.figure(figsize=(3.36, 3.36))
ax = fig.add_axes([0.535, 0.112, 0.40, 0.868])
for y, (who, p, low, high) in zip(np.arange(len(rows))[::-1] + 1, rows):
    ax.plot([100 * low, 100 * high], [y, y], color=INK, lw=1.6, solid_capstyle="butt", zorder=2)
    ax.plot(100 * p, y, "o", color=INK, ms=4.6, zorder=3)
    left = p > 0.6
    ax.text(100 * p + (-6 if left else 8), y, f"{100 * p:.0f}%", ha="right" if left else "left", va="center", fontsize=7.5)
    ax.text(-8, y + 0.20, labels[who][0], ha="right", va="center", fontsize=7.5)
    ax.text(-8, y - 0.21, labels[who][1], ha="right", va="center", fontsize=7, color=SUB, linespacing=0.95)
ax.set(xlim=(0, 103), ylim=(0.45, len(rows) + 0.55), yticks=[], xticks=[0, 25, 50, 75, 100])
ax.set_xticklabels(["0", "25", "50", "75", "100%"])
ax.grid(axis="x", color=GRID, lw=0.6)
ax.set_axisbelow(True)
ax.set_xlabel("Buyers who say they use AI")
save(fig, "ai_use")

# ---------------- Figure 3: age and familiarity ----------------
s = book["Gen Z gaps"]
items = [[s.cell(r, c).value for c in (1, 2, 6, 7, 8, 12)] for r in range(5, s.max_row + 1) if s.cell(r, 2).value]
groups = ["Use of AI", "Resources used", "Reasons for the purchase", "Wishes for the buying process"]
if paper:
    with open("Age comparisons.csv", encoding="utf-8") as stream:
        contrasts = list(csv.DictReader(stream))
    assert len(contrasts) == 22
    items = [(row["Item"], groups[0 if i < 5 else 1 if i < 8 else 2 if i < 14 else 3],
              float(row["Gap pp"]), float(row["Lower pp"]), float(row["Upper pp"]),
              "yes" if float(row["Holm p"]) < .05 else "no")
             for i, row in enumerate(contrasts)]
assert {i[1] for i in items} == set(groups)
fig = plt.figure(figsize=(7.0, 4.75))
a, b = fig.add_axes([0.335, 0.088, 0.265, 0.895]), fig.add_axes([0.80, 0.088, 0.195, 0.895])
y = 0
for title in groups:
    a.text(-31.5, y, title, ha="right", va="center", fontsize=8, fontweight="bold")
    y -= 1
    for name, _, gap, low, high, holds in sorted([i for i in items if i[1] == title], key=lambda i: -i[2]):
        ok = holds == "yes"
        a.plot([low, high], [y, y], color=INK if ok else SOFT, lw=1.5 if ok else 1.1, zorder=2)
        a.plot(gap, y, "o", ms=4.6, mfc=INK if ok else "white", mec=INK if ok else OPEN, mew=1.0, zorder=3)
        a.text(-31.5, y, name, ha="right", va="center", fontsize=7.5, color=INK if ok else SUB)
        y -= 1
    y -= 0.35
a.axvline(0, color=INK, lw=0.8, zorder=1)
a.set(xlim=(-28, 28), ylim=(y + 0.75, 0.7), yticks=[], xticks=[-20, -10, 0, 10, 20])
a.set_xticklabels(["−20", "−10", "0", "+10", "+20"])
a.set_xlabel("Gen Z minus all other buyers (percentage points)")
a.plot([], [], "o", ms=4.6, mfc=INK, mec=INK, label="Holds after correction")
a.plot([], [], "o", ms=4.6, mfc="white", mec=OPEN, mew=1.0, label="Not significant after correction")
fig.legend(loc="lower left", bbox_to_anchor=(0, 0), handletextpad=0.3, borderaxespad=0, labelspacing=0.35)
b.text(-78, 0, "Find it helpful to speak to a salesperson", ha="left", va="center", fontsize=8, fontweight="bold")
if not paper:
    b.text(-78, -5.2, "Bought mainly through an account rep", ha="left", va="center", fontsize=8, fontweight="bold")
for y, name, p, n in ((-1.1, "New product or service", 0.76, 1000), (-2.2, "Repeat with changes", 0.50, 1000), (-3.3, "Identical repeat", 0.15, 1000),
                      (-6.3, "Buyer born after 1980", 0.28, None), (-7.4, "Buyer born by 1980", 0.35, None)):
    if paper and n is None:
        continue
    b.plot([0, 100 * p], [y, y], color=STEM, lw=1.0, zorder=1)
    if n:
        b.plot(wilson(p, n), [y, y], color=INK, lw=1.6, zorder=2)
    b.plot(100 * p, y, "o" if n else "s", ms=5, mfc=INK if n else "white", mec=INK if n else OPEN, mew=1.1, zorder=3)
    b.text(100 * p + 6, y, f"{100 * p:.0f}%", ha="left", va="center", fontsize=7.5)
    b.text(-6, y, name, ha="right", va="center", fontsize=7.5)
b.set(xlim=(0, 100), ylim=(-8.4, 0.25), yticks=[], xticks=[0, 25, 50, 75, 100])
b.set_xticklabels(["0", "25", "50", "75", "100%"])
b.set_xlabel("Share of buyers")
a.grid(axis="x", color=GRID, lw=0.6)
for axis in (a, b):
    axis.set_axisbelow(True)
fig.text(0.0, 0.962, "a", fontsize=10, fontweight="bold")
fig.text(0.622, 0.962, "b", fontsize=10, fontweight="bold")
save(fig, "age_familiarity")
