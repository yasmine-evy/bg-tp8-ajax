import os

import mysql.connector
from flask import Flask, jsonify, render_template, request

# Exo5 : Gestion Persons en SPA, qui consomme un service Web REST (Slides 32-36, 104).
app = Flask(__name__, template_folder="templates", static_folder="static")


# Connexion au SGBD MySQL via un connecteur (Slides 5-7).
def connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "db_persons"),
    )


# Cree la table PERSON et ses donnees de depart si necessaire (Slides 116-117).
def initialise_database():
    db = connection()
    cursor = db.cursor()
    try:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS PERSON (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                nom VARCHAR(255) NOT NULL,
                prenom VARCHAR(255) NOT NULL,
                points DOUBLE NOT NULL
            )
            """
        )
        cursor.execute("SELECT COUNT(*) FROM PERSON")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO PERSON (nom, prenom, points) VALUES (%s, %s, %s)",
                [("JOHN", "DOE", 18), ("BOB", "CARLTON", 9), ("RAYANE", "SMITH", 13)],
            )
            db.commit()
    finally:
        cursor.close()
        db.close()


# Route qui distribue la page Web, distincte des routes /api (Slide 123).
@app.get("/")
def index():
    return render_template("index.html")


# Endpoint REST de la collection PERSONS : nom de ressource au pluriel et prefixe /api (Slides 120, 123).
# GET consulte les donnees (SELECT), statut 200 OK (Slides 121-122).
@app.route("/api/persons", methods=["GET"])
def select_persons():
    db = connection()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, nom, prenom, points FROM PERSON ORDER BY id")
        # Reponse JSON brute des donnees PERSON pour un consommateur AJAX (Slides 57-65, 125).
        return jsonify(cursor.fetchall()), 200
    finally:
        cursor.close()
        db.close()


# POST insere une PERSON (INSERT), statut 201 CREATED (Slides 121-122, 126).
@app.route("/api/persons", methods=["POST"])
def insert_person():
    # Recuperation des donnees du formulaire envoye en POST (Slides 14-15, 126).
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]
    db = connection()
    cursor = db.cursor()
    try:
        cursor.execute("SELECT MAX(id) FROM PERSON")
        max_id = cursor.fetchone()[0]
        new_id = str((max_id or 0) + 1)
        cursor.execute(
            "INSERT INTO PERSON (nom, prenom, points) VALUES (%s, %s, %s)",
            (nom, prenom, points),
        )
        db.commit()
        # Retourne l'id cree au format JSON avec le statut 201 (Slides 122, 126).
        return jsonify([{"id": new_id}]), 201
    finally:
        cursor.close()
        db.close()


# Prepare la base avant de recevoir des requetes (Slide 117).
initialise_database()

if __name__ == "__main__":
    app.run(port=5000, debug=True)
