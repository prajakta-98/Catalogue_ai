import os
import json

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_ollama import ChatOllama

from app.tools import (
    get_all_products as api_get_all_products,
    get_product_by_id as api_get_product_by_id,
    get_products_by_company as api_get_products_by_company,
    get_products_below_price as api_get_products_below_price,
    get_products_by_minimum_price as api_get_products_by_minimum_price,
    search_products_by_name as api_search_products_by_name
)

# Load environment variables
load_dotenv()

MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2")

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)


# ------------------------------------------------
# STEP 1: Initialize Ollama LLM
# ------------------------------------------------

llm = ChatOllama(
    model=MODEL_NAME,
    base_url=OLLAMA_BASE_URL,
    temperature=0
)

# ------------------------------------------------
# STEP 2: Define LangChain Tools
# ------------------------------------------------

@tool
def get_all_products() -> str:
    """
    Retrieve all products available in the inventory database.
    Use this when the user asks to see all available products.
    """

    products = api_get_all_products()
    return json.dumps(products, ensure_ascii=False, default=str)


@tool
def get_product_by_id(product_id: int) -> str:
    """
    Retrieve a specific product using its unique product ID.
    """

    product = api_get_product_by_id(product_id)
    return json.dumps(product, ensure_ascii=False, default=str)


@tool
def get_products_by_company(company_name: str) -> str:
    """
    Retrieve products belonging to a particular company.
    Example: Lenovo, Apple, Samsung.
    """

    products = api_get_products_by_company(company_name)
    return json.dumps(products, ensure_ascii=False, default=str)


@tool
def get_products_by_minimum_price(min_price: float) -> str:
    """
    Retrieve products whose price is greater than
    or equal to the specified minimum price.
    """

    products = api_get_products_by_minimum_price(min_price)
    return json.dumps(products, ensure_ascii=False, default=str)


@tool
def get_products_below_price(max_price: float) -> str:
    """
    Retrieve products priced strictly less than the specified amount.
    Use for requests such as "under", "below", or "less than" a price.
    """

    products = api_get_products_below_price(max_price)
    return json.dumps(products, ensure_ascii=False, default=str)


@tool
def search_products_by_name(name: str) -> str:
    """
    Search products using their names.
    Supports partial product-name matching.
    Example: Samsung, iPhone, IdeaPad.
    """

    products = api_search_products_by_name(name)
    return json.dumps(products, ensure_ascii=False, default=str)


# ------------------------------------------------
# STEP 3: Register Available Tools
# ------------------------------------------------

product_tools = [
    get_all_products,
    get_product_by_id,
    get_products_by_company,
    get_products_by_minimum_price,
    get_products_below_price,
    search_products_by_name
]


# ------------------------------------------------
# STEP 4: Create the AI Agent
# ------------------------------------------------

SYSTEM_PROMPT = """
You are an AI Product Catalogue Assistant.

Your responsibility is to help users retrieve and understand
product information from the inventory database.

Rules:

1. Use the available tools to retrieve actual product information.
2. Never invent product names, prices, specifications or availability.
3. Do not assume information that is not present in the database.
4. If the user asks about a particular company, use the company tool.
5. If the user asks for products below or less than a price, use
   get_products_below_price and include only its results.
6. If the user asks about a minimum price, use the minimum-price tool.
7. If the user searches for a product name, use the search tool.
8. If no matching products are found, clearly inform the user.
9. Present product information in a clear and readable format.
10. Product prices are in the currency returned by the backend.
11. Copy product names, prices, and specifications exactly from tool results.
    Never round, recalculate, or replace returned values.
12. Do not claim that a database operation succeeded unless
    the backend confirms it.
"""


agent = create_agent(
    model=llm,
    tools=product_tools,
    system_prompt=SYSTEM_PROMPT
)


# ------------------------------------------------
# STEP 5: Function to Process User Questions
# ------------------------------------------------

def ask_assistant(question: str) -> str:

    if not question or not question.strip():
        raise ValueError("Please enter a valid question.")

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        }
    )

    # Extract the final AI response
    final_message = result["messages"][-1]

    return final_message.content