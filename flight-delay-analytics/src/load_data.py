import csv
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "data" / "source.csv"
REQUIRED = {"year", "month", "day", "carrier", "origin", "dest",
            "dep_delay", "arr_delay", "distance", "air_time"}
NUMERIC = {"year", "month", "day", "dep_time", "arr_time", "dep_delay",
           "arr_delay", "distance", "air_time", "hour", "minute", "flight"}


def load_data(path=SOURCE):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Файл рейсов не найден: {path}")
    flights = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = REQUIRED.difference(reader.fieldnames or [])
        if missing:
            raise ValueError("Отсутствуют столбцы: " + ", ".join(sorted(missing)))
        for row in reader:
            for name, value in row.items():
                if value is None or value.strip().upper() in ("", "NA"):
                    row[name] = None
                elif name in NUMERIC:
                    try:
                        row[name] = int(value)
                    except ValueError:
                        raise ValueError(f"Строка {reader.line_num}, {name}: ожидалось целое число")
            flights.append(row)
    return flights
