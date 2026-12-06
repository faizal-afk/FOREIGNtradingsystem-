"""
GlobalTrade AI Pro - AI powered international marketplace with
Autoencoder + DNN based fraud detection.

Run:   python app.py        then open http://127.0.0.1:5000
"""
import json
import os
import sqlite3
from datetime import datetime, timedelta
from functools import wraps

from flask import (Flask, abort, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import seed as seed_module
from database import close_db, connect, get_db, init_db
from fraud.detector import FraudDetector
from fraud.train import MANUAL_REVIEW_THRESHOLD
from recommender import Recommender

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-in-production")
app.teardown_appcontext(close_db)

# ------------------------------------------------------------------ startup
init_db()
detector = FraudDetector()          # loads models (trains them on first run)

_conn = connect()
if _conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
    seed_module.seed(_conn, detector)
recommender = Recommender([dict(r) for r in _conn.execute("SELECT * FROM products")])
_conn.close()


# ------------------------------------------------------------------ helpers
def inr(value):
    """Indian digit grouping: 1234567 -> Rs 12,34,567"""
    v = int(round(value or 0))
    s = str(abs(v))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return ("-" if v < 0 else "") + "₹" + s


app.jinja_env.filters["inr"] = inr
app.jinja_env.filters["fromjson"] = json.loads


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    if "user" not in g:
        g.user = get_db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    return g.user


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not current_user():
            flash("Please login first.", "warn")
            return redirect(url_for("login", next=request.path))
        return f(*a, **kw)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        user = current_user()
        if not user:
            return redirect(url_for("login", next=request.path))
        if user["role"] != "admin":
            abort(403)
        return f(*a, **kw)
    return wrapper


@app.context_processor
def inject():
    cart = session.get("cart", {})
    return {"user": current_user(), "cart_count": sum(cart.values()),
            "threshold": MANUAL_REVIEW_THRESHOLD}


def get_cart_items(db):
    cart = session.get("cart", {})
    items, total, qty = [], 0, 0
    for pid, q in cart.items():
        p = db.execute("SELECT * FROM products WHERE id=?", (int(pid),)).fetchone()
        if p:
            items.append({"product": p, "quantity": q, "subtotal": p["price"] * q})
            total += p["price"] * q
            qty += q
    return items, total, qty


# ------------------------------------------------------------------ shop pages
@app.route("/")
def home():
    db = get_db()
    featured = db.execute("SELECT * FROM products ORDER BY reviews DESC LIMIT 4").fetchall()
    stats = {
        "products": db.execute("SELECT COUNT(*) FROM products").fetchone()[0],
        "countries": db.execute("SELECT COUNT(DISTINCT country) FROM products").fetchone()[0],
    }
    return render_template("home.html", featured=featured, stats=stats)


@app.route("/products")
def products():
    db = get_db()
    q = request.args.get("q", "").strip()
    country = request.args.get("country", "")
    category = request.args.get("category", "")
    sql, args = "SELECT * FROM products WHERE 1=1", []
    if q:
        sql += " AND (name LIKE ? OR brand LIKE ? OR country LIKE ?)"
        args += [f"%{q}%"] * 3
    if country:
        sql += " AND country=?"
        args.append(country)
    if category:
        sql += " AND category=?"
        args.append(category)
    rows = db.execute(sql + " ORDER BY reviews DESC", args).fetchall()
    countries = [r[0] for r in db.execute("SELECT DISTINCT country FROM products ORDER BY country")]
    categories = [r[0] for r in db.execute("SELECT DISTINCT category FROM products ORDER BY category")]
    return render_template("products.html", products=rows, countries=countries, categories=categories,
                           q=q, country=country, category=category)


@app.route("/product/<int:pid>")
def product_detail(pid):
    db = get_db()
    p = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    if not p:
        abort(404)
    viewed = session.get("viewed", [])
    if pid not in viewed:
        viewed = (viewed + [pid])[-10:]
        session["viewed"] = viewed
    similar = recommender.similar(pid, 4)
    return render_template("product_detail.html", p=p, features=p["features"].split("|"), similar=similar)


@app.route("/compare")
def compare():
    db = get_db()
    ids = [int(i) for i in request.args.getlist("ids") if i.isdigit()][:3]
    selected = [db.execute("SELECT * FROM products WHERE id=?", (i,)).fetchone() for i in ids]
    selected = [s for s in selected if s]
    all_products = db.execute("SELECT id, name FROM products ORDER BY name").fetchall()
    return render_template("compare.html", selected=selected, all_products=all_products, ids=ids)


@app.route("/recommend")
def recommend():
    """AI recommendations from cart + viewed products + past orders."""
    db = get_db()
    history = list(session.get("viewed", [])) + [int(k) for k in session.get("cart", {})]
    user = current_user()
    if user:
        history += [r[0] for r in db.execute(
            "SELECT oi.product_id FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE o.user_id=?",
            (user["id"],))]
    recs = recommender.for_history(history, 6)
    based_on = bool(history)
    if not recs:
        recs = db.execute("SELECT * FROM products ORDER BY rating DESC, reviews DESC LIMIT 6").fetchall()
    return render_template("recommend.html", recs=recs, based_on=based_on)


# ------------------------------------------------------------------ cart
@app.route("/cart")
def cart():
    items, total, qty = get_cart_items(get_db())
    return render_template("cart.html", items=items, total=total, qty=qty)


@app.route("/cart/add/<int:pid>", methods=["POST"])
def cart_add(pid):
    db = get_db()
    if not db.execute("SELECT 1 FROM products WHERE id=?", (pid,)).fetchone():
        abort(404)
    try:
        qty = max(1, min(int(request.form.get("quantity", 1)), 100))
    except ValueError:
        qty = 1
    cart = session.get("cart", {})
    cart[str(pid)] = min(cart.get(str(pid), 0) + qty, 100)
    session["cart"] = cart
    if request.form.get("buy_now"):
        return redirect(url_for("checkout"))
    flash("Added to cart.", "ok")
    return redirect(request.referrer or url_for("cart"))


@app.route("/cart/update/<int:pid>", methods=["POST"])
def cart_update(pid):
    cart = session.get("cart", {})
    try:
        qty = int(request.form.get("quantity", 1))
    except ValueError:
        qty = 1
    if qty <= 0:
        cart.pop(str(pid), None)
    else:
        cart[str(pid)] = min(qty, 100)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:pid>", methods=["POST"])
def cart_remove(pid):
    cart = session.get("cart", {})
    cart.pop(str(pid), None)
    session["cart"] = cart
    return redirect(url_for("cart"))


# ------------------------------------------------------------------ checkout + fraud check
@app.route("/checkout")
@login_required
def checkout():
    items, total, qty = get_cart_items(get_db())
    if not items:
        flash("Your cart is empty.", "warn")
        return redirect(url_for("products"))
    return render_template("checkout.html", items=items, total=total, qty=qty)


@app.route("/checkout/place", methods=["POST"])
@login_required
def place_order():
    db = get_db()
    user = current_user()
    items, total, qty = get_cart_items(db)
    if not items:
        return redirect(url_for("products"))
    address = request.form.get("address", "").strip() or "Not provided"

    # ---- Step 1: Transaction data collection
    age_days = max(0, (datetime.now() - datetime.fromisoformat(user["created_at"])).days)
    since = (datetime.now() - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
    freq = db.execute("SELECT COUNT(*) FROM orders WHERE user_id=? AND created_at>=?",
                      (user["id"], since)).fetchone()[0]

    # ---- Steps 2-4: Autoencoder + DNN -> risk score
    res = detector.predict(total, qty, age_days, freq)

    # ---- Prevention action (current app: risk >= 55 goes to admin review)
    status = "pending_review" if res["needs_review"] else "approved"
    cur = db.execute(
        "INSERT INTO orders (user_id,total,quantity,account_age_days,orders_last_24h,anomaly_score,dnn_score,"
        "risk_score,action,reasons,status,address,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (user["id"], total, qty, age_days, freq, res["anomaly_score"], res["dnn_score"], res["risk_score"],
         res["action"], json.dumps(res["reasons"]), status, address, now_str()))
    oid = cur.lastrowid
    txn = f"TXN{7000 + oid}"
    db.execute("UPDATE orders SET txn_id=? WHERE id=?", (txn, oid))
    for it in items:
        db.execute("INSERT INTO order_items (order_id,product_id,quantity,price) VALUES (?,?,?,?)",
                   (oid, it["product"]["id"], it["quantity"], it["product"]["price"]))
    db.commit()
    session["cart"] = {}
    return redirect(url_for("order_analysis", txn=txn))


@app.route("/order/<txn>/analysis")
@login_required
def order_analysis(txn):
    return render_order(txn, "analysis.html")


@app.route("/order/<txn>")
@login_required
def order_detail(txn):
    return render_order(txn, "order_detail.html")


def render_order(txn, template):
    db = get_db()
    order = db.execute("SELECT * FROM orders WHERE txn_id=?", (txn,)).fetchone()
    if not order:
        abort(404)
    user = current_user()
    if order["user_id"] != user["id"] and user["role"] != "admin":
        abort(403)
    items = db.execute("SELECT oi.*, p.name, p.emoji FROM order_items oi JOIN products p ON p.id=oi.product_id "
                       "WHERE oi.order_id=?", (order["id"],)).fetchall()
    return render_template(template, order=order, items=items, reasons=json.loads(order["reasons"]))


@app.route("/orders")
@login_required
def orders():
    rows = get_db().execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (current_user()["id"],)).fetchall()
    return render_template("orders.html", orders=rows)


