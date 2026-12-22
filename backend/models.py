
from sqlalchemy import Column, Integer, String, Float, JSON
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    token = Column(String, unique=True, index=True, nullable=False)

    diet = Column(String, nullable=False)

    allergens = Column(JSON, default=list)

    city = Column(String, nullable=False)

    budget = Column(Float, nullable=False)
