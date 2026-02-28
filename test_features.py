from app import create_app
from models import db
from models.user import User
from models.plant import Plant
from models.order import Order, OrderItem

app = create_app()
with app.app_context():
    db.drop_all()
    db.create_all()
    # make a user
    user = User(username='u', email='u@example.com')
    user.set_password('pass')
    db.session.add(user)
    # make a plant
    p = Plant(name='Test', price=50, stock=10, description='x', image='', category='c')
    db.session.add(p)
    db.session.commit()

    client = app.test_client()
    # login
    client.post('/login', data={'email':'u@example.com','password':'pass','role':'user'})

    # create order manually
    order = Order(user_id=user.id, total_price=50)
    db.session.add(order)
    db.session.commit()
    item = OrderItem(order_id=order.id, plant_id=p.id, quantity=1, price=50)
    db.session.add(item)
    db.session.commit()

    resp = client.get(f'/payment_qr/{order.id}')
    print('payment qr status', resp.status_code, 'content-type', resp.content_type)
    
    # update plant using admin route
    admin = User(username='adm', email='adm@example.com', is_admin=True)
    admin.set_password('adminpass')
    db.session.add(admin)
    db.session.commit()
    client.post('/login', data={'email':'adm@example.com','password':'adminpass','role':'admin'})
    # edit plant
    resp = client.post(f'/admin/edit_plant/{p.id}', data={
        'name':'NewName', 'price':'75', 'stock':'5', 'category':'new',
        'description':'changed'
    }, follow_redirects=True)
    print('edit plant', resp.status_code)
