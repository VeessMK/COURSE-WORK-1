from unittest.mock import patch

import pandas as pd
import pytest

from src.views import load_data


@pytest.fixture
def sample_excel_data():
    return pd.DataFrame(
        {
            "Дата операции": ["01.01.2024 12:00:00", "15.01.2024 14:30:00"],
            "Категория": ["Супермаркеты", "Рестораны"],
            "Сумма операции": [-1500, -2500],
            "Описание": ["Покупка в Ленте", "Ужин в ресторане"],
        }
    )


class TestLoadData:

    @patch("pandas.read_excel")
    def test_load_data_success(self, mock_read_excel, sample_excel_data):
        mock_read_excel.return_value = sample_excel_data
        result = load_data()
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
        mock_read_excel.assert_called_once()

    @patch("pandas.read_excel")
    def test_load_data_empty_file(self, mock_read_excel):
        mock_read_excel.return_value = pd.DataFrame()
        result = load_data()
        assert result.empty

    @patch("pandas.read_excel")
    def test_load_data_file_not_found(self, mock_read_excel):
        mock_read_excel.side_effect = FileNotFoundError()
        result = load_data()
        assert result.empty

    @patch("pandas.read_excel")
    def test_load_data_with_custom_path(self, mock_read_excel, sample_excel_data):
        mock_read_excel.return_value = sample_excel_data
        custom_path = "custom/path/operations.xlsx"
        result = load_data(custom_path)
        mock_read_excel.assert_called_with(custom_path)

    @patch("pandas.read_excel")
    def test_load_data_exception_handling(self, mock_read_excel):
        mock_read_excel.side_effect = Exception("Test error")
        result = load_data()
        assert result.empty

    @patch("pandas.read_excel")
    def test_load_data_columns_preserved(self, mock_read_excel, sample_excel_data):
        mock_read_excel.return_value = sample_excel_data
        result = load_data()
        expected_columns = ["Дата операции", "Категория", "Сумма операции", "Описание"]
        assert all(col in result.columns for col in expected_columns)

    @patch("pandas.read_excel")
    def test_load_data_default_path(self, mock_read_excel, sample_excel_data):
        mock_read_excel.return_value = sample_excel_data
        load_data()
        mock_read_excel.assert_called_once()

    @pytest.mark.parametrize("row_count", [0, 1, 5, 10])
    @patch("pandas.read_excel")
    def test_load_data_different_sizes(self, mock_read_excel, row_count):
        test_data = pd.DataFrame({"col": range(row_count)})
        mock_read_excel.return_value = test_data
        result = load_data()
        assert len(result) == row_count


class TestLoadDataEdgeCases:

    @patch("pandas.read_excel")
    def test_load_data_none_values(self, mock_read_excel):
        test_data = pd.DataFrame(
            {
                "Дата операции": [None, "01.01.2024 12:00:00"],
                "Категория": [None, "Супермаркеты"],
                "Сумма операции": [None, -1500],
            }
        )
        mock_read_excel.return_value = test_data
        result = load_data()
        assert len(result) == 2

    @patch("pandas.read_excel")
    def test_load_data_mixed_types(self, mock_read_excel):
        test_data = pd.DataFrame(
            {
                "Дата операции": ["01.01.2024", 12345],
                "Категория": ["Супермаркеты", 123],
                "Сумма операции": [-1500, "invalid"],
            }
        )
        mock_read_excel.return_value = test_data
        result = load_data()
        assert len(result) == 2
