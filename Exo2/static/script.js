function getData() {
  const httpRequest = new XMLHttpRequest()
  httpRequest.open("GET", "/getData", true)
  httpRequest.onreadystatechange = doAfficherData
  httpRequest.send()
}

function doAfficherData() {
  if (this.readyState === 4) {
    if (this.status === 200) {
      const persons = JSON.parse(this.responseText)
      const table = createTable()
      persons.forEach((person, index) => insertRow(person, table, index + 1))
      document.body.append(table)
    } else {
      alert("Erreur lors de la recuperation des donnees")
    }
  }
}

function createTable() {
  if (document.getElementById("persons-table")) {
    document.getElementById("persons-table").remove()
  }
  const table = document.createElement("table")
  table.id = "persons-table"
  table.setAttribute("border", "1")

  const row = document.createElement("tr")
  const thId = document.createElement("th")
  const thNom = document.createElement("th")
  const thPrenom = document.createElement("th")
  const thPoints = document.createElement("th")

  thId.innerText = "Id"
  thNom.innerText = "Nom"
  thPrenom.innerText = "Prenom"
  thPoints.innerText = "Points"

  row.append(thId, thNom, thPrenom, thPoints)
  table.append(row)
  return table
}

function insertRow(person, table, id) {
  const row = document.createElement("tr")
  const tdId = document.createElement("td")
  const tdNom = document.createElement("td")
  const tdPrenom = document.createElement("td")
  const tdPoints = document.createElement("td")

  tdId.innerText = id
  tdNom.innerText = person.nom
  tdPrenom.innerText = person.prenom
  tdPoints.innerText = person.points
  row.append(tdId, tdNom, tdPrenom, tdPoints)
  table.append(row)
}
