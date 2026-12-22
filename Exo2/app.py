from pathlib import Path

from flask import Flask, jsonify, render_template

# Exo2 : Single Page Application avec AJAX (Slides 32-36, 39-41).
app = Flask(__name__, template_folder=str(Path(__file__).with_name("templates")), static_folder=str(Path(__file__).with_name("static")))
# Liste de PERSONS en memoire, a la place de la base de donnees (consigne du TP8).
PERSONS = [
    {"nom": "JOHN", "prenom": "DOE", "points": 18},
    {"nom": "BOB", "prenom": "CARLTON", "points": 9},
    {"nom": "RAYANE", "prenom": "SMITH", "points": 13},
]


@app.get("/")
# La page HTML est chargee une seule fois, puis mise a jour par AJAX (Slides 32-34).
def index():
    return render_template("index.html")


@app.get("/getData")
def get_data():
    # Retourne les donnees brutes au format JSON pour l'appel AJAX (Slides 55-57).
    # Donnees brutes et non une page mise en forme ; Content-Type application/json (Slides 57, 81).
    return jsonify(PERSONS)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
