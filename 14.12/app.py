from flask import Flask, render_template, request, redirect, flash
import sqlite3

app = Flask(__name__)
# 4. Секретный ключ нужен для работы flash-сообщений
app.secret_key = "change-this-key"


# 2. Создание таблицы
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


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST"])
def result():
    name = request.form.get("name")
    age = request.form.get("age")
    direction = request.form.get("direction")
    goal = request.form.get("goal")

    if not name or not age or not direction or not goal:
        return "Ошибка: пожалуйста, заполните все поля!"

    try:
        age = int(age)
    except ValueError:
        return "Ошибка: возраст должен быть числом!"

    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal)
    )
    conn.commit()
    conn.close()

    return redirect("/applications")


# 4. Маршрут отображения заявок + подсчёт количества
@app.route("/applications")
def show_applications():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    applications = cursor.fetchall()
    conn.close()

    # Задание 5: считаем количество через len()
    total = len(applications)

    return render_template(
        "applications.html",
        applications=applications,
        total=total
    )


# Задание 2 и 3: маршрут удаления заявки
@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    # ВАЖНО: WHERE id = ? — удаляет только одну запись
    cursor.execute(
        "DELETE FROM applications WHERE id = ?",
        (application_id,)
    )

    conn.commit()
    conn.close()

    # Задание 4: показываем сообщение после удаления
    flash("Заявка успешно удалена!")
    return redirect("/applications")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)