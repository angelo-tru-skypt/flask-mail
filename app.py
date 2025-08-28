from flask import Flask, render_template, redirect, request, session, send_file, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import db  # Tu conexión a MySQL
from flask_mail import Mail, Message
import os


app = Flask(__name__)
app.secret_key = "mi_clave_secreta"


app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'tu_correo@gmail.com'  # Cambia por tu correo
app.config['MAIL_PASSWORD'] = 'tu_contraseña_de_app '        # Contraseña de app de Gmail
app.config['MAIL_DEFAULT_SENDER'] = 'tu_correo@gmail.com'

mail = Mail(app)


@app.route("/", methods=["GET", "POST"])
def send_email():
    errors = {}
    success = None

    if "email" not in session:
        return redirect("/login")

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        # Validaciones
        if not name or len(name) < 2 or len(name) > 50 or not all(c.isalpha() or c.isspace() for c in name):
            errors['name'] = "Ingrese un nombre válido (solo letras, mínimo 2 caracteres)."
        if not email or not (len(email) <= 100 and "@" in email and "." in email):
            errors['email'] = "Ingrese un correo electrónico válido."
        if not message or len(message) < 10 or len(message) > 500:
            errors['message'] = "El mensaje debe tener entre 10 y 500 caracteres."

        if not errors:
            try:
                msg = Message(
                    subject=f"Nuevo mensaje de contacto de {name}",
                    recipients=['tu_correo@gmail.com', email],  # Envía a ti y al usuario
                    body=f"Nombre: {name}\nEmail: {email}\nMensaje:\n{message}"
                )
                mail.send(msg)
                success = "¡Mensaje enviado correctamente!"
            except Exception as e:
                errors['email'] = f"Error al enviar el correo: {str(e)}"

    return render_template("index.html", errors=errors, success=success)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        hash_password = generate_password_hash(password)

        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO users(username, email, password) VALUES(%s, %s, %s)",
            (username, email, hash_password)
        )
        db.commit()
        cursor.close()

        return redirect("/login")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cursor = db.cursor()
        cursor.execute("SELECT username, email, password FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()

        # user = (username, email, password_hash)
        if user and check_password_hash(user[2], password):
            session["email"] = email
            session["username"] = user[0]
            return redirect("/")
        else:
            flash("Correo o contraseña incorrectos", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("email", None)
    session.pop("username", None)
    return redirect("/login")


@app.route("/download")
def download():
    if "email" not in session:
        return redirect("/login")

    file_path = os.path.join(app.root_path, "static", "meguru.png")
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return "Archivo no encontrado", 404

# ---------------------
# Ejecutar servidor
# ---------------------
if __name__ == "__main__":
    app.run(debug=True)
