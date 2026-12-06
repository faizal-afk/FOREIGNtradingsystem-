"""Demo data: users, products and a week of sample transactions."""
import json
import random
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

PRODUCTS = [
    # name, brand, country, flag, category, price, old_price, rating, reviews, emoji, description, features
    ("Sony WH-1000XM5 Wireless Headphones", "Sony", "Japan", "🇯🇵", "Audio", 29999, 34999, 4.8, 2300, "🎧",
     "Industry-leading noise cancelling over-ear headphones with premium sound.",
     "Industry-leading noise cancellation|30-hour battery life|High-resolution audio|Lightweight and comfortable"),
    ("iPhone 15 Pro 256GB", "Apple", "USA", "🇺🇸", "Smartphones", 134900, 149900, 4.9, 5100, "📱",
     "Titanium smartphone with A17 Pro chip and advanced camera system.",
     "A17 Pro chip|48MP main camera|Titanium design|USB-C"),
    ("Nintendo Switch OLED Gaming Console", "Nintendo", "Japan", "🇯🇵", "Gaming", 34500, 39999, 4.8, 1200, "🎮",
     "Hybrid gaming console with a vibrant 7-inch OLED screen.",
     "7-inch OLED screen|Handheld and TV modes|64GB storage|Adjustable stand"),
    ("Samsung Galaxy S24 Ultra", "Samsung", "South Korea", "🇰🇷", "Smartphones", 119999, 129999, 4.9, 3800, "📱",
     "Flagship Android smartphone with built-in S Pen and AI features.",
     "200MP camera|Built-in S Pen|Galaxy AI features|Titanium frame"),
    ("Bose QuietComfort Ultra Headphones", "Bose", "USA", "🇺🇸", "Audio", 34999, 39999, 4.7, 1900, "🎧",
     "Premium wireless headphones with immersive spatial audio.",
     "World-class noise cancellation|Spatial audio|24-hour battery life|Comfortable fit"),
    ("MacBook Air M3 13-inch", "Apple", "USA", "🇺🇸", "Laptops", 114900, 119900, 4.8, 2600, "💻",
     "Thin and light laptop powered by the Apple M3 chip.",
     "Apple M3 chip|18-hour battery life|Liquid Retina display|Fanless design"),
    ("Dell XPS 13 Laptop", "Dell", "USA", "🇺🇸", "Laptops", 99999, 119999, 4.5, 980, "💻",
     "Compact premium Windows laptop with an InfinityEdge display.",
     "Intel Core Ultra processor|13.4-inch InfinityEdge display|Aluminium body|Fast SSD storage"),
    ("Samsung Galaxy Buds2 Pro", "Samsung", "South Korea", "🇰🇷", "Audio", 12999, 17999, 4.5, 2100, "🎧",
     "Compact wireless earbuds with active noise cancellation.",
     "Active noise cancellation|Hi-Fi 24-bit audio|360 audio|IPX7 water resistance"),
    ("Canon EOS R50 Mirrorless Camera", "Canon", "Japan", "🇯🇵", "Cameras", 67995, 74995, 4.6, 640, "📷",
     "Compact mirrorless camera for vlogging and travel photography.",
     "24.2MP sensor|4K video|Eye detection autofocus|Lightweight body"),
    ("Sony PlayStation 5 Slim", "Sony", "Japan", "🇯🇵", "Gaming", 44990, 49990, 4.8, 3300, "🎮",
     "Next-generation gaming console with ultra-fast SSD.",
     "Ultra-fast SSD|4K gaming at 120fps|Ray tracing|DualSense controller"),
    ("Xiaomi 14 5G", "Xiaomi", "China", "🇨🇳", "Smartphones", 69999, 79999, 4.5, 1500, "📱",
     "Compact flagship smartphone with Leica optics.",
     "Leica camera system|Snapdragon 8 Gen 3|Fast 90W charging|AMOLED display"),
    ("Dyson V15 Detect Vacuum Cleaner", "Dyson", "UK", "🇬🇧", "Home", 52900, 62900, 4.6, 870, "🧹",
     "Cordless vacuum with laser dust detection.",
     "Laser dust detection|Powerful suction|60-minute runtime|HEPA filtration"),
    ("Adidas Ultraboost Light Running Shoes", "Adidas", "Germany", "🇩🇪", "Fashion", 14999, 18999, 4.4, 1300, "👟",
     "Lightweight running shoes with responsive cushioning.",
     "Light boost cushioning|Primeknit upper|Continental rubber outsole|Comfortable for daily runs"),
    ("Seiko 5 Sports Automatic Watch", "Seiko", "Japan", "🇯🇵", "Watches", 24999, 28999, 4.6, 760, "⌚",
     "Classic automatic sports watch with day-date display.",
     "Automatic movement|100m water resistance|Day-date display|Stainless steel case"),
    ("Logitech MX Master 3S Wireless Mouse", "Logitech", "Switzerland", "🇨🇭", "Accessories", 9995, 11995, 4.7, 4200, "🖱️",
     "Ergonomic wireless mouse for productivity work.",
     "8000 DPI sensor|Quiet clicks|USB-C fast charging|Multi-device pairing"),
    ("LG C3 55-inch OLED 4K TV", "LG", "South Korea", "🇰🇷", "TVs", 109990, 149990, 4.7, 1100, "📺",
     "Self-lit OLED TV with Dolby Vision and webOS.",
     "OLED evo panel|120Hz refresh rate|Dolby Vision and Atmos|Four HDMI 2.1 ports"),
    ("Casio G-Shock GA-2100 Watch", "Casio", "Japan", "🇯🇵", "Watches", 9995, 11995, 4.7, 2800, "⌚",
     "Tough carbon-core guard watch with slim octagonal design.",
     "Shock resistant|200m water resistance|LED light|Long battery life"),
]

