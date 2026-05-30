"""AI Assistant service for CMR test.

This module provides AI integration for the CMR system, including:
- Query processing: Natural language queries over opportunities data
- Summaries: AI-generated summaries and priority recommendations for opportunities
- Recommendations: Priority recommendations based on opportunity data
"""

import json
import logging
from typing import Optional, Tuple, List
from datetime import datetime, timezone

import httpx
from sqlalchemy.orm import Session

from backend.models import Opportunity, AISummary, User
from backend.schemas import (
    AIQueryRequest,
    AIQueryResponse,
    OpportunityBase,
    OpportunityFilter,
    AISummaryCreate,
    AISummary as AISummarySchema,
)
from backend.shared.config import get_config
from backend.shared.utils import generate_uuid, now_utc
from backend.crud import get_opportunities, opportunity_to_base


logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """Base exception for AI service errors."""
    pass


class AIAPITimeoutError(AIServiceError):
    """Raised when AI API request times out."""
    pass


class AIAPIConnectionError(AIServiceError):
    """Raised when AI API connection fails."""
    pass


class AIAPIResponseError(AIServiceError):
    """Raised when AI API returns an error response."""
    pass


def build_opportunities_context(opportunities: List[Opportunity]) -> str:
    """Build a text context from opportunities for AI prompts."""
    if not opportunities:
        return "No opportunities found matching the criteria."

    context_lines = []
    for i, opp in enumerate(opportunities, 1):
        responsible = None
        if opp.responsible:
            responsible = opp.responsible.name

        next_followup_str = "Not scheduled"
        if opp.next_followup:
            next_followup_str = opp.next_followup.strftime("%Y-%m-%d %H:%M")

        currency_symbol = {"CLP": "$", "USD": "US$", "EUR": "€", "MXN": "MX$"}.get(opp.currency, "")

        line = f"""
Opportunity {i}:
  Title: {opp.title}
  Description: {opp.description or 'N/A'}
  Status: {opp.status}
  Priority: {opp.priority}
  Value: {currency_symbol}{opp.estimated_value:,.2f} {opp.currency}
  Responsible: {responsible or 'N/A'}
  Next Follow-up: {next_followup_str}
  Observations: {opp.observations or 'N/A'}
  Created: {opp.created_at.strftime('%Y-%m-%d %H:%M')}
  Active: {'Yes' if opp.active else 'No'}
"""
        context_lines.append(line)

    return "\n".join(context_lines)


