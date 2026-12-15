def column(rows, key):
    return [row[key] for row in rows if row[key] is not None]


def average(values):
    return sum(values) / len(values) if values else None


def delayed_count(arrivals):
    return sum(1 for delay in arrivals if delay >= 15)


def percentage(delayed, valid):
    return delayed / valid * 100 if valid else None


def changes(rows):
    # Сравниваем вылет и прибытие одного и того же рейса.
    return [row["arr_delay"] - row["dep_delay"] for row in rows
            if row["arr_delay"] is not None and row["dep_delay"] is not None]


def statistics(rows):
    arrivals = column(rows, "arr_delay")
    departures = column(rows, "dep_delay")
    delayed = delayed_count(arrivals)
    return {
        "total": len(rows), "valid": len(arrivals), "departures": len(departures),
        "dep": average(departures), "arr": average(arrivals),
        "delayed": delayed, "percent": percentage(delayed, len(arrivals))
    }


def fmt(value):
    return "нет данных" if value is None else f"{value:.2f}"
