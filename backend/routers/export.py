"""Export router for opportunities PDF and HTML."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import User
from backend.export import export_opportunities_to_html, export_opportunities_to_pdf
from backend.crud import get_opportunities
from backend.schemas import OpportunityFilter
from backend.dependencies import get_current_user_required

router = APIRouter(prefix="/api/opportunities", tags=["export"])


@router.get("/export/html")
async def export_opportunities_html(
    status: str = Query(default=None, description="Filter by status"),
    responsible_id: str = Query(default=None, description="Filter by responsible user ID"),
    priority: str = Query(default=None, description="Filter by priority"),
    search: str = Query(default=None, description="Search in title, description, observations"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Export filtered opportunities as HTML."""
    filters = OpportunityFilter(
        status=status,
        responsible_id=responsible_id,
        priority=priority,
        search=search,
        page=1,
        page_size=10000,
    )

    opportunities, _ = get_opportunities(db, filters=filters)

    filter_dict = {
        "status": status,
        "responsible_id": responsible_id,
        "priority": priority,
        "search": search,
    }

    html_content = export_opportunities_to_html(
        [opp.to_base() for opp in opportunities],
        filter_dict
    )

    return Response(
        content=html_content,
        media_type="text/html",
        headers={"Content-Disposition": "inline; filename=opportunities.html"},
    )


@router.get("/export/pdf")
async def export_opportunities_pdf(
    status: str = Query(default=None, description="Filter by status"),
    responsible_id: str = Query(default=None, description="Filter by responsible user ID"),
    priority: str = Query(default=None, description="Filter by priority"),
    search: str = Query(default=None, description="Search in title, description, observations"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required),
):
    """Export filtered opportunities as PDF."""
    filters = OpportunityFilter(
        status=status,
        responsible_id=responsible_id,
        priority=priority,
        search=search,
        page=1,
        page_size=10000,
    )

    opportunities, _ = get_opportunities(db, filters=filters)

    filter_dict = {
        "status": status,
        "responsible_id": responsible_id,
        "priority": priority,
        "search": search,
    }

    pdf_content = export_opportunities_to_pdf(
        [opp.to_base() for opp in opportunities],
        filter_dict
    )

    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=opportunities.pdf"},
    )