from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.alert import AlertDetailRead, AlertRead, AlertStatusUpdate
from app.schemas.note import NoteCreate, NoteRead
from app.services.alert_service import create_alert_note, get_alert_details, get_alerts, update_alert_status


router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=list[AlertRead])
def list_alerts_endpoint(db: Session = Depends(get_db)) -> list[AlertRead]:
    return get_alerts(db)


@router.get("/alerts/{alert_id}", response_model=AlertDetailRead)
def get_alert_details_endpoint(alert_id: int, db: Session = Depends(get_db)) -> AlertDetailRead:
    alert = get_alert_details(db, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/alerts/{alert_id}/status", response_model=AlertDetailRead)
def update_alert_status_endpoint(
    alert_id: int,
    payload: AlertStatusUpdate,
    db: Session = Depends(get_db),
) -> AlertDetailRead:
    try:
        alert = update_alert_status(db, alert_id, payload.status)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")

    db.commit()
    return alert


@router.post("/alerts/{alert_id}/notes", response_model=NoteRead)
def create_alert_note_endpoint(
    alert_id: int,
    payload: NoteCreate,
    db: Session = Depends(get_db),
) -> NoteRead:
    try:
        note = create_alert_note(db, alert_id, payload.body)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if note is None:
        raise HTTPException(status_code=404, detail="Alert not found")

    db.commit()
    return note
