from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask import session, flash

def init_db():
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    # Таблиця користувачів
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'client'
        )
    ''')
    conn.commit()
    conn.close()

# Виклик функції для створення таблиці
init_db()

app = Flask(__name__)
app.secret_key = "supersecretkey"  # для сесій
# ---------------- РЕЄСТРАЦІЯ ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        role = 'client'  # за замовчуванням всі користувачі — клієнти

        conn = sqlite3.connect('shop.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
                      (username, email, password, role))
            conn.commit()
            flash('Реєстрація пройшла успішно! Ви можете увійти.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Користувач з таким ім’ям або email вже існує.', 'danger')
        finally:
            conn.close()
    return render_template('register.html')

# ---------------- ВХІД ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('shop.db')
        c = conn.cursor()
        c.execute("SELECT id, password, role FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()

        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            session['username'] = username
            session['role'] = user[2]
            flash(f'Вітаємо, {username}!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Неправильне ім’я користувача або пароль.', 'danger')
    return render_template('login.html')

# ---------------- ВИХІД ----------------
@app.route('/logout')
def logout():
    session.clear()
    flash('Ви вийшли з облікового запису.', 'info')
    return redirect(url_for('home'))
# ---------------- ГОЛОВНІ СТОРІНКИ ----------------
@app.route('/', endpoint='home')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ---------------- ВІДГУКИ ----------------
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        message = request.form['message']
        c.execute("INSERT INTO feedback (name, message) VALUES (?, ?)", (name, message))
        conn.commit()
        return redirect(url_for('feedback'))
    c.execute("SELECT * FROM feedback")
    feedbacks = c.fetchall()
    conn.close()
    return render_template('feedback.html', feedbacks=feedbacks)

@app.route('/feedback/delete/<int:id>')
def delete_feedback(id):
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    c.execute("DELETE FROM feedback WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('feedback'))

# ---------------- ТОВАРИ ----------------
@app.route('/products', methods=['GET', 'POST'])
def products():
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        c.execute("INSERT INTO products (name, price) VALUES (?, ?)", (name, price))
        conn.commit()
        return redirect(url_for('products'))
    c.execute("SELECT * FROM products")
    products = c.fetchall()
    conn.close()
    return render_template('products.html', products=products)

@app.route('/products/delete/<int:id>')
def delete_product(id):
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('products'))

# ---------------- ЗАМОВЛЕННЯ ----------------
@app.route('/orders', methods=['GET', 'POST'])
def orders():
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    if request.method == 'POST':
        customer_id = request.form['customer_id']
        status = request.form.get('status', 'new')
        c.execute("INSERT INTO orders (customer_id, status) VALUES (?, ?)", (customer_id, status))
        conn.commit()
        return redirect(url_for('orders'))
    c.execute("SELECT * FROM orders")
    orders = c.fetchall()
    conn.close()
    return render_template('orders.html', orders=orders)

@app.route('/orders/delete/<int:id>')
def delete_order(id):
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    c.execute("DELETE FROM orders WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('orders'))

# ---------------- КЛІЄНТИ (Рівень 2) ----------------
@app.route('/clients', methods=['GET', 'POST'])
def clients():
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        c.execute("INSERT INTO clients (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        return redirect(url_for('clients'))
    c.execute("SELECT * FROM clients")
    clients = c.fetchall()
    conn.close()
    return render_template('clients.html', clients=clients)

@app.route('/clients/delete/<int:id>')
def delete_client(id):
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    c.execute("DELETE FROM clients WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('clients'))

# ---------------- ІСТОРІЯ ЗАМОВЛЕНЬ (Рівень 3) ----------------
@app.route('/my_orders/<int:customer_id>')
def my_orders(customer_id):
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    c.execute("SELECT * FROM orders WHERE customer_id=?", (customer_id,))
    orders = c.fetchall()
    conn.close()
    return render_template('my_orders.html', orders=orders)

# ---------------- ЗАПУСК ----------------
if __name__ == '__main__':
    app.run(debug=True)