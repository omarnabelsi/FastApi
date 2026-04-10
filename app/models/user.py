from sqlalchemy import Column, Integer, String

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=False)
    city = Column(String, nullable=True)
    age = Column(Integer, nullable=False)
    type = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
