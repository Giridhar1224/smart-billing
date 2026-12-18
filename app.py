from flask import Flask, render_template, request, redirect, url_for , session , send_file
from flask_sqlalchemy import SQLAlchemy
from invoice import generate_invoice
import os
import sys
from flask import response, session, flash
from werkzeug.security import generate_password_hash,check_password_hash
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = "Smartbilling_secret_key_2026"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///billing.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    shop_id = db.Column(db.Integer, db.ForeignKey("shop.id"), nullable=True)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default="owner")
    shop_id = db.Column(db.Integer, db.ForeignKey("shop.id"), nullable=True)

class Shop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    shop_name = db.Column(db.String(150), nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
   

def login_required():
    return "user_id" in session

def get_current_shop():
    if not login_required():
        return None
    user = db.session.get(User, session["user_id"])
    return user.shop_id if user else None
@app.route("/robots.txt")
def robots():
    rules = """
User-agent: *
Allow: /
Disallow: /billing
Disallow: /add_product
Disallow: /add_to_cart
Disallow: /generate_invoice
Disallow: /reset_cart
"""
    return Response(rules, mimetype="text/plain")
@app.route("/")
def dashboard():
    products = Product.query.all()

    total_products = Product.query.count()
    total_stock = sum(p.stock for p in products)

    return render_template(
        "index.html",
        products=products,
        total_products=total_products,
        total_stock=total_stock
    )


@app.route("/add_product", methods=["POST"])
def add_product():
    name = request.form["name"].strip()
    price = float(request.form["price"])
    stock = int(request.form["stock"])

    if not name or price < 0 or stock < 0:
        return "Invalid product details", 400

    product = Product(
        name=name,
        price=price,
        stock=stock
    )

    db.session.add(product)
    db.session.commit()

    return redirect(url_for("dashboard"))


@app.route("/delete/<int:id>")
def delete_product(id):
    product = Product.query.get_or_404(id)

    db.session.delete(product)
    db.session.commit()

    return redirect(url_for("dashboard"))
@app.route("/billing")
def billing():

    products = Product.query.all()
    
    cart = session.get("cart", {})
    cart_items = []
    subtotal = 0

    for product_id, quantity in cart.items():
        product = db.session.get(Product, int(product_id))

        if product:
            total = float(product.price) * int(quantity)
            subtotal += total

            cart_items.append({
                "name": product.name,
                "price": product.price,
                "quantity": quantity,
                "total": total
            })
    gst_rate = 5
    gst_amount = subtotal * gst_rate / 100
    grand_total = subtotal + gst_amount
    return render_template(
        "billing.html",
        products=products,
        cart_items=cart_items,
        subtotal=subtotal,
        gst_rate=gst_rate,
        gst_amount=gst_amount,
        grand_total=grand_total
    )


@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():

    product_id = request.form.get("product_id", type=int)
    quantity = request.form.get("quantity", type=int)

    product = db.session.get(Product, product_id)

    if not product or not quantity or quantity <= 0:
        return "Invalid product or quantity", 400

    cart = session.get("cart", {})
    current_quantity = cart.get(str(product_id), 0)

    if current_quantity + quantity > product.stock:
        return "Not enough stock available", 400

    cart[str(product_id)] = current_quantity + quantity
    session["cart"] = cart

    return redirect(url_for("billing"))

with app.app_context():
    db.create_all()
@app.route("/reset_cart")
def reset_cart():
    session.pop("cart", None)
    return redirect(url_for("billing"))

@app.route("/generate_invoice", methods=["POST"])
def generate_invoice_route():

    cart = session.get("cart", {})
    customer_name = request.form.get("customer_name", "")
    mobile = request.form.get("mobile", "")

    if not cart:
        return "Cart is empty!", 400

    cart_items = []
    subtotal = 0

    for product_id, quantity in cart.items():

        product = db.session.get(Product, int(product_id))

        if product:
            total = float(product.price) * int(quantity)
            subtotal += total

            cart_items.append({
                "name": product.name,
                "price": float(product.price),
                "quantity": int(quantity),
                "total": total
            })

    gst_rate = 5
    gst_amount = subtotal * gst_rate / 100
    grand_total = subtotal + gst_amount

    filename = generate_invoice(
        cart_items,
        subtotal,
        gst_rate,
        gst_amount,
        grand_total,
        customer_name,
        mobile
    )
    session.pop("cart", None)
    if app.config.get("DESKTOP_MODE"):
        os.startfile(os.path.abspath(filename))
        return redirect(url_for("billing"))
    return send_file(filename, as_attachment=True)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
