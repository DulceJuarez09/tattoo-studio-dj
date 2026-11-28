import sqlite3
from flask import Flask, redirect, render_template, request, session

app = Flask(__name__)
# Clave secreta para mantener la sesión activa cuando entro al sistema
app.secret_key = "clave_tattoo_studio"


# Creo la base de datos y las tablas si aún no existen
def iniciar_sqlite():
    conexion = sqlite3.connect("database.db")
    cursor = conexion.cursor()

    # Tabla de usuarios para controlar el acceso al panel
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            contrasena TEXT NOT NULL
        )
    """)

    # Inserto el usuario inicial solo si la tabla está vacía
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO usuarios (usuario, contrasena) VALUES (?, ?)",
            ("tatuador", "1234")
        )

    # Tabla principal donde guardo todas las citas del estudio
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            zona_idea TEXT NOT NULL,
            fecha TEXT NOT NULL,
            precio REAL NOT NULL
        )
    """)

    conexion.commit()
    conexion.close()


# Función para conectarme a la base de datos
def obtener_conexion():
    conexion = sqlite3.connect("database.db")
    conexion.row_factory = sqlite3.Row
    return conexion


# Página principal del estudio
@app.route("/")
def index():
    return render_template("index.html")


# Inicio de sesión para entrar a administrar citas
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario_ingresado = request.form["usuario"]
        contrasena_ingresada = request.form["contrasena"]

        conexion = obtener_conexion()
        usuario = conexion.execute(
            "SELECT * FROM usuarios WHERE usuario = ? AND contrasena = ?",
            (usuario_ingresado, contrasena_ingresada)
        ).fetchone()
        conexion.close()

        # Si los datos son correctos, guardo la sesión y abro /citas
        if usuario:
            session["usuario"] = usuario["usuario"]
            return redirect("/citas")
        else:
            error = "Usuario o contraseña incorrectos"

    return render_template("login.html", error=error)


# Cierro sesión y regreso a la página principal
@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect("/")


# Panel de citas: muestra la tabla y guarda citas nuevas
@app.route("/citas", methods=["GET", "POST"])
def citas():
    # Si no ha iniciado sesión, lo mando a /login
    if "usuario" not in session:
        return redirect("/login")

    conexion = obtener_conexion()

    # Guardo la cita nueva cuando envían el formulario
    if request.method == "POST":
        cliente = request.form["cliente"]
        zona_idea = request.form["zona_idea"]
        fecha = request.form["fecha"]
        precio = request.form["precio"]

        conexion.execute(
            "INSERT INTO citas (cliente, zona_idea, fecha, precio) VALUES (?, ?, ?, ?)",
            (cliente, zona_idea, fecha, precio)
        )
        conexion.commit()
        conexion.close()
        return redirect("/citas")

    # Consulto las citas guardadas para mostrarlas en la tabla
    lista_citas = conexion.execute("SELECT * FROM citas ORDER BY id DESC").fetchall()
    conexion.close()
    return render_template("citas.html", citas=lista_citas)


# Edita una cita existente por su id
@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    if "usuario" not in session:
        return redirect("/login")

    conexion = obtener_conexion()

    # Actualizo los datos de la cita en la base de datos
    if request.method == "POST":
        cliente = request.form["cliente"]
        zona_idea = request.form["zona_idea"]
        fecha = request.form["fecha"]
        precio = request.form["precio"]

        conexion.execute(
            "UPDATE citas SET cliente = ?, zona_idea = ?, fecha = ?, precio = ? WHERE id = ?",
            (cliente, zona_idea, fecha, precio, id)
        )
        conexion.commit()
        conexion.close()
        return redirect("/citas")

    # Cargo los datos actuales de la cita para editarlos
    cita = conexion.execute("SELECT * FROM citas WHERE id = ?", (id,)).fetchone()
    conexion.close()
    return render_template("editar.html", cita=cita)


# Elimina una cita de la base de datos por su id
@app.route("/eliminar/<int:id>")
def eliminar(id):
    if "usuario" not in session:
        return redirect("/login")

    conexion = obtener_conexion()
    conexion.execute("DELETE FROM citas WHERE id = ?", (id,))
    conexion.commit()
    conexion.close()
    return redirect("/citas")


# Preparo SQLite y arranco el servidor de Flask
if __name__ == "__main__":
    iniciar_sqlite()
    app.run(debug=True)