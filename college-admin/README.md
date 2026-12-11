# College Admin

FastAPI + SQLite + HTML/JS. CRUD for students and faculty with login, search, sort and range filter.

## Run
    pip install -r requirements.txt
    uvicorn main:app --reload

Open http://127.0.0.1:8000 (login: admin / admin123). API docs: /docs

## Status codes
| Code | When |
|------|------|
| 200 | Read, update, login succeeded |
| 201 | Record created |
| 204 | Record deleted |
| 400 | Invalid sort or order |
| 401 | Wrong password or not logged in |
| 404 | Record not found |
| 409 | Duplicate email |
| 422 | Validation failed |