# (username, email, password, role, account age in days)
USERS = [
    ("admin", "admin@globaltrade.ai", "admin123", "admin", 400),
    ("demo", "demo@globaltrade.ai", "demo123", "user", 180),
    ("priya.k", "priya@example.com", "user123", "user", 6),
    ("arun.m", "arun@example.com", "user123", "user", 12),
    ("ravi.s", "ravi@example.com", "user123", "user", 3),
    ("meena.r", "meena@example.com", "user123", "user", 520),
]


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def seed(conn, detector):
    now = datetime.now()
    for u in USERS:
        conn.execute(
            "INSERT INTO users (username,email,password_hash,role,created_at) VALUES (?,?,?,?,?)",
            (u[0], u[1], generate_password_hash(u[2]), u[3], fmt(now - timedelta(days=u[4]))),
        )
    for p in PRODUCTS:
        conn.execute(
            "INSERT INTO products (name,brand,country,flag,category,price,old_price,rating,reviews,emoji,description,features)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", p)
    conn.commit()

    users = {r["username"]: r for r in conn.execute("SELECT * FROM users")}
    prods = [dict(r) for r in conn.execute("SELECT * FROM products")]
    rng = random.Random(7)

    def add_order(user, items, when, freq, force_status=None):
        amount = sum(p["price"] * q for p, q in items)
        qty = sum(q for _, q in items)
        age = max(0, (when - datetime.fromisoformat(user["created_at"])).days)
        res = detector.predict(amount, qty, age, freq)
        if force_status:
            status = force_status
        else:
            status = "pending_review" if res["needs_review"] else "approved"
        cur = conn.execute(
            "INSERT INTO orders (user_id,total,quantity,account_age_days,orders_last_24h,anomaly_score,dnn_score,"
            "risk_score,action,reasons,status,address,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (user["id"], amount, qty, age, freq, res["anomaly_score"], res["dnn_score"], res["risk_score"],
             res["action"], json.dumps(res["reasons"]), status, "Chennai, Tamil Nadu", fmt(when)))
        oid = cur.lastrowid
        conn.execute("UPDATE orders SET txn_id=? WHERE id=?", (f"TXN{7000 + oid}", oid))
        for p, q in items:
            conn.execute("INSERT INTO order_items (order_id,product_id,quantity,price) VALUES (?,?,?,?)",
                         (oid, p["id"], q, p["price"]))

    normal_users = [users["demo"], users["meena.r"]]
    # ~30 normal orders over the last 7 days
    for i in range(30):
        when = now - timedelta(days=rng.randint(0, 6), hours=rng.randint(0, 20), minutes=rng.randint(0, 59))
        items = [(rng.choice(prods), rng.choice([1, 1, 1, 2]))]
        add_order(rng.choice(normal_users), items, when, rng.choice([0, 0, 1]))

    # a few suspicious ones waiting for manual review (as in the dashboard mockup)
    by_name = {p["name"]: p for p in prods}
    laptop = by_name["Dell XPS 13 Laptop"]
    watch = by_name["Casio G-Shock GA-2100 Watch"]
    phone = by_name["Xiaomi 14 5G"]
    add_order(users["priya.k"], [(phone, 8)], now - timedelta(hours=3), 2)
    add_order(users["arun.m"], [(laptop, 5)], now - timedelta(hours=5), 1)
    add_order(users["ravi.s"], [(watch, 10)], now - timedelta(hours=1), 3)
    conn.commit()
