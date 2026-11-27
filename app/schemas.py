#write a code for FastAPI schema using Pydantic 
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any
from decimal import Decimal

#schema for creating a product

class ProductCreate(BaseModel):
    name: str = Field(
        ..., 
        title="Product Name",
        max_length=100
        )
    company: str = Field(
        ...,
        title="Product Company",
        min_length=2,
        max_length=100
    )
    category: str = Field(
        ..., 
        title="Product Category",
        max_length=50
        )
    price: Decimal = Field(
        ..., 
        title="Product Price",
        ge=0
        )
    currency: str = "INR"
    description: Optional[str] = None
    specifications: dict[str, Any] = Field(
        default_factory=dict
    )
    
 #schema for updating a product
class ProductUpdate(BaseModel):

    name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=150
    )

    company: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100
    )

    category: Optional[str] = Field(
        None,
        min_length=2,
        max_length=50
    )

    price: Optional[Decimal] = Field(
        None,
        ge=0
    )

    currency: Optional[str] = None

    description: Optional[str] = None

    specifications: Optional[dict[str, Any]] = None
    
# Schema for returning product information
class ProductResponse(BaseModel):

    id: int

    name: str

    company: str

    category: str

    price: Decimal

    currency: str

    description: Optional[str] = None

    specifications: dict[str, Any] = Field(
        default_factory=dict
    )

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        question = value.strip()
        if not question:
            raise ValueError("Question must not be blank")
        return question


class ChatResponse(BaseModel):
    answer: str
    