from pathlib import Path
import importlib.util

# Exo4 : un client consomme le service Web REST sans connaitre son fonctionnement interne (Slides 108-112).
# Le client de test Flask complete ici l'outil ARC demande par le TP8.
path = Path(__file__).parents[1] / "Exo3" / "app.py"
specification = importlib.util.spec_from_file_location("exo3_app", path)
module = importlib.util.module_from_spec(specification)
specification.loader.exec_module(module)
client = module.app.test_client()

# HTTP GET consulte la collection PERSONS et doit recevoir 200 OK (Slides 121-122).
response = client.get("/api/persons")
assert response.status_code == 200

# HTTP POST insere une PERSON dans la collection et doit recevoir 201 CREATED (Slides 121-122).
response = client.post(
    "/api/persons",
    data={"valNom": "TEST", "valPrenom": "ARC", "valPoints": 15},
)
assert response.status_code == 201
person_id = response.get_json()[0]["id"]

# HTTP PUT met a jour la PERSON ciblee par son identifiant et doit recevoir 200 OK (Slides 121-122).
response = client.put(
    f"/api/persons/{person_id}",
    data={"valNom": "TEST", "valPrenom": "PUT", "valPoints": 20},
)
assert response.status_code == 200

# HTTP DELETE supprime la PERSON ciblee par son identifiant et doit recevoir 204 NO CONTENT (Slides 121-122).
response = client.delete(f"/api/persons/{person_id}")
assert response.status_code == 204

print("GET 200, POST 201, PUT 200, DELETE 204")
