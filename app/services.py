
import json
from decimal import Decimal
from typing import Any

from mysql.connector import Error

from app.database import get_db_connection

# Convert database rows into API-friendly dictionaries
def normalize_product(product: Any) -> dict[str, Any] | None:

    if product is None:
        return None

    specifications = product.get("specifications")

    if isinstance(specifications, str):
        specifications = json.loads(specifications)

    product["specifications"] = specifications or {}

    product["price"] = Decimal(str(product["price"]))

    return product

# GET: Retrieve all products
def get_all_products():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM products ORDER BY id"

        cursor.execute(query)

        products = cursor.fetchall()

        return [
            normalize_product(product)
            for product in products
        ]

    finally:
        cursor.close()
        connection.close()

# GET: Retrieve a product by ID
def get_product_by_id(product_id: int):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM products
            WHERE id = %s
        """

        cursor.execute(query, (product_id,))

        product = cursor.fetchone()

        if product:
            return normalize_product(product)

        return None

    finally:
        cursor.close()
        connection.close()

# GET: Retrieve products by company
def get_products_by_company(company_name: str):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM products
            WHERE LOWER(company) = LOWER(%s)
            ORDER BY id
        """

        cursor.execute(query, (company_name,))

        products = cursor.fetchall()

        return [
            normalize_product(product)
            for product in products
        ]

    finally:
        cursor.close()
        connection.close()

# GET: Retrieve products above a minimum price
def get_products_by_price(min_price: Decimal):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM products
            WHERE price >= %s
            ORDER BY price
        """

        cursor.execute(query, (min_price,))

        products = cursor.fetchall()

        return [
            normalize_product(product)
            for product in products
        ]

    finally:
        cursor.close()
        connection.close()

# GET: Retrieve products below a maximum price
def get_products_below_price(max_price: Decimal):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM products
            WHERE price < %s
            ORDER BY price
        """

        cursor.execute(query, (max_price,))

        products = cursor.fetchall()

        return [
            normalize_product(product)
            for product in products
        ]

    finally:
        cursor.close()
        connection.close()

# GET: Search products by name
def search_products_by_name(name: str):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM products
            WHERE name LIKE %s
            ORDER BY id
        """

        search_term = f"%{name}%"

        cursor.execute(query, (search_term,))

        products = cursor.fetchall()

        return [
            normalize_product(product)
            for product in products
        ]

    finally:
        cursor.close()
        connection.close()

# POST: Create a new product
def create_product(product_data: dict[str, Any]):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            INSERT INTO products
            (
                name,
                company,
                category,
                price,
                currency,
                description,
                specifications
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            product_data["name"],
            product_data["company"],
            product_data["category"],
            product_data["price"],
            product_data["currency"],
            product_data.get("description"),
            json.dumps(product_data.get("specifications", {}))
        )

        cursor.execute(query, values)

        product_id = cursor.lastrowid

        connection.commit()

        cursor.execute(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )

        product = cursor.fetchone()

        return normalize_product(product)

    except Error:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

# PUT: Replace all editable product fields
def replace_product(product_id: int, product_data: dict[str, Any]):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            UPDATE products
            SET
                name = %s,
                company = %s,
                category = %s,
                price = %s,
                currency = %s,
                description = %s,
                specifications = %s
            WHERE id = %s
        """

        values = (
            product_data["name"],
            product_data["company"],
            product_data["category"],
            product_data["price"],
            product_data["currency"],
            product_data.get("description"),
            json.dumps(product_data.get("specifications", {})),
            product_id
        )

        cursor.execute(query, values)

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT * FROM products WHERE id = %s",
                (product_id,)
            )

            if not cursor.fetchone():
                return None

        connection.commit()

        cursor.execute(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )

        return normalize_product(cursor.fetchone())

    except Error:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

# PATCH: Update only the supplied fields
def update_product(product_id: int, product_data: dict[str, Any]):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        if not product_data:
            cursor.execute(
                "SELECT * FROM products WHERE id = %s",
                (product_id,)
            )

            return normalize_product(cursor.fetchone())

        allowed_fields = {
            "name",
            "company",
            "category",
            "price",
            "currency",
            "description",
            "specifications"
        }

        for field in ("name", "company", "category", "price", "currency", "specifications"):
            if field in product_data and product_data[field] is None:
                raise ValueError(f"{field} cannot be null")

        if "specifications" in product_data:
            product_data["specifications"] = json.dumps(
                product_data["specifications"]
            )

        fields = [
            field for field in product_data
            if field in allowed_fields
        ]

        set_clause = ", ".join(
            f"{field} = %s" for field in fields
        )

        values = [
            product_data[field]
            for field in fields
        ]

        query = f"""
            UPDATE products
            SET {set_clause}
            WHERE id = %s
        """

        values.append(product_id)

        cursor.execute(query, tuple(values))

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT * FROM products WHERE id = %s",
                (product_id,)
            )

            product = cursor.fetchone()

            if not product:
                return None

        connection.commit()

        cursor.execute(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )

        return normalize_product(cursor.fetchone())

    except (Error, ValueError):
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

# DELETE: Delete a product
def delete_product(product_id: int):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM products
            WHERE id = %s
        """

        cursor.execute(query, (product_id,))

        deleted = cursor.rowcount > 0

        connection.commit()

        return deleted

    except Error:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

