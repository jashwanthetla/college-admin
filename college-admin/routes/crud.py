from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from routes.auth import require_login


def crud_router(name, Model, Schema, range_field):
    """CRUD + search / sort / range for one table."""
    router = APIRouter(prefix=f"/api/{name}", tags=[name], dependencies=[Depends(require_login)])

    def find(db, item_id):
        item = db.get(Model, item_id)
        if not item:
            raise HTTPException(404, "Record not found")
        return item

    def save(db, item):
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(409, "Email already exists")
        db.refresh(item)
        return item

    def to_dict(item):
        return {c.name: getattr(item, c.name) for c in Model.__table__.columns}

    @router.get("")
    def list_items(search: str = "", sort: str = "id", order: str = "asc",
                   min: float | None = None, max: float | None = None,
                   db: Session = Depends(get_db)):
        if sort not in Model.__table__.columns.keys() or order not in ("asc", "desc"):
            raise HTTPException(400, "Invalid sort or order")
        q = db.query(Model)
        if search:
            q = q.filter(or_(*(c.icontains(search, autoescape=True)
                               for c in (Model.name, Model.email, Model.department))))
        column = getattr(Model, range_field)
        if min is not None:
            q = q.filter(column >= min)
        if max is not None:
            q = q.filter(column <= max)
        return [to_dict(i) for i in q.order_by(getattr(getattr(Model, sort), order)())]

    @router.get("/{item_id}")
    def get_item(item_id: int, db: Session = Depends(get_db)):
        return to_dict(find(db, item_id))

    @router.post("", status_code=201)
    def create_item(data: Schema, db: Session = Depends(get_db)):
        item = Model(**data.model_dump())
        db.add(item)
        return to_dict(save(db, item))

    @router.put("/{item_id}")
    def update_item(item_id: int, data: Schema, db: Session = Depends(get_db)):
        item = find(db, item_id)
        for key, value in data.model_dump().items():
            setattr(item, key, value)
        return to_dict(save(db, item))

    @router.delete("/{item_id}", status_code=204)
    def delete_item(item_id: int, db: Session = Depends(get_db)):
        db.delete(find(db, item_id))
        db.commit()
        return Response(status_code=204)

    return router
