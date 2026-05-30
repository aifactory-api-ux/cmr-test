# UI/UX Design Contract

> **READ THIS FILE BEFORE IMPLEMENTING ANY FRONTEND COMPONENT.**
> This is the single source of truth for all visual and functional requirements.

## Figma Source

File URL: https://www.figma.com/design/TJ0haN8ulDu3xevxY4oJWp

## Visual Direction

Interfaz profesional, limpia y funcional para un mini CRM de seguimiento comercial. Se prioriza la claridad y usabilidad sobre la perfección visual, con un diseño minimalista que facilite la gestión de oportunidades y la interacción con el asistente de IA. Se utilizarán colores corporativos neutros con acentos en azul para denotar acción y confianza, tipografía sans-serif legible, y componentes modulares reutilizables.

## Pages / Figma Frames

### 1. Lista de Oportunidades

### 2. Crear Oportunidad

### 3. Editar Oportunidad

### 4. Detalle de Oportunidad

## Design Tokens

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

## Base Components

### `Navbar`
Barra de navegación superior con logo de APIUX LABS, enlace a lista de oportunidades, enlace a chat IA, y avatar de usuario (placeholder).

### `CTA Button`
Botón principal de acción (ej. 'Nueva Oportunidad', 'Enviar', 'Guardar'). Fondo primary, texto blanco, border-radius md, padding horizontal 20px, vertical 10px. Estados: hover, active, disabled.

### `Card`
Contenedor con sombra md, border-radius md, padding md, fondo surface. Utilizado para mostrar resumen de oportunidad en lista y para contener formularios.

### `Input Field`
Campo de texto con label, borde de 1px solid border, border-radius sm, padding sm, estado focus con borde primary. Incluye variante para textarea.

### `Select Dropdown`
Selector desplegable con label, estilo similar a input, con flecha de indicación. Utilizado para stage, priority, currency, owner.

### `Filter Bar`
Barra horizontal con múltiples selectores y un campo de búsqueda para filtrar la lista de oportunidades. Incluye botón de limpiar filtros.

### `Table Row`
Fila de tabla con celdas para company_name, opportunity_name, stage, priority, estimated_value, owner, next_follow_up_date. Incluye acciones (editar, eliminar). Alternancia de color de fondo en filas.

### `Pagination`
Componente de paginación con botones anterior/siguiente y números de página. Estilo simple con botones outline.

### `Chat Bubble`
Burbuja de chat para el asistente IA. Mensajes del usuario alineados a la derecha (fondo primary), respuestas del asistente a la izquierda (fondo surface con borde). Incluye avatar del asistente.

### `Chat Input`
Campo de texto multilínea con botón de envío adjunto. Estilo consistente con input field.

### `Modal`
Ventana modal con overlay semitransparente, centrada, con padding lg, border-radius lg, sombra lg. Utilizada para confirmación de eliminación.

### `Badge`
Etiqueta pequeña para mostrar stage o priority con colores de estado (success, warning, danger, info). Border-radius full, padding xs horizontal.

### `Status Indicator`
Círculo de color que indica estado (verde=activo, rojo=inactivo/eliminado).


## Preliminary Spec

