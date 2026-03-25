from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from models.customer import Customer
from services.ingestion import fetch_and_store_customers
from typing import List
from pydantic import BaseModel, ConfigDict
from datetime import date, datetime

Base.metadata.create_all(bind=engine)

app = FastAPI()

class CustomerResponse(BaseModel):
    customer_id: str
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    address: str | None = None
    date_of_birth: date
    account_balance: float
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/ingest")
def trigger_ingestion(db: Session = Depends(get_db)):
    try:
        count = fetch_and_store_customers(db)
        return {"status": "success", "records_processed": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customers", response_model=List[CustomerResponse])
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    skip = (page - 1) * limit
    customers = db.query(Customer).offset(skip).limit(limit).all()
    return customers

@app.get("/api/customers/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer
