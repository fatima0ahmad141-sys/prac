import logging
import os

import groq
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.orm import Session

import ai
import models
import schemas
from database import Base, engine, get_db
from security import create_token, get_current_user, hash_password, verify_password

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("taskflow")

Base.metadata.create_all(engine)  # creates the tables if they don't exist

app = FastAPI(title="TaskFlow API")

# The sites that are allowed to call this API
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


# ---------- auth ----------


@app.post("/auth/register", status_code=201, response_model=schemas.UserOut)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(models.User).where(models.User.email == email)):
        raise HTTPException(409, "Email already used")
    user = models.User(email=email, name=data.name, password_hash=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(models.User).where(models.User.email == form.username.lower()))
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"access_token": create_token(user.id), "token_type": "bearer"}


@app.get("/auth/me", response_model=schemas.UserOut)
def me(user: models.User = Depends(get_current_user)):
    return user


# ---------- tasks ----------


def get_own_task(db: Session, task_id: int, user: models.User) -> models.Task:
    # someone else's task is a 404, like it doesn't exist
    task = db.get(models.Task, task_id)
    if task is None or task.user_id != user.id:
        raise HTTPException(404, "Task not found")
    return task


def save_changes(db: Session, task: models.Task, changes: dict) -> models.Task:
    for field, value in changes.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@app.get("/tasks", response_model=list[schemas.Task])
def list_tasks(
    status: schemas.Status | None = None,
    priority: schemas.Priority | None = None,
    q: str | None = Query(None, max_length=100, description="Search in the titles"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    stmt = select(models.Task).where(models.Task.user_id == user.id)
    if status:
        stmt = stmt.where(models.Task.status == status)
    if priority:
        stmt = stmt.where(models.Task.priority == priority)
    if q:
        stmt = stmt.where(models.Task.title.ilike(f"%{q}%"))  # any case
    return db.scalars(stmt.order_by(models.Task.id).offset(skip).limit(limit)).all()


@app.get("/stats", response_model=schemas.Stats)
def stats(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    # SELECT status, COUNT(*) FROM tasks WHERE user_id = ? GROUP BY status
    stmt = (
        select(models.Task.status, func.count())
        .where(models.Task.user_id == user.id)
        .group_by(models.Task.status)
    )
    counts = dict(db.execute(stmt).all())
    return {status: counts.get(status, 0) for status in ("todo", "doing", "done")}


@app.get("/tasks/{task_id}", response_model=schemas.Task)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return get_own_task(db, task_id, user)


@app.post("/tasks", status_code=201, response_model=schemas.Task)
def create_task(
    data: schemas.TaskCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    task = models.Task(**data.model_dump(), user_id=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.put("/tasks/{task_id}", response_model=schemas.Task)
def replace_task(
    task_id: int,
    data: schemas.TaskCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return save_changes(db, get_own_task(db, task_id, user), data.model_dump())


@app.patch("/tasks/{task_id}", response_model=schemas.Task)
def update_task(
    task_id: int,
    data: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    changes = data.model_dump(exclude_unset=True)  # only the fields that were sent
    return save_changes(db, get_own_task(db, task_id, user), changes)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    db.delete(get_own_task(db, task_id, user))
    db.commit()


NEXT_STATUS = {"todo": "doing", "doing": "done"}


@app.post("/tasks/{task_id}/move", response_model=schemas.Task)
def move_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    # todo -> doing -> done
    task = get_own_task(db, task_id, user)
    if task.status not in NEXT_STATUS:
        raise HTTPException(409, "The task is already done")
    return save_changes(db, task, {"status": NEXT_STATUS[task.status]})


# ---------- AI ----------


@app.post("/ai/summary", response_model=ai.Summary)
def ai_summary(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    # Send only what the AI needs: titles, status and priority -- at most 50 tasks
    stmt = select(models.Task).where(models.Task.user_id == user.id).limit(50)
    tasks = [
        {"title": t.title, "status": t.status, "priority": t.priority}
        for t in db.scalars(stmt)
    ]
    if not tasks:
        raise HTTPException(400, "Add a few tasks first")
    try:
        return ai.summarize(tasks)
    except groq.RateLimitError:
        log.warning("AI rate limit hit for user %s", user.id)
        raise HTTPException(429, "The AI is busy, try again in a minute")
    except (groq.APIError, ValueError):
        log.exception("AI call failed")
        raise HTTPException(502, "The AI couldn't answer, try again")