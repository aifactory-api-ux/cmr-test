"""CRUD operations for opportunities."""

from typing import Optional, List, Tuple
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import or_

from backend.models import Opportunity, User
from backend.schemas import OpportunityCreate, OpportunityUpdate, OpportunityFilter
from backend.shared.utils import generate_uuid, now_utc, sanitize_search_query


def create_opportunity(db: Session, opportunity_data: OpportunityCreate) -> Opportunity:
    """Create a new opportunity."""
    responsible = db.query(User).filter(User.id == opportunity_data.responsible_id).first()
    if not responsible:
        raise ValueError(f"Responsible user with id {opportunity_data.responsible_id} not found")

    opportunity = Opportunity(
        id=generate_uuid(),
        title=opportunity_data.title,
        description=opportunity_data.description,
        status=opportunity_data.status,
        priority=opportunity_data.priority,
        estimated_value=opportunity_data.estimated_value,
        currency=opportunity_data.currency,
        responsible_id=opportunity_data.responsible_id,
        next_followup=opportunity_data.next_followup,
        observations=opportunity_data.observations,
        created_at=now_utc(),
        updated_at=now_utc(),
        active=True,
    )

    db.add(opportunity)
    db.commit()
    db.refresh(opportunity)
    return opportunity


def get_opportunity(db: Session, opportunity_id: str) -> Optional[Opportunity]:
    """Get an opportunity by ID."""
    return db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()


def get_opportunity_including_inactive(db: Session, opportunity_id: str) -> Optional[Opportunity]:
    """Get an opportunity by ID including inactive ones."""
    return db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()


def get_opportunities(
    db: Session,
    filters: Optional[OpportunityFilter] = None,
    include_inactive: bool = False
) -> Tuple[List[Opportunity], int]:
    """Get opportunities with filtering and pagination.

    Returns a tuple of (opportunities, total_count).
    """
    if filters is None:
        filters = OpportunityFilter()

    query = db.query(Opportunity)

    if not include_inactive:
        query = query.filter(Opportunity.active == True)

    if filters.status:
        query = query.filter(Opportunity.status == filters.status)

    if filters.responsible_id:
        query = query.filter(Opportunity.responsible_id == filters.responsible_id)

    if filters.priority:
        query = query.filter(Opportunity.priority == filters.priority)

    if filters.search:
        search_term = f"%{sanitize_search_query(filters.search)}%"
        query = query.filter(
            or_(
                Opportunity.title.ilike(search_term),
                Opportunity.description.ilike(search_term),
                Opportunity.observations.ilike(search_term)
            )
        )

    total = query.count()

    page = max(1, filters.page)
    page_size = max(1, min(100, filters.page_size))
    offset = (page - 1) * page_size

    opportunities = query.order_by(Opportunity.created_at.desc()).offset(offset).limit(page_size).all()

    return opportunities, total


def update_opportunity(
    db: Session,
    opportunity_id: str,
    opportunity_data: OpportunityUpdate
) -> Optional[Opportunity]:
    """Update an existing opportunity."""
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        return None

    if opportunity_data.title is not None:
        opportunity.title = opportunity_data.title

    if opportunity_data.description is not None:
        opportunity.description = opportunity_data.description

    if opportunity_data.status is not None:
        opportunity.status = opportunity_data.status

    if opportunity_data.priority is not None:
        opportunity.priority = opportunity_data.priority

    if opportunity_data.estimated_value is not None:
        opportunity.estimated_value = opportunity_data.estimated_value

    if opportunity_data.currency is not None:
        opportunity.currency = opportunity_data.currency

    if opportunity_data.responsible_id is not None:
        responsible = db.query(User).filter(User.id == opportunity_data.responsible_id).first()
        if not responsible:
            raise ValueError(f"Responsible user with id {opportunity_data.responsible_id} not found")
        opportunity.responsible_id = opportunity_data.responsible_id

    if opportunity_data.next_followup is not None:
        opportunity.next_followup = opportunity_data.next_followup

    if opportunity_data.observations is not None:
        opportunity.observations = opportunity_data.observations

    if opportunity_data.active is not None:
        opportunity.active = opportunity_data.active

    opportunity.updated_at = now_utc()

    db.commit()
    db.refresh(opportunity)
    return opportunity


def delete_opportunity(db: Session, opportunity_id: str, logical: bool = True) -> bool:
    """Delete an opportunity.

    Args:
        db: Database session
        opportunity_id: ID of the opportunity to delete
        logical: If True, performs logical delete (sets active=False).
                 If False, performs physical delete.

    Returns:
        True if deleted, False if not found.
    """
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        return False

    if logical:
        opportunity.active = False
        opportunity.updated_at = now_utc()
        db.commit()
    else:
        db.delete(opportunity)
        db.commit()

    return True


def reactivate_opportunity(db: Session, opportunity_id: str) -> Optional[Opportunity]:
    """Reactivate a logically deleted opportunity."""
    opportunity = db.query(Opportunity).filter(
        Opportunity.id == opportunity_id,
        Opportunity.active == False
    ).first()

    if not opportunity:
        return None

    opportunity.active = True
    opportunity.updated_at = now_utc()
    db.commit()
    db.refresh(opportunity)
    return opportunity


def opportunity_to_base(opportunity: Opportunity) -> dict:
    """Convert an Opportunity model to OpportunityBase dict."""
    return {
        "id": opportunity.id,
        "title": opportunity.title,
        "description": opportunity.description,
        "status": opportunity.status,
        "priority": opportunity.priority,
        "estimated_value": opportunity.estimated_value,
        "currency": opportunity.currency,
        "responsible_id": opportunity.responsible_id,
        "next_followup": opportunity.next_followup,
        "observations": opportunity.observations,
        "created_at": opportunity.created_at,
        "updated_at": opportunity.updated_at,
        "active": opportunity.active,
    }