```json
{
  "site_goal": "Desarrollar un mini CRM de seguimiento comercial con un asistente de IA integrado para el equipo comercial de APIUX LABS, con el fin de gestionar y hacer seguimiento a las oportunidades de negocio relacionadas con proyectos de inteligencia artificial, mejorando la eficiencia y la toma de decisiones.",
  "audience": "Miembros del equipo comercial de APIUX LABS (vendedores y gerentes de cuenta), gerentes de ventas y administradores del sistema.",
  "brand_tone": "Profesional, eficiente, claro y orientado a la productividad.",
  "style_preferences": "Simple, clara, usable y coherente. La prioridad es la funcionalidad y la demostraci\u00f3n de buenas pr\u00e1cticas t\u00e9cnicas sobre la perfecci\u00f3n visual.",
  "readiness_reason": "El usuario ha confirmado la comprensi\u00f3n del brief del proyecto, que incluye los objetivos, alcance funcional, requisitos t\u00e9cnicos, restricciones y criterios de evaluaci\u00f3n.",
  "visual_references": [],
  "constraints": [
    "Timeline: 48-72 horas (o 6-8 horas intensivas) para el MVP, priorizando backend, persistencia e integraci\u00f3n de IA.",
    "Seguridad: Prohibici\u00f3n estricta de subir secretos, API keys o credenciales al repositorio Git; todas las variables sensibles deben manejarse mediante archivos .env.",
    "Ejecuci\u00f3n: El proyecto debe ser completamente ejecutable de forma local para su evaluaci\u00f3n.",
    "Tecnol\u00f3gicas: El uso de librer\u00edas externas est\u00e1 permitido, pero debe estar justificado. Se permite la elecci\u00f3n entre modelos de IA comerciales u open source, y cualquier API de IA externa debe ser claramente identificada.",
    "Recursos: El proyecto ser\u00e1 desarrollado por un candidato individual, lo que implica limitaci\u00f3n en la capacidad de ejecuci\u00f3n y necesidad de priorizar el alcance m\u00ednimo.",
    "El objetivo no es crear una soluci\u00f3n visualmente perfecta, sino demostrar criterio t\u00e9cnico, arquitectura, integraci\u00f3n con IA, persistencia de datos, buenas pr\u00e1cticas y capacidad de entrega."
  ],
  "sections_or_pages": [
    "Lista de oportunidades comerciales (con filtros por estado, responsable o prioridad)",
    "Formulario para crear una nueva oportunidad",
    "Formulario para editar una oportunidad existente",
    "Vista de detalle de una oportunidad",
    "Interfaz de chat para interactuar con el asistente de IA"
  ],
  "confirmed_assumptions": [
    "El objetivo principal es un mini CRM para el seguimiento de oportunidades de negocio de IA.",
    "La soluci\u00f3n debe incluir frontend web, backend API, base de datos persistente y asistente de IA integrado.",
    "Los usuarios principales son el equipo comercial de APIUX LABS.",
    "El proyecto debe demostrar criterio t\u00e9cnico, arquitectura robusta, integraci\u00f3n efectiva de IA y buenas pr\u00e1cticas de desarrollo.",
    "El desarrollo del MVP tiene un plazo recomendado de 48-72 horas (o 6-8 horas intensivas).",
    "Las variables sensibles (API keys, credenciales) deben manejarse mediante archivos .env y no subirse a Git.",
    "El proyecto debe ser completamente ejecutable de forma local.",
    "Se permite el uso de librer\u00edas externas justificadas y modelos de IA comerciales u open source."
  ],
  "design_requirements": {
    "brand_identity": "No se especifica una identidad de marca visual detallada, pero se espera una interfaz profesional y coherente con la imagen de APIUX LABS.",
    "content_needs": "Gesti\u00f3n de oportunidades comerciales con campos como: id, company_name, contact_name, contact_email, opportunity_name, description, estimated_value, currency, stage, priority, probability, owner, next_follow_up_date, last_interaction_summary, ai_recommendation, created_at, updated_at. El asistente de IA debe generar res\u00famenes, priorizaciones y respuestas a consultas sobre estos datos.",
    "interaction_needs": "Interfaz web para visualizar, crear, editar, eliminar/desactivar y filtrar oportunidades. In
```

## Last Refinement Notes

```json
{
  "modification_scope": "minor adjustments to design tokens and component styling for consistency",
  "targets": [
    "design_tokens.colors.primary",
    "design_tokens.colors.primary_dark",
    "design_tokens.border_radius.md",
    "design_tokens.shadows.md"
  ],
  "preserve_structure": true,
  "patch_operations": [
    {
      "op": "replace",
      "path": "/design_tokens/colors/primary",
      "value": "#1A3A5C"
    },
    {
      "op": "replace",
      "path": "/design_tokens/colors/primary_dark",
      "value": "#0D1F33"
    },
    {
      "op": "replace",
      "path": "/design_tokens/border_radius/md",
      "value": "6px"
    },
    {
      "op": "replace",
      "path": "/design_tokens/shadows/md",
      "value": "0 4px 8px rgba(0,0,0,0.08)"
    }
  ]
}
```

## Figma Design Context (layout, spacing, component tree)

```json
{
  "success": true,
  "result": {
    "success": true,
    "action": "get_design_context",
    "auth_required": false,
    "message": "Retrieved React + TypeScript + Tailwind design context for the Design System Overview frame.",
    "figma": {
      "file_key": "TJ0haN8ulDu3xevxY4oJWp",
      "file_url": "https://www.figma.com/design/TJ0haN8ulDu3xevxY4oJWp",
      "node_id": "2:2",
      "node_name": "Design System Overview",
      "node_url": "https://www.figma.com/design/TJ0haN8ulDu3xevxY4oJWp?node-id=2-2",
      "client_frameworks": [
        "React"
      ],
      "client_languages": [
        "TypeScript"
      ],
      "implementation_target": "React + TypeScript + Tailwind CSS",
      "context_available": true,
      "screenshot_available": true,
      "code_available": true
    }
  },
  "auth_required": false,
  "provider": "codex",
  "return_code": 0,
  "model": null
}
```

## Figma Variable Definitions (token names + values)

