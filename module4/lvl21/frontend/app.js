const API = "http://localhost:8000";

const statusEl = document.querySelector("#status");
const notesEl = document.querySelector("#notes");
const noteForm = document.querySelector("#note-form");
const noteText = document.querySelector("#note-text");
const loginForm = document.querySelector("#login-form");
const notesSection = document.querySelector("#notes-section");
const currentUser = document.querySelector("#current-user");
const logoutButton = document.querySelector("#logout");

function showError(error) {
  statusEl.textContent = `Помилка: ${error.message}. Деталі в консолі (F12).`;
}

async function api(path, options = {}) {
  // credentials: "include" — надсилати кукі на інший origin і приймати їх у відповідь
  const response = await fetch(API + path, { ...options, credentials: "include" });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const error = new Error(body.detail ?? `HTTP ${response.status}`);
    error.status = response.status;
    throw error;
  }
  return response.status === 204 ? null : response.json();
}

function showLoggedIn(username) {
  currentUser.textContent = username;
  loginForm.hidden = true;
  notesSection.hidden = false;
}

function showLoggedOut() {
  loginForm.hidden = false;
  notesSection.hidden = true;
  notesEl.innerHTML = "";
}

async function loadNotes() {
  const notes = await api("/notes");
  notesEl.innerHTML = "";
  for (const note of notes) {
    const li = document.createElement("li");
    li.textContent = `${note.text} `;
    const button = document.createElement("button");
    button.textContent = "×";
    button.addEventListener("click", () => deleteNote(note.id).catch(showError));
    li.append(button);
    notesEl.append(li);
  }
  statusEl.textContent = "";
}

async function addNote(text) {
  await api("/notes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  noteText.value = "";
  await loadNotes();
}

async function deleteNote(id) {
  await api(`/notes/${id}`, { method: "DELETE" });
  await loadNotes();
}

async function login(username, password) {
  await api("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  await start();
}

async function logout() {
  await api("/logout", { method: "POST" });
  showLoggedOut();
}

async function start() {
  try {
    const me = await api("/me");
    showLoggedIn(me.username);
  } catch (error) {
    showLoggedOut();
    if (error.status === 401) {
      return; // кукі ще немає або вона прострочена — просто показуємо форму входу
    }
    throw error;
  }
  await loadNotes();
}

loginForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const username = document.querySelector("#username").value;
  const password = document.querySelector("#password").value;
  login(username, password).catch(showError);
});

noteForm.addEventListener("submit", (event) => {
  event.preventDefault();
  addNote(noteText.value).catch(showError);
});

logoutButton.addEventListener("click", () => logout().catch(showError));

start().catch(showError);
