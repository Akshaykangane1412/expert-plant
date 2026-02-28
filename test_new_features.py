from app import create_app
from models import db
from models.user import User
from models.plant import Plant
from models.order import Order, OrderItem
from models.cart import Cart

app = create_app()

with app.app_context():
    # Drop old data and recreate
    db.drop_all()
    db.create_all()
    
    # Create test user
    user = User(username='testuser', email='test@example.com')
    user.set_password('pass123')
    db.session.add(user)
    
    # Create admin user
    admin = User(username='admin', email='admin@example.com', is_admin=True)
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Create test plants
    p1 = Plant(name='Rose', price=50, stock=20, description='Beautiful rose', image='rose.jpg', category='Flowering')
    p2 = Plant(name='Cactus', price=30, stock=15, description='Low maintenance', image='cactus.jpg', category='Succulent')
    p3 = Plant(name='Orchid', price=150, stock=5, description='Exotic orchid', image='orchid.jpg', category='Flowering')
    db.session.add_all([p1, p2, p3])
    db.session.commit()
    
    client = app.test_client()
    
    # Test 1: Login as user
    print("Test 1: User Login")
    resp = client.post('/login', data={
        'email': 'test@example.com',
        'password': 'pass123',
        'role': 'user'
    }, follow_redirects=True)
    print(f"  Status: {resp.status_code}, Redirected to: {resp.request.path}")
    
    # Test 2: Add items to cart
    print("\nTest 2: Add to Cart (multiple items)")
    resp = client.get(f'/add_to_cart/{p1.id}')
    print(f"  Added Rose: {resp.status_code}")
    resp = client.get(f'/add_to_cart/{p2.id}')
    print(f"  Added Cactus: {resp.status_code}")
    
    # Test 3: Verify cart contents
    print("\nTest 3: View Cart with quantities")
    resp = client.get('/cart')
    print(f"  Cart page: {resp.status_code}")
    
    # Get the cart ID to test quantity update
    items = Cart.query.filter_by(user_id=user.id).all()
    if items:
        cart_id = items[0].id
        # Test 4: Update quantity
        print("\nTest 4: Update Cart Quantity")
        resp = client.post(f'/update_quantity/{cart_id}', data={'quantity': '3'}, follow_redirects=True)
        print(f"  Update quantity to 3: {resp.status_code}")
        
        updated_item = Cart.query.get(cart_id)
        print(f"  Quantity in DB: {updated_item.quantity}")
    
    # Test 5: Checkout without delivery details (should fail or require)
    print("\nTest 5: Checkout Page")
    resp = client.get('/checkout')
    print(f"  Checkout page: {resp.status_code}")
    
    # Test 6: Place order with delivery details
    print("\nTest 6: Place Order with Delivery Details")
    resp = client.post('/place_order', data={
        'delivery_address': '123 Green Street, Plant City, State 12345',
        'contact_number': '9876543210'
    }, follow_redirects=True)
    print(f"  Place order: {resp.status_code}, Redirected to: {resp.request.path}")
    if b'Order Confirmation' in resp.data:
        print("    ✓ Confirmation page shown")
    if b'payment_qr' in resp.data:
        print("    ✓ QR code present")
    
    # Verify order was created with delivery details
    order = Order.query.filter_by(user_id=user.id).first()
    if order:
        print(f"  Order #{order.id} created:")
        print(f"    - Address: {order.delivery_address[:30]}...")
        print(f"    - Contact: {order.contact_number}")
        print(f"    - Total: {order.total_price}")
        print(f"    - Items: {len(order.items)}")
    
    # Test 7: Admin Login and Dashboard
    print("\nTest 7: Admin Login")
    resp = client.post('/login', data={
        'email': 'admin@example.com',
        'password': 'admin123',
        'role': 'admin'
    }, follow_redirects=True)
    print(f"  Admin login: {resp.status_code}, Redirected to: {resp.request.path}")
    
    # Test 8: Admin Dashboard (should show revenue and stats)
    print("\nTest 8: Admin Dashboard")
    resp = client.get('/admin/dashboard')
    print(f"  Dashboard: {resp.status_code}")
    if b'Total Revenue' in resp.data:
        print(f"  ✓ Revenue section found")
    if b'Recent Orders' in resp.data:
        print(f"  ✓ Recent Orders section found")
    if b'Top Selling' in resp.data or b'Best Sellers' in resp.data or b'selling' in resp.data.lower():
        print(f"  ✓ Best Sellers section found")
    
    # Test 9: Verify stock was reduced after order
    print("\nTest 9: Stock Management")
    rose = Plant.query.filter_by(name='Rose').first()
    cactus = Plant.query.filter_by(name='Cactus').first()
    print(f"  Rose stock (was 20, ordered 3): {rose.stock}")
    print(f"  Cactus stock (was 15, ordered 1): {cactus.stock}")
    
    print("\n✅ All tests completed!")
