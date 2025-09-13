import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import db, Usuario
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()  # Carga variables del .env

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# Configuración de la base de datos
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

app.config["SQLALCHEMY_DATABASE_URI"] = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Crear tablas si no existen
with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if Usuario.query.filter_by(email=email).first():
            flash("El usuario ya existe", "warning")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(password) # se genera el hash con generate_password_hash
        nuevo = Usuario(email=email, password=hashed_pw)
        db.session.add(nuevo)
        db.session.commit()

        flash("Usuario creado con éxito. Ahora podés iniciar sesión.", "success")
        return redirect(url_for("login"))

    return render_template("register.html") # se pone esta linea aca porque me indica que sino le paso un cuerpo lo toma como get

@app.route("/login", methods=["GET", "POST"]) 
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = Usuario.query.filter_by(email=email).first() # trae al primer usuario que le coincida el email
        if user and check_password_hash(user.password, password): 
            session["user_id"] = user.id
            flash("Bienvenido!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Credenciales inválidas", "error")

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Primero iniciá sesión", "warning")
        return redirect(url_for("login"))
    user = Usuario.query.get(session["user_id"])
    return render_template("dashboard.html", user=user)

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("Sesión cerrada", "info")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
