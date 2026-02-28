from . import db

class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    plant_id = db.Column(db.Integer)
    quantity = db.Column(db.Integer)