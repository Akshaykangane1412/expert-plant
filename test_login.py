from app import create_app
from models import db
from models.user import User

app = create_app()
with app.app_context():
    db.drop_all()
    db.create_all()
    u = User(username='test', email='test@example.com')
    u.set_password('pass')
    db.session.add(u)
    a = User(username='admin', email='admin@example.com', is_admin=True)
    a.set_password('adminpass')
    db.session.add(a)
    db.session.commit()
    print('created users')

    client = app.test_client()
    # login as regular user (role provided)
    resp = client.post('/login', data={'email':'test@example.com','password':'pass','role':'user'}, follow_redirects=True)
    print('user login', resp.status_code, resp.request.path)
    # login as admin
    resp = client.post('/login', data={'email':'admin@example.com','password':'adminpass','role':'admin'}, follow_redirects=True)
    print('admin login', resp.status_code, resp.request.path)
    # try admin account but choose user role
    resp = client.post('/login', data={'email':'admin@example.com','password':'adminpass','role':'user'}, follow_redirects=True)
    print('admin wrong role', resp.status_code, resp.request.path)
    # try user account but choose admin role
    resp = client.post('/login', data={'email':'test@example.com','password':'pass','role':'admin'}, follow_redirects=True)
    print('user wrong role', resp.status_code, resp.request.path)
