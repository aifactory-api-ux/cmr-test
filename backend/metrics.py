"""Prometheus metrics for CMR test."""

import time
from functools import wraps

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

http_requests_total = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"],
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
)

active_opportunities = Gauge(
    "active_opportunities_total",
    "Number of active opportunities",
)

opportunities_by_status = Gauge(
    "opportunities_by_status",
    "Number of opportunities by status",
    ["status"],
)

opportunities_by_priority = Gauge(
    "opportunities_by_priority",
    "Number of opportunities by priority",
    ["priority"],
)

ai_queries_total = Counter(
    "ai_queries_total",
    "Total number of AI queries",
)

ai_query_duration_seconds = Histogram(
    "ai_query_duration_seconds",
    "AI query duration in seconds",
)


def track_request_metrics(func):
    """Decorator to track HTTP request metrics."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            response = await func(*args, **kwargs)
            return response
        finally:
            duration = time.time() - start_time
            method = func.__name__.upper()
            endpoint = getattr(func, "__endpoint__", "/unknown")
            status = getattr(response, "status_code", 200) if hasattr(response, "status_code") else 200
            http_requests_total.labels(method=method, endpoint=endpoint, status=status).inc()
            http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)
    return wrapper


def update_opportunity_metrics(db_session):
    """Update opportunity-related metrics from database."""
    from backend.models import Opportunity
    from sqlalchemy import func

    total = db_session.query(func.count(Opportunity.id)).filter(Opportunity.active == True).scalar()
    active_opportunities.set(total or 0)

    status_counts = db_session.query(
        Opportunity.status,
        func.count(Opportunity.id)
    ).filter(Opportunity.active == True).group_by(Opportunity.status).all()

    for status, count in status_counts:
        opportunities_by_status.labels(status=status).set(count)

    priority_counts = db_session.query(
        Opportunity.priority,
        func.count(Opportunity.id)
    ).filter(Opportunity.active == True).group_by(Opportunity.priority).all()

    for priority, count in priority_counts:
        opportunities_by_priority.labels(priority=priority).set(count)


def get_metrics():
    """Generate Prometheus metrics output."""
    return generate_latest()