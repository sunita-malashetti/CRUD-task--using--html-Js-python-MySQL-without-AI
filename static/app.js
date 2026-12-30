const form = document.querySelector("#user-form-fields");
const tableBody = document.querySelector("#users-table-body");
const statusMessage = document.querySelector("#status-message");
const formTitle = document.querySelector("#form-title");
const saveButton = document.querySelector("#save-button");
const cancelButton = document.querySelector("#cancel-button");
const passwordInput = document.querySelector("#password");
const passwordHint = document.querySelector("#password-hint");
const fileNotice = document.querySelector("#file-notice");

let editingEmail = null;
const openedFromFile = window.location.protocol === "file:";

function showStatus(message, isError = false) {
    statusMessage.textContent = message;
    statusMessage.classList.toggle("error", isError);
}

async function requestJson(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers,
        },
    });

    if (!response.ok) {
        let detail = `Request failed (${response.status}).`;
        try {
            const body = await response.json();
            if (body.detail) {
                detail = body.detail;
            }
        } catch {
            // Keep the HTTP status message when the server does not return JSON.
        }
        throw new Error(detail);
    }

    if (response.status === 204) {
        return null;
    }
    return response.json();
}

function addCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value;
    row.append(cell);
}

function renderUsers(users) {
    tableBody.replaceChildren();
    if (users.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.colSpan = 4;
        cell.className = "empty-row";
        cell.textContent = "No users yet. Add one using the form above.";
        row.append(cell);
        tableBody.append(row);
        return;
    }

    users.forEach((user) => {
        const row = document.createElement("tr");
        addCell(row, user.firstname);
        addCell(row, user.lastname);
        addCell(row, user.emailid);

        const actionsCell = document.createElement("td");
        const actions = document.createElement("div");
        actions.className = "row-actions";
        const editButton = document.createElement("button");
        editButton.type = "button";
        editButton.className = "button secondary";
        editButton.textContent = "Edit";
        editButton.addEventListener("click", () => beginEdit(user));
        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "button danger";
        deleteButton.textContent = "Delete";
        deleteButton.addEventListener("click", () => removeUser(user.emailid));
        actions.append(editButton, deleteButton);
        actionsCell.append(actions);
        row.append(actionsCell);
        tableBody.append(row);
    });
}

async function loadUsers() {
    showStatus("Loading users...");
    try {
        const users = await requestJson("/api/users");
        renderUsers(users);
        showStatus(`${users.length} user${users.length === 1 ? "" : "s"} found.`);
    } catch (error) {
        showStatus(error.message, true);
    }
}

function beginEdit(user) {
    editingEmail = user.emailid;
    form.elements.firstname.value = user.firstname;
    form.elements.lastname.value = user.lastname;
    form.elements.emailid.value = user.emailid;
    passwordInput.value = "";
    passwordInput.required = false;
    passwordHint.textContent = "(optional while editing)";
    formTitle.textContent = "Edit user";
    saveButton.textContent = "Save changes";
    cancelButton.classList.remove("hidden");
    showStatus(`Editing ${user.emailid}.`);
    document.querySelector("#user-form").scrollIntoView({ behavior: "smooth" });
}

function resetForm() {
    editingEmail = null;
    form.reset();
    passwordInput.required = true;
    passwordHint.textContent = "(at least 8 characters)";
    formTitle.textContent = "Add a user";
    saveButton.textContent = "Add user";
    cancelButton.classList.add("hidden");
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (openedFromFile) {
        showStatus(
            "This page cannot save users from a file. Start FastAPI and open http://127.0.0.1:8000/.",
            true,
        );
        return;
    }

    const formData = new FormData(form);
    const user = {
        firstname: formData.get("firstname").trim(),
        lastname: formData.get("lastname").trim(),
        emailid: formData.get("emailid").trim(),
    };
    const password = formData.get("password");
    if (password) {
        user.password = password;
    }

    const isEditing = editingEmail !== null;
    const url = isEditing
        ? `/api/users/${encodeURIComponent(editingEmail)}`
        : "/api/users";
    saveButton.disabled = true;
    try {
        await requestJson(url, {
            method: isEditing ? "PUT" : "POST",
            body: JSON.stringify(user),
        });
        showStatus(isEditing ? "User updated." : "User created.");
        resetForm();
        await loadUsers();
    } catch (error) {
        showStatus(error.message, true);
    } finally {
        saveButton.disabled = false;
    }
});

async function removeUser(emailid) {
    if (!window.confirm(`Delete ${emailid}? This cannot be undone.`)) {
        return;
    }
    try {
        await requestJson(`/api/users/${encodeURIComponent(emailid)}`, {
            method: "DELETE",
        });
        if (editingEmail === emailid) {
            resetForm();
        }
        showStatus("User deleted.");
        await loadUsers();
    } catch (error) {
        showStatus(error.message, true);
    }
}

cancelButton.addEventListener("click", () => {
    resetForm();
    showStatus("Edit cancelled.");
});

document.querySelector("#refresh-button").addEventListener("click", loadUsers);

if (openedFromFile) {
    if (window.location.search) {
        window.history.replaceState(null, "", window.location.pathname);
    }
    fileNotice.classList.remove("hidden");
    document.querySelector("#refresh-button").disabled = true;
    document.querySelector("#docs-link").hidden = true;
    form.querySelectorAll("input, button[type='submit']").forEach((control) => {
        control.disabled = true;
    });
    showStatus("Start the app with run.bat, then open it at http://127.0.0.1:8000/.");
} else {
    loadUsers();
}
