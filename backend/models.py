from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)

    # A user owns many projects
    projects = relationship("Project", back_populates="owner")

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Wire User <-> Project relationship
    owner = relationship("User", back_populates="projects")
    
    # A project contains many tasks
    tasks = relationship("Task", back_populates="project")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    # Priority is restricted to "low", "medium", "high" - we'll handle validation in Pydantic/API
    priority = Column(String, nullable=False)
    # Due date stored as plain text
    due_date = Column(String, nullable=True)
    
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    # Wire Project <-> Task relationship
    project = relationship("Project", back_populates="tasks")
