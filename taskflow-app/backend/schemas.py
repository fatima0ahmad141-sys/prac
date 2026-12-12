from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Status = Literal["todo", "doing", "done"]
Priority = Literal["low", "medium", "high"]


# ---------- users ----------


class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=8, max_length=100)


class UserOut(BaseModel):  # no password here, so it is never sent back
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    name: str


# ---------- tasks ----------


class TaskCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=100)
    priority: Priority = "medium"


class TaskUpdate(BaseModel):  # PATCH: send only what you want to change
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(default="", min_length=1, max_length=100)
    priority: Priority = "medium"
    status: Status = "todo"


class Stats(BaseModel):  # GET /stats: how many tasks in each column
    todo: int
    doing: int
    done: int


class Task(TaskCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: Status
    created_at: datetime