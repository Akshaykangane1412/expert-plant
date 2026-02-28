from flask import Blueprint, render_template, redirect, request
from models.user import User
from models import db
from flask_login import login_user, logout_user, login_required
from config import Config

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=["GET","POST"])
def register():
    error = None
    if request.method == "POST":
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(email=email).first():
            error = "Email already registered"
        elif User.query.filter_by(username=username).first():
            error = "Username already taken"
        else:
            user = User(username=username, email=email, is_admin=False)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            return redirect('/login')
    return render_template("register.html", error=error)

@auth.route('/register/admin', methods=["GET","POST"])
def register_admin():
    error = None
    success = False
    if request.method == "POST":
        admin_code = request.form.get('admin_code')
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check admin code
        if admin_code != Config.ADMIN_CODE:
            error = "Invalid admin code"
        elif User.query.filter_by(email=email).first():
            error = "Email already registered"
        elif User.query.filter_by(username=username).first():
            error = "Username already taken"
        else:
            user = User(username=username, email=email, is_admin=True)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            success = True
    return render_template("admin_register.html", error=error, success=success)

@auth.route('/login', methods=["GET","POST"])
def login():
    error = None
    selected = 'user'

    if request.method == "POST":
        # gather form fields safely
        email = request.form.get('email')
        password = request.form.get('password')
        selected = request.form.get('role', 'user')  # default to user

        try:
            user = User.query.filter_by(email=email).first()
            if not user or not user.check_password(password):
                error = "Invalid email or password"
            elif selected == 'admin' and not user.is_admin:
                error = "Account is not an admin"
            else:
                login_user(user)
                # decide landing page
                if user.is_admin and selected == 'admin':
                    return redirect('/admin/dashboard')
                return redirect('/dashboard')
        except Exception as exc:
            # log unexpected exceptions for debugging
            import traceback, sys
            traceback.print_exc(file=sys.stderr)
            error = f"Login error: {exc}"

    return render_template("login.html", error=error, selected=selected)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/')