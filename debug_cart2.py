from app import create_app
from models import db
from models.user import User
from models.plant import Plant
from models.cart import Cart

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()
    
    user = User(username='test', email='test@test.com')
    user.set_password('pass')
    db.session.add(user)
    
    plant = Plant(name='Rose', price=50, stock=10, description='test', 
                  image='test.jpg', category='Flower')
    db.session.add(plant)
    db.session.commit()
    
    with app.test_client() as client:
        # Login
        client.post('/login', data={'email': 'test@test.com', 'password': 'pass', 'role': 'user'})
        
        # Add to cart
        client.get(f'/add_to_cart/{plant.id}')
        
        # Get cart page
        resp = client.get('/cart')
        html = resp.data.decode()
        
        # Look for key sections
        print("Cart page analysis:")
        print(f"Total response size: {len(html)} bytes")
        
        if 'Your Shopping Cart' in html:
            print("✓ Page title found")
        
        if 'Your Cart is Empty' in html:
            print("! Found 'Empty cart' message - THIS IS THE PROBLEM")
        
        if 'Grand Total' in html:
            print("✓ Grand Total visible")
        else:
            print("! Grand Total NOT visible")
        
        # Find the exact section
        if '{% if plants %}' in html:
            print("! Template not compiled - showing raw Jinja2")
        
        # Show a snippet
        import re
        # Find cart/shopping section
        match = re.search(r'<h2[^>]*>.*?Your.*?Cart.*?</h2>', html, re.DOTALL)
        if match:
            print(f"\nPage header snippet: {match.group()}")
        
        # Check if table exists
        if '<table' in html and 'Rose' not in html:
            print("\n! Table exists but no Rose product shown")
        
        # Show actual cart state
        items_in_db = Cart.query.all()
        print(f"\nDatabase state:")
        print(f"  Cart items: {len(items_in_db)}")
        
        # Try a fresh database query in view context
        print("\nChecking query in app context:")
        items = Cart.query.all()
        print(f"  Total cart items: {len(items)}")
        for item in items:
            print(f"    - User {item.user_id}: Plant {item.plant_id} x{item.quantity}")