def call_ai_api(prompt: str, system_prompt: Optional[str] = None) -> str:
    """Call external AI API with a prompt and return the response text.

    Args:
        prompt: The user prompt to send to the AI
        system_prompt: Optional system prompt for context

    Returns:
        The AI response text

    Raises:
        AIAPITimeoutError: If the request times out
        AIAPIConnectionError: If connection fails
        AIAPIResponseError: If API returns an error
    """
    config = get_config()

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": config.AI_MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2000,
    }

    headers = {
        "Authorization": f"Bearer {config.AI_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        with httpx.Client(timeout=config.AI_TIMEOUT) as client:
            response = client.post(
                config.AI_API_URL,
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

    except httpx.TimeoutException:
        logger.error(f"AI API timeout after {config.AI_TIMEOUT}s")
        raise AIAPITimeoutError(f"AI API request timed out after {config.AI_TIMEOUT} seconds")

    except httpx.ConnectError as e:
        logger.error(f"AI API connection error: {e}")
        raise AIAPIConnectionError(f"Failed to connect to AI API: {e}")

    except httpx.HTTPStatusError as e:
        logger.error(f"AI API HTTP error: {e.response.status_code} - {e.response.text}")
        raise AIAPIResponseError(f"AI API returned error: {e.response.status_code}")

    except (KeyError, ValueError) as e:
        logger.error(f"AI API response parsing error: {e}")
        raise AIAPIResponseError(f"Invalid AI API response format: {e}")

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        logger.error(f"Failed to extract content from AI response: {e}")
        raise AIAPIResponseError("AI API response missing expected content")


def generate_opportunity_summary_text(opportunity: Opportunity) -> Tuple[str, str]:
    """Generate summary and priority recommendation for a single opportunity.

    Args:
        opportunity: The opportunity to summarize

    Returns:
        Tuple of (summary_text, priority_recommendation)
    """
    responsible_name = opportunity.responsible.name if opportunity.responsible else "Unknown"

    context = f"""
Opportunity Details:
  Title: {opportunity.title}
  Description: {opportunity.description or 'N/A'}
  Status: {opportunity.status}
  Priority: {opportunity.priority}
  Value: {opportunity.currency} {opportunity.estimated_value:,.2f}
  Responsible: {responsible_name}
  Next Follow-up: {opportunity.next_followup.strftime('%Y-%m-%d %H:%M') if opportunity.next_followup else 'Not scheduled'}
  Observations: {opportunity.observations or 'N/A'}
  Created: {opportunity.created_at.strftime('%Y-%m-%d %H:%M')}
  Updated: {opportunity.updated_at.strftime('%Y-%m-%d %H:%M')}
"""

    system_prompt = """You are a CRM AI assistant specialized in analyzing sales opportunities.
Your task is to:
1. Provide a concise summary of the opportunity
2. Recommend a priority level (alta, media, baja) based on the opportunity characteristics

Return your response in JSON format with exactly this structure:
{
  "summary": "A 2-3 sentence summary of the opportunity focusing on key details and business value",
  "priority_recommendation": "alta, media, or baja"
}"""

    prompt = f"Analyze this opportunity and provide summary and priority recommendation:\n{context}"

    try:
        response_text = call_ai_api(prompt, system_prompt)
        data = json.loads(response_text)
        summary = data.get("summary", "Summary not available")
        recommendation = data.get("priority_recommendation", opportunity.priority)

        if recommendation not in ["alta", "media", "baja"]:
            recommendation = opportunity.priority

        return summary, recommendation

    except (json.JSONDecodeError, AIServiceError) as e:
        logger.warning(f"AI summary generation failed, using fallback: {e}")
        fallback_summary = f"Oportunidad '{opportunity.title}' con valor estimado de {opportunity.currency} {opportunity.estimated_value:,.2f}. Estado actual: {opportunity.status}."
        return fallback_summary, opportunity.priority


def query_opportunities_natural_language(
    question: str,
    db: Session,
    filters: Optional[OpportunityFilter] = None
) -> AIQueryResponse:
    """Process a natural language query about opportunities.

    Args:
        question: The natural language question
        db: Database session
        filters: Optional filters to apply before querying

    Returns:
        AIQueryResponse with answer and relevant opportunities
    """
    opportunities, total = get_opportunities(db, filters=filters, include_inactive=False)
    context = build_opportunities_context(opportunities)

    system_prompt = """You are a CRM AI assistant specialized in analyzing sales opportunities.
You have access to a list of opportunities from the CRM system.
Your task is to answer user questions about these opportunities based on the provided data.

Guidelines:
- Be specific and reference actual data from the opportunities
- If the question asks for recommendations, provide actionable insights
- If data is insufficient to answer, say so
- Prioritize high-value, high-priority opportunities in recommendations
- Format numbers appropriately (currency in proper format)
- Use Spanish language for responses (the CRM is in Spanish)"""

    prompt = f"""Based on the following opportunities data, answer the user's question.

Opportunities Data:
{context}

User Question: {question}

If you reference specific opportunities in your answer, include their IDs and key details."""

    trace_id = generate_uuid()

    try:
        answer = call_ai_api(prompt, system_prompt)

        opportunity_bases = [
            OpportunityBase(**opportunity_to_base(opp))
            for opp in opportunities
        ]

        return AIQueryResponse(
            answer=answer,
            opportunities=opportunity_bases if opportunities else None,
            trace_id=trace_id,
        )

    except AIServiceError as e:
        logger.error(f"AI query failed: {e}")
        return AIQueryResponse(
            answer=f"Lo siento, no pude procesar su consulta en este momento. Error: {str(e)}",
            opportunities=None,
            trace_id=trace_id,
        )


def create_ai_summary(db: Session, opportunity_id: str) -> AISummarySchema:
    """Generate and store an AI summary for an opportunity.

    Args:
        db: Database session
        opportunity_id: ID of the opportunity to summarize

    Returns:
        Created AISummary schema

    Raises:
        ValueError: If opportunity not found
    """
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise ValueError(f"Opportunity with id {opportunity_id} not found")

    summary_text, priority_recommendation = generate_opportunity_summary_text(opportunity)

    ai_summary = AISummary(
        id=generate_uuid(),
        opportunity_id=opportunity_id,
        summary=summary_text,
        priority_recommendation=priority_recommendation,
        created_at=now_utc(),
    )

    db.add(ai_summary)
    db.commit()
    db.refresh(ai_summary)

    return AISummarySchema(
        id=ai_summary.id,
        opportunity_id=ai_summary.opportunity_id,
        summary=ai_summary.summary,
        priority_recommendation=ai_summary.priority_recommendation,
        created_at=ai_summary.created_at,
    )


def get_ai_summaries_for_opportunity(
    db: Session,
    opportunity_id: str
) -> List[AISummarySchema]:
    """Get all AI summaries for an opportunity.

    Args:
        db: Database session
        opportunity_id: ID of the opportunity

    Returns:
        List of AISummary schemas ordered by creation date (newest first)
    """
    summaries = db.query(AISummary).filter(
        AISummary.opportunity_id == opportunity_id
    ).order_by(AISummary.created_at.desc()).all()

    return [
        AISummarySchema(
            id=s.id,
            opportunity_id=s.opportunity_id,
            summary=s.summary,
            priority_recommendation=s.priority_recommendation,
            created_at=s.created_at,
        )
        for s in summaries
    ]
