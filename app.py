import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "tellohweb-secret-key-2024")

DB_PATH = os.path.join(os.path.dirname(__file__), "tellohweb.db")

CATEGORIES = [
    {"id": "shower",    "label": "Shower & Bath", "icon": "🚿"},
    {"id": "sports",    "label": "Sports Gear",   "icon": "⚽"},
    {"id": "furniture", "label": "Furniture",      "icon": "🛋️"},
    {"id": "gardening", "label": "Gardening",      "icon": "🌿"},
    {"id": "hitech",    "label": "High-Tech",      "icon": "💻"},
]

SEED_PRODUCTS = [
    ("Rainfall Shower Head",   "shower",    49.99, 30, "https://images.unsplash.com/photo-1552321554-5fefe8c9ef14?w=400", "Luxury 12-inch rainfall shower head with 304 stainless steel and easy universal installation."),
    ("Bamboo Bath Mat",        "shower",    19.99, 50, "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=400", "Eco-friendly bamboo bath mat with natural antimicrobial properties."),
    ("Towel Warmer Rack",      "shower",    89.99, 15, "https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=400", "Electric towel warmer rack, stainless steel, wall-mounted."),
    ("Aromatherapy Shower Kit","shower",    34.99, 40, "https://images.unsplash.com/photo-1608248597279-f99d160bfcbc?w=400", "Set of 6 essential oil shower steamers for a spa-like experience."),
    ("Yoga Mat Pro",           "sports",    59.99, 25, "https://images.unsplash.com/photo-1601925228520-71be4d37d8de?w=400", "Non-slip 6mm thick TPE yoga mat with alignment lines and carry strap."),
    ("Adjustable Dumbbells",   "sports",   199.99, 10, "https://images.unsplash.com/photo-1526506118085-60ce8714f8c5?w=400", "Space-saving adjustable dumbbell set from 5 to 52.5 lbs per hand."),
    ("Running Shoes X1",       "sports",   129.99, 20, "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400", "Lightweight breathable running shoes with responsive cushioning."),
    ("Jump Rope Pro",          "sports",    24.99, 60, "https://images.unsplash.com/photo-1598289431512-b97b0917afba?w=400", "Speed jump rope with ball bearings and adjustable cable."),
    ("Ergonomic Office Chair", "furniture",349.99,  8, "https://images.unsplash.com/photo-1505843513577-22bb7d21e455?w=400", "Mesh back ergonomic office chair with lumbar support and adjustable armrests."),
    ("Solid Oak Coffee Table", "furniture",279.99,  5, "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=400", "Handcrafted solid oak coffee table with minimalist Scandinavian design."),
    ("Bookshelf Ladder",       "furniture",149.99, 12, "https://images.unsplash.com/photo-1594620302200-9a762244a156?w=400", "5-tier leaning ladder bookshelf in rustic industrial style."),
    ("Velvet Accent Chair",    "furniture",229.99,  7, "https://images.unsplash.com/photo-1567538096621-38d2284b23ff?w=400", "Luxurious velvet accent chair with solid wood legs in emerald green."),
    ("Garden Hose 50ft",       "gardening", 39.99, 35, "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=400", "Flexible expandable garden hose with 7-pattern spray nozzle."),
    ("Raised Garden Bed",      "gardening", 89.99, 18, "https://images.unsplash.com/photo-1592150621744-aca64f48394a?w=400", "Cedar wood raised garden bed, 4x4ft, naturally rot-resistant."),
    ("Herb Seed Kit",          "gardening", 22.99, 70, "https://images.unsplash.com/photo-1583486914637-8b6a234f1f18?w=400", "12-variety organic herb garden starter kit with peat pods and markers."),
    ("Solar Garden Lights",    "gardening", 44.99, 45, "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400", "Pack of 8 waterproof solar-powered LED pathway lights."),
    ("Wireless Earbuds Pro",   "hitech",    89.99, 22, "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400", "True wireless earbuds with ANC, 30hr battery, and IPX5 water resistance."),
    ("Smart Watch Series 5",   "hitech",   249.99, 14, "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400", "Advanced smartwatch with health tracking, GPS, and 5-day battery life."),
    ("Mechanical Keyboard",    "hitech",   139.99, 16, "https://images.unsplash.com/photo-1541140532154-b024d705b90a?w=400", "TKL mechanical keyboard with Cherry MX switches and RGB backlighting."),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            category    TEXT    NOT NULL,
            price       REAL    NOT NULL,
            stock       INTEGER NOT NULL DEFAULT 0,
            image_url   TEXT,
            description TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        conn.executemany(
            "INSERT INTO products (name, category, price, stock, image_url, description) VALUES (?, ?, ?, ?, ?, ?)",
            SEED_PRODUCTS
        )
        conn.commit()
    conn.close()


def get_cart():
    return session.get("cart", {})


def save_cart(cart):
    session["cart"] = cart
    session.modified = True


def cart_count():
    return sum(item["qty"] for item in get_cart().values())


@app.context_processor
def inject_globals():
    return {"categories": CATEGORIES, "cart_count": cart_count()}


@app.route("/")
def index():
    conn = get_db()
    q = request.args.get("q", "").strip()
    if q:
        products = conn.execute(
            "SELECT * FROM products WHERE name LIKE ? OR description LIKE ? ORDER BY created_at DESC",
            (f"%{q}%", f"%{q}%")
        ).fetchall()
    else:
        products = conn.execute("SELECT * FROM products ORDER BY created_at DESC").fetchall()
    stats = {
        "total":      conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
        "categories": conn.execute("SELECT COUNT(DISTINCT category) FROM products").fetchone()[0],
        "low_stock":  conn.execute("SELECT COUNT(*) FROM products WHERE stock < 5").fetchone()[0],
    }
    conn.close()
    return render_template("index.html", products=products, stats=stats, q=q)


@app.route("/category/<cat_id>")
def category(cat_id):
    cat = next((c for c in CATEGORIES if c["id"] == cat_id), None)
    if not cat:
        return redirect(url_for("index"))
    conn = get_db()
    products = conn.execute(
        "SELECT * FROM products WHERE category = ? ORDER BY created_at DESC", (cat_id,)
    ).fetchall()
    conn.close()
    return render_template("category.html", products=products, cat=cat)


@app.route("/product/<int:pid>")
def product_detail(pid):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    conn.close()
    if not product:
        return redirect(url_for("index"))
    cat = next((c for c in CATEGORIES if c["id"] == product["category"]), None)
    return render_template("product.html", product=product, cat=cat)


@app.route("/cart/add/<int:pid>", methods=["POST"])
def add_to_cart(pid):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    conn.close()
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("index"))
    qty = int(request.form.get("qty", 1))
    cart = get_cart()
    key = str(pid)
    if key in cart:
        cart[key]["qty"] = min(cart[key]["qty"] + qty, product["stock"])
    else:
        cart[key] = {"name": product["name"], "price": product["price"], "qty": qty, "image": product["image_url"]}
    save_cart(cart)
    flash(f'"{product["name"]}" added to cart!', "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/cart")
