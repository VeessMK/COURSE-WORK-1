from unittest.mock import patch

import pandas as pd
import pytest

from src.services import simple_search


@pytest.fixture
def sample_transactions():
    return pd.DataFrame(
        {
            "Категория": ["Супермаркеты", "Рестораны", "Транспорт", "Супермаркеты"],
            "Описание": ["Покупка в Ленте", "Ужин в ресторане", "Такси до работы", "Магнит продукты"],
            "Сумма операции": [-1500, -2500, -500, -1800],
        }
    )


class TestSimpleSearch:

    @pytest.mark.parametrize(
        "search_query,expected_count", [("супермаркеты", 2), ("ресторан", 1), ("такси", 1), ("несуществующий", 0)]
    )
    def test_simple_search_count(self, search_query, expected_count, sample_transactions):
        with patch("src.services.df", sample_transactions):
            result = simple_search(search_query)
            assert len(result) == expected_count

    def test_simple_search_case_insensitive(self, sample_transactions):
        with patch("src.services.df", sample_transactions):
            result_upper = simple_search("СУПЕРМАРКЕТЫ")
            result_lower = simple_search("супермаркеты")
            assert len(result_upper) == len(result_lower) == 2

    def test_simple_search_empty_result(self, sample_transactions):
        with patch("src.services.df", sample_transactions):
            result = simple_search("несуществующийзапрос")
            assert len(result) == 0

    def test_simple_search_partial_match(self, sample_transactions):
        with patch("src.services.df", sample_transactions):
            result = simple_search("рест")
            assert len(result) == 1

    @pytest.mark.parametrize(
        "search_query,expected_descriptions", [("магнит", ["Магнит продукты"]), ("ужин", ["Ужин в ресторане"])]
    )
    def test_simple_search_description_match(self, search_query, expected_descriptions, sample_transactions):
        with patch("src.services.df", sample_transactions):
            result = simple_search(search_query)
            descriptions = [item["Описание"] for item in result]
            assert descriptions == expected_descriptions

    def test_simple_search_exception(self):
        broken_df = pd.DataFrame({"Категория": ["test"], "Описание": ["test"]})
        with patch("src.services.df", broken_df):
            result = simple_search("test")
            assert len(result) == 1


@pytest.fixture
def complex_transactions():
    return pd.DataFrame(
        {
            "Категория": ["Супермаркеты", "Рестораны", "Транспорт", "Супермаркеты", "Рестораны", "Развлечения"],
            "Описание": [
                "Лента супермаркет",
                "Ресторан Париж",
                "Такси Яндекс",
                "Магнит супермаркет",
                "Кафе Москва",
                "Кинотеатр",
            ],
            "Сумма операции": [-1500, -2500, -500, -1800, -1200, -800],
        }
    )


class TestSimpleSearchIntegration:

    @pytest.mark.parametrize(
        "search_query,expected_categories",
        [("супермаркет", ["Супермаркеты", "Супермаркеты"]), ("такси", ["Транспорт"])],
    )
    def test_simple_search_categories(self, search_query, expected_categories, complex_transactions):
        with patch("src.services.df", complex_transactions):
            result = simple_search(search_query)
            categories = [item["Категория"] for item in result]
            assert categories == expected_categories

    def test_simple_search_multiple_matches(self, complex_transactions):
        with patch("src.services.df", complex_transactions):
            result = simple_search("рест")
            assert len(result) == 2


class TestSimpleSearchEdgeCases:

    def test_simple_search_empty_string(self, sample_transactions):
        with patch("src.services.df", sample_transactions):
            result = simple_search("")
            assert len(result) == 4

    def test_simple_search_special_characters(self, sample_transactions):
        with patch("src.services.df", sample_transactions):
            result = simple_search("@#$%")
            assert len(result) == 0
