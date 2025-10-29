import os

import pandas as pd
from pandas import DataFrame

# Путь к файлу с данными операций
ABSPATH_TO_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")


def load_data(path: str = ABSPATH_TO_FILE) -> DataFrame:
    """Загружает финансовые данные из Excel файла"""
    try:
        # Читаем данные из Excel файла
        df = pd.read_excel(path)
        return df
    except Exception as e:
        print(f"Ошибка в load_data: {e}")
        return pd.DataFrame()