def cart():
    conn = get_db()
    items, subtotal = [], 0
    for pid, item in get_cart().items():
        row = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
        if row:
            lt = row["price"] * item["qty"]
            subtotal += lt
            items.append({"id": pid, "name": row["name"], "price": row["price"],
                          "qty": item["qty"], "image": row["image_url"],
                          "line_total": lt, "stock": row["stock"]})
    conn.close()
    tax   = round(subtotal * 0.1, 2)
    total = round(subtotal + tax, 2)
    return render_template("cart.html", items=items, subtotal=round(subtotal, 2), tax=tax, total=total)


@app.route("/cart/update/<pid>", methods=["POST"])
def update_cart(pid):
    qty  = int(request.form.get("qty", 1))
    cart = get_cart()
    if pid in cart:
        if qty <= 0:
            del cart[pid]
        else:
            cart[pid]["qty"] = qty
        save_cart(cart)
    return redirect(url_for("cart"))


@app.route("/cart/remove/<pid>", methods=["POST"])
def remove_from_cart(pid):
    cart = get_cart()
    cart.pop(pid, None)
    save_cart(cart)
    return redirect(url_for("cart"))


@app.route("/cart/clear", methods=["POST"])
def clear_cart():
    save_cart({})
    return redirect(url_for("cart"))


