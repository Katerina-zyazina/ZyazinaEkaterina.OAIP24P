from flask import Flask, render_template, request

app = Flask(__name__)

# 1. Создайте список для хранения заявок (хранится в памяти)
applications = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/result", methods=["POST"])
def result():
    # Получаем данные из формы
    name = request.form.get("name")
    age = request.form.get("age")
    direction = request.form.get("direction")
    goal = request.form.get("goal")

    # Простая проверка на заполненность полей
    if name and age and direction and goal:
        # 2. Добавьте заявку в список (после успешной проверки)
        applications.append({
            "name": name,
            "age": age,
            "direction": direction,
            "goal": goal
        })
        return render_template("result.html", name=name, age=age, direction=direction, goal=goal)
    else:
        return "Ошибка: заполните все поля формы. <a href='/'>Вернуться к форме</a>"

# 3. Создайте маршрут для просмотра заявок
@app.route("/applications")
def show_applications():
    return render_template("applications.html", applications=applications)

if __name__ == "__main__":
    app.run(debug=True)