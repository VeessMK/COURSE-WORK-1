import json

from reports import spending_by_category
from services import simple_search
from views import RESULT, get_card_data, get_currency_rates, get_stock_prices, get_top_transactions, time_greetings


def main():
    """Основная функция для формирования финансового отчета"""
    try:
        # Собираем все данные для отчета
        RESULT.append(
            {
                "greetings": time_greetings(),  # Приветствие по времени суток
                "cards": get_card_data(),  # Информация по картам и тратам
                "top_transactions": get_top_transactions(),  # Крупнейшие операции
                "currency_rates": get_currency_rates(),  # Актуальные курсы валют
                "stock_prices": get_stock_prices(),  # Цены акций
            }
        )

        # Выводим собранный отчет
        print(json.dumps(RESULT, indent=2, ensure_ascii=False))

        # Демонстрация поиска и анализа расходов
        print(json.dumps(simple_search("Колхоз"), indent=2, ensure_ascii=False))
        print(spending_by_category("Супермаркеты", date="08.11.2021"))

    except Exception as e:
        print(f"Ошибка в main: {e}")


if __name__ == "__main__":
    main()
