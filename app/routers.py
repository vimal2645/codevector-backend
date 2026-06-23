from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
import base64
from datetime import datetime

from app.database import get_db
from app.models import Product
from app.schemas import PaginatedProducts

router = APIRouter()

# Helper function to create the encoded cursor string
def encode_cursor(dt: datetime, product_id: int) -> str:
    cursor_str = f"{dt.timestamp()}_{product_id}"
    return base64.urlsafe_b64encode(cursor_str.encode()).decode()

# Helper function to decode the cursor back into a time and ID
def decode_cursor(cursor: str):
    try:
        decoded = base64.urlsafe_b64decode(cursor).decode()
        timestamp_str, product_id_str = decoded.split('_')
        return datetime.fromtimestamp(float(timestamp_str)), int(product_id_str)
    except Exception:
        return None, None

@router.get("/api/products", response_model=PaginatedProducts)
def get_products(
    category: str = Query(None, description="Filter by category"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    cursor: str = Query(None, description="Bookmark for the next page")
):
    db: Session = next(get_db())
    
    # 1. Start building the query (sort newest first)
    query = db.query(Product)
    
    if category:
        query = query.filter(Product.category == category)

    # 2. THE CURSOR LOGIC (This is what the founders are looking for!)
    if cursor:
        cursor_time, cursor_id = decode_cursor(cursor)
        if cursor_time and cursor_id:
            # "Show me items older than the cursor, or if same time, lower ID"
            query = query.filter(
                or_(
                    Product.created_at < cursor_time,
                    and_(Product.created_at == cursor_time, Product.id < cursor_id)
                )
            )
            
    # Always sort by newest first
    query = query.order_by(Product.created_at.desc(), Product.id.desc())
    
    # 3. Fetch one extra item to see if there is a "Next Page"
    items = query.limit(limit + 1).all()
    
    next_cursor = None
    if len(items) > limit:
        # We have more items! Grab the cursor of the last item on THIS page
        last_item = items[limit - 1]
        next_cursor = encode_cursor(last_item.created_at, last_item.id)
        items = items[:limit] # Remove the extra item before sending to user

    return {"items": items, "next_cursor": next_cursor}