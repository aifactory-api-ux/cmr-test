"""Opportunities router with CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List

from backend.db import get_db
from backend.models import User
from backend.schemas import (
    OpportunityBase,
    OpportunityCreate,
    OpportunityUpdate,
    OpportunityFilter,
    OpportunityListResponse,
    AISummary,
)
from backend.crud import (
    create_opportunity,
    get_opportunity,
    get_opportunities,
    update_opportunity,
    delete_opportunity,
    opportunity_to_base,
)
from backend.dependencies import get_current_user_required
from backend.ai_service import (
    create_ai_summary,
    get_ai_summaries_for_opportunity,
    AIAPITimeoutError,
    AIAPIConnectionError,
    AIAPIResponseError,
)


router = APIRouter(prefix="/api/opportunities", tags=["opportunities"])


@router.get("", response_model=OpportunityListResponse)
async def list_opportunities(
    status: str = Query(default=None, description="Filter by status"),
    responsible_id: str = Query(default=None, description="Filter by responsible user ID"),
    priority: str = Query(default=None, description="Filter by priority"),
    search: str = Query(default=None, description="Search in title, description, observations"),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """List all opportunities with filtering and pagination."""
    filters = OpportunityFilter(
        status=status,
        responsible_id=responsible_id,
        priority=priority,
        search=search,
        page=page,
        page_size=page_size,
    )

    opportunities, total = get_opportunities(db, filters=filters)

    return OpportunityListResponse(
        total=total,
        page=page,
        page_size=page_size,
        opportunities=[OpportunityBase(**opportunity_to_base(opp)) for opp in opportunities],
    )


@router.post("", response_model=OpportunityBase, status_code=status.HTTP_201_CREATED)
async def create_new_opportunity(
    opportunity_data: OpportunityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Create a new opportunity."""
    try:
        opportunity = create_opportunity(db, opportunity_data)
        return OpportunityBase(**opportunity_to_base(opportunity))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/{opportunity_id}", response_model=OpportunityBase)
async def get_opportunity_detail(
    opportunity_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Get a specific opportunity by ID."""
    opportunity = get_opportunity(db, opportunity_id)
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )
    return OpportunityBase(**opportunity_to_base(opportunity))


@router.put("/{opportunity_id}", response_model=OpportunityBase)
async def update_existing_opportunity(
    opportunity_id: str,
    opportunity_data: OpportunityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Update an existing opportunity."""
    try:
        opportunity = update_opportunity(db, opportunity_id, opportunity_data)
        if not opportunity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opportunity not found",
            )
        return OpportunityBase(**opportunity_to_base(opportunity))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{opportunity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_existing_opportunity(
    opportunity_id: str,
    logical: bool = Query(default=True, description="If true, performs logical delete (active=false)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Delete an opportunity (logical by default, physical if logical=false)."""
    success = delete_opportunity(db, opportunity_id, logical=logical)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )


@router.get(
    "/{opportunity_id}/ai-summary",
    response_model=List[AISummary],
    status_code=status.HTTP_200_OK,
)
async def get_opportunity_ai_summaries(
    opportunity_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Get existing AI summaries for a specific opportunity.

    Returns a list of all AI-generated summaries for the opportunity,
    ordered by creation date (newest first).
    """
    opportunity = get_opportunity(db, opportunity_id)
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )

    summaries = get_ai_summaries_for_opportunity(db, opportunity_id)
    return summaries


@router.post(
    "/{opportunity_id}/ai-summary",
    response_model=AISummary,
    status_code=status.HTTP_201_CREATED,
)
async def create_opportunity_ai_summary(
    opportunity_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Generate and store a new AI summary for a specific opportunity.

    This endpoint:
    1. Retrieves the opportunity data
    2. Sends it to the AI service for analysis
    3. Generates a summary and priority recommendation
    4. Stores the result in the database
    5. Returns the generated summary
    """
    opportunity = get_opportunity(db, opportunity_id)
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )

    try:
        summary = create_ai_summary(db, opportunity_id)
        return summary

    except AIAPITimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="AI service timed out while generating summary. Please try again.",
        )

    except AIAPIConnectionError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is temporarily unavailable. Please try again later.",
        )

    except AIAPIResponseError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI service returned an error: {str(e)}",
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error generating summary: {str(e)}",
        )
