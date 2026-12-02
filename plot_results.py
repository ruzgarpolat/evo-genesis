"""
EVO GENESIS - Ablasyon Grafikleri
results/*.csv dosyalarını sinyal moduna göre gruplar; nesil başına seed ortalaması
ve ±1 standart sapma bandı çizer. Seed'siz (eski) koşumlar atlanır.
Kullanım: python plot_results.py [--out results/ablation.png]
"""
import argparse
import csv
import glob
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

MODES = ["normal", "mute", "shuffle"]
COLORS = {"normal": "#257de0", "mute": "#f47230", "shuffle": "#00b894"}  # sabit kategori sırası
METRICS = [("coop_events", "Nesil başına ortak avlanma"), ("avg_food", "Ortalama yenen besin")]


def load(task, pattern="results/*.csv"):
    """{mode: {seed: [row, ...]}} for one task (base / asym)."""
    runs = defaultdict(dict)
    for path in sorted(glob.glob(pattern)):
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if not rows or not rows[0].get("seed") or (rows[0].get("task") or "base") != task:
            continue
        runs[rows[0]["signal_mode"]][rows[0]["seed"]] = rows  # aynı seed tekrar koşulduysa son dosya kazanır
    return runs


def summarize(seed_runs, metric):
    """Nesil -> (ortalama, std, n); tüm seed'lerin ortak nesilleriyle sınırlı."""
    n_gen = min(len(r) for r in seed_runs.values())
    out = []
    for g in range(n_gen):
        vals = [float(r[g][metric]) for r in seed_runs.values()]
        out.append((statistics.mean(vals), statistics.stdev(vals) if len(vals) > 1 else 0.0, len(vals)))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--task", default="base", help="base, asym veya asym_f0.125 gibi")
    p.add_argument("--out", default=None)
    args = p.parse_args()
    runs = load(args.task)
    args.out = args.out or f"results/ablation_{args.task}.png"
    if not runs:
        raise SystemExit("Seed'li CSV bulunamadı. Önce: python run_headless.py --mode normal mute shuffle --seed 1 2 3")

    fig, axes = plt.subplots(1, len(METRICS), figsize=(12, 4.5))
    for ax, (metric, title) in zip(axes, METRICS):
        ends = []
        for mode in [m for m in MODES if m in runs]:
            s = summarize(runs[mode], metric)
            x = range(1, len(s) + 1)
            mean = [m for m, _, _ in s]
            sd = [d for _, d, _ in s]
            c = COLORS[mode]
            ax.fill_between(x, [max(0.0, m - d) for m, d in zip(mean, sd)], [m + d for m, d in zip(mean, sd)], color=c, alpha=0.15, linewidth=0)
            ax.plot(x, mean, color=c, linewidth=2, label=f"{mode} (n={s[0][2]})")
            ends.append([mean[-1], len(s), mode])
        lo, hi = ax.get_ylim()
        gap = (hi - lo) * 0.05  # uç etiketleri çakışmasın diye dikeyde it
        ends.sort()
        for i in range(1, len(ends)):
            ends[i][0] = max(ends[i][0], ends[i - 1][0] + gap)
        for y, x_end, mode in ends:
            ax.annotate(mode, (x_end, y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=9, color="#333333")
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_title(title, loc="left", fontsize=11)
        ax.set_xlabel("Nesil")
        ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.suptitle(f"Sinyal ablasyonu ({args.task}): seed ortalaması ±1 std", x=0.01, ha="left", fontsize=12)
    fig.tight_layout()
    fig.savefig(args.out, dpi=150)
    print(f"Kaydedildi: {args.out}")

    for mode in [m for m in MODES if m in runs]:
        last = summarize(runs[mode], "coop_events")[-1]
        print(f"{mode:8s} son nesil coop_events: {last[0]:.1f} ± {last[1]:.1f} (n={last[2]})")


if __name__ == "__main__":
    main()
