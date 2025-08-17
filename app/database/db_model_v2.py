from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy import Column, String, ForeignKey, Boolean, DateTime, JSON, Enum as PgEnum
from datetime import datetime, timezone
from uuid import uuid4
from app.database.db import Base
import enum


# ENUM for user roles
class UserRole(enum.Enum):
    admin = "admin"
    maintainer = "maintainer"
    reader = "reader"

# USER table
class User(Base):
    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    mail = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    # role = Column(PgEnum(UserRole, name="userrole_enum"), nullable=False)

    #projects = relationship("Project", back_populates="user")
    project_roles = relationship("ProjectUser", back_populates="user", cascade="all, delete-orphan")
    module_roles = relationship("ModuleUser", back_populates="user", cascade="all, delete-orphan")



# PROJECT table
class Project(Base):
    __tablename__ = "projects"

    project_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    project_name = Column(String, unique=True, nullable=False)
    # user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=True)

    # user = relationship("User", back_populates="projects")
    modules = relationship("Module", back_populates="project", cascade="all, delete-orphan")
    user_roles = relationship("ProjectUser", back_populates="project", cascade="all, delete-orphan")



# MODULE table
class Module(Base):
    __tablename__ = "modules"

    module_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    module_name = Column(String, nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False)
    schema = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="modules")
    user_roles = relationship("ModuleUser", back_populates="module", cascade="all, delete-orphan")


# PROJECT-USER role mapping table
class ProjectUser(Base):
    __tablename__ = "project_users"

    #id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), primary_key=True, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id",ondelete="CASCADE"), primary_key=True, nullable=False)
    role = Column(PgEnum(UserRole, name="userrole_enum"), nullable=False)

    user = relationship("User", back_populates="project_roles")
    project = relationship("Project", back_populates="user_roles")


# MODULE-USER role mapping table
class ModuleUser(Base):
    __tablename__ = "module_users"

    #id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    module_id = Column(UUID(as_uuid=True), ForeignKey("modules.module_id", ondelete="CASCADE"), primary_key=True, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True, nullable=False)
    role = Column(PgEnum(UserRole, name="userrole_enum"), nullable=False)

    user = relationship("User", back_populates="module_roles")
    module = relationship("Module", back_populates="user_roles")


class Session(Base):
    __tablename__ = "sessions"
    jid = Column(String, primary_key=True, unique=True, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    issued_at = Column(DateTime, nullable=False)    
    expires_at = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)    

    user = relationship("User", backref="sessions")