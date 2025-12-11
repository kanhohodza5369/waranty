from datetime import datetime
from database import db


class WarrantyRegistration(db.Model):
    __tablename__ = 'warranty_registrations'
    
    id = db.Column(db.Integer, primary_key=True)
    device_name = db.Column(db.String(200), nullable=False)
    serial_number = db.Column(db.String(100), unique=True, nullable=False)
    purchase_date = db.Column(db.Date, nullable=False)
    warranty_period_months = db.Column(db.Integer, nullable=False, default=12)
    customer_name = db.Column(db.String(200), nullable=False)
    customer_email = db.Column(db.String(254), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=True)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'device_name': self.device_name,
            'serial_number': self.serial_number,
            'purchase_date': self.purchase_date.isoformat(),
            'warranty_period_months': self.warranty_period_months,
            'customer_name': self.customer_name,
            'customer_email': self.customer_email,
            'customer_phone': self.customer_phone,
            'registered_at': self.registered_at.isoformat() if self.registered_at else None
        }