import os

import mysql.connector
from flask import Flask, jsonify, render_template, request

# Exo6 : SPA complete avec les operations CRUD via un service Web REST (Slides 32-36, 114-123).
app = Flask(__name__, template_folder="templates", static_folder="static")


def connection():
    # Connexion au SGBD MySQL pour permettre au serveur Flask d'acceder aux donnees (Slides 5-7).
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "db_persons"),
    )


def initialise_database():
    # Initialise la base de donnees et la ressource PERSON utilisee par le service REST (Slides 116-118).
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


def values():
    # Lit les donnees envoyees par le client : formulaire (Slides 14-15, 126) ou corps JSON (format JSON : Slide 55).
    data = request.get_json(silent=True) or request.form
    try:
        nom_key = "valNom" if "valNom" in data else "nom"
        prenom_key = "valPrenom" if "valPrenom" in data else "prenom"
        points_key = "valPoints" if "valPoints" in data else "points"
        nom = str(data[nom_key]).strip()
        prenom = str(data[prenom_key]).strip()
        points = float(data[points_key])
    except (KeyError, TypeError, ValueError):
        return None
    return (nom, prenom, points) if nom and prenom else None


@app.get("/")
def index():
    # Affiche la page principale de la Single Page App sans recharger toute la page (Slides 32-34).
    return render_template("index.html")


@app.route("/api/persons", methods=["GET", "POST"])
def persons():
    # Endpoint REST de la collection PERSONS: /api/persons utilisee pour consulter ou inserer (Slides 120-123).
    db = connection()
    cursor = db.cursor(dictionary=True)
    try:
        if request.method == "GET":
            # GET consulte les donnees; le serveur retourne les PERSONS sous forme JSON, statut 200 OK (Slides 121-122).
            cursor.execute("SELECT id, nom, prenom, points FROM PERSON ORDER BY id")
            # Reponse JSON brute pour le consommateur AJAX (Slides 57-65).
            return jsonify(cursor.fetchall())
        data = values()
        if data is None:
            # 400 : donnees invalides (code non traite dans le cours).
            return jsonify({"error": "Données invalides"}), 400
        # POST insere une PERSON dans la collection et retourne le statut 201 CREATED (Slides 121-122).
        cursor.execute("SELECT MAX(id) FROM PERSON")
        max_id = cursor.fetchone()["MAX(id)"]
        cursor.execute("INSERT INTO PERSON (nom, prenom, points) VALUES (%s, %s, %s)", data)
        db.commit()
        return jsonify([{"id": str((max_id or 0) + 1)}]), 201
    finally:
        cursor.close()
        db.close()


@app.route("/api/persons/<int:person_id>", methods=["PUT", "DELETE"])
def person(person_id):
    # Endpoint REST cible une PERSON precise avec son identifiant, comme /api/persons/<id> (Slides 120-123).
    db = connection()
    cursor = db.cursor(dictionary=True)
    try:
        if request.method == "DELETE":
            # DELETE supprime la PERSON ciblee et retourne 204 NO CONTENT (Slides 121-122).
            cursor.execute("DELETE FROM PERSON WHERE id = %s", (person_id,))
            if cursor.rowcount == 0:
                # 404 : ressource inexistante (code non traite dans le cours).
                return jsonify({"error": "Personne introuvable"}), 404
            db.commit()
            return "Record deleted", 204
        data = values()
        if data is None:
            return jsonify({"error": "Données invalides"}), 400
        # PUT met a jour la PERSON ciblee et retourne 200 OK (Slides 121-122).
        cursor.execute(
            "UPDATE PERSON SET nom = %s, prenom = %s, points = %s WHERE id = %s",
            (*data, person_id),
        )
        db.commit()
        return "Record updated", 200
    finally:
        cursor.close()
        db.close()


# Prepare la base avant de recevoir des requetes (Slide 117).
initialise_database()

if __name__ == "__main__":
    app.run(port=5000, debug=True)
