let persons = []
const body = document.getElementById("persons_body")

function getPersons() {
  const request = new XMLHttpRequest()
  request.onreadystatechange = function () {
    if (request.readyState === XMLHttpRequest.DONE) {
      if (request.status === 200) {
        const data = JSON.parse(request.responseText)
        doAfficherPersons(data)
      }
    }
  }
  request.open("GET", "/api/persons", true)
  request.send()
}
function actualiser() {
  getPersons()
}
function doAfficherPersons(data) {
  persons = data
  body.replaceChildren()
  data.forEach(function (person, index) {
    doInsert(person.id, person.nom, person.prenom, person.points, index)
  })
  document.getElementById("line_count").textContent = `${data.length} ligne(s)`
  document.getElementById("total_points").textContent =
    `Total point(s) = ${data.reduce((sum, person) => sum + Number(person.points), 0)}`
}
function doInsert(id, nom, prenom, points, index) {
  const row = document.createElement("tr")
  row.innerHTML = `<td>${index + 1}</td><td></td><td></td><td>${points}</td><td><input type="checkbox" data-id="${id}"></td>`
  row.children[1].textContent = nom
  row.children[2].textContent = prenom
  body.append(row)
}
function doNewData() {
  const nom = document.getElementById("nom").value
  const prenom = document.getElementById("prenom").value
  const points = document.getElementById("points").value

  if (!nom || !prenom || points === "") {
    alert("Veuillez remplir tous les champs")
    return
  }
  const request = new XMLHttpRequest()
  request.onreadystatechange = function () {
    if (request.readyState === XMLHttpRequest.DONE && request.status === 201) {
      const result = JSON.parse(request.responseText)[0]
      persons.push({ id: Number(result.id), nom: nom, prenom: prenom, points: Number(points) })
      doAfficherPersons(persons)
      document.getElementById("person_form").reset()
    }
  }
  request.open("POST", "/api/persons", true)
  request.setRequestHeader("Content-Type", "application/x-www-form-urlencoded")
  const data = `valNom=${encodeURIComponent(nom)}&valPrenom=${encodeURIComponent(prenom)}&valPoints=${encodeURIComponent(points)}`
  request.send(data)
}
function init() {
  getPersons()
}

init()
