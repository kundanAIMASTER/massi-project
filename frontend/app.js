const API_BASE_URL = "http://127.0.0.1:8000";
const DEFAULT_PROJECT_ID = 1;

let currentTasks = [];

// Form and input elements
const manualForm = document.getElementById("add-task-form");
const taskTitleInput = document.getElementById("task-title");
const titleError = document.getElementById("title-error");
const taskDueDateInput = document.getElementById("task-due-date");
const taskPrioritySelect = document.getElementById("task-priority");

const aiForm = document.getElementById("ai-quick-add-form");
const aiDescriptionInput = document.getElementById("ai-description");
const aiError = document.getElementById("ai-error");

const taskListContainer = document.getElementById("task-list-container");
const taskCounter = document.getElementById("task-counter");
const statTotal = document.getElementById("stat-total");
const statHigh = document.getElementById("stat-high");
const statMed = document.getElementById("stat-med");
const statLow = document.getElementById("stat-low");

const searchInput = document.getElementById("search-input");
const searchAlgoSelect = document.getElementById("search-algo");
const btnSearch = document.getElementById("btn-search");
const btnClearSearch = document.getElementById("btn-clear-search");
const searchAlert = document.getElementById("search-alert");
const sortSelect = document.getElementById("sort-select");

// Edit modal elements
const editModal = document.getElementById("edit-modal");
const editForm = document.getElementById("edit-task-form");
const editTaskIdInput = document.getElementById("edit-task-id");
const editTitleInput = document.getElementById("edit-title");
const editTitleError = document.getElementById("edit-title-error");
const editDueDateInput = document.getElementById("edit-due-date");
const editPrioritySelect = document.getElementById("edit-priority");
const btnCloseModal = document.getElementById("btn-close-modal");
const btnCancelEdit = document.getElementById("btn-cancel-edit");


document.addEventListener("DOMContentLoaded", () => {
    // Load cached tasks first for instant UI response
    const cachedJSON = localStorage.getItem("taskflow_tasks_cache");
    if (cachedJSON) {
        try {
            currentTasks = JSON.parse(cachedJSON);
            renderTaskList(currentTasks);
            updateStatsBar(currentTasks);
        } catch (e) {
            console.error("Failed to parse cached tasks", e);
        }
    }

    fetchTasks();
    fetchStats();
    attachEventListeners();
});

function cacheTasks(tasks) {
    localStorage.setItem("taskflow_tasks_cache", JSON.stringify(tasks));
}

async function fetchTasks(sortOption = null) {
    try {
        let url = `${API_BASE_URL}/tasks`;
        if (sortOption && sortOption !== "none") {
            url += `?sort=${encodeURIComponent(sortOption)}`;
        }

        const response = await fetch(url);
        if (!response.ok) {
            throw new Error(`HTTP error ${response.status}`);
        }

        const tasks = await response.json();
        currentTasks = tasks;
        cacheTasks(tasks);
        renderTaskList(tasks);
        fetchStats();
    } catch (err) {
        console.error("Error fetching tasks:", err);
    }
}

