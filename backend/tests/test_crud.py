"""Tests for CRUD operations module."""

import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from backend.crud import (
    create_opportunity,
    get_opportunity,
    get_opportunities,
    update_opportunity,
    delete_opportunity,
    reactivate_opportunity,
    opportunity_to_base,
)
from backend.schemas import OpportunityCreate, OpportunityUpdate, OpportunityFilter


class TestCreateOpportunity:
    """Test create_opportunity function."""

    def test_create_opportunity_success(self):
        """Test successful opportunity creation."""
        mock_db = MagicMock()
        mock_user = MagicMock()
        mock_user.id = "user-123"

        mock_db.query.return_value.filter.return_value.first.return_value = mock_user

        opportunity_data = OpportunityCreate(
            title="Test Opportunity",
            description="Test description",
            status="nuevo",
            priority="alta",
            estimated_value=1000000.0,
            currency="CLP",
            responsible_id="user-123",
            next_followup=None,
            observations="Test observations",
        )

        with patch('backend.crud.generate_uuid', return_value="opp-123"):
            with patch('backend.crud.now_utc', return_value=datetime.now(timezone.utc)):
                result = create_opportunity(mock_db, opportunity_data)

        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
        assert result.title == "Test Opportunity"
        assert result.status == "nuevo"

    def test_create_opportunity_responsible_not_found(self):
        """Test opportunity creation fails when responsible user not found."""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None

        opportunity_data = OpportunityCreate(
            title="Test Opportunity",
            status="nuevo",
            priority="alta",
            estimated_value=1000000.0,
            currency="CLP",
            responsible_id="nonexistent-user",
        )

        with pytest.raises(ValueError, match="Responsible user with id nonexistent-user not found"):
            create_opportunity(mock_db, opportunity_data)


class TestGetOpportunity:
    """Test get_opportunity function."""

    def test_get_opportunity_found(self):
        """Test getting an existing opportunity."""
        mock_db = MagicMock()
        mock_opportunity = MagicMock()
        mock_opportunity.id = "opp-123"

        mock_db.query.return_value.filter.return_value.first.return_value = mock_opportunity

        result = get_opportunity(mock_db, "opp-123")

        assert result == mock_opportunity
        mock_db.query.return_value.filter.return_value.first.assert_called_once()

    def test_get_opportunity_not_found(self):
        """Test getting a non-existing opportunity."""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None

        result = get_opportunity(mock_db, "nonexistent-opp")

        assert result is None


class TestGetOpportunities:
    """Test get_opportunities function."""

    def test_get_opportunities_with_filters(self):
        """Test getting opportunities with filters."""
        mock_db = MagicMock()
        mock_query = MagicMock()
        mock_db.query.return_value = mock_query

        mock_opportunities = [MagicMock(), MagicMock()]
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 2
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = mock_opportunities

        filters = OpportunityFilter(
            status="nuevo",
            priority="alta",
            page=1,
            page_size=10,
        )

        opportunities, total = get_opportunities(mock_db, filters=filters)

        assert total == 2
        assert len(opportunities) == 2

    def test_get_opportunities_pagination(self):
        """Test opportunities pagination."""
        mock_db = MagicMock()
        mock_query = MagicMock()
        mock_db.query.return_value = mock_query

        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 50
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = []

        filters = OpportunityFilter(page=3, page_size=10)

        opportunities, total = get_opportunities(mock_db, filters=filters)

        assert total == 50

    def test_get_opportunities_search(self):
        """Test search filtering."""
        mock_db = MagicMock()
        mock_query = MagicMock()
        mock_db.query.return_value = mock_query

        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 0

        filters = OpportunityFilter(search="test search", page=1, page_size=10)

        get_opportunities(mock_db, filters=filters)

        mock_query.filter.assert_called()


