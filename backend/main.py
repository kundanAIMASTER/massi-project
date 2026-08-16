import os
import re
import time
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

from . import models, schemas
from .database import engine, get_db
from .algorithms import insertion_sort, binary_search, linear_search

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API")

@app.on_event("startup")
def init_default_data():
    db = next(get_db())
    try:
        user = db.query(models.User).filter(models.User.id == 1).first()
        if not user:
            user = models.User(email="ops.lead@blinkit.com")
            db.add(user)
            db.commit()
            db.refresh(user)

        project = db.query(models.Project).filter(models.Project.id == 1).first()
        if not project:
            project = models.Project(owner_id=user.id)
            db.add(project)
            db.commit()
            db.refresh(project)
    finally:
        db.close()

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = (time.time() - start) * 1000
    print(f"[{request.method}] {request.url.path} - {response.status_code} ({duration_ms:.2f}ms)")
    return response

# CORS configuration
origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# --- User Endpoints ---

@app.post("/users", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_user = models.User(email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users", response_model=List[schemas.User])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.User).offset(skip).limit(limit).all()


# --- Project Endpoints ---

@app.post("/projects", response_model=schemas.Project, status_code=status.HTTP_201_CREATED)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    owner = db.query(models.User).filter(models.User.id == project.owner_id).first()
    if not owner:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Owner not found")
        
    db_project = models.Project(owner_id=project.owner_id)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@app.get("/projects", response_model=List[schemas.Project])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Project).offset(skip).limit(limit).all()

@app.get("/projects/stats")
def get_project_stats(db: Session = Depends(get_db)):
    # Aggregation query executed in SQL via join and group_by
    total_counts = (
        db.query(
            models.Project.id.label("project_id"),
            func.count(models.Task.id).label("total_tasks")
        )
        .outerjoin(models.Task, models.Project.id == models.Task.project_id)
        .group_by(models.Project.id)
        .all()
    )

    status_counts = (
        db.query(
            models.Project.id.label("project_id"),
            models.Task.priority.label("priority"),
            func.count(models.Task.id).label("count")
        )
        .outerjoin(models.Task, models.Project.id == models.Task.project_id)
        .group_by(models.Project.id, models.Task.priority)
        .all()
    )

    result = []
    for proj_id, total in total_counts:
        breakdown = {}
        for s_proj_id, priority, count in status_counts:
            if s_proj_id == proj_id and priority is not None:
                breakdown[priority] = count
        result.append({
            "project_id": proj_id,
            "total_tasks": total,
            "status_counts": breakdown
        })
    return result


# --- Natural Language Task Parser ---

def parse_task_description(description: str):
    desc_lower = description.lower()

    # Determine priority based on keyword groups
    priority = "medium"
    if "urgent" in desc_lower or "asap" in desc_lower:
        priority = "high"
    elif "whenever" in desc_lower or "low priority" in desc_lower:
        priority = "low"

    # Match due date phrases in priority order
    due_date_hint = None
    matched_phrase = None

    date_phrases = [
        "today",
        "tomorrow",
        "next week",
        "next monday",
        "next tuesday",
        "next wednesday",
        "next thursday",
        "next friday",
        "next saturday",
        "next sunday",
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday"
    ]

    for phrase in date_phrases:
        if phrase in desc_lower:
            due_date_hint = phrase
            matched_phrase = phrase
            break

    # Strip matched keywords from title
    title = description
    for kw in ["urgent", "asap", "whenever", "low priority"]:
        title = re.sub(re.escape(kw), "", title, flags=re.IGNORECASE)

    if matched_phrase:
        title = re.sub(re.escape(matched_phrase), "", title, flags=re.IGNORECASE)

    title = title.strip()
    if not title:
        title = "Untitled task"

    return {
        "title": title,
        "priority": priority,
        "due_date_hint": due_date_hint
    }


@app.post("/tasks/quick-add", response_model=schemas.Task, status_code=status.HTTP_201_CREATED)
def quick_add_task(request_data: schemas.QuickAddRequest, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == request_data.project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Project does not exist"
        )

    # Prompt structure for zero-shot extraction
    system_instruction = "Extract title, priority (low/medium/high), and due date from the task description."
    user_input = request_data.description

    parsed = parse_task_description(request_data.description)

    task_create = schemas.TaskCreate(
        title=parsed["title"],
        priority=parsed["priority"],
        due_date=parsed["due_date_hint"],
        project_id=request_data.project_id
    )

    db_task = models.Task(
        title=task_create.title,
        priority=task_create.priority,
        due_date=task_create.due_date,
        project_id=task_create.project_id
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


# --- Task CRUD & Algorithm Routes ---

@app.post("/tasks", response_model=schemas.Task, status_code=status.HTTP_201_CREATED)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == task.project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Project does not exist"
        )
        
    db_task = models.Task(
        title=task.title,
        priority=task.priority,
        due_date=task.due_date,
        project_id=task.project_id
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/tasks", response_model=List[schemas.Task])
def get_tasks(skip: int = 0, limit: int = 100, sort: Optional[str] = None, db: Session = Depends(get_db)):
    tasks = db.query(models.Task).offset(skip).limit(limit).all()

    if sort == "priority":
        priority_rank = {"low": 1, "medium": 2, "high": 3}
        task_dicts = []
        for t in tasks:
            task_dicts.append({
                "id": t.id,
                "title": t.title,
                "priority": t.priority,
                "due_date": t.due_date,
                "project_id": t.project_id,
                "priority_rank": priority_rank.get(t.priority, 0)
            })

        insertion_sort(task_dicts, "priority_rank")
        return task_dicts

    elif sort == "due_date":
        task_dicts = []
        for t in tasks:
            task_dicts.append({
                "id": t.id,
                "title": t.title,
                "priority": t.priority,
                "due_date": t.due_date or "",
                "project_id": t.project_id
            })
        insertion_sort(task_dicts, "due_date")
        return task_dicts

    return tasks

@app.get("/tasks/search", response_model=schemas.Task)
def search_tasks(title: str, algo: str = "binary", db: Session = Depends(get_db)):
    tasks = db.query(models.Task).all()
    index = [{"id": t.id, "title": t.title} for t in tasks]

    found_id = None

    if algo == "binary":
        insertion_sort(index, "title")
        idx = binary_search(index, title, "title")
        if idx != -1:
            found_id = index[idx]["id"]
    else:
        idx = linear_search(index, title, "title")
        if idx != -1:
            found_id = index[idx]["id"]

    if found_id is None:
        raise HTTPException(status_code=404, detail=f"Task with title '{title}' not found")

    task = db.query(models.Task).filter(models.Task.id == found_id).first()
    return task

@app.get("/tasks/{task_id}", response_model=schemas.Task)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=schemas.Task)
def update_task(task_id: int, task_update: schemas.TaskUpdate, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_fields = task_update.dict(exclude_unset=True)
    for field, val in update_fields.items():
        setattr(db_task, field, val)

    db.commit()
    db.refresh(db_task)
    return db_task

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted successfully", "id": task_id}
