"""Export functionality for opportunities to PDF and HTML."""

from datetime import datetime
from typing import List, Optional
from html import escape

from backend.schemas import OpportunityBase


def format_currency(value: float, currency: str) -> str:
    """Format currency value with symbol."""
    symbols = {"CLP": "$", "USD": "US$", "EUR": "€", "MXN": "MX$"}
    symbol = symbols.get(currency, currency)
    return f"{symbol} {value:,.2f}"


def status_display(status: str) -> str:
    """Convert status code to display label."""
    labels = {
        "nuevo": "Nuevo",
        "en_proceso": "En Proceso",
        "negociacion": "Negociación",
        "ganado": "Ganado",
        "perdido": "Perdido",
        "desactivado": "Desactivado",
    }
    return labels.get(status, status)


def priority_display(priority: str) -> str:
    """Convert priority code to display label."""
    labels = {"alta": "Alta", "media": "Media", "baja": "Baja"}
    return labels.get(priority, priority)


def generate_html_table(opportunities: List[OpportunityBase]) -> str:
    """Generate HTML table for opportunities."""
    rows = []
    for opp in opportunities:
        rows.append(f"""
        <tr>
            <td>{escape(opp.title)}</td>
            <td>{escape(opp.description or "-")}</td>
            <td>{escape(status_display(opp.status))}</td>
            <td>{escape(priority_display(opp.priority))}</td>
            <td>{format_currency(opp.estimated_value, opp.currency)}</td>
            <td>{escape(opp.responsible_id)}</td>
            <td>{escape(opp.next_followup.strftime("%Y-%m-%d") if opp.next_followup else "-")}</td>
            <td>{escape(opp.observations or "-")}</td>
        </tr>
        """)

    return f"""
    <table>
        <thead>
            <tr>
                <th>Título</th>
                <th>Descripción</th>
                <th>Estado</th>
                <th>Prioridad</th>
                <th>Valor Estimado</th>
                <th>Responsable</th>
                <th>Próximo Seguimiento</th>
                <th>Observaciones</th>
            </tr>
        </thead>
        <tbody>
            {"".join(rows)}
        </tbody>
    </table>
    """


def generate_html_report(opportunities: List[OpportunityBase], filters: Optional[dict] = None) -> str:
    """Generate complete HTML report for opportunities."""
    title = "Reporte de Oportunidades - CMR test"
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    filter_info = ""
    if filters:
        filter_parts = []
        if filters.get("status"):
            filter_parts.append(f"Estado: {status_display(filters['status'])}")
        if filters.get("priority"):
            filter_parts.append(f"Prioridad: {priority_display(filters['priority'])}")
        if filters.get("responsible_id"):
            filter_parts.append(f"Responsable: {filters['responsible_id']}")
        if filters.get("search"):
            filter_parts.append(f"Búsqueda: {filters['search']}")
        if filter_parts:
            filter_info = "<p>" + " | ".join(filter_parts) + "</p>"

    table_html = generate_html_table(opportunities)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(title)}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            color: #333;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }}
        .meta {{
            color: #7f8c8d;
            font-size: 0.9em;
            margin-bottom: 20px;
        }}
        .meta strong {{
            color: #2c3e50;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th {{
            background-color: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }}
        tr:nth-child(even) {{
            background-color: #f8f9fa;
        }}
        tr:hover {{
            background-color: #e8f4f8;
        }}
    </style>
</head>
<body>
    <h1>{escape(title)}</h1>
    <div class="meta">
        <p><strong>Generado:</strong> {escape(generated_at)}</p>
        <p><strong>Total de oportunidades:</strong> {len(opportunities)}</p>
        {filter_info}
    </div>
    {table_html}
</body>
</html>"""


def generate_pdf_from_html(html_content: str, output_path: str) -> bool:
    """Generate PDF from HTML content using WeasyPrint."""
    try:
        from weasyprint import HTML
        HTML(string=html_content).write_pdf(output_path)
        return True
    except ImportError:
        return False


def export_opportunities_to_html(opportunities: List[OpportunityBase], filters: Optional[dict] = None) -> str:
    """Export opportunities to HTML format."""
    return generate_html_report(opportunities, filters)


def export_opportunities_to_pdf(opportunities: List[OpportunityBase], filters: Optional[dict] = None) -> bytes:
    """Export opportunities to PDF format."""
    html_content = generate_html_report(opportunities, filters)

    try:
        from weasyprint import HTML
        pdf_content = HTML(string=html_content).write_pdf()
        return pdf_content
    except ImportError:
        return b"PDF generation requires weasyprint library"