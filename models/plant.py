from . import db

class Plant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    price = db.Column(db.Float)
    stock = db.Column(db.Integer)
    description = db.Column(db.Text)
    image = db.Column(db.String(200))
    category = db.Column(db.String(100))

    # for reverse lookups if needed
    orders = db.relationship('OrderItem', backref='plant')