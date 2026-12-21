"""
TellohWeb — Boutique E-commerce (Flask + SQLite)
Développé par Telloh
"""

import os
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tellohweb.db"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "tellohweb-dev-secret-2026")
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024  # 4 Mo max par image

# Configuration admin (personnalisable via variables d'environnement)
ADMIN_USER = os.environ.get("ADMIN_USER", "telloh")
ADMIN_PASSWORD_HASH = generate_password_hash(os.environ.get("ADMIN_PASSWORD", "Telloh2026!"))
ADMIN_LOGIN_PATH = os.environ.get("ADMIN_LOGIN_PATH", "/gestion-telloh/connexion")
if not ADMIN_LOGIN_PATH.startswith("/"):
    ADMIN_LOGIN_PATH = "/" + ADMIN_LOGIN_PATH

MOMO_NUMBER = os.environ.get("MOMO_NUMBER", "67X XX XX XX")
OM_NUMBER = os.environ.get("OM_NUMBER", "69X XX XX XX")

CATEGORIES = [
    {"id": "hitech", "label": "High-Tech", "icon": "💻"},
    {"id": "sports", "label": "Sport & Fitness", "icon": "⚽"},
    {"id": "furniture", "label": "Maison & Bureau", "icon": "🛋️"},
    {"id": "shower", "label": "Bain & Soins", "icon": "🧴"},
    {"id": "gardening", "label": "Jardin", "icon": "🌿"},
]

PAYMENT_METHODS = [
    {
        "id": "cash",
        "label": "Paiement à la réception (Cash)",
        "desc": "Réglez en espèces directement à la livraison.",
    },
    {
        "id": "mtn_momo",
        "label": "MTN Mobile Money (MoMo)",
        "desc": f"Transfert vers le {MOMO_NUMBER} puis confirmation téléphonique.",
    },
    {
        "id": "orange_money",
        "label": "Orange Money (OM)",
        "desc": f"Transfert vers le {OM_NUMBER} puis confirmation téléphonique.",
    },
    {
        "id": "other",
        "label": "Autre mode de paiement",
        "desc": "Virement bancaire ou arrangement direct avec le vendeur.",
    },
]

ORDER_STATUSES = ["En attente", "Confirmée", "En livraison", "Livrée", "Annulée"]

