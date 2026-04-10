from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User

TOP_CITIES_LIMIT = 5

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/count")
def count_users(db: Session = Depends(get_db)) -> dict[str, int]:
    total = db.query(func.count(User.id)).scalar() or 0
    return {"count": int(total)}


@router.get("/average-age")
def average_age(db: Session = Depends(get_db)) -> dict[str, float]:
    avg_age = db.query(func.avg(User.age)).scalar()
    return {"average_age": float(avg_age) if avg_age is not None else 0.0}


@router.get("/top-cities")
def top_cities(db: Session = Depends(get_db)) -> dict[str, list[dict[str, int | str]]]:
    rows = (
        db.query(User.city, func.count(User.id).label("count"))
        .filter(User.city.isnot(None), User.city != "")
        .group_by(User.city)
        .order_by(func.count(User.id).desc())
        .limit(TOP_CITIES_LIMIT)
        .all()
    )

    top_city_stats = [{"city": city, "count": int(count)} for city, count in rows]
    return {"top_cities": top_city_stats}
