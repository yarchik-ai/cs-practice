import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .analysis import MONTHS, ranking

BLUE = "#226499"
DARK = "#17334D"
SLATE = "#829BB1"


def canvas(title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(12, 6), layout="constrained")
    ax.set_title(title, loc="left", fontsize=19, weight="bold", color=DARK, pad=20)
    ax.set_xlabel(xlabel, fontsize=12, color=DARK, labelpad=10)
    ax.set_ylabel(ylabel, fontsize=12, color=DARK, labelpad=10)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE8EF")
    ax.tick_params(colors=DARK, labelsize=11, length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig, ax


def save(fig, path):
    fig.savefig(path, dpi=180, facecolor="white", pad_inches=0.25, bbox_inches="tight")
    plt.close(fig)


def plot_months(months, folder):
    fig, ax = canvas("Средняя задержка прибытия по месяцам", "Месяц",
                     "Средняя задержка прибытия, мин")
    ax.axhline(0, color=SLATE)
    ax.plot(list(months), list(months.values()), color=BLUE, lw=2.6, marker="o", ms=8)
    ax.set_xticks(range(1, 13), MONTHS)
    ax.margins(y=0.14)
    for m, value in months.items():
        if value is not None:
            offset = {5: (0, -20), 8: (24, 0), 11: (-12, 12)}
            default = (0, 12 if value >= 0 else -20)
            ax.annotate(f"{value:.2f}", (m, value), xytext=offset.get(m, default),
                        textcoords="offset points", ha="center", color=DARK)
    save(fig, folder / "monthly_delays.png")


def plot_carriers(carriers, folder):
    names = ranking(carriers)
    heights = [carriers[name]["percent"] for name in names]
    colors = [BLUE if carriers[name]["valid"] >= 100 else SLATE for name in names]
    fig, ax = canvas("Доля задержанных рейсов по авиакомпаниям",
                     "Код авиакомпании  •  Светлые столбцы — менее 100 наблюдений",
                     "Задержанные рейсы, %")
    bars = ax.bar(names, heights, color=colors, width=0.72)
    ax.bar_label(bars, fmt="%.2f", padding=5, color=DARK)
    ax.margins(x=0.015, y=0.14)
    ax.set_ylim(bottom=0)
    save(fig, folder / "carrier_delays.png")


def plot_distribution(values, folder):
    fig, ax = canvas("Распределение задержек прибытия",
                     "Задержка прибытия, мин  •  Ширина интервала — 10 минут",
                     "Количество рейсов (логарифмическая шкала)")
    # Логарифмическая шкала позволяет увидеть даже единичные опоздания.
    if values.size:
        start = (values.min() // 10) * 10 - 5
        bins = np.arange(start, values.max() + 11, 10)
        ax.hist(values, bins=bins, color=BLUE, rwidth=0.9)
        ax.set_yscale("log")
        ax.set_ylim(bottom=0.7)
    ax.axvline(15, color=DARK, lw=2, ls="--", label="Порог задержки — 15 мин")
    ax.legend(frameon=False, fontsize=12)
    save(fig, folder / "delay_distribution.png")


def plot_distance(table, folder):
    fig, ax = canvas("Зависимость задержки прибытия от расстояния полёта",
                     "Расстояние, мили", "Задержка прибытия, мин")
    ax.scatter(table[:, 0], table[:, 1], s=10, color=BLUE, alpha=0.32, linewidths=0)
    ax.axhline(0, color=SLATE, lw=0.8)
    save(fig, folder / "distance_vs_delay.png")
