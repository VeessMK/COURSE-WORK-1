from src.utils import load_data

df = load_data()


def simple_search(search: str) -> dict:
    """Поиск транзакций по ключевым словам в категории или описании"""
    try:
        # Создаем маску для поиска в категории и описании (без учета регистра)
        mask = df["Категория"].str.lower().str.contains(search.lower().strip(), na=False) | df[
            "Описание"
        ].str.lower().str.contains(search.lower().strip(), na=False)

        # Фильтруем DataFrame по результатам поиска
        filtered_df = df[mask]

        # Возвращаем результаты в формате словаря
        return filtered_df.to_dict("records")
    except Exception as e:
        print(f"Ошибка в simple_search: {e}")
        return {}
