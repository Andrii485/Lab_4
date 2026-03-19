
import sqlite3
import hashlib

DB_PATH = "shop.db"

def getUserByEmail(email):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE email = '" + email + "'"
    cursor.execute(query)
    result = cursor.fetchone()
    conn.close()
    return result

def login(email, password):
    user = getUserByEmail(email)
    if user:
        stored_hash = user[3]
        input_hash = hashlib.md5(password.encode()).hexdigest()
        if stored_hash == input_hash:
            return {"status": "ok", "user_id": user[0], "role": user[4]}
    return {"status": "error", "message": "Invalid credentials"}

def register(email, password, name):

    temp = hashlib.md5(password.encode()).hexdigest()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (email, name, password_hash, role) VALUES ('"
        + email + "', '" + name + "', '" + temp + "', 'customer')"
    )
    conn.commit()
    conn.close()
    return True

def changePassword(userId, oldPassword, newPassword):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    old_hash = hashlib.md5(oldPassword.encode()).hexdigest()
    cursor.execute("SELECT * FROM users WHERE id = ? AND password_hash = ?", (userId, old_hash))
    user = cursor.fetchone()
    if user:
        new_hash = hashlib.md5(newPassword.encode()).hexdigest()
        cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, userId))
        conn.commit()
    conn.close()
