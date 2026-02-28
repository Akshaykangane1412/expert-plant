from app import create_app
from models import db
from models.user import User
from models.plant import Plant
from models.cart import Cart
from flask_login import login_user

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()
    
    # Create user and plant
    user = User(username='test', email='test@test.com')
    user.set_password('pass')
    db.session.add(user)
    
    plant = Plant(name='Rose', price=50, stock=10, description='test', 
                  image='test.jpg', category='Flower')
    db.session.add(plant)
    db.session.commit()
    
    print("Setup complete")
    print(f"User: {user.username} (id={user.id})")
    print(f"Plant: {plant.name} (id={plant.id})")
    
    # Create a request context and manually login
    with app.test_client() as client:
        # Step 1: Regular login
        print("\n1. Regular login test...")
        resp = client.post('/login', data={
            'email': 'test@test.com',
            'password': 'pass',
            'role': 'user'
        })
        print(f"   Login response: {resp.status_code}")
        
        # Step 2: Now try to access cart (should be empty)
        resp = client.get('/cart')
        print(f"   Cart (before add): {resp.status_code}")
        if b'empty' in resp.data.lower() or b'Empty' in resp.data:
            print("   Message: Shows empty cart")
        
        # Step 3: Add to cart via direct link
        print("\n2. Add to cart...")
        resp = client.get(f'/add_to_cart/{plant.id}')
        print(f"   Add to cart response code: {resp.status_code}")
        if resp.status_code == 302:
            print(f"   Redirect location: {resp.headers.get('Location')}")
        
        # Step 4: Check cart again WITHOUT following redirect
        print("\n3. Check cart after add (no auto-redirect)...")
        # Do a fresh get request (previous connection still has session)
        resp = client.get('/cart')
        print(f"   Cart response: {resp.status_code}")
        
        # Check for Rose in response
        if b'Rose' in resp.data:
            print("   SUCCESS: Rose product found in cart page!")
        else:
            print("   PROBLEM: Rose NOT found in cart page")
        
        if b'Grand Total' in resp.data:
            print("   SUCCESS: Grand Total visible!")
        else:
            print("   PROBLEM: Grand Total NOT visible")
        
        # Debug: Check DB
        cart_items = Cart.query.all()
        print(f"\n4. Database check:")
        print(f"   Total cart items in DB: {len(cart_items)}")
        for item in cart_items:
            print(f"     User:{item.user_id}, Plant:{item.plant_id}, Qty:{item.quantity}")
        
        # Debug: Try to manually render with the data
        print(f"\n5. Manual check of cart render:")
        items = Cart.query.all()
        plants_data = []
        for item in items:
            plant_obj = Plant.query.get(item.plant_id)
            if plant_obj:
                plants_data.append((plant_obj.name, item.quantity))
                print(f"   Would render: {plant_obj.name} x{item.quantity}")
