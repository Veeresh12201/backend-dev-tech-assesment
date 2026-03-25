from sqlalchemy import Column, String, Numeric, DateTime, Date
from database import Base

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(String(50), primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    address = Column(String, nullable=True)
    date_of_birth = Column(Date, nullable=False)
    account_balance = Column(Numeric(15, 2), default=0.0)
    created_at = Column(DateTime, nullable=False)
