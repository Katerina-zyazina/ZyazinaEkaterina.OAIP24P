from flask import Flask, render_template, request

app = Flask(__name__)

# Маршрут для отображения формы
@app.route("/")
def index():
    return render_template("index.html")

# Маршрут для обработки отправленной формы
@app.route("/result", methods=["POST"])
def result():
    # Получаем данные из формы и очищаем их от лишних пробелов по краям
    name = request.form.get("username", "").strip()
    age_text = request.form.get("age", "").strip()
    direction = request.form.get("direction", "")
    goal = request.form.get("goal", "").strip()

    # 1. Проверка имени (не должно быть пустым или состоять только из пробелов)
    if not name:
        return render_template("index.html", error="Введите имя (оно не должно быть пустым).")

    # 2. Проверка цели (не менее 5 символов)
    if len(goal) < 5:
        return render_template("index.html", error="Цель участия должна содержать не менее 5 символов.")

    # 3. Проверка возраста (должен быть числом от 14 до 100)
    try:
        age = int(age_text)
    except ValueError:
        return render_template("index.html", error="Возраст должен быть числом.")

    if age < 14 or age > 100:
        return render_template("index.html", error="Возраст должен быть от 14 до 100 лет.")

    # Если все проверки пройдены, передаем данные на страницу результата
    return render_template(
        "result.html",
        name=name,
        age=age,
        direction=direction,
        goal=goal
    )

if __name__ == "__main__":
    app.run(debug=True)