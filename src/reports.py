import datetime
import json
import os.path
from typing import Any, Optional

import pandas as pd

from src.views import load_data


def spending_by_category(
    category: str, transactions: pd.DataFrame = load_data(), date: Optional[str] = datetime.datetime.now()
) -> pd.DataFrame:
    """Возвращает траты по заданной категории за последние три месяца"""
    try:
        # Преобразуем даты в правильный формат
        transactions["Дата операции"] = pd.to_datetime(transactions["Дата операции"], format="%d.%m.%Y %H:%M:%S")

        # Определяем целевой месяц для анализа
        if date:
            target_date = datetime.datetime.strptime(date, "%d.%m.%Y")
            target_month = target_date.month
            target_year = target_date.year
        else:
            target_month = datetime.datetime.now().month
            target_year = datetime.datetime.now().year

        # Фильтруем транзакции по категории, дате и отрицательным суммам (расходы)
        result = transactions[
            (transactions["Категория"] == category)
            & (transactions["Дата операции"].dt.month == target_month)
            & (transactions["Дата операции"].dt.year == target_year)
            & (transactions["Сумма операции"] < 0)
        ]

        return result[["Дата операции", "Сумма операции"]]
    except Exception as e:
        print(f"Ошибка в spending_by_category: {e}")
        return pd.DataFrame()


def record_to_file(filename: str = "operations.json") -> str | Any:
    """Декоратор для сохранения результатов функции в JSON файл"""
    filename = os.path.join(os.path.dirname(__file__), "..", "data", filename)

    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                # Сохраняем результат в файл
                with open(filename, "w", newline="", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)
                print(f"Сохранено в {filename}")
                return result
            except Exception as e:
                print(f"Ошибка в record_to_file: {e}")
                return None

        return wrapper

    return decorator
