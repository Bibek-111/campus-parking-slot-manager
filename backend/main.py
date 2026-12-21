from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from .database import get_db, init_db
from .models import Slot
from .schemas import SlotCreate, SlotResponse, SlotUpdate


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield


app = FastAPI(
    title="Campus Parking Slot Manager API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _commit_or_raise(db: Session, operation: str) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        original_error = str(exc.orig).lower()
        if (
            "unique constraint failed" in original_error
            and "vehicle_number" in original_error
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A slot with this vehicle number already exists.",
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot {operation}: slot data violates a database constraint.",
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not {operation} because of a database error.",
        ) from exc


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Campus Parking Slot Manager API",
        "status": "running",
        "docs": "/docs",
    }


@app.post(
    "/slots/",
    response_model=SlotResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_slot(payload: SlotCreate, db: Session = Depends(get_db)) -> Slot:
    slot = Slot(**payload.model_dump())
    db.add(slot)
    _commit_or_raise(db, "create slot")
    db.refresh(slot)
    return slot


@app.get("/slots/", response_model=list[SlotResponse])
def list_slots(db: Session = Depends(get_db)) -> list[Slot]:
    return list(db.scalars(select(Slot).order_by(Slot.slot_id)).all())


@app.get("/slots/{slot_id}", response_model=SlotResponse)
def get_slot(slot_id: int, db: Session = Depends(get_db)) -> Slot:
    slot = db.get(Slot, slot_id)
    if slot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Parking slot {slot_id} was not found.",
        )
    return slot


@app.put("/slots/{slot_id}", response_model=SlotResponse)
def update_slot(
    slot_id: int,
    payload: SlotUpdate,
    db: Session = Depends(get_db),
) -> Slot:
    slot = db.get(Slot, slot_id)
    if slot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Parking slot {slot_id} was not found.",
        )

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(slot, field, value)
    _commit_or_raise(db, "update slot")
    db.refresh(slot)
    return slot


@app.delete(
    "/slots/{slot_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_slot(slot_id: int, db: Session = Depends(get_db)) -> Response:
    slot = db.get(Slot, slot_id)
    if slot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Parking slot {slot_id} was not found.",
        )
    db.delete(slot)
    _commit_or_raise(db, "delete slot")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/stats/total-vehicles")
def total_vehicles(db: Session = Depends(get_db)) -> dict[str, int]:
    total = db.scalar(
        select(func.count(Slot.slot_id)).where(
            Slot.status == "Occupied",
            Slot.vehicle_number.is_not(None),
        )
    )
    return {"total_vehicles": int(total or 0)}


@app.get("/stats/busiest-zone")
def busiest_zone(db: Session = Depends(get_db)) -> dict[str, list[str] | int]:
    occupied_count = func.sum(
        case((Slot.status == "Occupied", 1), else_=0)
    ).label("occupied_count")
    rows = db.execute(
        select(Slot.slot_zone, occupied_count)
        .group_by(Slot.slot_zone)
        .order_by(Slot.slot_zone)
    ).all()

    if not rows:
        return {"busiest_zones": [], "occupied_count": 0}

    max_occupied = max(int(row.occupied_count or 0) for row in rows)
    return {
        "busiest_zones": [
            row.slot_zone
            for row in rows
            if int(row.occupied_count or 0) == max_occupied
        ],
        "occupied_count": max_occupied,
    }


@app.get("/stats/zone-summary")
def zone_summary(db: Session = Depends(get_db)) -> list[dict[str, int | str]]:
    occupied_count = func.sum(
        case((Slot.status == "Occupied", 1), else_=0)
    ).label("occupied_count")
    free_count = func.sum(
        case((Slot.status == "Free", 1), else_=0)
    ).label("free_count")
    rows = db.execute(
        select(Slot.slot_zone, occupied_count, free_count)
        .group_by(Slot.slot_zone)
        .order_by(Slot.slot_zone)
    ).all()

    return [
        {
            "slot_zone": row.slot_zone,
            "occupied_slots": int(row.occupied_count or 0),
            "free_slots": int(row.free_count or 0),
        }
        for row in rows
    ]