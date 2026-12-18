
const API = "/api";

async function apiRequest(url, options = {}) {
    const response = await fetch(API + url, {
        headers: { "Content-Type": "application/json" },
        ...options
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}

function showMessage(message, isError = false) {
    const output = document.getElementById("console-output");
    const line = document.createElement("p");

    line.textContent = message;
    line.style.color = isError ? "#ff777f" : "#39d98a";

    output.appendChild(line);
    output.scrollTop = output.scrollHeight;
}

async function refreshDashboard() {
    try {
        const status = await apiRequest("/status");

        document.getElementById("connection-status").textContent = "Connected";
        document.getElementById("server-status").textContent = status.status;
        document.getElementById("total-keys").textContent = status.keys;

        await loadKeys();
    } catch (error) {
        document.getElementById("connection-status").textContent = "Disconnected";
        document.getElementById("server-status").textContent = "Offline";
    }
}

async function loadKeys() {
    const table = document.getElementById("keys-table");
    const keys = await apiRequest("/keys");

    document.getElementById("total-keys").textContent = keys.length;
    table.replaceChildren();

    if (keys.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.colSpan = 4;
        cell.className = "empty";
        cell.textContent = "No keys found. Add your first key!";
        row.appendChild(cell);
        table.appendChild(row);
        return;
    }

    keys.forEach(item => {
        const row = document.createElement("tr");

        const keyCell = document.createElement("td");
        keyCell.className = "key-name";
        keyCell.textContent = item.key;

        const valueCell = document.createElement("td");
        valueCell.className = "value-cell";
        valueCell.textContent = item.value ?? "null";

        const ttlCell = document.createElement("td");

        if (item.ttl === -1) {
            ttlCell.textContent = "No expiry";
        } else {
            const badge = document.createElement("span");
            badge.className = "ttl-badge";
            badge.textContent = item.ttl + " sec";
            ttlCell.appendChild(badge);
        }

        const actionCell = document.createElement("td");

        const editButton = document.createElement("button");
        editButton.className = "action-btn edit-btn";
        editButton.textContent = "Edit";
        editButton.addEventListener("click", () => editKey(item));

        const expireButton = document.createElement("button");
        expireButton.className = "action-btn edit-btn";
        expireButton.textContent = "Set TTL";
        expireButton.addEventListener("click", () => setKeyTTL(item.key));

        const persistButton = document.createElement("button");
        persistButton.className = "action-btn edit-btn";
        persistButton.textContent = "Persist";
        persistButton.disabled = item.ttl === -1;
        persistButton.addEventListener("click", () => persistKey(item.key));

        const deleteButton = document.createElement("button");
        deleteButton.className = "action-btn";
        deleteButton.textContent = "Delete";
        deleteButton.addEventListener("click", () => deleteKey(item.key));

        actionCell.append(editButton, expireButton, persistButton, deleteButton);
        row.append(keyCell, valueCell, ttlCell, actionCell);
        table.appendChild(row);
    });
}

function openAddForm() {
    document.getElementById("key-form").classList.remove("hidden");
}

function closeAddForm() {
    document.getElementById("key-form").classList.add("hidden");
}

async function saveKey() {
    const key = document.getElementById("key-input").value.trim();
    const value = document.getElementById("value-input").value;
    const ttl = document.getElementById("ttl-input").value;

    if (!key || !value.trim()) {
        alert("Please enter both a key and a value.");
        return;
    }

    if (ttl && (!Number.isInteger(Number(ttl)) || Number(ttl) <= 0)) {
        alert("TTL must be a positive whole number.");
        return;
    }

    try {
        const data = await apiRequest("/keys", {
            method: "POST",
            body: JSON.stringify({ key, value, ttl: ttl || null })
        });

        showMessage(data.message);

        document.getElementById("key-input").value = "";
        document.getElementById("value-input").value = "";
        document.getElementById("ttl-input").value = "";

        closeAddForm();
        await refreshDashboard();
    } catch (error) {
        alert(error.message);
    }
}

async function editKey(item) {
    const value = prompt("Enter the new value:", item.value);

    if (value === null) return;

    if (!value.trim()) {
        alert("Value cannot be empty.");
        return;
    }

    try {
        const data = await apiRequest("/keys", {
            method: "POST",
            body: JSON.stringify({
                key: item.key,
                value: value,
                ttl: null
            })
        });

        showMessage(data.message);
        await refreshDashboard();
    } catch (error) {
        alert(error.message);
    }
}

async function setKeyTTL(key) {
    const seconds = prompt("Enter expiration time in seconds:");

    if (seconds === null) return;

    if (!/^\d+$/.test(seconds) || Number(seconds) <= 0) {
        alert("Enter a positive whole number.");
        return;
    }

    try {
        const data = await apiRequest(
            "/keys/" + encodeURIComponent(key) + "/expire",
            {
                method: "POST",
                body: JSON.stringify({ seconds: Number(seconds) })
            }
        );

        showMessage(data.message);
        await refreshDashboard();
    } catch (error) {
        alert(error.message);
    }
}

async function persistKey(key) {
    try {
        const data = await apiRequest(
            "/keys/" + encodeURIComponent(key) + "/persist",
            { method: "POST" }
        );

        showMessage(data.message);
        await refreshDashboard();
    } catch (error) {
        alert(error.message);
    }
}

async function deleteKey(key) {
    if (!confirm(`Delete key "${key}"?`)) return;

    try {
        const data = await apiRequest(
            "/keys/" + encodeURIComponent(key),
            { method: "DELETE" }
        );

        showMessage(data.message);
        await refreshDashboard();
    } catch (error) {
        alert(error.message);
    }
}

async function runCommand() {
    const input = document.getElementById("command-input");
    const command = input.value.trim();

    if (!command) return;

    showMessage("miniredis> " + command);

    try {
        const data = await apiRequest("/command", {
            method: "POST",
            body: JSON.stringify({ command })
        });

        showMessage(JSON.stringify(data.result));
        input.value = "";
        await refreshDashboard();
    } catch (error) {
        showMessage("Error: " + error.message, true);
    }
}

document.getElementById("command-input").addEventListener("keydown", event => {
    if (event.key === "Enter") runCommand();
});

refreshDashboard();
setInterval(refreshDashboard, 5000);
