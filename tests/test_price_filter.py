import unittest
from decimal import Decimal
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.services import get_products_below_price


class BelowPriceFilterTests(unittest.TestCase):
    def test_database_query_uses_strict_less_than(self):
        connection = Mock()
        cursor = connection.cursor.return_value
        cursor.fetchall.return_value = [
            {
                "id": 1,
                "name": "Budget Tablet",
                "company": "Example",
                "category": "Tablet",
                "price": Decimal("49999.99"),
                "currency": "INR",
                "description": None,
                "specifications": {}
            }
        ]

        with patch("app.services.get_db_connection", return_value=connection):
            products = get_products_below_price(Decimal("50000"))

        query, parameters = cursor.execute.call_args[0]
        self.assertRegex(query, r"WHERE\s+price\s+<\s+%s")
        self.assertEqual(parameters, (Decimal("50000"),))
        self.assertEqual(products[0]["price"], Decimal("49999.99"))

    @patch(
        "app.routes.services.get_products_below_price",
        return_value=[
            {
                "id": 1,
                "name": "Budget Tablet",
                "company": "Example",
                "category": "Tablet",
                "price": Decimal("49999.99"),
                "currency": "INR",
                "description": None,
                "specifications": {}
            }
        ]
    )
    def test_api_exposes_below_price_filter(self, get_products):
        response = TestClient(app).get(
            "/products/price/below",
            params={"max_price": "50000"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["id"], 1)
        get_products.assert_called_once_with(Decimal("50000"))


if __name__ == "__main__":
    unittest.main()
