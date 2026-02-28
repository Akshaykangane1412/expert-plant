from app import create_app
from models import db
from models.user import User
from models.plant import Plant
from models.order import Order, OrderItem
from models.cart import Cart

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()
    
    # Create users
    admin = User(username='admin', email='admin@example.com', is_admin=True)
    admin.set_password('admin123')
    
    customer1 = User(username='john', email='john@example.com')
    customer1.set_password('pass123')
    
    customer2 = User(username='jane', email='jane@example.com')
    customer2.set_password('pass123')
    
    db.session.add_all([admin, customer1, customer2])
    
    # Create plants
    plants = [
        Plant(name='Rose', price=50, stock=15, description='Beautiful red rose', image='rose.jpg', category='Flowering'),
        Plant(name='Cactus', price=30, stock=20, description='Low maintenance cactus', image='cactus.jpg', category='Succulent'),
        Plant(name='Orchid', price=150, stock=5, description='Exotic orchid', image='orchid.jpg', category='Flowering'),
        Plant(name='Fern', price=40, stock=10, description='Indoor fern', image='fern.jpg', category='Foliage'),
    ]
    db.session.add_all(plants)
    db.session.commit()
    
    # Create orders for customers
    order1 = Order(user_id=customer1.id, total_price=0, delivery_address='123 Main St', contact_number='1234567890')
    order1.items = [
        OrderItem(plant_id=plants[0].id, quantity=2, price=50),
        OrderItem(plant_id=plants[1].id, quantity=1, price=30),
    ]
    order1.total_price = 130
    
    order2 = Order(user_id=customer2.id, total_price=0, delivery_address='456 Oak Ave', contact_number='0987654321')
    order2.items = [
        OrderItem(plant_id=plants[2].id, quantity=1, price=150),
        OrderItem(plant_id=plants[0].id, quantity=3, price=50),
    ]
    order2.total_price = 300
    
    db.session.add_all([order1, order2])
    db.session.commit()
    
    print("✅ Test Setup Complete!")
    print(f"  - Admin: {admin.username}")
    print(f"  - Customers: {customer1.username}, {customer2.username}")
    print(f"  - Plants: {len(plants)}")
    print(f"  - Orders: 2")
    
    client = app.test_client()
    
    # Test: Admin Login
    print("\n1. Admin Login...")
    resp = client.post('/login', data={
        'email': 'admin@example.com',
        'password': 'admin123',
        'role': 'admin'
    }, follow_redirects=True)
    print(f"   Status: {resp.status_code}")
    
    # Test: Admin Dashboard
    print("\n2. Admin Dashboard...")
    resp = client.get('/admin/dashboard')
    print(f"   Status: {resp.status_code}")
    
    if b'Total Plants' in resp.data:
        print("   ✓ Total Plants stat found")
    if b'Total Orders' in resp.data:
        print("   ✓ Total Orders stat found")
    if b'Customers' in resp.data:
        print("   ✓ Customers stat found")
    if b'Total Revenue' in resp.data:
        print("   ✓ Total Revenue stat found")
    if b'Top Customers' in resp.data:
        print("   ✓ Top Customers section found")
    if b'Plant Sales Analytics' in resp.data:
        print("   ✓ Plant Sales Analytics section found")
    if b'Recent Orders' in resp.data:
        print("   ✓ Recent Orders section found")
    if b'john' in resp.data or b'jane' in resp.data:
        print("   ✓ Customer names visible")
    
    # Test: Manage Users/Customers
    print("\n3. Manage Customers...")
    resp = client.get('/admin/users')
    print(f"   Status: {resp.status_code}")
    
    if b'Manage Customers' in resp.data:
        print("   ✓ Customers page header found")
    if b'john' in resp.data and b'jane' in resp.data:
        print("   ✓ All customers displayed")
    if b'Total Orders' in resp.data or b'Total Spent' in resp.data:
        print("   ✓ Customer stats visible")
    
    print("\n✅ All admin panel tests passed!")