SEED_PRODUCTS = [
    ("Écouteurs Sans Fil Pro", "hitech", 25000, 18, "", "Réduction de bruit, autonomie 24h et boîtier de charge compact."),
    ("Montre Connectée Sport", "hitech", 32000, 12, "", "Suivi d'activité, notifications appels/messages et étanche."),
    ("Clavier Mécanique Compact", "hitech", 42000, 9, "", "Rétroéclairage sobre et frappe réactive pour coder ou jouer."),
    ("Tapis de Yoga 6mm", "sports", 12000, 22, "", "Matière antidérapante avec sangle de transport incluse."),
    ("Haltères Réglables 20kg", "sports", 48000, 6, "", "Paire d'haltères modulables pour l'entraînement à domicile."),
    ("Corde à Sauter Pro", "sports", 6500, 35, "", "Roulements fluides et câble réglable pour le cardio."),
    ("Chaise de Bureau Ergonomique", "furniture", 75000, 5, "", "Dossier respirant avec soutien lombaire et hauteur réglable."),
    ("Bureau Minimaliste Bois", "furniture", 95000, 4, "", "Surface spacieuse et solide, idéale pour le travail ou les études."),
    ("Gel Douche Verveine 500ml", "shower", 5500, 30, "", "Formule douce et rafraîchissante pour un usage quotidien."),
    ("Lot de Serviettes Bambou", "shower", 14000, 16, "", "Tissu épais, doux et très absorbant."),
    ("Kit Graines Aromatiques", "gardening", 7000, 25, "", "Assortiment facile à planter sur balcon ou en jardin."),
    ("Lampes Solaires Jardin (x4)", "gardening", 18000, 14, "", "Éclairage LED étanche avec recharge solaire automatique."),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_db()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            category    TEXT NOT NULL,
            price       REAL NOT NULL,
            stock       INTEGER NOT NULL DEFAULT 0,
            image_url   TEXT NOT NULL DEFAULT '',
            description TEXT NOT NULL DEFAULT '',
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS orders (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            reference      TEXT UNIQUE NOT NULL,
            customer_name  TEXT NOT NULL,
            phone          TEXT NOT NULL,
            city           TEXT NOT NULL,
            address        TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            payment_phone  TEXT NOT NULL DEFAULT '',
            note           TEXT NOT NULL DEFAULT '',
            total          REAL NOT NULL,
            status         TEXT NOT NULL DEFAULT 'En attente',
            created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id     INTEGER NOT NULL,
            product_id   INTEGER,
            product_name TEXT NOT NULL,
            unit_price   REAL NOT NULL,
            qty          INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
        );
        """
    )
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        conn.executemany(
            "INSERT INTO products (name, category, price, stock, image_url, description) VALUES (?, ?, ?, ?, ?, ?)",
            SEED_PRODUCTS,
        )
    conn.commit()
    conn.close()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_image(file_storage):
    if not file_storage or not file_storage.filename:
        return ""
    if not allowed_file(file_storage.filename):
        raise ValueError("Format d'image non supporté (png, jpg, jpeg ou webp).")
    clean_name = secure_filename(file_storage.filename)
    ext = clean_name.rsplit(".", 1)[1].lower()
    unique_name = f"prod_{secrets.token_hex(6)}.{ext}"
    file_storage.save(UPLOAD_DIR / unique_name)
    return f"/static/uploads/{unique_name}"


def get_cart():
    return session.get("cart", {})


def save_cart(cart):
    session["cart"] = cart
    session.modified = True


def build_cart_summary(conn):
    items = []
    subtotal = 0.0
    for pid_str, entry in get_cart().items():
        row = conn.execute("SELECT * FROM products WHERE id = ?", (pid_str,)).fetchone()
        if not row:
            continue
        qty = min(max(int(entry.get("qty", 1)), 1), max(int(row["stock"]), 1))
        line_total = float(row["price"]) * qty
        subtotal += line_total
        items.append(
            {
                "id": row["id"],
                "name": row["name"],
                "category": row["category"],
                "price": float(row["price"]),
                "stock": int(row["stock"]),
                "qty": qty,
                "image_url": row["image_url"],
                "line_total": line_total,
            }
        )
    return items, subtotal


def category_map():
    return {c["id"]: c for c in CATEGORIES}


def payment_label(method_id):
    for m in PAYMENT_METHODS:
        if m["id"] == method_id:
            return m["label"]
    return method_id


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            abort(404)
        return view(*args, **kwargs)

    return wrapped


@app.template_filter("fcfa")
def format_fcfa(value):
    try:
        return f"{int(round(float(value))):,}".replace(",", " ") + " FCFA"
    except (ValueError, TypeError):
        return "0 FCFA"


@app.context_processor
def inject_globals():
    return {
        "categories": CATEGORIES,
        "cat_map": category_map(),
        "cart_count": sum(int(i.get("qty", 0)) for i in get_cart().values()),
        "payment_label": payment_label,
    }


# ---------------------------------------------------------
# Routes publiques (Boutique)
# ---------------------------------------------------------


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    cat = request.args.get("cat", "").strip()
    sort = request.args.get("sort", "newest").strip()

    sql = "SELECT * FROM products WHERE 1=1"
    params = []
    if cat and cat in category_map():
        sql += " AND category = ?"
        params.append(cat)
    if q:
        sql += " AND (name LIKE ? OR description LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%"])

    if sort == "price_asc":
        sql += " ORDER BY price ASC"
    elif sort == "price_desc":
        sql += " ORDER BY price DESC"
    else:
        sql += " ORDER BY id DESC"

    conn = get_db()
    products = conn.execute(sql, params).fetchall()
    total_products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    in_stock_count = conn.execute("SELECT COUNT(*) FROM products WHERE stock > 0").fetchone()[0]
    conn.close()

    return render_template(
        "index.html",
        products=products,
        q=q,
        active_cat=cat,
        sort=sort,
        total_products=total_products,
        in_stock_count=in_stock_count,
    )


@app.route("/produit/<int:pid>")
def product_detail(pid):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    if not product:
        conn.close()
        abort(404)
    related = conn.execute(
        "SELECT * FROM products WHERE category = ? AND id != ? ORDER BY id DESC LIMIT 4",
        (product["category"], pid),
    ).fetchall()
    conn.close()
    return render_template("product.html", product=product, related=related)


@app.route("/panier")
def cart_view():
    conn = get_db()
    items, subtotal = build_cart_summary(conn)
    conn.close()
    return render_template("cart.html", items=items, subtotal=subtotal)


@app.route("/panier/ajouter/<int:pid>", methods=["POST"])
def cart_add(pid):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    conn.close()
    if not product or product["stock"] <= 0:
        flash("Ce produit est indisponible pour le moment.", "error")
        return redirect(request.referrer or url_for("index"))

    try:
        qty = max(1, int(request.form.get("qty", 1)))
    except ValueError:
        qty = 1

    cart = get_cart()
    key = str(pid)
    new_qty = cart.get(key, {}).get("qty", 0) + qty
    cart[key] = {"qty": min(new_qty, int(product["stock"]))}
    save_cart(cart)
    flash(f'« {product["name"]} » ajouté au panier.', "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/panier/modifier/<int:pid>", methods=["POST"])
def cart_update(pid):
    try:
        qty = int(request.form.get("qty", 1))
    except ValueError:
        qty = 1
    cart = get_cart()
    key = str(pid)
    if key in cart:
        if qty <= 0:
            del cart[key]
        else:
            conn = get_db()
            row = conn.execute("SELECT stock FROM products WHERE id = ?", (pid,)).fetchone()
            conn.close()
            if row:
                cart[key]["qty"] = min(qty, int(row["stock"]))
        save_cart(cart)
    return redirect(url_for("cart_view"))


@app.route("/panier/retirer/<int:pid>", methods=["POST"])
def cart_remove(pid):
    cart = get_cart()
    cart.pop(str(pid), None)
    save_cart(cart)
    flash("Article retiré du panier.", "success")
    return redirect(url_for("cart_view"))


@app.route("/panier/vider", methods=["POST"])
def cart_clear():
    save_cart({})
    flash("Panier vidé.", "success")
    return redirect(url_for("cart_view"))


@app.route("/commande", methods=["GET", "POST"])
def checkout():
    conn = get_db()
    items, total = build_cart_summary(conn)
    if not items:
        conn.close()
        flash("Votre panier est vide.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        address = request.form.get("address", "").strip()
        payment_method = request.form.get("payment_method", "cash").strip()
        payment_phone = request.form.get("payment_phone", "").strip()
        note = request.form.get("note", "").strip()

        valid_methods = {m["id"] for m in PAYMENT_METHODS}
        if not customer_name or not phone or not city or not address:
            conn.close()
            flash("Merci de remplir votre nom, téléphone, ville et quartier/adresse.", "error")
            return render_template("checkout.html", items=items, total=total, payment_methods=PAYMENT_METHODS)

        if payment_method not in valid_methods:
            payment_method = "cash"

        if payment_method in ("mtn_momo", "orange_money") and not payment_phone:
            conn.close()
            flash("Indiquez le numéro Mobile Money utilisé pour le paiement.", "error")
            return render_template("checkout.html", items=items, total=total, payment_methods=PAYMENT_METHODS)

        ref = f"TW-{secrets.token_hex(3).upper()}"
        cur = conn.execute(
            """
            INSERT INTO orders (
                reference, customer_name, phone, city, address,
                payment_method, payment_phone, note, total, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'En attente')
            """,
            (ref, customer_name, phone, city, address, payment_method, payment_phone, note, total),
        )
        order_id = cur.lastrowid

        for item in items:
            conn.execute(
                """
                INSERT INTO order_items (order_id, product_id, product_name, unit_price, qty)
                VALUES (?, ?, ?, ?, ?)
                """,
                (order_id, item["id"], item["name"], item["price"], item["qty"]),
            )
            conn.execute(
                "UPDATE products SET stock = MAX(stock - ?, 0) WHERE id = ?",
                (item["qty"], item["id"]),
            )

        conn.commit()
        conn.close()
        save_cart({})
        return render_template(
            "order_success.html",
            ref=ref,
            customer_name=customer_name,
            payment_method=payment_method,
            payment_phone=payment_phone,
            total=total,
            momo_number=MOMO_NUMBER,
            om_number=OM_NUMBER,
        )

    conn.close()
    return render_template("checkout.html", items=items, total=total, payment_methods=PAYMENT_METHODS)


# ---------------------------------------------------------
# Routes Admin cachées et protégées
# ---------------------------------------------------------


@app.route(ADMIN_LOGIN_PATH, methods=["GET", "POST"])
def admin_login():
    if session.get("is_admin"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == ADMIN_USER and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session["is_admin"] = True
            flash("Connexion administrateur réussie.", "success")
            return redirect(url_for("admin_dashboard"))
        flash("Identifiant ou mot de passe incorrect.", "error")

    return render_template("admin_login.html")


@app.route("/gestion-telloh/deconnexion", methods=["POST"])
@admin_required
def admin_logout():
    session.pop("is_admin", None)
    flash("Vous êtes déconnecté de l'administration.", "success")
    return redirect(url_for("index"))


@app.route("/gestion-telloh")
@admin_required
def admin_dashboard():
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    orders_rows = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 30").fetchall()
    orders = []
    for o in orders_rows:
        o_dict = dict(o)
        o_dict["items"] = conn.execute(
            "SELECT product_name, unit_price, qty FROM order_items WHERE order_id = ?", (o["id"],)
        ).fetchall()
        orders.append(o_dict)

    stats = {
        "total_products": len(products),
        "low_stock": conn.execute("SELECT COUNT(*) FROM products WHERE stock < 5").fetchone()[0],
        "orders_count": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        "revenue": conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM orders WHERE status != 'Annulée'"
        ).fetchone()[0],
    }
    conn.close()
    return render_template(
        "admin.html",
        products=products,
        orders=orders,
        stats=stats,
        order_statuses=ORDER_STATUSES,
    )


@app.route("/gestion-telloh/produit/ajouter", methods=["POST"])
@admin_required
def admin_add_product():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    image_url = request.form.get("image_url", "").strip()

    if not name or category not in category_map():
        flash("Le nom et une catégorie valide sont requis.", "error")
        return redirect(url_for("admin_dashboard"))

    try:
        price = max(0.0, float(request.form.get("price", "0")))
        stock = max(0, int(request.form.get("stock", "0")))
    except ValueError:
        flash("Prix et stock doivent être des nombres valides.", "error")
        return redirect(url_for("admin_dashboard"))

    uploaded = request.files.get("image_file")
    if uploaded and uploaded.filename:
        try:
            image_url = save_uploaded_image(uploaded)
        except ValueError as err:
            flash(str(err), "error")
            return redirect(url_for("admin_dashboard"))

    conn = get_db()
    conn.execute(
        "INSERT INTO products (name, category, price, stock, image_url, description) VALUES (?, ?, ?, ?, ?, ?)",
        (name, category, price, stock, image_url, description),
    )
    conn.commit()
    conn.close()
    flash(f'Produit « {name} » ajouté avec succès.', "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/gestion-telloh/produit/<int:pid>/modifier", methods=["POST"])
@admin_required
def admin_edit_product(pid):
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    image_url = request.form.get("image_url", "").strip()

    if not name or category not in category_map():
        flash("Nom ou catégorie invalide.", "error")
        return redirect(url_for("admin_dashboard"))

    try:
        price = max(0.0, float(request.form.get("price", "0")))
        stock = max(0, int(request.form.get("stock", "0")))
    except ValueError:
        flash("Prix et stock invalides.", "error")
        return redirect(url_for("admin_dashboard"))

    conn = get_db()
    current = conn.execute("SELECT image_url FROM products WHERE id = ?", (pid,)).fetchone()
    if not current:
        conn.close()
        abort(404)

    final_img = image_url if image_url else current["image_url"]
    uploaded = request.files.get("image_file")
    if uploaded and uploaded.filename:
        try:
            final_img = save_uploaded_image(uploaded)
        except ValueError as err:
            conn.close()
            flash(str(err), "error")
            return redirect(url_for("admin_dashboard"))

    conn.execute(
        "UPDATE products SET name=?, category=?, price=?, stock=?, image_url=?, description=? WHERE id=?",
        (name, category, price, stock, final_img, description, pid),
    )
    conn.commit()
    conn.close()
    flash(f'Produit « {name} » mis à jour.', "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/gestion-telloh/produit/<int:pid>/supprimer", methods=["POST"])
@admin_required
def admin_delete_product(pid):
    conn = get_db()
    row = conn.execute("SELECT name FROM products WHERE id = ?", (pid,)).fetchone()
    if row:
        conn.execute("DELETE FROM products WHERE id = ?", (pid,))
        conn.commit()
        flash(f'Produit « {row["name"]} » supprimé.', "success")
    conn.close()
    return redirect(url_for("admin_dashboard"))


@app.route("/gestion-telloh/commande/<int:oid>/statut", methods=["POST"])
@admin_required
def admin_update_order_status(oid):
    status = request.form.get("status", "").strip()
    if status not in ORDER_STATUSES:
        flash("Statut invalide.", "error")
        return redirect(url_for("admin_dashboard"))
    conn = get_db()
    conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status, oid))
    conn.commit()
    conn.close()
    flash("Statut de la commande mis à jour.", "success")
    return redirect(url_for("admin_dashboard"))


# Initialise la base automatiquement au chargement
init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
