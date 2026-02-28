from app import create_app
from models import db
from models.user import User

app = create_app()
with app.app_context():
    db.drop_all()
    db.create_all()
    
    client = app.test_client()
    
    # Test: Register admin with correct code
    resp = client.post('/register/admin', 
                       data={
                           'admin_code': 'ADMIN@2026',
                           'username': 'admin1',
                           'email': 'admin1@example.com',
                           'password': 'adminpass'
                       },
                       follow_redirects=True)
    print(f'Admin registration (correct code): {resp.status_code}')
    
    # Test: Register admin with wrong code
    resp = client.post('/register/admin',
                       data={
                           'admin_code': 'WRONGCODE',
                           'username': 'hacker',
                           'email': 'hacker@example.com',
                           'password': 'pass'
                       },
                       follow_redirects=False)
    print(f'Admin registration (wrong code): {resp.status_code}')
    
    # Test: Login as admin
    resp = client.post('/login',
                       data={
                           'email': 'admin1@example.com',
                           'password': 'adminpass',
                           'role': 'admin'
                       },
                       follow_redirects=True)
    print(f'Admin login: {resp.status_code}, redirected to {resp.request.path}')
    
    # Check users in DB
    users = User.query.all()
    print(f'\nUsers in DB: {len(users)}')
    for u in users:
        print(f'  - {u.username} ({u.email}): is_admin={u.is_admin}')
