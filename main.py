from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from database import Base, engine
from models.faculty import Faculty, FacultySchema
from models.student import Student, StudentSchema
from routes import auth
from routes.crud import crud_router

Base.metadata.create_all(engine)

app = FastAPI(title="College Admin")
app.include_router(auth.router)
app.include_router(crud_router("students", Student, StudentSchema, "cgpa"))
app.include_router(crud_router("faculty", Faculty, FacultySchema, "experience"))
app.mount("/", StaticFiles(directory="static", html=True), name="static")
