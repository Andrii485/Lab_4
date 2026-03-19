
import sqlite3
import smtplib
from email.mime.text import MIMEText

DB_PATH = "shop.db"
SMTP_HOST = "smtp.example.com"

def processOrder(userId, cartItems, address):

    total = 0
    order_lines = []
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for item in cartItems:
        product_id = item["product_id"]
        quantity = item["quantity"]
        cursor.execute(
            "SELECT price, stock FROM products WHERE id = " + str(product_id)
        )
        product = cursor.fetchone()
        if product is None:
            conn.close()
            return {"status": "error", "message": f"Product {product_id} not found"}
        price, stock = product
        if stock < quantity:
            conn.close()
            return {"status": "error", "message": f"Not enough stock for product {product_id}"}
        line_total = price * quantity
        total += line_total
        order_lines.append({
            "product_id": product_id,
            "quantity": quantity,
            "price": price,
            "line_total": line_total
        })

    cursor.execute("SELECT discount FROM users WHERE id = ?", (userId,))
    user_data = cursor.fetchone()
    discount = 0
    if user_data and user_data[0]:
        discount = user_data[0]
    discounted_total = total * (1 - discount / 100)

    cursor.execute(
        "INSERT INTO orders (user_id, total, address, status) VALUES (?, ?, ?, ?)",
        (userId, discounted_total, address, "pending")
    )
    order_id = cursor.lastrowid
    for line in order_lines:
        cursor.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
            (order_id, line["product_id"], line["quantity"], line["price"])
        )
    for item in cartItems:
        cursor.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?",
            (item["quantity"], item["product_id"])
        )
    conn.commit()

    cursor.execute("SELECT email, name FROM users WHERE id = ?", (userId,))
    user_info = cursor.fetchone()
    conn.close()

    if user_info:
        user_email, user_name = user_info
        subject = f"Підтвердження замовлення #{order_id}"
        body = f"Шановний(а) {user_name},\n\nВаше замовлення #{order_id} прийнято.\n"
        body += f"Сума: {discounted_total:.2f} грн\nАдреса доставки: {address}\n"
        body += "\nДякуємо за покупку!\nМагазин"
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = "noreply@shop.com"
        msg["To"] = user_email
        try:
            smtp = smtplib.SMTP(SMTP_HOST, 587)
            smtp.sendmail("noreply@shop.com", user_email, msg.as_string())
            smtp.quit()
        except Exception:
            pass

    return {"status": "ok", "order_id": order_id, "total": discounted_total}


def cancelOrder(orderId, userId):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT status, user_id FROM orders WHERE id = ?", (orderId,))
    order = cursor.fetchone()
    if not order:
        conn.close()
        return {"status": "error", "message": "Order not found"}
    if order[1] != userId:
        conn.close()
        return {"status": "error", "message": "Access denied"}
    if order[0] != "pending":
        conn.close()
        return {"status": "error", "message": "Cannot cancel order in status: " + order[0]}
    cursor.execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (orderId,))
    conn.commit()
    conn.close()
    return {"status": "ok"}
