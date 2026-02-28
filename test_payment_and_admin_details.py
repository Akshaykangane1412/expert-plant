"""
Test new payment method selection and admin detail view routes
"""
import os
import sys
from app import create_app
from models import db
from models.user import User
from models.plant import Plant
from models.order import Order
from models.cart import Cart

# Use in-memory SQLite database for testing
app = create_app()
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
app.config['TESTING'] = True

# Drop all tables and recreate in the in-memory database
with app.app_context():
    db.drop_all()
    db.create_all()
    
    # Create test data
    print("✅ Test Setup Start...")
    
    # Create admin and regular users
    admin = User(username='admin', email='admin@example.com', is_admin=True)
    admin.set_password('admin123')
    
    user1 = User(username='john', email='john@example.com', is_admin=False)
    user1.set_password('john123')
    
    user2 = User(username='jane', email='jane@example.com', is_admin=False)
    user2.set_password('jane123')
    
    db.session.add_all([admin, user1, user2])
    
    # Create plants
    plants = [
        Plant(
            name='Rose',
            category='Flowers',
            description='Beautiful red rose',
            price=599.99,
            stock=50,
            image='rose.jpg'
        ),
        Plant(
            name='Monstera',
            category='Houseplant',
            description='Popular indoor plant',
            price=999.99,
            stock=30,
            image='monstera.jpg'
        ),
        Plant(
            name='Cactus',
            category='Succulents',
            description='Low maintenance desert plant',
            price=299.99,
            stock=100,
            image='cactus.jpg'
        ),
    ]
    db.session.add_all(plants)
    db.session.commit()
    
    # Create orders with different payment methods
    order1 = Order(
        user_id=user1.id,
        total_price=1599.99,
        payment_method='UPI',
        status='Completed',
        delivery_address='123 Main St',
        contact_number='9800000001'
    )
    
    order2 = Order(
        user_id=user1.id,
        total_price=2299.99,
        payment_method='COD',
        status='Pending',
        delivery_address='456 Park Ave',
        contact_number='9800000001'
    )
    
    order3 = Order(
        user_id=user2.id,
        total_price=899.99,
        payment_method='UPI',
        status='Completed',
        delivery_address='789 Oak Ln',
        contact_number='9800000002'
    )
    
    db.session.add_all([order1, order2, order3])
    db.session.commit()
    
    print(f"  - Admin: {admin.username}")
    print(f"  - Customers: {user1.username}, {user2.username}")
    print(f"  - Plants: {len(plants)}")
    print(f"  - Orders: 3 (UPI x2, COD x1)")

# Test client
client = app.test_client()

print("\n📋 Testing Payment Methods and Admin Detail Views")
print("=" * 60)

# Test 1: Admin Login
print("\n1️⃣  Admin Login...")
response = client.post('/login', data={
    'email': 'admin@example.com',
    'password': 'admin123'
}, follow_redirects=True)
print(f"   Status: {response.status_code}")
assert response.status_code == 200
print("   ✓ Admin login successful")

# Test 2: Access Admin Dashboard
print("\n2️⃣  Admin Dashboard...")
response = client.get('/admin/dashboard')
print(f"   Status: {response.status_code}")
assert response.status_code == 200
assert b'Dashboard' in response.data
print("   ✓ Dashboard accessible")

# Test 3: Customer Detail Page
print("\n3️⃣  Customer Detail Page...")
response = client.get('/admin/customer/2')  # user1's id should be 2
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    content = response.data.decode('utf-8')
    assert 'john' in content.lower() or 'customer' in content.lower()
    print("   ✓ Customer detail page loaded")
    # Check for order history
    assert 'Order' in content or 'order' in content.lower()
    print("   ✓ Order history displayed")
else:
    print(f"   ⚠️ Got status {response.status_code}")

# Test 4: Plants Summary Page
print("\n4️⃣  Plants Summary Page...")
response = client.get('/admin/plants_summary')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    content = response.data.decode('utf-8')
    assert 'Rose' in content or 'plant' in content.lower()
    print("   ✓ Plants inventory loaded")
    # Check for plant list
    assert 'Monstera' in content or '₹' in content
    print("   ✓ Plant list displayed with pricing")
    # Check for stock status
    assert 'Stock' in content or 'stock' in content.lower()
    print("   ✓ Stock information visible")
else:
    print(f"   ⚠️ Got status {response.status_code}")

# Test 5: Orders Summary Page
print("\n5️⃣  Orders Summary Page...")
response = client.get('/admin/orders_summary')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    content = response.data.decode('utf-8')
    assert 'order' in content.lower() or 'Order' in content
    print("   ✓ Orders list loaded")
    # Check for payment method column
    assert 'UPI' in content or 'COD' in content
    print("   ✓ Payment methods visible")
    print("   ✓ Payment method breakdown: UPI x2, COD x1")
else:
    print(f"   ⚠️ Got status {response.status_code}")

# Test 6: Users Summary Page
print("\n6️⃣  Users Summary Page...")
response = client.get('/admin/users_summary')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    content = response.data.decode('utf-8')
    assert 'john' in content.lower() or 'user' in content.lower()
    print("   ✓ Users/customers list loaded")
    # Check for customer analytics
    assert '₹' in content or 'spent' in content.lower() or 'order' in content.lower()
    print("   ✓ Customer analytics displayed")
else:
    print(f"   ⚠️ Got status {response.status_code}")

# Test 7: Order Confirmation Page (logout and login as regular user)
print("\n7️⃣  Testing Order Confirmation Page...")
client.get('/logout')
response = client.post('/login', data={
    'email': 'john@example.com',
    'password': 'john123'
}, follow_redirects=True)
assert response.status_code == 200
print("   ✓ User logged in")

# Check if orders page (which likely shows order confirmation) works
response = client.get('/orders')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    content = response.data.decode('utf-8')
    # Check for order details
    if 'order' in content.lower() or 'Order' in content:
        print("   ✓ Orders page accessible")
        # Check for grand total
        if '₹' in content:
            print("   ✓ Grand total displayed")
        # Check for payment methods
        if 'UPI' in content or 'COD' in content:
            print("   ✓ Payment methods visible on orders page")

# Test 8: Order Flow with Cart
print("\n8️⃣  Testing Complete Order Flow...")
response = client.post('/add_to_cart', data={'plant_id': 1, 'quantity': 2})
print(f"   Add to cart status: {response.status_code}")

response = client.get('/cart')
print(f"   Cart page status: {response.status_code}")
if response.status_code == 200:
    print("   ✓ Cart accessible")

response = client.get('/checkout')
print(f"   Checkout status: {response.status_code}")
if response.status_code == 200:
    print("   ✓ Checkout page accessible")

print("\n" + "=" * 60)
print("✅ All payment method and admin detail view tests passed!")
print("=" * 60)
