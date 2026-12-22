import os

import mysql.connector
from flask import Flask, jsonify, make_response, request

# Exo3 : service Web REST pour la table PERSON, avec les fonctionnalites CRUD (Slides 114-124).
app = Flask(__name__)


# Connexion au SGBD MySQL (port 3306 par defaut) via un connecteur (Slides 6-7).
def connection(with_database=True):
    config = {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
    }
    if with_database:
        config["database"] = os.getenv("MYSQL_DATABASE", "db_persons")
    return mysql.connector.connect(**config)


# Cree la base db_persons et la table PERSON si elles n'existent pas (Slides 116-117).
def initialise_database():
    db = connection(with_database=False)
    cursor = db.cursor()
    try:
        database = os.getenv("MYSQL_DATABASE", "db_persons")
        if not database.replace("_", "").isalnum():
            raise ValueError("MYSQL_DATABASE must contain only letters, numbers, and underscores")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4")
    finally:
        cursor.close()
        db.close()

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


# Endpoint de consultation : SELECT (Slide 125 ; TP8 p. 24).
# REST: GET permet de consulter la ressource PERSONS au format JSON, statut 200 OK (Slides 121-123).
@app.route("/api/persons", methods=["GET"])
def selectPersons():
    db = connection()
    cursor = db.cursor()
    try:
        cursor.execute("SELECT id, nom, prenom, points FROM PERSON")
        data = cursor.fetchall()
        # Associe chaque nom de colonne a sa valeur pour construire le JSON (Slides 55, 125).
        row_headers = [x[0] for x in cursor.description]
        json_data = []
        for result in data:
            json_data.append(dict(zip(row_headers, result)))
        # Donnees brutes au format application/json, consommables par tout client (Slides 57, 98-101, 125).
        return make_response(jsonify(json_data), 200)
    finally:
        cursor.close()
        db.close()


# Endpoint d'insertion : INSERT (Slide 126 ; TP8 p. 25).
# REST: POST permet d'inserer une PERSON dans la ressource /api/persons, statut 201 CREATED (Slides 121-123).
@app.route("/api/persons", methods=["POST"])
def insertPerson():
    # Recuperation des donnees du formulaire envoye en POST (Slides 14-15, 126).
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    db = connection()
    cursor = db.cursor()
    try:
        # Calcule l'ID a retourner au client (Slide 126). Des insertions simultanees peuvent le fausser.
        cursor.execute("SELECT MAX(id) FROM PERSON")
        max_id = cursor.fetchone()[0]
        new_id = str((max_id or 0) + 1)

        cursor.execute(
            "INSERT INTO PERSON (nom, prenom, points) VALUES (%s, %s, %s)",
            (nom, prenom, points),
        )
        # commit confirme l'ecriture dans la base (Slide 126).
        db.commit()
        return make_response(jsonify([{"id": new_id}]), 201)
    finally:
        cursor.close()
        db.close()


# Endpoint de mise a jour : UPDATE (Slide 127 ; TP8 p. 26).
# REST: PUT permet de modifier une PERSON ciblee par son identifiant, statut 200 OK (Slides 121-123).
@app.route("/api/persons/<string:id>", methods=["PUT"])
def updatePerson(id):
    # <string:id> est un argument qui cible une ligne de la table (Slides 120, 127).
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    db = connection()
    cursor = db.cursor()
    try:
        cursor.execute(
            # Requete parametree (%s) : protege contre l'injection SQL (complement au cours).
            "UPDATE PERSON SET nom=%s, prenom=%s, points=%s WHERE id=%s",
            (nom, prenom, points, id),
        )
        db.commit()
        return make_response("Record updated", 200)
    finally:
        cursor.close()
        db.close()


# Endpoint de suppression : DELETE (Slide 128 ; TP8 p. 27).
# REST: DELETE permet de supprimer une PERSON ciblee par son identifiant, statut 204 No Content (Slides 121-123).
@app.route("/api/persons/<string:id>", methods=["DELETE"])
def deletePerson(id):
    db = connection()
    cursor = db.cursor()
    try:
        # DELETE de la ligne ciblee par son id (Slide 128).
        cursor.execute("DELETE FROM PERSON WHERE id=%s", (id,))
        db.commit()
        return make_response("Record deleted", 204)
    finally:
        cursor.close()
        db.close()


# Initialisation au demarrage, avec un message clair si MySQL echoue (hors chapitre 8).
try:
    initialise_database()
except mysql.connector.Error as error:
    if error.errno == 1045:
        raise RuntimeError(
            "MySQL authentication failed. Set MYSQL_PASSWORD to the password of "
            "MYSQL_USER (default: root), for example: "
            '$env:MYSQL_PASSWORD = "your_password"'
        ) from error
    raise RuntimeError(
        "MySQL connection failed. Start MySQL80 and configure MYSQL_HOST, "
        "MYSQL_PORT, MYSQL_USER, and MYSQL_PASSWORD."
    ) from error


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
