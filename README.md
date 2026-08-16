# TaskFlow — Dark-Store Operations Task Management

TaskFlow is an internal task and project management platform designed for dark-store engineering operations. The system helps pods organize tasks under projects, monitor live task statistics, search and sort tasks efficiently using custom algorithms, and quickly create structured task records from natural language descriptions.

---

## 1. Setup and Local Execution

### Prerequisites
- Python 3.10 or higher
- Web browser (Chrome, Edge, Firefox, etc.)

### Installation

```bash
# 1. Navigate to the project directory
cd PROJECT

# 2. Create and activate a virtual environment
python -m venv venv

# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Windows CMD:
.\venv\Scripts\activate.bat
# On macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Running Locally (Two-Process Mode)

#### Terminal 1 — Start the Backend
```bash
uvicorn backend.main:app --reload --port 8000
```
- API Base URL: `http://127.0.0.1:8000`
- Swagger UI Documentation: `http://127.0.0.1:8000/docs`

#### Terminal 2 — Start the Frontend
```bash
cd frontend
python -m http.server 5500
```
- Web Dashboard: `http://localhost:5500`

---

## 2. Database Schema

The database is built on SQLite using SQLAlchemy ORM and consists of three relational tables:

### `users`
- `id`: Integer, Primary Key, Auto-increment
- `email`: String, Unique, Not Null

### `projects`
- `id`: Integer, Primary Key, Auto-increment
- `owner_id`: Integer, Foreign Key (`users.id`), Not Null

### `tasks`
- `id`: Integer, Primary Key, Auto-increment
- `title`: String, Not Null
- `priority`: String, Not Null (Allowed values: `"low"`, `"medium"`, `"high"`)
- `due_date`: String, Nullable (Stores raw text phrases like `"today"`, `"next friday"`, or formatted dates)
- `project_id`: Integer, Foreign Key (`projects.id`), Not Null

---

## 3. API Endpoints

### Users

#### `POST /users` (Create User)
Request:
```json
{
  "email": "lead.engineer@blinkit.com"
}
```
Response (`201 Created`):
```json
{
  "email": "lead.engineer@blinkit.com",
  "id": 2
}
```

#### `GET /users` (List Users)
Response (`200 OK`):
```json
[
  {
    "email": "ops.lead@blinkit.com",
    "id": 1
  },
  {
    "email": "lead.engineer@blinkit.com",
    "id": 2
  }
]
```

---

### Projects

#### `POST /projects` (Create Project)
Request:
```json
{
  "owner_id": 1
}
```
Response (`201 Created`):
```json
{
  "owner_id": 1,
  "id": 2
}
```

#### `GET /projects` (List Projects)
Response (`200 OK`):
```json
[
  {
    "owner_id": 1,
    "id": 1
  },
  {
    "owner_id": 1,
    "id": 2
  }
]
```

#### `GET /projects/stats` (Project Statistics)
Calculates per-project task counts and breakdown by priority status directly in SQL using aggregate `COUNT` and `GROUP BY` across a `JOIN`.
Response (`200 OK`):
```json
[
  {
    "project_id": 1,
    "total_tasks": 15,
    "status_counts": {
      "high": 6,
      "medium": 5,
      "low": 4
    }
  }
]
```

---

### Tasks

#### `POST /tasks` (Create Task)
Request:
```json
{
  "title": "Inspect cold storage ventilation dampers",
  "priority": "high",
  "due_date": "tomorrow",
  "project_id": 1
}
```
Response (`201 Created`):
```json
{
  "title": "Inspect cold storage ventilation dampers",
  "priority": "high",
  "due_date": "tomorrow",
  "project_id": 1,
  "id": 16
}
```

#### `GET /tasks` (List Tasks)
Response (`200 OK`):
```json
[
  {
    "title": "Inspect freezer temperature telemetry sensors",
    "priority": "high",
    "due_date": "today",
    "project_id": 1,
    "id": 1
  },
  {
    "title": "Restock barcode scanner battery backups",
    "priority": "medium",
    "due_date": "tomorrow",
    "project_id": 1,
    "id": 2
  }
]
```

#### `GET /tasks/{id}` (Get Task by ID)
Response (`200 OK`):
```json
{
  "title": "Inspect cold storage ventilation dampers",
  "priority": "high",
  "due_date": "tomorrow",
  "project_id": 1,
  "id": 16
}
```

#### `PUT /tasks/{id}` (Update Task)
Request:
```json
{
  "priority": "low",
  "due_date": "next week"
}
```
Response (`200 OK`):
```json
{
  "title": "Inspect cold storage ventilation dampers",
  "priority": "low",
  "due_date": "next week",
  "project_id": 1,
  "id": 16
}
```

#### `DELETE /tasks/{id}` (Delete Task)
Response (`200 OK`):
```json
{
  "message": "Task deleted successfully",
  "id": 16
}
```

---

### Sorting & Search (Algorithms Engine)

#### `GET /tasks?sort=priority` (Sorted by Priority)
Fetches tasks from the database, maps priority to rank values (`low=1, medium=2, high=3`), and applies custom in-place `insertion_sort`.
Response (`200 OK`):
```json
[
  {
    "title": "Organize shelf racks aisle 3B",
    "priority": "low",
    "due_date": null,
    "project_id": 1,
    "id": 7
  },
  {
    "title": "Restock barcode scanner battery backups",
    "priority": "medium",
    "due_date": "tomorrow",
    "project_id": 1,
    "id": 2
  },
  {
    "title": "Inspect freezer temperature telemetry sensors",
    "priority": "high",
    "due_date": "today",
    "project_id": 1,
    "id": 1
  }
]
```

