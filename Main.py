import os
from datetime import datetime

from flask import Flask, request, jsonify, render_template
from email_validator import validate_email, EmailNotValidError

from database import db, init_db
from Models import WarrantyRegistration

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET") or "a secret key"

init_db(app)

with app.app_context():
    db.create_all()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api')
def api_info():
    return jsonify({
        'name': 'Warranty Register API',
        'version': '1.0.0',
        'endpoints': {
            'POST /api/warranty/register': 'Register a device for warranty',
            'GET /api/warranty/<serial_number>': 'Get warranty registration by serial number'
        }
    })


@app.route('/api/warranty/register', methods=['POST'])
def register_warranty():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    required_fields = ['device_name', 'serial_number', 'purchase_date', 'customer_name', 'customer_email']
    missing_fields = [field for field in required_fields if field not in data or not data[field]]
    
    if missing_fields:
        return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
    
    try:
        valid_email = validate_email(data['customer_email'], check_deliverability=False)
        email = valid_email.normalized
    except EmailNotValidError as e:
        return jsonify({'error': f'Invalid email address: {str(e)}'}), 400
    
    try:
        purchase_date = datetime.strptime(data['purchase_date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid purchase_date format. Use YYYY-MM-DD'}), 400
    
    existing = WarrantyRegistration.query.filter_by(serial_number=data['serial_number']).first()
    if existing:
        return jsonify({'error': 'Device with this serial number is already registered'}), 409
    
    warranty_period = data.get('warranty_period_months', 12)
    if not isinstance(warranty_period, int) or warranty_period < 1:
        return jsonify({'error': 'warranty_period_months must be a positive integer'}), 400
    
    registration = WarrantyRegistration(
        device_name=data['device_name'],
        serial_number=data['serial_number'],
        purchase_date=purchase_date,
        warranty_period_months=warranty_period,
        customer_name=data['customer_name'],
        customer_email=email,
        customer_phone=data.get('customer_phone')
    )
    
    try:
        db.session.add(registration)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Failed to save registration. Please try again.'}), 500
    
    return jsonify({
        'message': 'Warranty registered successfully',
        'registration': registration.to_dict()
    }), 201


@app.route('/api/warranty/<serial_number>', methods=['GET'])
def get_warranty(serial_number):
    registration = WarrantyRegistration.query.filter_by(serial_number=serial_number).first()
    
    if not registration:
        return jsonify({'error': 'No warranty registration found for this serial number'}), 404
    
    return jsonify({'registration': registration.to_dict()})


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)