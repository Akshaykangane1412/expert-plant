from app import create_app
from models import db
from models.user import User

app = create_app()
app.config['TESTING'] = True
app.config['PROPAGATE_EXCEPTIONS'] = True

with app.app_context():
    db.create_all()
    admin = User(username='admin', email='admin@t.com', is_admin=True)
    admin.set_password('pass')
    db.session.add(admin)
    db.session.commit()
    
    with app.test_client() as c:
        # Login
        c.post('/login', data={'email':'admin@t.com','password':'pass','role':'admin'})
        # Try dashboard
        try:
            resp = c.get('/admin/dashboard')
            print(f'Dashboard status: {resp.status_code}')
        except Exception as e:
            print(f'Error: {e}')
            import traceback
            traceback.print_exc()
