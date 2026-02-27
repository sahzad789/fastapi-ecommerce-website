from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str


class ProductCreate(BaseModel):
    name: str
    description: str
    price: float


class CartCreate(BaseModel):
    product_id: int
    quantity: int