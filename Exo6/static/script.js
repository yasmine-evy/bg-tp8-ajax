let persons = []
const body = document.getElementById("persons_body")

function getPersons() {
  const request = new XMLHttpRequest()
  request.onreadystatechange = function () {
    if (request.readyState === XMLHttpRequest.DONE) {
      if (request.status === 200) {
        persons = JSON.parse(request.responseText)
        doAfficherPersons(persons)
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
  body.replaceChildren()
  data.forEach(function (person, index) {
    doInsertRowTable(person, index)
  })
  document.getElementById("line_count").textContent = `${data.length} ligne(s)`
  document.getElementById("total_points").textContent =
    `Total point(s) = ${data.reduce((sum, person) => sum + Number(person.points), 0)}`
}
function doInsertRowTable(person, index) {
  const row = document.createElement("tr")
  row.innerHTML =
    `<td>${index + 1}</td><td></td><td></td><td>${person.points}</td>` +
    `<td><input type="checkbox" data-id="${person.id}"></td>` +
    `<td><button type="button">Edit</button></td>`
  row.children[1].textContent = person.nom
  row.children[2].textContent = person.prenom
  row.querySelector("button").addEventListener("click", function () {
    editRow(person.id)
  })
  body.append(row)
}
function doNewData(event) {
  event.preventDefault()
  const nom = document.getElementById("nom").value
  const prenom = document.getElementById("prenom").value
  const points = document.getElementById("points").value
  const request = new XMLHttpRequest()
  request.onreadystatechange = function () {
    if (request.readyState === XMLHttpRequest.DONE && request.status === 201) {
      const result = JSON.parse(request.responseText)[0]
      persons.push({ id: Number(result.id), nom: nom, prenom: prenom, points: Number(points) })
      doAfficherPersons(persons)
      document.getElementById("create_form").reset()
    }
  }
  request.open("POST", "/api/persons", true)
  request.setRequestHeader("Content-Type", "application/x-www-form-urlencoded")
  request.send(`valNom=${encodeURIComponent(nom)}&valPrenom=${encodeURIComponent(prenom)}&valPoints=${encodeURIComponent(points)}`)
}
function editRow(id) {
  const person = persons.find(function (item) {
    return item.id === id || String(item.id) === String(id)
  })
  if (!person) return
  document.getElementById("edit_id").value = person.id
  document.getElementById("edit_nom").value = person.nom
  document.getElementById("edit_prenom").value = person.prenom
  document.getElementById("edit_points").value = person.points
  document.getElementById("form_container").hidden = true
  document.getElementById("form_edit_container").hidden = false
}
function annulerEdit() {
  document.getElementById("form_edit_container").hidden = true
  document.getElementById("form_container").hidden = false
}
function doEditData(event) {
  event.preventDefault()
  const id = document.getElementById("edit_id").value
  const nom = document.getElementById("edit_nom").value
  const prenom = document.getElementById("edit_prenom").value
  const points = document.getElementById("edit_points").value
  const request = new XMLHttpRequest()
  request.onreadystatechange = function () {
    if (request.readyState === XMLHttpRequest.DONE && request.status === 200) {
      persons = persons.map(function (person) {
        return String(person.id) === String(id)
          ? { id: Number(id), nom: nom, prenom: prenom, points: Number(points) }
          : person
      })
      doAfficherPersons(persons)
      annulerEdit()
    }
  }
  request.open("PUT", `/api/persons/${id}`, true)
  request.setRequestHeader("Content-Type", "application/x-www-form-urlencoded")
  request.send(`valNom=${encodeURIComponent(nom)}&valPrenom=${encodeURIComponent(prenom)}&valPoints=${encodeURIComponent(points)}`)
}
function deleteRow() {
  const checkboxes = body.querySelectorAll("input:checked")
  const ids = Array.from(checkboxes).map(function (checkbox) {
    return checkbox.dataset.id
  })
  let remaining = ids.length
  if (remaining === 0) return

  ids.forEach(function (id) {
    const request = new XMLHttpRequest()
    request.onreadystatechange = function () {
      if (request.readyState === XMLHttpRequest.DONE && request.status === 204) {
        remaining -= 1
        if (remaining === 0) {
          persons = persons.filter(function (person) {
            return !ids.includes(String(person.id))
          })
          doAfficherPersons(persons)
        }
      }
    }
    request.open("DELETE", `/api/persons/${id}`, true)
    request.send()
  })
}
function consoleTableau() {
  console.table(persons)
}
document.getElementById("create_form").addEventListener("submit", doNewData)
document.getElementById("edit_form").addEventListener("submit", doEditData)
getPersons()
