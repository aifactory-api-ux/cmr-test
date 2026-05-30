# Component Guide

Quick reference for components and design tokens. Use exact names — do not rename or create synonyms.

## Token Quick Reference

```json
{
  "colors": {
    "primary": "#1A3A5C",
    "primary_light": "#2E5A8F",
    "primary_dark": "#0D1F33",
    "secondary": "#00A3E0",
    "secondary_light": "#33B8E6",
    "secondary_dark": "#0077A3",
    "background": "#F5F7FA",
    "surface": "#FFFFFF",
    "text_primary": "#1A1A2E",
    "text_secondary": "#6B7280",
    "text_on_primary": "#FFFFFF",
    "border": "#E5E7EB",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "info": "#3B82F6"
  },
  "typography": {
    "font_family": "Inter, system-ui, sans-serif",
    "headings": {
      "h1": {
        "size": "28px",
        "weight": 700,
        "line_height": "1.3"
      },
      "h2": {
        "size": "22px",
        "weight": 600,
        "line_height": "1.35"
      },
      "h3": {
        "size": "18px",
        "weight": 600,
        "line_height": "1.4"
      },
      "h4": {
        "size": "16px",
        "weight": 600,
        "line_height": "1.4"
      }
    },
    "body": {
      "large": {
        "size": "16px",
        "weight": 400,
        "line_height": "1.5"
      },
      "default": {
        "size": "14px",
        "weight": 400,
        "line_height": "1.5"
      },
      "small": {
        "size": "12px",
        "weight": 400,
        "line_height": "1.4"
      }
    },
    "label": {
      "size": "14px",
      "weight": 500,
      "line_height": "1.4"
    },
    "caption": {
      "size": "12px",
      "weight": 400,
      "line_height": "1.3"
    }
  },
  "spacing": {
    "xs": "4px",
    "sm": "8px",
    "md": "16px",
    "lg": "24px",
    "xl": "32px",
    "2xl": "48px"
  },
  "border_radius": {
    "sm": "4px",
    "md": "6px",
    "lg": "12px",
    "full": "9999px"
  },
  "shadows": {
    "sm": "0 1px 2px rgba(0,0,0,0.05)",
    "md": "0 4px 8px rgba(0,0,0,0.08)",
    "lg": "0 10px 15px rgba(0,0,0,0.1)"
  },
  "icon_style": "Outline icons, 20x20px default, stroke width 1.5, rounded caps",
  "image_style": "No images required; use icons and illustrations only if needed for empty states",
  "motion": {
    "duration_fast": "150ms",
    "duration_normal": "250ms",
    "easing": "ease-in-out"
  }
}
```

## Available Components

- **Navbar**: Barra de navegación superior con logo de APIUX LABS, enlace a lista de oportunidades, enlace a chat IA, y avatar de usuario (placeholder).
- **CTA Button**: Botón principal de acción (ej. 'Nueva Oportunidad', 'Enviar', 'Guardar'). Fondo primary, texto blanco, border-radius md, padding horizontal 20px, vertical 10px. Estados: hover, active, disabled.
- **Card**: Contenedor con sombra md, border-radius md, padding md, fondo surface. Utilizado para mostrar resumen de oportunidad en lista y para contener formularios.
- **Input Field**: Campo de texto con label, borde de 1px solid border, border-radius sm, padding sm, estado focus con borde primary. Incluye variante para textarea.
- **Select Dropdown**: Selector desplegable con label, estilo similar a input, con flecha de indicación. Utilizado para stage, priority, currency, owner.
- **Filter Bar**: Barra horizontal con múltiples selectores y un campo de búsqueda para filtrar la lista de oportunidades. Incluye botón de limpiar filtros.
- **Table Row**: Fila de tabla con celdas para company_name, opportunity_name, stage, priority, estimated_value, owner, next_follow_up_date. Incluye acciones (editar, eliminar). Alternancia de color de fondo en filas.
- **Pagination**: Componente de paginación con botones anterior/siguiente y números de página. Estilo simple con botones outline.
- **Chat Bubble**: Burbuja de chat para el asistente IA. Mensajes del usuario alineados a la derecha (fondo primary), respuestas del asistente a la izquierda (fondo surface con borde). Incluye avatar del asistente.
- **Chat Input**: Campo de texto multilínea con botón de envío adjunto. Estilo consistente con input field.
- **Modal**: Ventana modal con overlay semitransparente, centrada, con padding lg, border-radius lg, sombra lg. Utilizada para confirmación de eliminación.
- **Badge**: Etiqueta pequeña para mostrar stage o priority con colores de estado (success, warning, danger, info). Border-radius full, padding xs horizontal.
- **Status Indicator**: Círculo de color que indica estado (verde=activo, rojo=inactivo/eliminado).