class TestUpdateOpportunity:
    """Test update_opportunity function."""

    def test_update_opportunity_success(self):
        """Test successful opportunity update."""
        mock_db = MagicMock()
        mock_opportunity = MagicMock()
        mock_opportunity.id = "opp-123"
        mock_opportunity.title = "Old Title"

        mock_db.query.return_value.filter.return_value.first.return_value = mock_opportunity

        update_data = OpportunityUpdate(title="New Title", status="en_proceso")

        with patch('backend.crud.now_utc', return_value=datetime.now(timezone.utc)):
            result = update_opportunity(mock_db, "opp-123", update_data)

        assert result.title == "New Title"
        assert result.status == "en_proceso"
        mock_db.commit.assert_called_once()

    def test_update_opportunity_not_found(self):
        """Test updating a non-existing opportunity."""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None

        update_data = OpportunityUpdate(title="New Title")

        result = update_opportunity(mock_db, "nonexistent-opp", update_data)

        assert result is None

    def test_update_opportunity_responsible_change(self):
        """Test changing responsible user."""
        mock_db = MagicMock()
        mock_opportunity = MagicMock()
        mock_opportunity.id = "opp-123"

        mock_db.query.return_value.filter.return_value.first.side_effect = [mock_opportunity, MagicMock()]

        new_user = MagicMock()
        new_user.id = "new-user-123"
        mock_db.query.return_value.filter.return_value.first.return_value = new_user

        update_data = OpportunityUpdate(responsible_id="new-user-123")

        with patch('backend.crud.now_utc', return_value=datetime.now(timezone.utc)):
            result = update_opportunity(mock_db, "opp-123", update_data)

        assert result.responsible_id == "new-user-123"


class TestDeleteOpportunity:
    """Test delete_opportunity function."""

    def test_logical_delete_sets_active_false(self):
        """Test logical delete sets active to False."""
        mock_db = MagicMock()
        mock_opportunity = MagicMock()
        mock_opportunity.id = "opp-123"
        mock_opportunity.active = True

        mock_db.query.return_value.filter.return_value.first.return_value = mock_opportunity

        with patch('backend.crud.now_utc', return_value=datetime.now(timezone.utc)):
            result = delete_opportunity(mock_db, "opp-123", logical=True)

        assert result is True
        assert mock_opportunity.active is False
        mock_db.commit.assert_called_once()

    def test_physical_delete_removes_record(self):
        """Test physical delete removes the record."""
        mock_db = MagicMock()
        mock_opportunity = MagicMock()
        mock_opportunity.id = "opp-123"

        mock_db.query.return_value.filter.return_value.first.return_value = mock_opportunity

        result = delete_opportunity(mock_db, "opp-123", logical=False)

        assert result is True
        mock_db.delete.assert_called_once_with(mock_opportunity)
        mock_db.commit.assert_called_once()

    def test_delete_opportunity_not_found(self):
        """Test deleting a non-existing opportunity."""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None

        result = delete_opportunity(mock_db, "nonexistent-opp")

        assert result is False


class TestReactivateOpportunity:
    """Test reactivate_opportunity function."""

    def test_reactivate_success(self):
        """Test successful opportunity reactivation."""
        mock_db = MagicMock()
        mock_opportunity = MagicMock()
        mock_opportunity.id = "opp-123"
        mock_opportunity.active = False

        mock_db.query.return_value.filter.return_value.first.return_value = mock_opportunity

        with patch('backend.crud.now_utc', return_value=datetime.now(timezone.utc)):
            result = reactivate_opportunity(mock_db, "opp-123")

        assert result is not None
        assert result.active is True
        mock_db.commit.assert_called_once()

    def test_reactivate_not_found(self):
        """Test reactivating a non-existing or active opportunity."""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None

        result = reactivate_opportunity(mock_db, "nonexistent-opp")

        assert result is None


class TestOpportunityToBase:
    """Test opportunity_to_base function."""

    def test_convert_opportunity_to_dict(self):
        """Test converting opportunity model to dictionary."""
        mock_opportunity = MagicMock()
        mock_opportunity.id = "opp-123"
        mock_opportunity.title = "Test Opportunity"
        mock_opportunity.description = "Test description"
        mock_opportunity.status = "nuevo"
        mock_opportunity.priority = "alta"
        mock_opportunity.estimated_value = 1000000.0
        mock_opportunity.currency = "CLP"
        mock_opportunity.responsible_id = "user-123"
        mock_opportunity.next_followup = datetime.now(timezone.utc)
        mock_opportunity.observations = "Some observations"
        mock_opportunity.created_at = datetime.now(timezone.utc)
        mock_opportunity.updated_at = datetime.now(timezone.utc)
        mock_opportunity.active = True

        result = opportunity_to_base(mock_opportunity)

        assert result["id"] == "opp-123"
        assert result["title"] == "Test Opportunity"
        assert result["status"] == "nuevo"
        assert result["active"] is True