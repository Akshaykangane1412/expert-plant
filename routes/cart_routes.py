from flask import Blueprint, redirect, render_template, request, flash, url_for
from models.cart import Cart
from models.plant import Plant
from models import db
from flask_login import current_user, login_required
from models.order import Order, OrderItem

cart = Blueprint('cart', __name__)

@cart.route('/add_to_cart/<int:id>')
@login_required
def add_to_cart(id):
    # check if already in cart
    existing = Cart.query.filter_by(user_id=current_user.id, plant_id=id).first()
    if existing:
        existing.quantity += 1
        db.session.commit()
    else:
        item = Cart(user_id=current_user.id, plant_id=id, quantity=1)
        db.session.add(item)
        db.session.commit()
    flash(f'Added to cart', 'success')
    return redirect('/cart')

@cart.route('/cart')
@login_required
def view_cart():
    items = Cart.query.filter_by(user_id=current_user.id).all()
    plants = []
    total = 0
    for item in items:
        plant = Plant.query.get(item.plant_id)
        if plant:
            total += plant.price * item.quantity
            plants.append((plant, item.quantity, item.id))
    return render_template("cart.html", plants=plants, total=total)

@cart.route('/update_quantity/<int:cart_id>', methods=['POST'])
@login_required
def update_quantity(cart_id):
    item = Cart.query.get_or_404(cart_id)
    if item.user_id != current_user.id:
        return redirect('/cart')
    qty = request.form.get('quantity', type=int)
    if qty and qty > 0:
        item.quantity = qty
        db.session.commit()
        flash('Quantity updated', 'success')
    return redirect('/cart')

@cart.route('/remove_from_cart/<int:cart_id>')
@login_required
def remove_from_cart(cart_id):
    item = Cart.query.get_or_404(cart_id)
    if item.user_id != current_user.id:
        return redirect('/cart')
    db.session.delete(item)
    db.session.commit()
    flash('Item removed from cart', 'success')
    return redirect('/cart')

@cart.route('/checkout')
@login_required
def checkout():
    items = Cart.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash("Cart is empty!", 'warning')
        return redirect('/cart')
    plants = []
    total = 0
    for item in items:
        plant = Plant.query.get(item.plant_id)
        if plant:
            total += plant.price * item.quantity
            plants.append((plant, item.quantity))
    return render_template("checkout.html", plants=plants, total=total)

@cart.route('/order/<int:order_id>')
@login_required
# confirmation page showing order details and payment QR

def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and not current_user.is_admin:
        return "Unauthorized", 403
    return render_template('order_confirmation.html', order=order)

@cart.route('/place_order', methods=['POST'])
@login_required
def place_order():
    items = Cart.query.filter_by(user_id=current_user.id).all()

    if not items:
        flash("Cart is empty!", 'warning')
        return redirect('/cart')

    # get delivery details from form
    delivery_address = request.form.get('delivery_address', '').strip()
    contact_number = request.form.get('contact_number', '').strip()

    if not delivery_address or not contact_number:
        flash("Please provide delivery address and contact number", 'warning')
        return redirect('/checkout')

    total = 0

    order = Order(user_id=current_user.id, total_price=0, 
                  delivery_address=delivery_address, contact_number=contact_number)
    db.session.add(order)
    db.session.commit()

    for item in items:
        plant = Plant.query.get(item.plant_id)
        if plant:
            total += plant.price * item.quantity

            order_item = OrderItem(
                order_id=order.id,
                plant_id=plant.id,
                quantity=item.quantity,
                price=plant.price
            )
            db.session.add(order_item)

            # Reduce stock
            plant.stock -= item.quantity

    order.total_price = total

    # Clear cart
    Cart.query.filter_by(user_id=current_user.id).delete()

    db.session.commit()
    flash(f"Order placed successfully! ID: {order.id}", 'success')
    # redirect the user to order confirmation/payment page
    return redirect(url_for('cart.order_confirmation', order_id=order.id))

@cart.route('/confirm_payment', methods=['POST'])
@login_required
def confirm_payment():
    payment_method = request.form.get('payment_method', 'UPI')
    order = Order.query.filter_by(user_id=current_user.id).order_by(Order.date.desc()).first()
    if order:
        order.payment_method = payment_method
        db.session.commit()
        flash(f'Payment method set to {payment_method}', 'success')
    return redirect(url_for('main.orders'))
