import numpy as np


def arrays(rows):
    # Для среднего достаточно задержки. Для корреляции нужны оба числа.
    values = np.array([r["arr_delay"] for r in rows if r["arr_delay"] is not None])
    pairs = [[r["distance"], r["arr_delay"]] for r in rows
             if r["distance"] is not None and r["arr_delay"] is not None]
    # Даже пустая таблица должна иметь два столбца.
    table = np.array(pairs).reshape(-1, 2)
    return values, table


def numpy_report(values, table):
    lines = [f"Форма массива: {values.shape}", f"Число элементов: {values.size}"]
    if values.size:
        # Маски оставляют только те элементы, для которых условие истинно.
        above_average = values[values > values.mean()]
        delayed = values[values >= 15]
        lines += [
            f"Среднее: {values.mean():.2f} мин",
            f"Максимум: {values.max():.2f} мин",
            f"Минимум: {values.min():.2f} мин",
            f"Медиана: {np.median(values):.2f} мин",
            f"Стандартное отклонение: {values.std():.2f} мин",
            f"Выше среднего: {above_average.size}",
            f"Задержано: {delayed.size} ({delayed.size / values.size * 100:.2f} %)"
        ]
    else:
        lines.append("Нет известных задержек прибытия.")
    lines += [f"Форма таблицы: {table.shape}", "Первые три пары (мили, минуты):",
              str(table[:3, :2])]
    # Вне диагонали матрицы находится корреляция двух разных столбцов.
    if len(table) >= 2 and table[:, 0].std() > 0 and table[:, 1].std() > 0:
        correlation = np.corrcoef(table[:, 0], table[:, 1])[0, 1]
        lines.append(f"Корреляция Пирсона: {correlation:.2f}")
    else:
        lines.append("Корреляция не определена.")
    return "\n".join(lines)
