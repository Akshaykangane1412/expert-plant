from flask import Blueprint, render_template, request, redirect
from models.plant import Plant
from models.user import User
from models import db
from flask_login import login_required, current_user
from models.order import Order, OrderItem
import os


admin = Blueprint('admin', __name__, url_prefix="/admin")

@admin.route('/dashboard')
@login_required
def dashboard():
    if not current_user.is_admin:
        return redirect('/')

    plants = Plant.query.count()
    orders = Order.query.count()
    users = User.query.count()
    low_stock = Plant.query.filter(Plant.stock < 5).count()

    # Calculate revenue (only from non-pending orders for accuracy)
    total_revenue = 0
    for order in Order.query.all():
        total_revenue += order.total_price if order.total_price else 0

    # Get recent orders (last 5)
    recent_orders = Order.query.order_by(Order.date.desc()).limit(5).all()

    # Get best sellers (top 5 plants by quantity sold)
    from sqlalchemy import func
    try:
        best_sellers = db.session.query(
            Plant.name, 
            Plant.id,
            func.sum(OrderItem.quantity).label('total_sold')
        ).outerjoin(OrderItem, Plant.id == OrderItem.plant_id).group_by(
            Plant.id, Plant.name
        ).order_by(func.sum(OrderItem.quantity).desc()).limit(5).all()
    except Exception as e:
        best_sellers = []

    # Get all plant sales (for detailed analytics)
    try:
        plant_sales = db.session.query(
            Plant.id,
            Plant.name,
            Plant.price,
            func.sum(OrderItem.quantity).label('quantity_sold'),
            func.sum(OrderItem.quantity * OrderItem.price).label('revenue')
        ).outerjoin(OrderItem, Plant.id == OrderItem.plant_id).group_by(
            Plant.id, Plant.name, Plant.price
        ).order_by(func.sum(OrderItem.quantity * OrderItem.price).desc()).all()
    except:
        plant_sales = []

    # Get customer stats: total customers, and top customers by purchase value
    total_customers = User.query.filter_by(is_admin=False).count()
    try:
        top_customers = db.session.query(
            User.id,
            User.username,
            User.email,
            func.count(Order.id).label('order_count'),
            func.sum(Order.total_price).label('total_spent')
        ).outerjoin(Order, User.id == Order.user_id).filter(
            User.is_admin == False
        ).group_by(User.id, User.username, User.email).order_by(
            func.sum(Order.total_price).desc()
        ).limit(5).all()
    except:
        top_customers = []

    # Compute order status distribution for chart
    status_counts = {}
    for o in Order.query.all():
        status_counts[o.status] = status_counts.get(o.status, 0) + 1
    labels = list(status_counts.keys())
    data = [status_counts.get(k, 0) for k in labels]

    return render_template(
        "admin/dashboard.html",
        plants=plants,
        orders=orders,
        users=total_customers,
        low_stock=low_stock,
        total_revenue=total_revenue,
        recent_orders=recent_orders,
        best_sellers=best_sellers,
        plant_sales=plant_sales,
        top_customers=top_customers,
        chart_labels=labels,
        chart_data=data
    )
@admin.route('/add_plant', methods=["GET","POST"])
@login_required
def add_plant():
    if request.method == "POST":
        file = request.files['image']
        filename = file.filename
        file.save(os.path.join("static/uploads", filename))

        plant = Plant(
            name=request.form['name'],
            price=request.form['price'],
            stock=request.form['stock'],
            description=request.form['description'],
            image=filename,
            category=request.form['category']
        )
        db.session.add(plant)
        db.session.commit()
        return redirect('/admin/manage_plants')

    return render_template("admin/add_plant.html")

@admin.route('/manage_plants')
@login_required
def manage_plants():
    if not current_user.is_admin:
        return redirect('/')
    plants = Plant.query.all()
    return render_template("admin/manage_plants.html", plants=plants)


@admin.route('/orders')
@login_required
def manage_orders():
    if not current_user.is_admin:
        return redirect('/')

    orders = Order.query.all()
    return render_template("admin/manage_orders.html", orders=orders)


@admin.route('/users')
@login_required
def users():
    if not current_user.is_admin:
        return redirect('/')

    users = User.query.all()
    return render_template("admin/manage_users.html", users=users)


@admin.route('/edit_plant/<int:id>', methods=['GET','POST'])
@login_required
def edit_plant(id):
    if not current_user.is_admin:
        return redirect('/')
    plant = Plant.query.get_or_404(id)
    if request.method == 'POST':
        plant.name = request.form['name']
        plant.price = float(request.form['price'])
        plant.stock = int(request.form['stock'])
        plant.category = request.form['category']
        plant.description = request.form['description']
        file = request.files.get('image')
        if file and file.filename:
            filename = file.filename
            file.save(os.path.join('static/uploads', filename))
            plant.image = filename
        db.session.commit()
        return redirect('/admin/manage_plants')
    return render_template('admin/edit_plant.html', plant=plant)


@admin.route('/delete_plant/<int:id>')
@login_required
def delete_plant(id):
    if not current_user.is_admin:
        return redirect('/')
    plant = Plant.query.get_or_404(id)
    db.session.delete(plant)
    db.session.commit()
    return redirect('/admin/manage_plants')

@admin.route('/update_order/<int:id>/<status>')
@login_required
def update_order(id, status):
    if not current_user.is_admin:
        return redirect('/')

    order = Order.query.get_or_404(id)
    order.status = status
    db.session.commit()

    return redirect('/admin/orders')

# Detail Views

@admin.route('/customer/<int:user_id>')
@login_required
def customer_detail(user_id):
    if not current_user.is_admin:
        return redirect('/')
    user = User.query.get_or_404(user_id)
    user_orders = Order.query.filter_by(user_id=user_id).all()
    total_spent = sum(o.total_price or 0 for o in user_orders)
    return render_template('admin/customer_detail.html', user=user, user_orders=user_orders, total_spent=total_spent)


@admin.route('/plants_summary')
@login_required
def plants_summary():
    if not current_user.is_admin:
        return redirect('/')
    from sqlalchemy import func
    plants_data = db.session.query(
        Plant.id, Plant.name, Plant.price, Plant.stock, Plant.category,
        func.sum(OrderItem.quantity).label('total_sold')
    ).outerjoin(OrderItem, Plant.id == OrderItem.plant_id).group_by(
        Plant.id, Plant.name, Plant.price, Plant.stock, Plant.category
    ).order_by(Plant.name).all()
    return render_template('admin/plants_summary.html', plants=plants_data)


@admin.route('/orders_summary')
@login_required
def orders_summary():
    if not current_user.is_admin:
        return redirect('/')
    all_orders = Order.query.order_by(Order.date.desc()).all()
    return render_template('admin/orders_summary.html', orders=all_orders)


@admin.route('/users_summary')
@login_required
def users_summary():
    if not current_user.is_admin:
        return redirect('/')
    from sqlalchemy import func
    users_data = db.session.query(
        User.id, User.username, User.email,
        func.count(Order.id).label('order_count'),
        func.sum(Order.total_price).label('total_spent')
    ).outerjoin(Order, User.id == Order.user_id).filter(
        User.is_admin == False
    ).group_by(User.id, User.username, User.email).order_by(
        func.sum(Order.total_price).desc()
    ).all()
    return render_template('admin/users_summary.html', users=users_data)