@app.route("/checkout")
def checkout():
    conn = get_db()
    items, subtotal = [], 0
    for pid, item in get_cart().items():
        row = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
        if row:
            lt = row["price"] * item["qty"]
            subtotal += lt
            items.append({"name": row["name"], "qty": item["qty"], "line_total": lt})
    conn.close()
    tax   = round(subtotal * 0.1, 2)
    total = round(subtotal + tax, 2)
    return render_template("checkout.html", items=items, subtotal=round(subtotal, 2), tax=tax, total=total)


@app.route("/checkout/place", methods=["POST"])
def place_order():
    save_cart({})
    flash("Order placed successfully! Thank you for shopping with TellohWeb.", "success")
    return redirect(url_for("index"))


@app.route("/admin")
def admin():
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY created_at DESC").fetchall()
    stats = {
        "total":       len(products),
        "categories":  conn.execute("SELECT COUNT(DISTINCT category) FROM products").fetchone()[0],
        "low_stock":   conn.execute("SELECT COUNT(*) FROM products WHERE stock < 5").fetchone()[0],
        "total_value": conn.execute("SELECT COALESCE(SUM(price * stock), 0) FROM products").fetchone()[0],
    }
    conn.close()
    return render_template("admin.html", products=products, stats=stats)


@app.route("/admin/add", methods=["POST"])
def admin_add():
    name        = request.form.get("name", "").strip()
    category    = request.form.get("category", "").strip()
    price_raw   = request.form.get("price", "0")
    stock_raw   = request.form.get("stock", "0")
    image_url   = request.form.get("image_url", "").strip()
    description = request.form.get("description", "").strip()

    if not name or not category:
        flash("Name and category are required.", "error")
        return redirect(url_for("admin"))
    try:
        price = float(price_raw)
        stock = int(stock_raw)
    except ValueError:
        flash("Price and stock must be valid numbers.", "error")
        return redirect(url_for("admin"))

    conn = get_db()
    conn.execute(
        "INSERT INTO products (name, category, price, stock, image_url, description) VALUES (?, ?, ?, ?, ?, ?)",
        (name, category, price, stock, image_url, description)
    )
    conn.commit()
    conn.close()
    flash(f'"{name}" added successfully!', "success")
    return redirect(url_for("admin"))


@app.route("/admin/edit/<int:pid>", methods=["POST"])
def admin_edit(pid):
    name        = request.form.get("name", "").strip()
    category    = request.form.get("category", "").strip()
    image_url   = request.form.get("image_url", "").strip()
    description = request.form.get("description", "").strip()
    try:
        price = float(request.form.get("price", "0"))
        stock = int(request.form.get("stock", "0"))
    except ValueError:
        flash("Price and stock must be valid numbers.", "error")
        return redirect(url_for("admin"))

    conn = get_db()
    conn.execute(
        "UPDATE products SET name=?, category=?, price=?, stock=?, image_url=?, description=? WHERE id=?",
        (name, category, price, stock, image_url, description, pid)
    )
    conn.commit()
    conn.close()
    flash(f'"{name}" updated.', "success")
    return redirect(url_for("admin"))


@app.route("/admin/delete/<int:pid>", methods=["POST"])
def admin_delete(pid):
    conn = get_db()
    row = conn.execute("SELECT name FROM products WHERE id = ?", (pid,)).fetchone()
    if row:
        conn.execute("DELETE FROM products WHERE id = ?", (pid,))
        conn.commit()
        flash(f'"{row["name"]}" deleted.', "success")
    conn.close()
    return redirect(url_for("admin"))


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
