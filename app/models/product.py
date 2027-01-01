
from sqlalchemy import Column, Integer, String, Float
from app.database.connection import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), unique=True, nullable=False, index=True)

    aliases = Column(String, nullable=True)

    unit = Column(String(50), nullable=False)

    stock_qty = Column(Float, default=0, nullable=False)

    unit_price = Column(Float, nullable=False)

    stock_price = Column(Float, nullable=True)

    low_stock_threshold = Column(Float, default=5, nullable=False)
