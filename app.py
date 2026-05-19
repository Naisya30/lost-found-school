from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "lostfound"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ======================
# HOME
# ======================

@app.route("/")
def home():

    search = request.args.get("search")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if search:
        cursor.execute("""
        SELECT * FROM items
        WHERE name LIKE ?
        """, ('%' + search + '%',))
    else:
        cursor.execute("""
        SELECT * FROM items
        ORDER BY id DESC
        """)

    items = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        items=items
    )

# ======================
# LOGIN
# ======================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        nis = request.form["nis"]

        session["user"] = nis

        return redirect("/")

    return render_template("login.html")

# ======================
# LOGOUT
# ======================

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/")

# ======================
# TAMBAH BARANG
# ======================

@app.route("/tambah", methods=["GET", "POST"])
def tambah():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        name = request.form["name"]
        description = request.form["description"]
        location = request.form["location"]
        status = request.form["status"]

        image = request.files["image"]

        filename = ""

        if image:
            filename = image.filename

            image.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO items
        (name, description, location, status, image)
        VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            description,
            location,
            status,
            filename
        ))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("tambah.html")

# ======================
# DELETE
# ======================

@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM items
    WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/")

# ======================
# EDIT
# ======================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        description = request.form["description"]
        location = request.form["location"]
        status = request.form["status"]

        cursor.execute("""
        UPDATE items
        SET
        name=?,
        description=?,
        location=?,
        status=?
        WHERE id=?
        """, (
            name,
            description,
            location,
            status,
            id
        ))

        conn.commit()

        return redirect("/")

    cursor.execute("""
    SELECT * FROM items
    WHERE id=?
    """, (id,))

    item = cursor.fetchone()

    conn.close()

    return render_template(
        "edit.html",
        item=item
    )

# ======================

app.run(
    host="0.0.0.0",
    port=5000,
    debug=True
)