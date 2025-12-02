import datetime
import json
import logging
import os
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv
from pandas import unique

from src.reports import spending_by_category
from src.services import simple_search
from src.utils import load_data

ABSPATH_TO_LOG = os.path.join(os.path.dirname(__file__), "..", "logs", str(__name__) + ".log")

logger = logging.getLogger(__name__)
file_handler = logging.FileHandler(ABSPATH_TO_LOG, mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s %(name)s %(levelname)s: %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)

load_dotenv()
RESULT = []


def time_greetings(date: str = "25-11-2003 06:00:01") -> str:
    """Определяет приветствие по времени суток"""
    try:
        date_obj = datetime.datetime.strptime(date, "%d-%m-%Y %H:%M:%S")
        hour = date_obj.hour

        if 0 <= hour < 6:
            return "Доброй ночи"
        elif 6 <= hour < 12:
            return "Доброе утро"
        elif 12 <= hour < 18:
            return "Добрый день"
        else:
            return "Добрый вечер"
    except Exception as e:
        logger.error(f"Ошибка в time_greetings: {e}")
        return "Добрый день"


def get_card_data(df: pd.DataFrame = load_data()) -> list:
    """Обрабатывает DataFrame объект и возвращает данные по картам"""
    try:
        card_numbers = []
        formatted_numbers = []
        card_data = []

        if "Номер карты" in df:
            # Получаем уникальные номера карт и их последние 4 цифры
            for card in unique(df["Номер карты"]):
                if isinstance(card, str):
                    card_numbers.append(card[-4:])
                    formatted_numbers.append(df[df["Номер карты"] == card])

            # Рассчитываем общие траты и кэшбэк для каждой карты
            for index, value in enumerate(formatted_numbers):
                card_data.append(
                    {
                        "last_digits": card_numbers[index],
                        "total_spent": sum(value[value["Сумма операции"] < 0]["Сумма операции"]) * -1,
                        "cashback": (sum(value[value["Сумма операции"] < 0]["Сумма операции"]) * -1) / 100,
                    }
                )

            return card_data
        else:
            raise Exception("Данные недействительны")
    except Exception as e:
        logger.error(f"Ошибка в get_card_data: {e}")
        return []


def get_top_transactions(df: pd.DataFrame = load_data()) -> list:
    """Возвращает 5 крупнейших транзакций"""
    try:
        transactions_dict = df.to_dict("records")
        top_transactions = []

        # Сортируем транзакции по сумме (по убыванию)
        transactions_dict.sort(key=lambda x: abs(x["Сумма операции"]), reverse=True)

        # Берем топ-5 транзакций
        for i in range(5):
            if i < len(transactions_dict):
                item = transactions_dict[i]
                top_transactions.append(
                    {
                        "date": item["Дата операции"],
                        "amount": abs(item["Сумма операции"]),
                        "category": item.get("Категория"),
                        "description": item.get("Описание"),
                    }
                )
        return top_transactions
    except Exception as e:
        logger.error(f"Ошибка в get_top_transactions: {e}")
        return []


def get_currency_rates() -> str | list[Any]:
    """Получает актуальные курсы валют через API"""
    currency_rates = []

    try:
        for currency in ["USD", "EUR"]:
            url = f"https://api.apilayer.com/exchangerates_data/convert?to=RUB&from={currency}&amount=1"
            payload = {}
            headers = {"apikey": f"{os.getenv('API_KEY_EXCHANGERATES')}"}

            logger.debug("Запрос к API для получения курса валют")

            response = requests.request("GET", url, headers=headers, data=payload)

            currency_rates.append({"currency": currency, "rate": round(json.loads(response.text)["result"], 2)})

        return currency_rates
    except Exception as e:
        logger.error(f"Ошибка в get_currency_rates: {e}")
        return []


def get_stock_prices() -> str | list[Any]:
    """Получает текущие цены акций из S&P500"""
    stock_prices = []
    try:
        for index, stock in enumerate(["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]):
            url = f"https://api.marketstack.com/v1/eod/latest?access_key={os.getenv('API_KEY_MARKETSTACK')}"
            querystring = {"symbols": stock}

            logger.debug("Запрос к API для получения стоимости акций из S&P500")

            data = (requests.get(url, params=querystring)).json()

            stock_prices.append({"stock": stock, "price": data["data"][0]["close"]})

        return stock_prices
    except Exception as e:
        logger.error(f"Ошибка в get_stock_prices: {e}")
        return []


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
