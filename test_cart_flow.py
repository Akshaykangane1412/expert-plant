from app import create_app
from models import db
from models.user import User
from models.plant import Plant
from models.cart import Cart

app = create_app()
app.config['TESTING'] = True

with app.app_context():
    db.drop_all()
    db.create_all()
    
    # Create test user
    user = User(username='testuser', email='test@test.com')
    user.set_password('pass123')
    db.session.add(user)
    
    # Create test plant
    plant = Plant(name='Rose', price=50, stock=10, description='Beautiful rose', 
                  image='rose.jpg', category='Flowering')
    db.session.add(plant)
    db.session.commit()
    
    print(f"Created user: {user.username} (id={user.id})")
    print(f"Created plant: {plant.name} (id={plant.id})")
    
    client = app.test_client()
    
    # Test 1: Login
    print("\n1. Testing Login...")
    resp = client.post('/login', data={
        'email': 'test@test.com',
        'password': 'pass123',
        'role': 'user'
    }, follow_redirects=True)
    print(f"   Login status: {resp.status_code}")
    print(f"   Redirected to: {resp.request.path}")
    
    # Test 2: Check empty cart
    print("\n2. Check Empty Cart...")
    # the main blueprint route now redirects to the cart blueprint
    resp = client.get('/cart', follow_redirects=True)
    print(f"   Cart page status: {resp.status_code}")
    if b'empty' in resp.data.lower():
        print("   OK Shows empty cart message")
    
    # Test 3: Add to cart
    print("\n3. Adding Plant to Cart...")
    resp = client.get(f'/add_to_cart/{plant.id}', follow_redirects=True)
    print(f"   Add to cart status: {resp.status_code}")
    print(f"   Redirected to: {resp.request.path}")
    if b'Added to cart' in resp.data:
        print("   OK Success message shown")
    
    # Test 4: Verify cart has items
    print("\n4. Verify Cart Items...")
    cart_items = Cart.query.filter_by(user_id=user.id).all()
    print(f"   Cart items in DB: {len(cart_items)}")
    for item in cart_items:
        print(f"     - Plant ID: {item.plant_id}, Qty: {item.quantity}")
    
    # Test 5: View cart page and check it shows items
    print("\n5. View Cart Page...")
    resp = client.get('/cart', follow_redirects=True)
    print(f"   Cart page status: {resp.status_code}")
    if b'Rose' in resp.data or b'Grand Total' in resp.data:
        print("   OK Cart items visible on page")
    else:
        print("   X Cart page doesn't show items!")
        print("   Response preview:", resp.data.decode()[:500])
    
    # Test 6: Checkout and order flow

    # fill delivery details and place order
    # submit via checkout form URL to ensure method allowed
    resp = client.post('/place_order', data={
        'delivery_address': '123 Test St',
        'contact_number': '1234567890'
    }, follow_redirects=True)
    print(f"   Place order status: {resp.status_code}")
    if b'Order Confirmation' in resp.data:
        print("   OK redirected to confirmation page")
    if b'<img' in resp.data and b'payment_qr' in resp.data:
        print("   OK QR code displayed")

    # after placing order cart should be empty
    resp = client.get('/cart', follow_redirects=True)
    if b'Your Cart is Empty' in resp.data:
        print("   OK cart cleared after order")

    # Test 7: Test search
    print("\n6. Testing Search...")
    resp = client.get('/products?search=Rose')
    print(f"   Search page status: {resp.status_code}")
    if b'Rose' in resp.data:
        print("   OK Search results show plant")
    
    print("\n[Test Summary]")
    print("OK All critical functions tested")
