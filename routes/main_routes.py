from flask import Blueprint, render_template, request, send_file
from models.plant import Plant
from flask_login import login_required, current_user
from models.order import Order
from models.cart import Cart
import io
import qrcode

main = Blueprint('main', __name__)

@main.route('/')
def home():
    plants = Plant.query.limit(6).all()
    return render_template("home.html", plants=plants)


@main.route('/orders')
@login_required
def orders():
    user_orders = Order.query.filter_by(user_id=current_user.id).all()
    return render_template("orders.html", orders=user_orders)

@main.route('/products')
def products():
    search = request.args.get("search")
    if search:
        plants = Plant.query.filter(Plant.name.contains(search)).all()
    else:
        plants = Plant.query.all()
    return render_template("products.html", plants=plants)

@main.route('/product/<int:id>')
def product_detail(id):
    plant = Plant.query.get_or_404(id)
    return render_template("product_detail.html", plant=plant)

@main.route('/dashboard')
@login_required
def user_dashboard():
    total_orders = Order.query.filter_by(user_id=current_user.id).count()
    cart_items = Cart.query.filter_by(user_id=current_user.id).count()
    recent_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.date.desc()).limit(3).all()

    return render_template(
        "user_dashboard.html",
        total_orders=total_orders,
        cart_items=cart_items,
        recent_orders=recent_orders
    )


@main.route('/payment_qr/<int:order_id>')
@login_required

def payment_qr(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and not current_user.is_admin:
        return "Unauthorized", 403
    # sample UPI/QR payload; replace with real vendor details as needed
    payload = f"UPI://pay?pn=expertplant@upi&am={order.total_price}&tn=Order%20{order.id}"
    img = qrcode.make(payload)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')
