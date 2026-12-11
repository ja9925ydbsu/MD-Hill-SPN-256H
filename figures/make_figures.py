"""Manuscript Figures 1-3 for MD-Hill-SPN-256H (vector PDF and SVG, 300 dpi PNG).

Requires the optional plotting package:  pip install -r requirements-figures.txt
Run from the repository root:            python figures/make_figures.py [OUTPUT_DIR]
The default output directory is figures/.

Figure 3 plots one optimal two-round activity profile for each model. The
profiles are checked here against the repository's own calculations: the
relaxation profile must satisfy the layer-total constraints and sum to
mdhill.bounds.active_bound(2); the support-aware profile must sum to the
value in mdhill.milp.EXPECTED[2] (python -m mdhill.milp 2 prints it).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mdhill.bounds import active_bound
from mdhill.milp import EXPECTED

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42, "svg.fonttype": "none",
    "axes.linewidth": 0.6, "mathtext.fontset": "dejavusans", "svg.hashsalt": "md-hill-spn-256h",
})
INK, MUTED, GRID = "#1f2933", "#52606d", "#cbd2d9"
SBOX_FILL, KEY_FILL = "#eef2f6", "#f6ecd9"
TIER = {4: "#d6e6fa", 8: "#bcd6f5", 16: "#9cc2ef", 32: "#78a9e6"}
TIER_EDGE = "#2a5b9a"
BLUE, ORANGE = "#257de0", "#f47230"


def box(ax, x, y, w, h, text="", fc=SBOX_FILL, ec=INK, lw=0.7, fs=7.5, r=0.06, ls="-", color=INK, weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, weight=weight)


def arrow(ax, x0, y0, x1, y1, ls="-", color=INK, lw=0.8):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=7, lw=lw, color=color, ls=ls,
                                 shrinkA=0, shrinkB=0))


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(f"{OUT}/{name}.svg", metadata={"Date": None})
    fig.savefig(f"{OUT}/{name}.png", dpi=300, metadata={"Software": None})
    plt.close(fig)


# ---------------------------------------------------------------- Figure 1
H1 = 6.75
fig = plt.figure(figsize=(5.4, H1))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 5.4); ax.set_ylim(0, H1); ax.axis("off")

# (a) byte partition of one round
ax.text(0.05, H1 - 0.13, "(a)", fontsize=9, weight="bold", va="center")
ax.text(0.32, H1 - 0.13, "One round (rounds 1–11): which bytes each layer acts on", fontsize=8, va="center", color=INK)
cw, x0 = 0.118, 1.02
ax.text(x0, H1 - 0.33, "byte 0", fontsize=6, color=MUTED, ha="left", va="center")
ax.text(x0 + 32 * cw, H1 - 0.33, "byte 31", fontsize=6, color=MUTED, ha="right", va="center")
rows = ["S", 4, "S", 8, "S", 16, "S", 32, "K"]
labels = {"S": "S-layer", 4: "M4 · 8 × (4×4)", 8: "M8 · 4 × (8×8)", 16: "M16 · 2 × (16×16)", 32: "M32 · 1 × (32×32)", "K": "Round key"}
bn = {4: "B = 5", 8: "B = 9", 16: "B = 17", 32: "B = 33"}
rh, gap, ytop = 0.22, 0.072, H1 - 0.45
for k, r in enumerate(rows):
    y = ytop - k * (rh + gap) - rh
    ax.text(x0 - 0.06, y + rh / 2, labels[r], ha="right", va="center", fontsize=6.5, color=INK)
    if r == "S":
        for c in range(32):
            ax.add_patch(Rectangle((x0 + c * cw + 0.008, y + 0.035), cw - 0.016, rh - 0.07, fc=SBOX_FILL, ec="#9aa5b1", lw=0.35))
            ax.text(x0 + c * cw + cw / 2, y + rh / 2, "S", ha="center", va="center", fontsize=4.6, color=MUTED)
    elif r == "K":
        box(ax, x0 + 0.008, y + 0.035, 32 * cw - 0.016, rh - 0.07, "⊕ Kᵣ  (256-bit round key)", fc=KEY_FILL, fs=6.5, r=0.03)
    else:
        for b in range(32 // r):
            box(ax, x0 + b * r * cw + 0.012, y + 0.02, r * cw - 0.024, rh - 0.04, f"M{r}", fc=TIER[r], ec=TIER_EDGE, lw=0.6,
                fs=6.3, r=0.04)
        ax.text(x0 + 32 * cw + 0.07, y + rh / 2, bn[r], ha="left", va="center", fontsize=6.3, color=MUTED)
    if k < len(rows) - 1:
        arrow(ax, x0 - 0.0 + 16 * cw, y, x0 + 16 * cw, y - gap + 0.005, lw=0.5, color=MUTED)
yb = ytop - len(rows) * (rh + gap) + gap
ax.text(x0, yb - 0.14, "Round 12 omits M32. Every S-layer applies the FIPS 197 S-box to all 32 bytes.",
        fontsize=6.3, color=MUTED, ha="left", va="center")

# divider
ax.plot([0.05, 5.35], [yb - 0.32, yb - 0.32], color=GRID, lw=0.6)

# (b) full cipher and key schedule
yt = yb - 0.48
ax.text(0.05, yt, "(b)", fontsize=9, weight="bold", va="center")
ax.text(0.32, yt, "Encryption and key schedule", fontsize=8, va="center")
cx, bw = 0.25, 2.35
ys = [yt - 0.42, yt - 0.9, yt - 1.58, yt - 2.26, yt - 2.74]
box(ax, cx, ys[0], bw, 0.3, "Plaintext P (256 bits)", fc="white")
box(ax, cx, ys[1], bw, 0.3, "⊕ K₀  (whitening)", fc=KEY_FILL)
box(ax, cx, ys[2], bw, 0.5, "Rounds r = 1, …, 11\nS → M4 → S → M8 → S → M16 → S → M32 → ⊕ Kᵣ", fs=6.6)
box(ax, cx, ys[3], bw, 0.5, "Round 12\nS → M4 → S → M8 → S → M16 → S → ⊕ K₁₂", fs=6.6)
box(ax, cx, ys[4], bw, 0.3, "Ciphertext C (256 bits)", fc="white")
mid = cx + bw / 2
for a_, b_ in [(ys[0], ys[1] + 0.3), (ys[1], ys[2] + 0.5), (ys[2], ys[3] + 0.5), (ys[3], ys[4] + 0.3)]:
    arrow(ax, mid, a_, mid, b_)
ax.text(cx + bw / 2, ys[4] - 0.17, "Decryption: inverse layers in reverse order, Mₙ⁻¹ = cₙ⁻² Mₙ", fontsize=6.2, color=MUTED,
        ha="center", va="center")

kx, kw = 2.95, 2.3
box(ax, kx, ys[0] + 0.02, kw, 0.36, "Optional: password → Argon2id\n(16-byte salt, t = 3, 64 MiB, p = 2)", fc="white",
    ls=(0, (3, 2)), fs=6.2, color=MUTED, ec=MUTED)
box(ax, kx, ys[1] - 0.06, kw, 0.36, "Master key K (256 bits)", fc=KEY_FILL)
box(ax, kx, ys[2] - 0.02, kw, 0.52, "Kᵣ = HMAC-SHA-256(K, “MDH256H-RK” ‖ r)\nr = 0, …, 12 (16-bit big-endian)", fc=KEY_FILL, fs=6.4)
box(ax, kx, ys[3] - 0.08, kw, 0.66, "Mixing matrices (public constants)\nMₙ[i][j] = (i ⊕ (n + j))⁻¹ over GF(2⁸)\nsame for every key; MDS, B = n + 1",
    fc=TIER[4], ec=TIER_EDGE, fs=6.3)
arrow(ax, kx + kw / 2, ys[0] + 0.02, kx + kw / 2, ys[1] + 0.30, ls=(0, (3, 2)), color=MUTED)
arrow(ax, kx + kw / 2, ys[1] - 0.06, kx + kw / 2, ys[2] + 0.50)
arrow(ax, kx, ys[2] + 0.18, cx + bw, ys[2] + 0.18, color=INK)
ax.text((kx + cx + bw) / 2, ys[2] + 0.36, "K₀…K₁₂", fontsize=5.8, color=MUTED, ha="center")
arrow(ax, kx, ys[3] + 0.25, cx + bw, ys[3] + 0.25, color=TIER_EDGE, ls=(0, (2, 2)))
save(fig, "Figure1")

# ---------------------------------------------------------------- Figure 2
fig = plt.figure(figsize=(5.4, 3.55))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 5.4); ax.set_ylim(0, 3.55); ax.axis("off")
ax.text(0.05, 3.42, "(a)", fontsize=9, weight="bold", va="center")
ax.text(0.32, 3.42, "Layer-total constraints (Theorem 2)", fontsize=8, va="center")
nodes = ["a₁", "a₂", "a₃", "a₄", "a′₁"]
cons = ["M4: a₁ + a₂ ≥ 5", "M8: a₂ + a₃ ≥ 9", "M16: a₃ + a₄ ≥ 17", "M32: a₄ + a′₁ ≥ 33"]
nx = [0.15 + i * 1.15 for i in range(5)]; ny, nw, nh = 2.72, 0.56, 0.34
for i, (x, t) in enumerate(zip(nx, nodes)):
    box(ax, x, ny, nw, nh, (f"S{i + 1} · " if i < 4 else "next · ") + t, fc=KEY_FILL if i == 4 else SBOX_FILL, fs=6.8)
for i in range(4):
    arrow(ax, nx[i] + nw, ny + nh / 2, nx[i + 1], ny + nh / 2, ls=(0, (3, 2)) if i == 3 else "-")
    ax.text((nx[i] + nw + nx[i + 1]) / 2, ny - 0.13, cons[i], fontsize=6.2, ha="center", va="center", color=INK)
ax.text(0.25, 2.33, "aₖ = number of active bytes at S-layer k; only layer totals are constrained.", fontsize=6.3, color=MUTED)
ax.plot([0.05, 5.35], [2.15, 2.15], color=GRID, lw=0.6)

ax.text(0.05, 1.98, "(b)", fontsize=9, weight="bold", va="center")
ax.text(0.32, 1.98, "Block support (Section 5.3): every touched block must meet its own branch number", fontsize=8, va="center")
cw, x0 = 0.118, 1.02
act_in, act_out = {0, 4}, {0, 1, 2, 3, 4, 5, 6, 7}
for row, (yy, act, lab) in enumerate([(1.45, act_in, "S-layer k"), (0.72, act_out, "S-layer k + 1")]):
    ax.text(x0 - 0.06, yy + 0.11, lab, ha="right", va="center", fontsize=6.5)
    for c in range(32):
        ax.add_patch(Rectangle((x0 + c * cw + 0.008, yy), cw - 0.016, 0.22, fc=BLUE if c in act else "white",
                               ec="#9aa5b1", lw=0.35))
for b in range(8):
    box(ax, x0 + b * 4 * cw + 0.012, 1.0, 4 * cw - 0.024, 0.3, "M4", fc=TIER[4] if b < 2 else "#f3f6fa",
        ec=TIER_EDGE if b < 2 else GRID, lw=0.6, fs=6, color=INK if b < 2 else MUTED, r=0.04)
ax.text(x0 + 4 * cw, 0.55, "each active block: 1 + 4 ≥ 5", ha="center", va="center", fontsize=6.2)
ax.text(x0 + 32 * cw, 0.55, "other blocks inactive", ha="right", va="center", fontsize=6.2, color=MUTED)
ax.text(0.25, 0.22, "Two active bytes in different blocks force at least 8 active bytes in the next layer (total ≥ 10);\n"
        "the layer-total constraint alone would allow 3 (total ≥ 5).", fontsize=6.3, color=INK, va="center")
save(fig, "Figure2")

# ---------------------------------------------------------------- Figure 3
dp = [1, 8, 1, 29, 4, 1, 16, 1]          # optimal for the relaxation (total 61)
milp = [2, 8, 10, 29, 4, 1, 8, 9]        # optimal for the support-aware model (total 71)
_th = [5, 9, 17, 33, 5, 9, 17]
assert all(dp[k] + dp[k + 1] >= _th[k] for k in range(7)) and sum(dp) == active_bound(2)
assert all(milp[k] + milp[k + 1] >= _th[k] for k in range(7)) and sum(milp) == EXPECTED[2]
fig, ax = plt.subplots(figsize=(5.4, 2.55))
fig.subplots_adjust(left=0.1, right=0.98, top=0.83, bottom=0.13)
xs = range(8); w = 0.36
b1 = ax.bar([x - w / 2 - 0.01 for x in xs], dp, w, color=ORANGE, label="Relaxation, Theorem 2 (total 61)", zorder=3,
            edgecolor="white", linewidth=0.8, hatch="////")
b2 = ax.bar([x + w / 2 + 0.01 for x in xs], milp, w, color=BLUE, label="Support-aware MILP (total 71)", zorder=3,
            edgecolor="white", linewidth=0.8)
for bars in (b1, b2):
    for r in bars:
        ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 0.5, f"{int(r.get_height())}", ha="center",
                va="bottom", fontsize=6.2, color=INK)
ax.axvline(3.5, color=MUTED, lw=0.7, ls=(0, (3, 2)), zorder=2)
ax.text(1.5, 33.5, "Round 1", ha="center", fontsize=7, color=MUTED)
ax.text(5.5, 33.5, "Round 2", ha="center", fontsize=7, color=MUTED)
ax.set_xticks(list(xs)); ax.set_xticklabels(["S1", "S2", "S3", "S4"] * 2)
ax.set_ylim(0, 36); ax.set_yticks([0, 8, 16, 24, 32])
ax.set_ylabel("Active bytes", fontsize=7.5)
ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.spines["left"].set_color(MUTED); ax.spines["bottom"].set_color(MUTED)
ax.tick_params(colors=INK, labelsize=7, length=2)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=2, frameon=False, fontsize=7, handlelength=1.6)
save(fig, "Figure3")
print("ok")
