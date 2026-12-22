from pathlib import Path

from src.load_data import load_data
from src.analysis import analyze, grouped, monthly_delays
from src.numpy_analysis import arrays, numpy_report
from src.visualization import plot_months, plot_carriers, plot_distribution, plot_distance

ROOT = Path(__file__).resolve().parent


def output(path, text):
    path.write_text(text + "\n", encoding="utf-8")
    print(text, end="\n\n")


def main():
    rows = load_data()
    results = ROOT / "results"
    charts = ROOT / "charts"
    results.mkdir(exist_ok=True)
    charts.mkdir(exist_ok=True)
    output(results / "answers.txt", analyze(rows))
    values, table = arrays(rows)
    output(results / "numpy_results.txt", numpy_report(values, table))
    plot_months(monthly_delays(rows), charts)
    plot_carriers(grouped(rows, "carrier"), charts)
    plot_distribution(values, charts)
    plot_distance(table, charts)
    print("Анализ завершён. Результаты записаны в results, графики — в charts.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Ошибка: {error}")
