from flask import Flask, render_template
from config import Config
from models import db
from flask_login import LoginManager, login_required, current_user
from models.user import User
from models.order import Order

login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from routes.main_routes import main
    from routes.auth_routes import auth
    from routes.cart_routes import cart
    from routes.admin_routes import admin

    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(cart)
    app.register_blueprint(admin)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route("/invoice/<int:order_id>")
    @login_required
    def invoice(order_id):
        order = Order.query.get_or_404(order_id)

        # Optional: security check (user can only see own invoice)
        if order.user_id != current_user.id and not current_user.is_admin:
            return "Unauthorized", 403

        return render_template("invoice.html", order=order)

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)