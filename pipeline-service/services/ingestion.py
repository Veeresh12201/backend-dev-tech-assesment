import os
import httpx
import dlt
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from datetime import datetime
from models.customer import Customer
import logging

MOCK_SERVER_URL = os.environ.get("MOCK_SERVER_URL", "http://localhost:5000")
logger = logging.getLogger(__name__)


@dlt.resource(name="customers")
def mock_customers_resource():
    """dlt resource that extracts all paginated customer data from the mock server."""
    page = 1
    limit = 10
    with httpx.Client() as client:
        while True:
            response = client.get(f"{MOCK_SERVER_URL}/api/customers?page={page}&limit={limit}")
            response.raise_for_status()
            data = response.json()

            customers = data.get("data", [])
            if not customers:
                break

            yield customers

            if len(customers) < limit:
                break
            page += 1


def fetch_and_store_customers(db: Session):
    """Use dlt resource for extraction, SQLAlchemy for upsert loading."""
    total_upserted = 0

    for cust_data in mock_customers_resource():
        dob = datetime.strptime(cust_data["date_of_birth"], "%Y-%m-%d").date()
        created_at = datetime.fromisoformat(
            cust_data["created_at"].replace("Z", "+00:00")
        ).replace(tzinfo=None)

        stmt = insert(Customer).values(
            customer_id=cust_data["customer_id"],
            first_name=cust_data["first_name"],
            last_name=cust_data["last_name"],
            email=cust_data["email"],
            phone=cust_data["phone"],
            address=cust_data["address"],
            date_of_birth=dob,
            account_balance=float(cust_data["account_balance"]),
            created_at=created_at,
        )

        do_update_stmt = stmt.on_conflict_do_update(
            index_elements=["customer_id"],
            set_=dict(
                first_name=stmt.excluded.first_name,
                last_name=stmt.excluded.last_name,
                email=stmt.excluded.email,
                phone=stmt.excluded.phone,
                address=stmt.excluded.address,
                date_of_birth=stmt.excluded.date_of_birth,
                account_balance=stmt.excluded.account_balance,
                created_at=stmt.excluded.created_at,
            ),
        )
        db.execute(do_update_stmt)
        total_upserted += 1

    db.commit()
    return total_upserted
