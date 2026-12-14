from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# 2. Функция создания таблицы
def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Маршрут главной страницы с формой
@app.route("/")
def index():
    return render_template("index.html")

# 3. Маршрут обработки и сохранения заявки
@app.route("/result", methods=["POST"])
def result():
    name = request.form.get("name")
    age = request.form.get("age")
    direction = request.form.get("direction")
    goal = request.form.get("goal")

    # Простая проверка данных
    if not name or not age or not direction or not goal:
        return "Ошибка: пожалуйста, заполните все поля!"
    
    try:
        age = int(age)
    except ValueError:
        return "Ошибка: возраст должен быть числом!"

    # Сохранение в SQLite
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal)
    )
    conn.commit()
    conn.close()

    # После успешного сохранения перенаправляем на страницу заявок
    return redirect(url_for('show_applications'))

# 4. Маршрут отображения заявок и статистики
@app.route("/applications")
def show_applications():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row  # Позволяет обращаться к полям по имени
    cursor = conn.cursor()
    
    # Получаем все заявки
    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    applications = cursor.fetchall()

    # --- ДОПОЛНИТЕЛЬНОЕ ЗАДАНИЕ 1: Общее количество ---
    cursor.execute("SELECT COUNT(*) FROM applications")
    total = cursor.fetchone()[0]

    # --- ДОПОЛНИТЕЛЬНОЕ ЗАДАНИЕ 2: Средний возраст ---
    cursor.execute("SELECT AVG(age) FROM applications")
    avg_age_raw = cursor.fetchone()[0]
    # Если заявок нет, AVG вернет None, поэтому делаем проверку
    avg_age = round(avg_age_raw) if avg_age_raw is not None else 0 

    conn.close()

    return render_template("applications.html",
                           applications=applications,
                           total=total,
                           avg_age=avg_age)

# Запуск сервера
if __name__ == "__main__":
    init_db()  # Вызываем создание таблицы перед запуском
    app.run(debug=True)