from flask import render_template,request,redirect,session
from models import User,Farms,Product,Orders
from ext import db, login_manager
from flask_login import current_user,login_user,logout_user,login_required
def get_cart_items():
    if "cart" not in session:
        session["cart"] = []
    cart_items = []
    for item in session["cart"]:
        product = Product.query.get(item)
        if product:
            cart_items.append(product)
    return cart_items
def index():
    return render_template("index.html",title = "home")
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        user = User.query.filter_by(email = email).first()
        if user:
            if user.password == password:
                login_user(user)
                return redirect("/")
            return redirect("/login")
        return redirect("/register")
    return render_template("login.html",title = "login")
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        username = request.form["username"]
        name = request.form["name"]
        surname = request.form["lastname"]
        img_url = request.form["img_url"]
        try:
            isFarmer = request.form["isFarmer"]
        except:
            isFarmer = "nofarmer"
        if User.query.filter_by(email = email).first():
            return render_template("register.html",title = "register",message = "Email already used")
        if User.query.filter_by(username = username).first():
            return render_template("register.html",title = "register",message = "username already used")

        user = User(
            username = username,password = password,name = name,
            surname = surname,email = email,profile_url = img_url
        )
        db.session.add(user)
        db.session.commit()
        if isFarmer == "farmer":
            user.is_farmer = True
            farm = Farms(farmname = username,farmer_id = user.id)
            db.session.add(farm)
            db.session.commit()
        return redirect("/login")
    return render_template("register.html",title = "register")
def myfarm():
    farm = Farms.query.filter_by(farmer_id = current_user.id).first()
    print(farm.farmname)
    return render_template("farm.html",farm = farm)
def addProduct(farm_id):
    if request.method == "POST":
        title = request.form['title']
        picture = request.form["picture"]
        product = Product(title = title , img_url = picture , farm_id = farm_id)
        db.session.add(product)
        db.session.commit()
    return render_template("farm_addproduct.html")
def products():
    products = Product.query.all()
    cart_items = len(get_cart_items())
    return render_template("all_products.html",products = products, cart_items = cart_items)
def makeOrder(product_id):
    if request.method == "POST":
        number = request.form["qountety"]
        date = request.form["date"]
        product = Product.query.get(product_id)
        order = Orders(
            number = number,
            date = date,
            product_id = product_id,
            user_id = current_user.id,
            farm_id = product.farm.id
        )
        db.session.add(order)
        db.session.commit()
    product = Product.query.get(product_id)
    return render_template("make_order.html",title = "make order",product = product)
def add_to_cart(product_id):
    if "cart" not in session:
        session["cart"] = []
    if product_id not in session["cart"]:
        session["cart"].append(product_id)
        session.modified = True
    return redirect("/allproduct")
def cart():
    cart_items = get_cart_items()
    return render_template("cart.html", cart_items=len(cart_items), all_cart_items=cart_items)
def remove_from_cart(product_id):
    if "cart" in session and product_id in session["cart"]:
        session["cart"].remove(product_id)
        session.modified = True
    return redirect("/cart")
@login_required
def singout():
    logout_user()
    return redirect("/")