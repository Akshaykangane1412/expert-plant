from . import db
from datetime import datetime

class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_price = db.Column(db.Float)
    status = db.Column(db.String(50), default="Pending")
    date = db.Column(db.DateTime, default=datetime.utcnow)
    delivery_address = db.Column(db.Text, default="")
    contact_number = db.Column(db.String(20), default="")
    payment_method = db.Column(db.String(50), default="UPI")
    payment_method = db.Column(db.String(50), default="UPI")  # UPI or Cash on Delivery

    # relationships for easy access in templates
    user = db.relationship('User', backref='orders')
    items = db.relationship('OrderItem', backref='order', cascade="all, delete-orphan")

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'))
    plant_id = db.Column(db.Integer, db.ForeignKey('plant.id'))
    quantity = db.Column(db.Integer)
    price = db.Column(db.Float)

    product = db.relationship('Plant')