```json
{
  "success": false,
  "result": {
    "success": false,
    "action": "get_variable_defs",
    "auth_required": false,
    "message": "Could not retrieve variable definitions: Figma MCP requires a selected layer for this file/page. Top-level metadata found page 0:1 named Design System, but get_variable_defs returned: You currently have nothing selected. You need to select a layer first before using this tool.",
    "figma": {
      "file_key": "TJ0haN8ulDu3xevxY4oJWp",
      "file_url": "https://www.figma.com/design/TJ0haN8ulDu3xevxY4oJWp",
      "page_id": "0:1",
      "page_name": "Design System",
      "debug_uuid": "e978bd6a-6a5d-4668-ad3f-3c0434f286d5"
    }
  },
  "auth_required": false,
  "provider": "codex",
  "return_code": 0,
  "model": null,
  "error": "Could not retrieve variable definitions: Figma MCP requires a selected layer for this file/page. Top-level metadata found page 0:1 named Design System, but get_variable_defs returned: You currently have nothing selected. You need to select a layer first before using this tool."
}
```

## Code Connect Map (Figma component → code file)

```json
{
  "success": false,
  "result": {
    "success": false,
    "action": "get_code_connect_map",
    "auth_required": false,
    "message": "Code Connect map could not be retrieved because the authenticated Figma account needs a Developer seat in an Organization or Enterprise plan. Figma Debug UUID: c86e6b27-5b09-4513-9856-18e53479a2f5",
    "figma": {
      "file_key": "TJ0haN8ulDu3xevxY4oJWp",
      "file_url": "https://www.figma.com/design/TJ0haN8ulDu3xevxY4oJWp",
      "node_id": "0:1",
      "code_connect_label": "React",
      "code_connect_map": null,
      "error": "Developer seat in an Organization or Enterprise plan required",
      "debug_uuid": "c86e6b27-5b09-4513-9856-18e53479a2f5"
    }
  },
  "auth_required": false,
  "provider": "codex",
  "return_code": 0,
  "model": null,
  "error": "Code Connect map could not be retrieved because the authenticated Figma account needs a Developer seat in an Organization or Enterprise plan. Figma Debug UUID: c86e6b27-5b09-4513-9856-18e53479a2f5"
}
```

## Design System Rules

```json
{
  "success": true,
  "result": {
    "success": true,
    "action": "create_design_system_rules",
    "auth_required": false,
    "message": "Design system rules generated for React + TypeScript + Tailwind CSS from the Figma design system metadata.",
    "figma": {
      "file_key": "TJ0haN8ulDu3xevxY4oJWp",
      "file_url": "https://www.figma.com/design/TJ0haN8ulDu3xevxY4oJWp",
      "suggested_path": "docs/design-system-rules.md",
      "rules": "Use React + TypeScript + Tailwind CSS. Map Figma tokens to Tailwind theme values: primary #1E3A5F, primary_light #2E5A8F, primary_dark #0F2440, secondary #00A3E0, secondary_light #33B8E6, secondary_dark #0077A3, background #F5F7FA, surface #FFFFFF, text_primary #1A1A2E, text_secondary #6B7280, text_on_primary #FFFFFF, border #E5E7EB, success #10B981, warning #F59E0B, danger #EF4444, info #3B82F6. Use Inter with system fallback. Typography scale: h1 28px bold line-height 1.3, h2 22px semibold line-height 1.35, h3 18px semibold line-height 1.4, h4 16px semibold line-height 1.4, body-lg 16px regular line-height 1.5, body 14px regular line-height 1.5, body-sm 12px regular line-height 1.4, label 14px medium line-height 1.4, caption 12px regular line-height 1.3. Spacing scale: xs 4px, sm 8px, md 16px, lg 24px, xl 32px, 2xl 48px. Radius scale: sm 4px, md 8px, lg 12px, full 9999px. Shadows: sm 0 1px 2px rgba(0,0,0,0.05), md 0 4px 6px rgba(0,0,0,0.07), lg 0 10px 15px rgba(0,0,0,0.1). Implement CRM UI in Spanish for APIUX LABS. Prioritize clear pipeline management, opportunity CRUD, filters, detail views, forms, and AI assistant chat. Reusable components should include Navbar, CTA Button, Card, Input Field, Select Dropdown, Filter Bar, Table Row, Pagination, Chat Bubble, Chat Input, Modal, Badge, and Status Indicator. Keep layouts operational and restrained: white surfaces on #F5F7FA, clear borders, compact hierarchy, and status color only where it communicates CRM state or priority."
    }
  },
  "auth_required": false,
  "provider": "codex",
  "return_code": 0,
  "model": null
}
```
