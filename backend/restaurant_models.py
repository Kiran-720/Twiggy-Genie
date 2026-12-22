from sqlalchemy import Column, String, Float, Boolean, Text, Integer
from sqlalchemy import Column, String, Float, Boolean, Text
from backend.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=False, index=True)
    cuisine = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)

    rating = Column(Float, default=0)
    open_hours = Column(String, nullable=True)
    is_open = Column(Boolean, default=True)
    price_band = Column(Integer, default=1)
