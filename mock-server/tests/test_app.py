import pytest
from app import app, load_data

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health(client):
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json == {"status": "ok"}

def test_get_customers_pagination(client):
    response = client.get('/api/customers?page=1&limit=5')
    assert response.status_code == 200
    assert response.json['page'] == 1
    assert response.json['limit'] == 5
    assert len(response.json['data']) <= 5
    assert 'total' in response.json

def test_get_customers_empty_page(client):
    response = client.get('/api/customers?page=100&limit=5')
    assert response.status_code == 200
    assert len(response.json['data']) == 0

def test_get_customer_success(client):
    customers = load_data()
    if not customers:
        pytest.skip("No mock data available for test")
    
    first_customer_id = customers[0]['customer_id']
    response = client.get(f'/api/customers/{first_customer_id}')
    assert response.status_code == 200
    assert response.json['customer_id'] == first_customer_id

def test_get_customer_not_found(client):
    response = client.get('/api/customers/NON_EXISTENT')
    assert response.status_code == 404
    assert response.json['error'] == "Customer not found"
