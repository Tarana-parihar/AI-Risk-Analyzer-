from flask import Flask, render_template, request
import sqlite3
import uuid
from datetime import datetime

app = Flask(__name__)

# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("cafe.db")

# ---------------- FOOD MENU ----------------
foods = [
    {"id": 1, "name": "Coffee", "price": 50},
    {"id": 2, "name": "Tea", "price": 30},
    {"id": 3, "name": "Sandwich", "price": 80},
    {"id": 4, "name": "Burger", "price": 120}
]

# ---------------- HOME ----------------
@app.route('/')
def index():
    return render_template("cafe_management_system.html")

# ---------------- LOGIN / REGISTER ----------------
@app.route('/checkout', methods=['POST'])
def checkout():
    page = "login"
    message = ""
    result = foods

    action = request.form.get("action")

    if action == "login":
        u = request.form["username"]
        p = request.form["password"]
        r = request.form["role"]

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=? AND role=?",
            (u, p, r)
        )

        if cur.fetchone():
            return render_template("menu.html", foods=foods)
        else:
            message = "Invalid login"
        con.close()

    elif action == "register":
        u = request.form["username"]
        p = request.form["password"]

        try:
            con = get_db()
            con.execute(
                "INSERT INTO users VALUES (?,?,?)",
                (u, p, "user")
            )
            con.commit()
            message = "Registered successfully! Login now."
        except:
            message = "User already exists!"
        con.close()

    return render_template("cafe_management_system.html", message=message)

# ---------------- PLACE ORDER ----------------
@app.route('/order', methods=['POST'])
def place_order():
    order_id = str(uuid.uuid4())[:8]
    order_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    details = request.form.get("details")
    total = request.form.get("total")

    con = get_db()
    con.execute(
        "INSERT INTO orders VALUES (?,?,?,?,?)",
        (order_id, details, total, "Preparing", order_time)
    )
    con.commit()
    con.close()

    return render_template("track.html", order_id=order_id)

# ---------------- TRACK ORDER ----------------
@app.route('/track', methods=['POST'])
def track():
    order_id = request.form["order_id"]

    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM orders WHERE order_id=?", (order_id,))
    order = cur.fetchone()
    con.close()

    return render_template("track.html", order=order)

# ---------------- MAIN ----------------
app.run(host="127.0.0.1", port=5000, debug=True)