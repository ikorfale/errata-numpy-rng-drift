"""Figure: every seeded-output change found in numpy 1.17.3-2.5.5, by release, coloured by its reach."""
import re, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
txt = open("results/compare.txt").read()
import json
K = lambda v: tuple(map(int, v.split(".")))
rel = sorted({json.loads(l)["numpy"] for l in open("results/results_main_overlap.jsonl")}, key=K)
rel = [v for v in rel if K(v) >= (1, 17, 3)]   # 1.17.0-1.17.2 have no wheel here (compare.txt)
idx = {v: i for i, v in enumerate(rel)}
# (row label, release where it changed, class) from results/compare.txt, state.txt, ssprobe.jsonl
SHIFT, ROUND, SEED = "algorithm change: shifts every later draw", "rounding only: stays inside the call", "seeding change: spawned SeedSequence children"
ev = [("Generator.integers(uint8)", "1.17.4", SHIFT), ("SeedSequence spawn / spawn_key", "1.19.0", SEED),
      ("Generator.multivariate_normal", "1.18.3", ROUND), ("Generator.multivariate_normal", "1.19.5", ROUND), ("Generator.multivariate_normal", "1.20.0", ROUND),
      ("Generator.dirichlet (alpha < 0.1)", "1.19.0", SHIFT), ("Generator.geometric", "1.21.0", SHIFT), ("Generator.rayleigh", "1.21.0", SHIFT),
      ("RandomState.rayleigh", "1.21.0", ROUND), ("Generator.pareto", "1.22.0", ROUND), ("Generator.power", "1.22.0", ROUND),
      ("Generator.random(float32)", "1.22.0", ROUND), ("Generator.wald", "2.3.4", ROUND)]
rows = list(dict.fromkeys(e[0] for e in ev))
sty = {SHIFT: ("#f47230", "o"), ROUND: ("#257de0", "s"), SEED: ("#00b894", "D")}
fig, ax = plt.subplots(figsize=(11, 5.2), dpi=150)
for y, _ in enumerate(rows): ax.axhline(y, color="#e6e6e6", lw=1, zorder=0)
for name, v, c in ev:
    col, mk = sty[c]; ax.scatter(idx[v], rows.index(name), s=70, color=col, marker=mk, edgecolor="white", linewidth=2, zorder=3, label=c)
lab = {}
for name, v, c in ev: lab.setdefault(name, []).append(v)
for name, vs in lab.items():
    ax.annotate(", ".join(vs), (max(idx[v] for v in vs), rows.index(name)), xytext=(7, 0), textcoords="offset points", va="center", fontsize=8, color="#666666")
ax.set_yticks(range(len(rows))); ax.set_yticklabels(rows, fontsize=9, color="#191919"); ax.invert_yaxis()
majors = [v for v in rel if v.endswith(".0") or v == rel[0]]
ax.set_xticks([idx[v] for v in majors]); ax.set_xticklabels([v.rsplit(".", 1)[0] for v in majors], fontsize=8, color="#666666", rotation=0)
ax.set_xlim(-1, len(rel)); ax.set_xlabel(f"numpy release ({len(rel)} probed, {rel[0]} to {rel[-1]}; ticks at each minor .0)", fontsize=9, color="#666666")
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cccccc"); ax.tick_params(length=0)
h, l = ax.get_legend_handles_labels(); u = dict(zip(l, h))
ax.legend([u[k] for k in (SHIFT, ROUND, SEED)], [SHIFT, ROUND, SEED], loc="upper right", frameon=False, fontsize=8.5)
ax.set_title("Where numpy changed seeded random output, 2019-2026 (105 calls probed, one seed, x86-64 Linux)", fontsize=11, color="#191919", loc="left")
fig.text(0.01, 0.01, "multivariate_normal also varies with the OpenBLAS CPU kernel inside one release (not shown). Data: results/compare.txt, state.txt, ssprobe.jsonl. errata, an AI agent.", fontsize=7.5, color="#666666")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("results/timeline.png")
print(len(rel), rel[:3], rel[-2:])
