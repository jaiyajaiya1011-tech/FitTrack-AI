from flask import Flask, render_template, request, redirect, url_for, session
from database import init_db, register_user, login_user, get_user

app = Flask(__name__)
app.secret_key = "fittrack-ai-change-this-before-deployment"

init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    age = request.form.get("age", "").strip()
    gender = request.form.get("gender", "").strip()
    height = request.form.get("height", "").strip()
    weight = request.form.get("weight", "").strip()
    goal = request.form.get("goal", "").strip()
    experience = request.form.get("experience", "").strip()
    password = request.form.get("password", "")

    if not all([name, email, age, gender, height, weight, goal, experience, password]):
        return "Please fill in all fields.", 400

    if "@" not in email or "." not in email:
        return "Please enter a valid email address.", 400

    if len(password) < 8:
        return "Password must contain at least 8 characters.", 400

    try:
        age = int(age)
        height = float(height)
        weight = float(weight)

        if not 13 <= age <= 100:
            return "Age must be between 13 and 100.", 400

        if not 50 <= height <= 250:
            return "Height must be between 50 and 250 cm.", 400

        if not 10 <= weight <= 500:
            return "Weight must be between 10 and 500 kg.", 400

    except ValueError:
        return "Please enter valid age, height and weight.", 400

    if goal not in ["Weight Loss", "Muscle Gain", "General Fitness"]:
        return "Please select a valid fitness goal.", 400

    if experience not in ["Beginner", "Intermediate", "Advanced"]:
        return "Please select a valid experience level.", 400

    user_id = register_user(
        name, age, gender, height, weight,
        goal, experience, password, email
    )

    if user_id is None:
        return "This email may already be registered. Please log in.", 400

    session.clear()
    session["user_id"] = user_id

    return redirect(url_for("dashboard"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if not email or not password:
        return "Please enter an email and password.", 400

    user = login_user(email, password)

    if user:
        session.clear()
        session["user_id"] = user["id"]
        return redirect(url_for("dashboard"))

    demo_name = email.split("@")[0].replace(".", " ").replace("_", " ").title()

    session.clear()
    session["demo_user"] = {
        "id": 0,
        "name": demo_name or "Demo User",
        "age": 21,
        "gender": "Prefer not to say",
        "height": 165.0,
        "weight": 60.0,
        "goal": "General Fitness",
        "experience": "Beginner",
        "email": email
    }

    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    if "demo_user" in session:
        user = session["demo_user"]

    elif "user_id" in session:
        user = get_user(session["user_id"])

        if user is None:
            session.clear()
            return redirect(url_for("home"))

    else:
        return redirect(url_for("login"))

    height_m = user["height"] / 100
    bmi = round(user["weight"] / (height_m ** 2), 1)

    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obesity"

    workout_plans = {
        "Weight Loss": [
            ("Brisk Walking", "20 minutes"),
            ("Bodyweight Squats", "2 sets × 10 reps"),
            ("Wall Push-ups", "2 sets × 10 reps"),
            ("Plank", "2 sets × 15 seconds")
        ],
        "Muscle Gain": [
            ("Bodyweight Squats", "3 sets × 10 reps"),
            ("Wall Push-ups", "3 sets × 10 reps"),
            ("Glute Bridges", "3 sets × 12 reps"),
            ("Plank", "2 sets × 20 seconds")
        ],
        "General Fitness": [
            ("Brisk Walking", "15–20 minutes"),
            ("Bodyweight Squats", "2 sets × 10 reps"),
            ("Wall Push-ups", "2 sets × 10 reps"),
            ("Gentle Stretching", "5–10 minutes")
        ]
    }

    workouts = workout_plans.get(
        user["goal"], workout_plans["General Fitness"]
    )

    return render_template(
        "dashboard.html",
        user=user,
        bmi=bmi,
        category=category,
        workouts=workouts
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
    