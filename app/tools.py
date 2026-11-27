
from decimal import Decimal

from app import services

def get_all_products():
    return services.get_all_products()

def get_product_by_id(product_id: int):
    return services.get_product_by_id(product_id)

def get_products_by_company(company_name: str):
    return services.get_products_by_company(company_name)

def get_products_by_minimum_price(min_price: float):
    return services.get_products_by_price(Decimal(str(min_price)))

def get_products_below_price(max_price: float):
    return services.get_products_below_price(Decimal(str(max_price)))

def search_products_by_name(name: str):
    return services.search_products_by_name(name)