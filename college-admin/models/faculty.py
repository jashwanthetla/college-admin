from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String

from database import Base


class Faculty(Base):
    __tablename__ = "faculty"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    department = Column(String, nullable=False)
    experience = Column(Integer, nullable=False)


class FacultySchema(BaseModel):
    name: str = Field(min_length=1)
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")
    department: str = Field(min_length=1)
    experience: int = Field(ge=0, le=60)