async function fetchStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/projects/stats`);
        if (response.ok) {
            const stats = await response.json();
            if (stats.length > 0) {
                const s = stats[0];
                statTotal.textContent = `Total: ${s.total_tasks || 0}`;
                statHigh.textContent = `High: ${s.status_counts?.high || 0}`;
                statMed.textContent = `Med: ${s.status_counts?.medium || 0}`;
                statLow.textContent = `Low: ${s.status_counts?.low || 0}`;
            }
        }
    } catch (err) {
        updateStatsBar(currentTasks);
    }
}

function updateStatsBar(tasks) {
    let high = 0, med = 0, low = 0;
    tasks.forEach(t => {
        if (t.priority === "high") high++;
        else if (t.priority === "medium") med++;
        else if (t.priority === "low") low++;
    });
    statTotal.textContent = `Total: ${tasks.length}`;
    statHigh.textContent = `High: ${high}`;
    statMed.textContent = `Med: ${med}`;
    statLow.textContent = `Low: ${low}`;
}

function renderTaskList(tasks) {
    taskListContainer.innerHTML = "";
    taskCounter.textContent = `${tasks.length} item${tasks.length === 1 ? '' : 's'}`;

    if (tasks.length === 0) {
        const emptyDiv = document.createElement("div");
        emptyDiv.className = "empty-state";
        const emptyText = document.createElement("p");
        emptyText.textContent = "No tasks found. Add one from the sidebar!";
        emptyDiv.appendChild(emptyText);
        taskListContainer.appendChild(emptyDiv);
        return;
    }

    tasks.forEach(task => {
        const taskCard = document.createElement("div");
        taskCard.className = "task-item";
        taskCard.dataset.id = task.id;

        const infoSection = document.createElement("div");
        infoSection.className = "task-info";

        const titleEl = document.createElement("h3");
        titleEl.className = "task-title";
        titleEl.textContent = task.title;

        const metaEl = document.createElement("div");
        metaEl.className = "task-meta";

        const priorityBadge = document.createElement("span");
        priorityBadge.className = `priority-tag ${task.priority}`;
        priorityBadge.textContent = task.priority;

        const dueSpan = document.createElement("span");
        dueSpan.className = "due-badge";
        dueSpan.textContent = task.due_date ? `Due: ${task.due_date}` : "No due date";

        metaEl.appendChild(priorityBadge);
        metaEl.appendChild(dueSpan);

        infoSection.appendChild(titleEl);
        infoSection.appendChild(metaEl);

        const actionsSection = document.createElement("div");
        actionsSection.className = "task-actions";

        const editBtn = document.createElement("button");
        editBtn.className = "btn-small btn-edit";
        editBtn.textContent = "Edit";
        editBtn.type = "button";
        editBtn.addEventListener("click", () => openEditModal(task));

        const deleteBtn = document.createElement("button");
        deleteBtn.className = "btn-small btn-delete";
        deleteBtn.textContent = "Delete";
        deleteBtn.type = "button";
        deleteBtn.addEventListener("click", () => deleteTask(task.id));

        actionsSection.appendChild(editBtn);
        actionsSection.appendChild(deleteBtn);

        taskCard.appendChild(infoSection);
        taskCard.appendChild(actionsSection);

        taskListContainer.appendChild(taskCard);
    });
}

function attachEventListeners() {
    manualForm.addEventListener("submit", handleManualSubmit);
    taskTitleInput.addEventListener("input", () => {
        if (taskTitleInput.value.trim().length > 0) {
            titleError.style.display = "none";
        }
    });

    aiForm.addEventListener("submit", handleAISubmit);
    aiDescriptionInput.addEventListener("input", () => {
        if (aiDescriptionInput.value.trim().length > 0) {
            aiError.style.display = "none";
        }
    });

    editForm.addEventListener("submit", handleEditSubmit);
    btnCloseModal.addEventListener("click", closeEditModal);
    btnCancelEdit.addEventListener("click", closeEditModal);
    editModal.addEventListener("click", (e) => {
        if (e.target === editModal) closeEditModal();
    });

    btnSearch.addEventListener("click", handleSearch);
    btnClearSearch.addEventListener("click", () => {
        searchInput.value = "";
        btnClearSearch.style.display = "none";
        searchAlert.style.display = "none";
        fetchTasks(sortSelect.value);
    });

    sortSelect.addEventListener("change", (e) => {
        fetchTasks(e.target.value);
    });
}

async function handleManualSubmit(e) {
    e.preventDefault();

    const titleValue = taskTitleInput.value.trim();
    if (!titleValue) {
        titleError.textContent = "Task title is required.";
        titleError.style.display = "block";
        taskTitleInput.focus();
        return;
    }
    titleError.style.display = "none";

    const payload = {
        title: titleValue,
        priority: taskPrioritySelect.value,
        due_date: taskDueDateInput.value.trim() || null,
        project_id: DEFAULT_PROJECT_ID
    };

    try {
        const response = await fetch(`${API_BASE_URL}/tasks`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (response.status === 201) {
            taskTitleInput.value = "";
            taskDueDateInput.value = "";
            taskPrioritySelect.value = "medium";
            fetchTasks(sortSelect.value);
        } else {
            const errData = await response.json();
            alert(`Error: ${errData.detail || 'Failed to create task'}`);
        }
    } catch (err) {
        console.error("Network error adding task:", err);
    }
}

async function handleAISubmit(e) {
    e.preventDefault();

    const description = aiDescriptionInput.value.trim();
    if (!description) {
        aiError.textContent = "Please enter a task description.";
        aiError.style.display = "block";
        aiDescriptionInput.focus();
        return;
    }
    aiError.style.display = "none";

    const payload = {
        description: description,
        project_id: DEFAULT_PROJECT_ID
    };

    try {
        const response = await fetch(`${API_BASE_URL}/tasks/quick-add`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (response.status === 201) {
            aiDescriptionInput.value = "";
            fetchTasks(sortSelect.value);
        } else {
            const errData = await response.json();
            alert(`Quick-Add failed: ${errData.detail || 'Validation error'}`);
        }
    } catch (err) {
        console.error("Network error quick-adding task:", err);
    }
}

function openEditModal(task) {
    editTaskIdInput.value = task.id;
    editTitleInput.value = task.title;
    editDueDateInput.value = task.due_date || "";
    editPrioritySelect.value = task.priority;
    editTitleError.style.display = "none";
    editModal.style.display = "flex";
    editTitleInput.focus();
}

function closeEditModal() {
    editModal.style.display = "none";
    editForm.reset();
}

async function handleEditSubmit(e) {
    e.preventDefault();

    const taskId = editTaskIdInput.value;
    const titleVal = editTitleInput.value.trim();
    if (!titleVal) {
        editTitleError.textContent = "Title cannot be blank.";
        editTitleError.style.display = "block";
        return;
    }

    const payload = {
        title: titleVal,
        due_date: editDueDateInput.value.trim() || null,
        priority: editPrioritySelect.value
    };

    try {
        const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            closeEditModal();
            fetchTasks(sortSelect.value);
        }
    } catch (err) {
        console.error("Error updating task:", err);
    }
}

async function deleteTask(taskId) {
    if (!confirm("Delete this task?")) return;

    try {
        const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
            method: "DELETE"
        });

        if (response.ok) {
            fetchTasks(sortSelect.value);
        }
    } catch (err) {
        console.error("Error deleting task:", err);
    }
}

async function handleSearch() {
    const query = searchInput.value.trim();
    if (!query) {
        searchAlert.style.display = "none";
        fetchTasks(sortSelect.value);
        return;
    }

    const algo = searchAlgoSelect.value;
    try {
        const response = await fetch(`${API_BASE_URL}/tasks/search?title=${encodeURIComponent(query)}&algo=${algo}`);
        btnClearSearch.style.display = "inline-flex";

        if (response.status === 200) {
            const matchedTask = await response.json();
            renderTaskList([matchedTask]);
            searchAlert.className = "search-feedback success";
            searchAlert.textContent = `Found task (${algo.toUpperCase()} SEARCH): "${matchedTask.title}"`;
            searchAlert.style.display = "block";
        } else {
            renderTaskList([]);
            searchAlert.className = "search-feedback error";
            searchAlert.textContent = `No task with exact title "${query}" found.`;
            searchAlert.style.display = "block";
        }
    } catch (err) {
        console.error("Search error:", err);
    }
}
