from fastapi import APIRouter, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.investigation import (
    InvestigationRequest,
    InvestigationResponse,
    InvestigationListResponse
)
from app.orchestration.graph import run_investigation
from app.core.database import SessionLocal
from app.models.investigation import Investigation


router = APIRouter(
    prefix="/api/v1/investigations",
    tags=["Investigations"]
)


@router.post("", response_model=InvestigationResponse)
def create_investigation(payload: InvestigationRequest):
    db = SessionLocal()

    try:
        result = run_investigation(payload.request)

        if not result.get("validation", {}).get("passed", False):
            raise HTTPException(
                status_code=422,
                detail="Investigation failed validation"
            )

        investigation = Investigation(
            request=result["request"],
            task_type=result["task_type"],
            plan=result["plan"],
            analysis=result["analysis"],
            validation=result["validation"],
            report=result["report"]
        )

        db.add(investigation)
        db.commit()
        db.refresh(investigation)

        return investigation

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to save investigation"
        ) from exc

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Investigation execution failed"
        ) from exc

    finally:
        db.close()


@router.get("", response_model=InvestigationListResponse)
def list_investigations(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    db = SessionLocal()

    try:
        total = db.query(Investigation).count()

        items = (
            db.query(Investigation)
            .order_by(Investigation.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )

        return InvestigationListResponse(
            items=items,
            total=total,
            limit=limit,
            offset=offset
        )

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve investigation history"
        ) from exc

    finally:
        db.close()


@router.get("/{investigation_id}", response_model=InvestigationResponse)
def get_investigation(investigation_id: str):
    db = SessionLocal()

    try:
        investigation = (
            db.query(Investigation)
            .filter(Investigation.id == investigation_id)
            .first()
        )

        if investigation is None:
            raise HTTPException(
                status_code=404,
                detail="Investigation not found"
            )

        return investigation

    except HTTPException:
        raise

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve investigation"
        ) from exc

    finally:
        db.close()
