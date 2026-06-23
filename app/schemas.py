from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

# How a single product looks
class ProductOut(BaseModel):
    id: int
    name: str
    category: str
    price: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# How the whole response looks (List of products + the bookmark/cursor for the next page)
class PaginatedProducts(BaseModel):
    items: List[ProductOut]
    next_cursor: Optional[str] = None