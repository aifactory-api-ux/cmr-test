"""AI Assistant router with endpoints for query and summaries."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import User
from backend.schemas import (
    AIQueryRequest,
    AIQueryResponse,
    AISummaryCreate,
    AISummary,
    OpportunityBase,
)
from backend.dependencies import get_current_user_required
from backend.crud import opportunity_to_base
from backend.ai_service import (
    query_opportunities_natural_language,
    create_ai_summary,
    get_ai_summaries_for_opportunity,
    AIServiceError,
    AIAPITimeoutError,
    AIAPIConnectionError,
    AIAPIResponseError,
)


router = APIRouter(prefix="/api/ai", tags=["ai-assistant"])


@router.post("/query", response_model=AIQueryResponse, status_code=status.HTTP_200_OK)
async def query_opportunities(
    request: AIQueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Query opportunities using natural language.

    This endpoint allows users to ask questions about opportunities in natural language.
    The AI will analyze the opportunities data and provide insights, recommendations,
    or answers based on the actual CRM data.

    The response includes:
    - answer: The AI-generated response to the question
    - opportunities: Relevant opportunities that were considered (if any)
    - trace_id: A trace ID for debugging/logging purposes
    """
    try:
        response = query_opportunities_natural_language(
            question=request.question,
            db=db,
            filters=request.filters,
        )
        return response

    except AIAPITimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="AI service timed out. Please try again.",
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
            detail=f"Unexpected error processing query: {str(e)}",
        )


@router.get(
    "/opportunities/{opportunity_id}/ai-summary",
    response_model=list[AISummary],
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
    from backend.crud import get_opportunity

    opportunity = get_opportunity(db, opportunity_id)
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )

    summaries = get_ai_summaries_for_opportunity(db, opportunity_id)
    return summaries


@router.post(
    "/opportunities/{opportunity_id}/ai-summary",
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

    The summary includes:
    - summary: A concise overview of the opportunity
    - priority_recommendation: AI-suggested priority (alta/media/baja)
    """
    from backend.crud import get_opportunity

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
