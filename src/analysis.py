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


def grouped(rows, key):
    groups = {}
    for row in rows:
        name = row[key]
        if name is not None:
            groups.setdefault(name, []).append(row)
    return {name: statistics(group) for name, group in groups.items()}


def ranking(carriers, minimum=1):
    names = [name for name in carriers if carriers[name]["valid"] >= minimum]
    return sorted(names, key=lambda name: carriers[name]["percent"], reverse=True)


def carrier_lines(carriers):
    lines = ["", "Авиакомпании (* меньше 100 известных прибытий)",
             "Код | Всего | Известно | Средняя, мин | Задержано | Доля, %"]
    names = ranking(carriers)
    for name in names + sorted(set(carriers) - set(names)):
        s = carriers[name]
        mark = "*" if s["valid"] < 100 else ""
        lines.append(f"{name}{mark} | {s['total']} | {s['valid']} | "
                     f"{fmt(s['arr'])} | {s['delayed']} | {fmt(s['percent'])}")
    for minimum in (1, 100):
        order = ranking(carriers, minimum)
        leader = "нет данных"
        if order:
            name = order[0]
            leader = f"{name} ({fmt(carriers[name]['percent'])} %)"
        lines.append(f"Максимальная доля при числе известных прибытий от {minimum}: {leader}")
    return lines


def airport_lines(rows):
    lines = ["", "Аэропорт | Всего | Вылет, мин | Прибытие, мин | Доля, % | Известно вылетов / прибытий"]
    airports = grouped(rows, "origin")
    for code in ("JFK", "EWR"):
        s = airports.get(code, statistics([]))
        lines.append(f"{code} | {s['total']} | {fmt(s['dep'])} | {fmt(s['arr'])} | "
                     f"{fmt(s['percent'])} | {s['departures']} / {s['valid']}")
    return lines