#### `GET /tasks/search?title={title}&algo={binary|linear}` (Search Tasks)
Builds an in-memory title index from tasks and locates the exact record using `binary_search` (after sorting the index with `insertion_sort`) or `linear_search`.
- Example: `GET /tasks/search?title=Inspect freezer temperature telemetry sensors&algo=binary`
Response (`200 OK`):
```json
{
  "title": "Inspect freezer temperature telemetry sensors",
  "priority": "high",
  "due_date": "today",
  "project_id": 1,
  "id": 1
}
```

---

### AI Quick-Add

#### `POST /tasks/quick-add`
Takes natural language text, parses priority, due date hint, and clean title, validates fields against Pydantic schema, and inserts a task row into the database.
Request:
```json
{
  "description": "Fix cold chain temperature sensor urgent next friday",
  "project_id": 1
}
```
Response (`201 Created`):
```json
{
  "title": "Fix cold chain temperature sensor",
  "priority": "high",
  "due_date": "next friday",
  "project_id": 1,
  "id": 17
}
```

---

## 4. Algorithms Analysis & Benchmarks

### Time Complexity

| Algorithm | Function | Best Case | Worst Case | Space Complexity |
| :--- | :--- | :--- | :--- | :--- |
| Insertion Sort | `insertion_sort(records, key)` | O(N) | O(N^2) | O(1) in-place |
| Binary Search | `binary_search(sorted_records, target, key)` | O(1) | O(log N) | O(1) |
| Linear Search | `linear_search(records, target, key)` | O(1) | O(N) | O(1) |

### Comparison Count Benchmarks

Benchmark counts measured using the counting wrappers (`insertion_sort_count`, `binary_search_count`, `linear_search_count`) across realistic task dataset sizes:

| Dataset Size | Linear Search (Comparisons) | Insertion Sort (Comparisons) | Binary Search (Comparisons on Sorted Data) |
| :--- | :--- | :--- | :--- |
| 10 Tasks | 10 | 32 | 3 |
| 500 Tasks | 500 | 54,769 | 17 |
| 3,000 Tasks | 3,000 | 2,065,707 | 23 |

*(Raw benchmark counts are saved in `benchmark_results.json`)*

### Sort-First Justification

In dark-store operations, teams read and search task lists dozens of times per shift while creating new tasks only occasionally. At small sizes (10 tasks), doing 32 comparisons once to sort the list is completely fine and reduces all subsequent searches to just 3 comparisons. However, at larger sizes like 3,000 tasks, insertion sort requires over 2 million comparisons due to its O(N^2) complexity, whereas linear search takes at most 3,000 comparisons. Therefore, sorting upfront is only worth it if the sorted list is cached and reused for many repeated searches, rather than sorting from scratch on every single lookup request.

### Running Test and Benchmark Scripts

```bash
# Run automated pass/fail algorithm checks (7 cases)
python check_algorithms.py

# Run seeding and comparison benchmark runner
python seed.py
```

---

## 5. AI Quick-Add Prompting Rationale

### Prompting Strategy (< 300 words)

The quick-add feature uses a **zero-shot structured extraction** approach. In zero-shot prompting, the system instruction directly specifies the role, required output fields, and classification rules without including full worked example pairs in the prompt:

- **System Role**: "Extract title, priority (low/medium/high), and due date from the task description."
- **User Input**: "Task Description: {description}"

**Why Zero-Shot was Chosen**:
1. **Low Token Overhead & Latency**: Omitting few-shot example blocks saves tokens on every API call, which keeps latency low for quick task creation in fast-paced operational workflows.
2. **Reliable Rule-Based Fallback**: Because the priority classes (`low`, `medium`, `high`) and date phrases are well-defined, zero-shot structured parsing provides consistent field extraction. Combined with our deterministic mock parser and strict Pydantic validation, the system runs with zero third-party API dependencies and 100% test reproducibility.

### Worked Parser Examples

| # | Input Description | Parsed JSON Output | Reason |
| :--- | :--- | :--- | :--- |
| 1 | `"Deploy dark-store inventory telemetry patch urgent today"` | `{"title": "Deploy dark-store inventory telemetry patch", "priority": "high", "due_date_hint": "today"}` | Matched "urgent" for high priority; extracted "today" as due date; both stripped from title. |
| 2 | `"Calibrate weighing scale pod 4 next friday"` | `{"title": "Calibrate weighing scale pod 4", "priority": "medium", "due_date_hint": "next friday"}` | No priority word defaults to "medium"; "next friday" extracted as due date hint. |
| 3 | `"Clean dispatch roller bearings whenever"` | `{"title": "Clean dispatch roller bearings", "priority": "low", "due_date_hint": null}` | Matched "whenever" for low priority; no date phrase found (`null`). |
| 4 | `"asap urgent replace thermal receipt printer tomorrow"` | `{"title": "replace thermal receipt printer", "priority": "high", "due_date_hint": "tomorrow"}` | Matched "asap" and "urgent", both stripped from title; "tomorrow" extracted as date. |
| 5 | `"Low priority inspect aisle 3C lighting next monday"` | `{"title": "inspect aisle 3C lighting", "priority": "low", "due_date_hint": "next monday"}` | Matched "Low priority" for low priority; "next monday" extracted as date. |
