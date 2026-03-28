from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.investigation import InvestigationDetailRead
from app.services.investigation_service import get_investigation_details


router = APIRouter(tags=["investigations"])


@router.get("/investigations/{investigation_id}", response_model=InvestigationDetailRead)
def get_investigation_details_endpoint(
    investigation_id: int,
    db: Session = Depends(get_db),
) -> InvestigationDetailRead:
    investigation = get_investigation_details(db, investigation_id)
    if investigation is None:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return investigation
