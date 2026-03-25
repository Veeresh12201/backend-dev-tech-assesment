import json
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@app.route('/api/customers', methods=['GET'])
def get_customers():
    # Pagination via query params
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    
    customers = load_data()
    
    # Calculate offset and slice the list
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_data = customers[start_idx:end_idx]
    
    return jsonify({
        "page": page,
        "limit": limit,
        "total": len(customers),
        "data": paginated_data
    })

@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    customers = load_data()
    for customer in customers:
        if customer['customer_id'] == customer_id:
            return jsonify(customer)
    
    return jsonify({"error": "Customer not found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
