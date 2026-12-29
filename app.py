from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
from decimal import Decimal
from datetime import date

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "inventory_db"
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def query_db(sql, params=(), fetch=True):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    result = cur.fetchall() if fetch else None
    conn.commit()
    cur.close()
    conn.close()
    return result

@app.route("/")
def dashboard():
    stats = query_db("""
        SELECT
          (SELECT COUNT(*) FROM products) AS products,
          (SELECT COALESCE(SUM(quantity),0) FROM products) AS units,
          (SELECT COUNT(*) FROM products WHERE quantity <= reorder_level) AS low_stock,
          (SELECT COALESCE(SUM(quantity * unit_price),0) FROM products) AS stock_value
    """)[0]
    recent = query_db("""
        SELECT m.id, p.name AS product, m.movement_type, m.quantity, m.created_at
        FROM stock_movements m JOIN products p ON p.id=m.product_id
        ORDER BY m.created_at DESC LIMIT 6
    """)
    low_items = query_db("SELECT * FROM products WHERE quantity <= reorder_level ORDER BY quantity ASC LIMIT 5")
    return render_template("dashboard.html", stats=stats, recent=recent, low_items=low_items, active="dashboard")

@app.route("/products", methods=["GET", "POST"])
def products():
    if request.method == "POST":
        name = request.form["name"].strip()
        sku = request.form["sku"].strip()
        category = request.form.get("category", "").strip()
        quantity = int(request.form["quantity"])
        price = Decimal(request.form["unit_price"])
        reorder = int(request.form.get("reorder_level", 5))
        query_db("""INSERT INTO products(name, sku, category, quantity, unit_price, reorder_level)
                    VALUES(%s,%s,%s,%s,%s,%s)""",
                 (name, sku, category, quantity, price, reorder), fetch=False)
        flash("Product added successfully.", "success")
        return redirect(url_for("products"))
    search = request.args.get("q", "").strip()
    if search:
        items = query_db("SELECT * FROM products WHERE name LIKE %s OR sku LIKE %s ORDER BY id DESC",
                         (f"%{search}%", f"%{search}%"))
    else:
        items = query_db("SELECT * FROM products ORDER BY id DESC")
    return render_template("products.html", items=items, search=search, active="products")

@app.route("/products/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    query_db("DELETE FROM products WHERE id=%s", (product_id,), fetch=False)
    flash("Product deleted.", "success")
    return redirect(url_for("products"))

@app.route("/stock", methods=["GET", "POST"])
def stock():
    if request.method == "POST":
        product_id = int(request.form["product_id"])
        movement_type = request.form["movement_type"]
        quantity = int(request.form["quantity"])
        if quantity <= 0:
            flash("Quantity must be greater than zero.", "error")
            return redirect(url_for("stock"))
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT quantity FROM products WHERE id=%s FOR UPDATE", (product_id,))
        product = cur.fetchone()
        if not product:
            cur.close(); conn.close()
            flash("Product not found.", "error")
            return redirect(url_for("stock"))
        if movement_type == "OUT" and product["quantity"] < quantity:
            cur.close(); conn.close()
            flash("Not enough stock available.", "error")
            return redirect(url_for("stock"))
        delta = quantity if movement_type == "IN" else -quantity
        cur.execute("UPDATE products SET quantity=quantity+%s WHERE id=%s", (delta, product_id))
        cur.execute("INSERT INTO stock_movements(product_id,movement_type,quantity) VALUES(%s,%s,%s)",
                    (product_id, movement_type, quantity))
        conn.commit()
        cur.close(); conn.close()
        flash("Stock movement recorded.", "success")
        return redirect(url_for("stock"))
    items = query_db("SELECT id, name, sku, quantity FROM products ORDER BY name")
    movements = query_db("""SELECT m.*, p.name AS product FROM stock_movements m
                            JOIN products p ON p.id=m.product_id ORDER BY m.created_at DESC LIMIT 30""")
    return render_template("stock.html", items=items, movements=movements, active="stock")

@app.route("/suppliers")
def suppliers():
    items = query_db("SELECT * FROM suppliers ORDER BY company_name")
    return render_template("suppliers.html", items=items, active="suppliers")

@app.route("/suppliers/add", methods=["POST"])
def add_supplier():
    query_db("""INSERT INTO suppliers(company_name, contact_name, email, phone)
                VALUES(%s,%s,%s,%s)""",
             (request.form["company_name"], request.form.get("contact_name",""),
              request.form.get("email",""), request.form.get("phone","")), fetch=False)
    flash("Supplier added.", "success")
    return redirect(url_for("suppliers"))

@app.route("/reports")
def reports():
    summary = query_db("""SELECT category, COUNT(*) AS products, SUM(quantity) AS units,
                          SUM(quantity*unit_price) AS value
                          FROM products GROUP BY category ORDER BY value DESC""")
    total = query_db("SELECT COALESCE(SUM(quantity*unit_price),0) AS value FROM products")[0]["value"]
    return render_template("reports.html", summary=summary, total=total, active="reports")

if __name__ == "__main__":
    app.run(debug=True)
