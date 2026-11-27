
from decimal import Decimal

from fastapi import APIRouter, HTTPException, Query, Response, status

from app import services

from app.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

# GET: Retrieve all products
@router.get("/", response_model=list[ProductResponse])
def get_all_products():

    return services.get_all_products()

# GET: Retrieve products by company
@router.get("/company/{company_name}", response_model=list[ProductResponse])
def get_products_by_company(company_name: str):

    return services.get_products_by_company(company_name)

# GET: Retrieve products by minimum price
@router.get("/price", response_model=list[ProductResponse])
def get_products_by_price(
    min_price: Decimal = Query(..., ge=0)
):

    return services.get_products_by_price(min_price)

# GET: Retrieve products below a maximum price
@router.get("/price/below", response_model=list[ProductResponse])
def get_products_below_price(
    max_price: Decimal = Query(..., ge=0)
):

    return services.get_products_below_price(max_price)

# GET: Search products by name
@router.get("/search", response_model=list[ProductResponse])
def search_products(
    name: str = Query(..., min_length=1)
):

    return services.search_products_by_name(name)

# GET: Retrieve product by ID
@router.get("/{product_id}", response_model=ProductResponse)
def get_product_by_id(product_id: int):

    product = services.get_product_by_id(product_id)

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return product

# POST: Create a product
@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(product: ProductCreate):

    return services.create_product(
        product.model_dump()
    )

# PUT: Replace a product
@router.put("/{product_id}", response_model=ProductResponse)
def replace_product(
    product_id: int,
    product: ProductCreate
):

    updated_product = services.replace_product(
        product_id,
        product.model_dump()
    )

    if not updated_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return updated_product

# PATCH: Partially update a product
@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product: ProductUpdate
):

    try:
        updated_product = services.update_product(
            product_id,
            product.model_dump(exclude_unset=True)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error)
        )

    if not updated_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return updated_product

# DELETE: Delete a product
@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int):

    deleted = services.delete_product(product_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)