
const API = "/api";

let editingKey = null;

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(API + endpoint, {
        headers: {
            "Content-Type": "application/json"
        },
        ...options
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}

function formatBytes(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + " KB";
    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
}

function formatUptime(seconds) {
    const days = Math.floor(seconds / 86400);
    const hours = Math.floor((seconds % 86400) / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    return `${days}d ${hours}h ${minutes}m ${secs}s`;
}

async function loadStats() {
    try {
        const data = await apiRequest("/stats");

        document.getElementById("totalKeys").textContent = data.keys;
        document.getElementById("totalCommands").textContent =
            data.commands_processed;

        document.getElementById("memoryUsage").textContent =
            formatBytes(data.memory_estimate_bytes);

        document.getElementById("uptime").textContent =
            formatUptime(data.uptime_seconds);

    } catch (error) {
        console.error("Stats error:", error);
    }
}

async function loadKeys() {
    try {
        const search = document.getElementById("searchInput").value;

        const data = await apiRequest(
            "/keys?search=" + encodeURIComponent(search)
        );

        const table = document.getElementById("keysTable");
        table.replaceChildren();

        if (!data.length) {
            const row = table.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 5;
            cell.textContent = "No keys found.";
            return;
        }

        data.forEach(item => {
            const row = table.insertRow();

            const keyCell = row.insertCell();
            keyCell.textContent = item.key;

            const valueCell = row.insertCell();
            valueCell.textContent = item.value;

            const typeCell = row.insertCell();
            typeCell.textContent = item.type;

            const ttlCell = row.insertCell();
            ttlCell.textContent =
                item.ttl === -1 ? "No expiry" :
                item.ttl === -2 ? "Expired" :
                item.ttl + "s";

            const actionsCell = row.insertCell();
            const group = document.createElement("div");
            group.className = "action-group";

            const edit = document.createElement("button");
            edit.textContent = "Edit";
            edit.onclick = () => editKey(item.key, item.value);

            const expire = document.createElement("button");
            expire.textContent = "TTL";
            expire.onclick = () => setTTL(item.key);

            const persist = document.createElement("button");
            persist.textContent = "Persist";
            persist.onclick = () => persistKey(item.key);

            const remove = document.createElement("button");
            remove.textContent = "Delete";
            remove.className = "delete-btn";
            remove.onclick = () => deleteKey(item.key);

            group.append(edit, expire, persist, remove);
            actionsCell.appendChild(group);
        });

    } catch (error) {
        console.error("Key loading error:", error);
    }
}

function openAddForm() {
    editingKey = null;

    document.getElementById("modalTitle").textContent = "Add New Key";
    document.getElementById("keyName").value = "";
    document.getElementById("keyValue").value = "";
    document.getElementById("keyTTL").value = "";
    document.getElementById("keyName").disabled = false;

    document.getElementById("keyModal").style.display = "flex";
}

function editKey(key, value) {
    editingKey = key;

    document.getElementById("modalTitle").textContent = "Edit Key";
    document.getElementById("keyName").value = key;
    document.getElementById("keyValue").value = value;
    document.getElementById("keyTTL").value = "";
    document.getElementById("keyName").disabled = true;

    document.getElementById("keyModal").style.display = "flex";
}

function closeModal() {
    document.getElementById("keyModal").style.display = "none";
}

async function saveKey() {
    const key = document.getElementById("keyName").value.trim();
    const value = document.getElementById("keyValue").value;
    const ttl = document.getElementById("keyTTL").value;

    if (!key) {
        alert("Please enter a key.");
        return;
    }

    try {
        if (editingKey !== null) {
            await apiRequest(
                "/keys/" + encodeURIComponent(editingKey),
                {
                    method: "PUT",
                    body: JSON.stringify({ value })
                }
            );
        } else {
            await apiRequest("/keys", {
                method: "POST",
                body: JSON.stringify({ key, value, ttl })
            });
        }

        closeModal();
        await refreshDashboard();

    } catch (error) {
        alert(error.message);
    }
}

async function deleteKey(key) {
    if (!confirm(`Delete key "${key}"?`)) return;

    try {
        await apiRequest("/keys/" + encodeURIComponent(key), {
            method: "DELETE"
        });

        await refreshDashboard();

    } catch (error) {
        alert(error.message);
    }
}

async function setTTL(key) {
    const seconds = prompt("Enter expiration time in seconds:");

    if (seconds === null) return;

    try {
        await apiRequest(
            "/keys/" + encodeURIComponent(key) + "/expire",
            {
                method: "POST",
                body: JSON.stringify({ seconds })
            }
        );

        await refreshDashboard();

    } catch (error) {
        alert(error.message);
    }
}

async function persistKey(key) {
    try {
        const result = await apiRequest(
            "/keys/" + encodeURIComponent(key) + "/persist",
            { method: "POST" }
        );

        alert(result.success ? "Expiration removed." : "Key has no expiration.");
        await refreshDashboard();

    } catch (error) {
        alert(error.message);
    }
}

async function executeCommand() {
    const input = document.getElementById("commandInput");
    const command = input.value.trim();

    if (!command) return;

    const output = document.getElementById("consoleOutput");

    try {
        const data = await apiRequest("/command", {
            method: "POST",
            body: JSON.stringify({ command })
        });

        const entry = document.createElement("p");
        entry.textContent = `MiniRedis> ${command}\n${JSON.stringify(data.result)}`;
        output.appendChild(entry);

        input.value = "";
        output.scrollTop = output.scrollHeight;

        await refreshDashboard();
        await loadHistory();

    } catch (error) {
        alert(error.message);
    }
}

async function loadHistory() {
    try {
        const data = await apiRequest("/history");
        const container = document.getElementById("historyList");

        container.replaceChildren();

        if (!data.length) {
            container.textContent = "No command history yet.";
            return;
        }

        data.forEach(item => {
            const element = document.createElement("div");
            element.className = "history-item";
            element.textContent =
                `${item.command} → ${JSON.stringify(item.result)}`;

            container.appendChild(element);
        });

    } catch (error) {
        console.error("History error:", error);
    }
}

async function saveDatabase() {
    try {
        const data = await apiRequest("/save", { method: "POST" });
        alert(data.message);
    } catch (error) {
        alert(error.message);
    }
}

async function refreshDashboard() {
    await Promise.all([
        loadStats(),
        loadKeys()
    ]);
}

document.addEventListener("DOMContentLoaded", () => {
    refreshDashboard();
    loadHistory();
});
