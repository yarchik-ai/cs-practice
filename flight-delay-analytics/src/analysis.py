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


MONTHS = ["Янв", "Фев", "Мар", "Апр", "Май", "Июн",
          "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"]


def monthly_delays(rows):
    groups = grouped(rows, "month")
    return {m: groups.get(m, {}).get("arr") for m in range(1, 13)}


def month_lines(months):
    lines = ["", "Средняя задержка прибытия по месяцам, мин"]
    known = []
    for m, delay in months.items():
        lines.append(f"{MONTHS[m - 1]}: {fmt(delay)}")
        if delay is not None:
            known.append(m)
    if known:
        peak = max(known, key=months.get)
        lines.append(f"Максимум: {MONTHS[peak - 1]}, {fmt(months[peak])} мин")
    return lines


def analyze(rows):
    s = statistics(rows)
    diff = changes(rows)
    arrivals = column(rows, "arr_delay")
    early = sum(1 for delay in arrivals if delay < 0)
    lines = [
        f"Прочитано рейсов: {s['total']}",
        f"Средняя задержка вылета: {fmt(s['dep'])} мин (известно {s['departures']})",
        f"Средняя задержка прибытия: {fmt(s['arr'])} мин (известно {s['valid']})",
        f"Прибытие с задержкой от 15 минут: {s['delayed']} ({fmt(s['percent'])} %)",
        f"Раньше расписания: {early} ({fmt(percentage(early, len(arrivals)))} %)",
        f"Ровно на 15 минут позже: {arrivals.count(15)}",
        f"Среднее изменение в пути: {fmt(average(diff))} мин (пар: {len(diff)})",
        "", "Пропуски по столбцам"
    ]
    if rows:
        for key in rows[0]:
            lines.append(f"{key}: {len(rows) - len(column(rows, key))}")
    lines += carrier_lines(grouped(rows, "carrier"))
    lines += airport_lines(rows)
    lines += month_lines(monthly_delays(rows))
    return "\n".join(lines)
