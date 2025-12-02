from unittest.mock import Mock, patch

import pandas as pd
import pytest

from src.views import get_card_data, get_currency_rates, get_stock_prices, get_top_transactions, time_greetings


@pytest.fixture
def sample_transactions():
    return pd.DataFrame(
        {
            "Номер карты": ["1234567890123456", "1234567890123456", "9876543210987654"],
            "Сумма операции": [-1500, -2500, -1800],
            "Дата операции": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "Категория": ["Супермаркеты", "Рестораны", "Транспорт"],
            "Описание": ["Покупка в Ленте", "Ужин в ресторане", "Такси до работы"],
        }
    )


class TestTimeGreetings:

    @pytest.mark.parametrize(
        "time_input,expected",
        [
            ("25-11-2003 06:00:01", "Доброе утро"),
            ("25-11-2003 12:00:00", "Добрый день"),
            ("25-11-2003 18:00:00", "Добрый вечер"),
            ("25-11-2003 00:00:00", "Доброй ночи"),
        ],
    )
    def test_time_greetings(self, time_input, expected):
        result = time_greetings(time_input)
        assert result == expected

    def test_time_greetings_invalid_format(self):
        result = time_greetings("invalid_date")
        assert result == "Добрый день"


class TestGetCardData:

    def test_get_card_data_structure(self, sample_transactions):
        with patch("src.views.load_data", return_value=sample_transactions):
            result = get_card_data()
            assert isinstance(result, list)
            for item in result:
                assert "last_digits" in item
                assert "total_spent" in item
                assert "cashback" in item

    def test_get_card_data_with_mock(self):
        mock_df = pd.DataFrame({"Номер карты": ["1234567890123456"], "Сумма операции": [-1000]})
        with patch("src.views.load_data", return_value=mock_df):
            result = get_card_data()
            assert len(result) > 0


class TestGetTopTransactions:

    def test_get_top_transactions_structure(self, sample_transactions):
        with patch("src.views.load_data", return_value=sample_transactions):
            result = get_top_transactions()
            assert isinstance(result, list)
            for item in result:
                assert "date" in item
                assert "amount" in item
                assert "category" in item
                assert "description" in item

    def test_get_top_transactions_with_mock(self):
        mock_df = pd.DataFrame(
            {"Сумма операции": [-1000], "Дата операции": ["2024-01-01"], "Категория": ["Test"], "Описание": ["Test"]}
        )
        with patch("src.views.load_data", return_value=mock_df):
            result = get_top_transactions()
            assert len(result) > 0


class TestGetCurrencyRates:

    @patch("src.views.requests.request")
    @patch("src.views.os.getenv")
    def test_get_currency_rates_success(self, mock_getenv, mock_request):
        mock_getenv.return_value = "test_api_key"
        mock_response = Mock()
        mock_response.text = '{"result": 75.5}'
        mock_request.return_value = mock_response

        result = get_currency_rates()
        assert len(result) == 2
        assert result[0]["currency"] == "USD"
        assert result[1]["currency"] == "EUR"

    @patch("src.views.requests.request")
    def test_get_currency_rates_exception(self, mock_request):
        mock_request.side_effect = Exception("API error")
        result = get_currency_rates()
        assert result == []


class TestGetStockPrices:

    @patch("src.views.requests.get")
    @patch("src.views.os.getenv")
    def test_get_stock_prices_success(self, mock_getenv, mock_get):
        mock_getenv.return_value = "test_api_key"
        mock_response = Mock()
        mock_response.json.return_value = {"data": [{"close": 150.0}]}
        mock_get.return_value = mock_response

        result = get_stock_prices()
        assert len(result) == 5
        assert result[0]["stock"] == "AAPL"
        assert result[0]["price"] == 150.0

    @patch("src.views.requests.get")
    def test_get_stock_prices_exception(self, mock_get):
        mock_get.side_effect = Exception("API error")
        result = get_stock_prices()
        assert result == []


class TestIntegration:

    def test_full_flow_structure(self, sample_transactions):
        with patch("src.views.load_data", return_value=sample_transactions):
            card_data = get_card_data()
            top_transactions = get_top_transactions()

            assert isinstance(card_data, list)
            assert isinstance(top_transactions, list)
            assert len(card_data) > 0
            assert len(top_transactions) > 0


class TestEdgeCases:

    def test_get_card_data_empty_mock(self):
        mock_df = pd.DataFrame()
        with patch("src.views.load_data", return_value=mock_df):
            result = get_card_data()
            assert isinstance(result, list)

    def test_get_top_transactions_empty_mock(self):
        mock_df = pd.DataFrame()
        with patch("src.views.load_data", return_value=mock_df):
            result = get_top_transactions()
            assert isinstance(result, list)