@app.route("/api/predict", methods=["POST"])
@login_required
def api_predict():
    """JSON API: {"amount":..,"quantity":..,"account_age_days":..,"orders_last_24h":..}"""
    d = request.get_json(silent=True) or {}
    try:
        res = detector.predict(float(d["amount"]), float(d["quantity"]),
                               float(d["account_age_days"]), float(d["orders_last_24h"]))
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "send amount, quantity, account_age_days, orders_last_24h as numbers"}), 400
    return jsonify(res)


# ------------------------------------------------------------------ auth
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if len(username) < 3 or "@" not in email or len(password) < 6:
            flash("Username min 3 chars, valid email, password min 6 chars.", "error")
            return render_template("register.html")
        db = get_db()
        try:
            db.execute("INSERT INTO users (username,email,password_hash,role,created_at) VALUES (?,?,?,?,?)",
                       (username, email, generate_password_hash(password), "user", now_str()))
            db.commit()
        except sqlite3.IntegrityError:
            flash("Username or email already exists.", "error")
            return render_template("register.html")
        flash("Account created. Please login.", "ok")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        ident = request.form.get("username", "").strip()
        row = get_db().execute("SELECT * FROM users WHERE username=? OR email=?", (ident, ident.lower())).fetchone()
        if row and check_password_hash(row["password_hash"], request.form.get("password", "")):
            session["user_id"] = row["id"]
            nxt = request.args.get("next", "")
            if not nxt.startswith("/") or nxt.startswith("//"):
                nxt = url_for("admin_dashboard") if row["role"] == "admin" else url_for("home")
            return redirect(nxt)
        flash("Invalid username or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# ------------------------------------------------------------------ admin
@app.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    flagged = db.execute("SELECT COUNT(*) FROM orders WHERE risk_score>=?", (MANUAL_REVIEW_THRESHOLD,)).fetchone()[0]
    pending = db.execute("SELECT COUNT(*) FROM orders WHERE status='pending_review'").fetchone()[0]
    value = db.execute("SELECT COALESCE(SUM(total),0) FROM orders WHERE status!='rejected'").fetchone()[0]
    # last 7 days: normal vs suspicious
    days, normal, susp = [], [], []
    for i in range(6, -1, -1):
        d = (datetime.now() - timedelta(days=i)).date()
        days.append(d.strftime("%a"))
        rows = db.execute("SELECT risk_score FROM orders WHERE date(created_at)=?", (d.isoformat(),)).fetchall()
        normal.append(sum(1 for r in rows if r[0] < MANUAL_REVIEW_THRESHOLD))
        susp.append(sum(1 for r in rows if r[0] >= MANUAL_REVIEW_THRESHOLD))
    latest = db.execute("SELECT o.*, u.username FROM orders o JOIN users u ON u.id=o.user_id "
                        "ORDER BY o.id DESC LIMIT 8").fetchall()
    return render_template("admin/dashboard.html", total=total, flagged=flagged, pending=pending, value=value,
                           accuracy=detector.metrics.get("combined_accuracy", 0), metrics=detector.metrics,
                           chart={"days": days, "normal": normal, "susp": susp}, latest=latest)


@app.route("/admin/transactions")
@admin_required
def admin_transactions():
    rows = get_db().execute("SELECT o.*, u.username FROM orders o JOIN users u ON u.id=o.user_id "
                            "ORDER BY o.id DESC").fetchall()
    return render_template("admin/transactions.html", rows=rows, title="All Transactions", mode="all")


@app.route("/admin/flagged")
@admin_required
def admin_flagged():
    rows = get_db().execute("SELECT o.*, u.username FROM orders o JOIN users u ON u.id=o.user_id "
                            "WHERE o.status='pending_review' ORDER BY o.risk_score DESC").fetchall()
    return render_template("admin/transactions.html", rows=rows, title="Flagged Transactions (Manual Review)",
                           mode="flagged")


@app.route("/admin/transaction/<txn>")
@admin_required
def admin_transaction(txn):
    db = get_db()
    order = db.execute("SELECT o.*, u.username, u.email FROM orders o JOIN users u ON u.id=o.user_id "
                       "WHERE o.txn_id=?", (txn,)).fetchone()
    if not order:
        abort(404)
    items = db.execute("SELECT oi.*, p.name, p.emoji FROM order_items oi JOIN products p ON p.id=oi.product_id "
                       "WHERE oi.order_id=?", (order["id"],)).fetchall()
    return render_template("admin/transaction.html", order=order, items=items,
                           reasons=json.loads(order["reasons"]))


@app.route("/admin/decision/<txn>", methods=["POST"])
@admin_required
def admin_decision(txn):
    decision = request.form.get("decision")
    if decision not in ("approve", "reject"):
        abort(400)
    db = get_db()
    order = db.execute("SELECT * FROM orders WHERE txn_id=?", (txn,)).fetchone()
    if not order:
        abort(404)
    if order["status"] != "pending_review":
        flash("This transaction was already decided.", "warn")
    else:
        db.execute("UPDATE orders SET status=?, decided_by=?, decided_at=? WHERE id=?",
                   ("approved" if decision == "approve" else "rejected", current_user()["username"],
                    now_str(), order["id"]))
        db.commit()
        flash(f"{txn} {decision}d.", "ok")
    return redirect(request.referrer or url_for("admin_flagged"))


@app.route("/admin/users")
@admin_required
def admin_users():
    rows = get_db().execute(
        "SELECT u.*, COUNT(o.id) AS orders, COALESCE(ROUND(AVG(o.risk_score)),0) AS avg_risk "
        "FROM users u LEFT JOIN orders o ON o.user_id=u.id GROUP BY u.id ORDER BY u.id").fetchall()
    return render_template("admin/users.html", rows=rows)


@app.route("/admin/model", methods=["GET", "POST"])
@admin_required
def admin_model():
    if request.method == "POST":
        detector.retrain()
        flash("Models retrained on fresh synthetic data.", "ok")
        return redirect(url_for("admin_model"))
    return render_template("admin/model.html", metrics=detector.metrics)


if __name__ == "__main__":
    app.run(debug=True)
