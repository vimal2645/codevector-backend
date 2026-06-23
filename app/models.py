from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from datetime import datetime
from app.database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, index=True, nullable=False)
    price = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # THE MAGIC TRICK: This index is what makes looking through 200,000 items instantly fast.
    # It pre-sorts items by category, and then by newest first.
    __table_args__ = (
        Index('idx_product_pagination', 'category', 'created_at', 'id'),
    )