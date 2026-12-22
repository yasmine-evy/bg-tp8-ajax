from pathlib import Path

from flask import Flask, render_template

# Exo1 : application Multi Page, sans AJAX (Slides 38-39).
app = Flask(__name__, template_folder=str(Path(__file__).with_name("templates")))
# Liste de PERSONS en memoire, a la place de la base de donnees (consigne du TP8).
PERSONS = [
    {"nom": "JOHN", "prenom": "DOE", "points": 18},
    {"nom": "BOB", "prenom": "CARLTON", "points": 9},
    {"nom": "RAYANE", "prenom": "SMITH", "points": 13},
]


@app.get("/")
def index():
    # Reponse classique de la page initiale sous forme HTML (Slides 19-20).
    return render_template("index.html")


@app.get("/getData")
def get_data():
    # Route GET qui retourne une page HTML complete dans une application non SPA (Slides 38-39).
    # Les donnees sont inserees dans le template HTML cote serveur avec Jinja (Slides 11-12, 100).
    return render_template("data.html", persons=PERSONS)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
