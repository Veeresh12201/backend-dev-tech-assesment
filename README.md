# Data Pipeline Project

This project implements a complete data pipeline consisting of a `mock-server` (Flask) that serves paginated customer data, a `postgres` database, and a `pipeline-service` (FastAPI) that ingests the data from the mock server and stores it in the database.

## Project Structure
- `mock-server/`: Flask application that serves 20 mock customers from a JSON file.
- `pipeline-service/`: FastAPI application that fetches data from the mock server, upserts into Postgres, and serves it via an API.
- `docker-compose.yml`: Orchestrates the `mock-server`, `postgres`, and `pipeline-service`.

## Prerequisites
- Docker and Docker Compose installed.

## How to Run

Start all services in detached mode with build:
```bash
docker-compose up -d --build
```

Wait ~10 seconds for the database and services to fully initialize.

## Testing Endpoints

### 1. Mock Server Health
Verify the mock server is running:
```bash
curl http://localhost:5000/api/health
```

### 2. Mock Server Data
Fetch paginated customers from the mock server:
```bash
curl "http://localhost:5000/api/customers?page=1&limit=5"
```

### 3. Ingest Data
Trigger the pipeline service to ingest data from the mock server into Postgres:
```bash
curl -X POST http://localhost:8000/api/ingest
```

### 4. Fetch Ingested Data
Fetch the ingested customers from the FastAPI service (powered by PostgreSQL):
```bash
curl "http://localhost:8000/api/customers?page=1&limit=5"
```

### 5. Fetch Single Data
Fetch a specific customer by ID:
```bash
curl http://localhost:8000/api/customers/CUST001
```

## Running Unit Tests
Both services have `pytest` unit tests configured. To run them locally (requires `uv` and python dependencies installed):

**Mock Server:**
```bash
cd mock-server
uv pip install -r requirements.txt
pytest
```

**Pipeline Service:**
```bash
cd pipeline-service
uv pip install -r requirements.txt
pytest
```
