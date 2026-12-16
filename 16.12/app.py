from flask import Flask, render_template, request, redirect, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "change-this-key"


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


# === ОБНОВЛЁННЫЙ МАРШРУТ: ПОИСК И ФИЛЬТРАЦИЯ ===
@app.route("/applications")
def show_applications():
    # Получаем параметры из адресной строки
    search = request.args.get("search", "").strip()
    direction = request.args.get("direction", "")
    age_filter = request.args.get("age_filter", "")  # Доп. задание: фильтр по возрасту
    sort = request.args.get("sort", "new")

    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Базовый SQL-запрос
    sql = "SELECT * FROM applications WHERE 1=1"
    params = []

    # Поиск по имени (частичное совпадение)
    if search:
        sql += " AND name LIKE ?"
        params.append("%" + search + "%")

    # Фильтр по направлению
    if direction:
        sql += " AND direction = ?"
        params.append(direction)

    # Доп. задание: фильтр по возрасту
    if age_filter == "under18":
        sql += " AND age < 18"
    elif age_filter == "18plus":
        sql += " AND age >= 18"

    # Сортировка
    if sort == "old":
        sql += " ORDER BY id ASC"
    else:
        sql += " ORDER BY id DESC"

    cursor.execute(sql, params)
    applications = cursor.fetchall()
    conn.close()

    total = len(applications)

    return render_template(
        "applications.html",
        applications=applications,
        search=search,
        direction=direction,
        age_filter=age_filter,
        sort=sort,
        total=total
    )


@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM applications WHERE id = ?",
        (application_id,)
    )
    conn.commit()
    conn.close()

    flash("Заявка успешно удалена!")
    return redirect("/applications")


@app.route("/edit/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("username", "").strip()
        age_raw = request.form.get("age", "")
        direction = request.form.get("direction", "")
        goal = request.form.get("goal", "").strip()

        errors = []
        if not name:
            errors.append("Имя не может быть пустым.")
        try:
            age = int(age_raw)
            if age < 14 or age > 100:
                errors.append("Возраст должен быть от 14 до 100.")
        except ValueError:
            errors.append("Возраст должен быть числом.")
            age = None
        if len(goal) < 5:
            errors.append("Цель должна содержать не менее 5 символов.")

        if errors:
            for err in errors:
                flash(err)
            conn.close()
            return redirect(f"/edit/{application_id}")

        cursor.execute(
            """UPDATE applications
               SET name = ?, age = ?, direction = ?, goal = ?
               WHERE id = ?""",
            (name, age, direction, goal, application_id)
        )
        conn.commit()
        conn.close()

        flash("Заявка успешно обновлена!")
        return redirect("/applications")

    cursor.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,)
    )
    application = cursor.fetchone()
    conn.close()

    if application is None:
        return "Заявка не найдена", 404

    return render_template("edit.html", application=application)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)