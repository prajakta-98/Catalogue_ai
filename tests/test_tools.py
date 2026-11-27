import json
import unittest
from decimal import Decimal
from unittest.mock import patch

from app.tools import (
    get_products_below_price,
    get_products_by_company,
    get_products_by_minimum_price
)
from app.llm import (
    get_products_below_price as below_price_agent_tool,
    get_products_by_company as company_agent_tool
)


class ProductToolTests(unittest.TestCase):
    @patch(
        "app.tools.services.get_products_by_company",
        return_value=[{"id": 1, "company": "Lenovo"}]
    )
    def test_company_tool_queries_database_service(self, get_products):
        products = get_products_by_company("Lenovo")

        self.assertEqual(products, [{"id": 1, "company": "Lenovo"}])
        get_products.assert_called_once_with("Lenovo")

    @patch("app.tools.services.get_products_by_price", return_value=[])
    def test_minimum_price_tool_converts_to_decimal(self, get_products):
        get_products_by_minimum_price(100.5)

        get_products.assert_called_once_with(Decimal("100.5"))

    @patch("app.tools.services.get_products_below_price", return_value=[])
    def test_below_price_tool_converts_to_decimal(self, get_products):
        get_products_below_price(50000)

        get_products.assert_called_once_with(Decimal("50000"))

    @patch(
        "app.llm.api_get_products_by_company",
        return_value=[{"id": 1, "company": "Lenovo", "price": Decimal("99.50")}]
    )
    def test_agent_tool_returns_database_results_as_json(self, get_products):
        result = company_agent_tool.invoke({"company_name": "Lenovo"})

        self.assertEqual(
            json.loads(result),
            [{"id": 1, "company": "Lenovo", "price": "99.50"}]
        )
        get_products.assert_called_once_with("Lenovo")

    @patch(
        "app.llm.api_get_products_below_price",
        return_value=[{"id": 1, "price": Decimal("49999.99")}]
    )
    def test_below_price_agent_tool_serializes_database_results(self, get_products):
        result = below_price_agent_tool.invoke({"max_price": 50000})

        self.assertEqual(
            json.loads(result),
            [{"id": 1, "price": "49999.99"}]
        )
        get_products.assert_called_once_with(50000)


if __name__ == "__main__":
    unittest.main()
