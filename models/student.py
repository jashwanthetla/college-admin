from pydantic import BaseModel, Field
from sqlalchemy import Column, Float, Integer, String

from database import Base


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    department = Column(String, nullable=False)
    cgpa = Column(Float, nullable=False)


class StudentSchema(BaseModel):
    name: str = Field(min_length=1)
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")
    department: str = Field(min_length=1)
    cgpa: float = Field(ge=0, le=10)
