"""Tokens del sistema de diseño KitMux para la app de escritorio.

Espejo de `app/src/main/res/values/colors.xml` (tema claro) y `values-night/colors.xml`
(tema oscuro). Ver `docs/design-system.md`.

Los colores de rol se guardan como tuplas `(claro, oscuro)`: CustomTkinter las
intercambia solo cuando el sistema cambia de tema. No uses colores sueltos en la UI.
"""

# --- Paleta de marca (valores fijos del logo) ------------------------------

BRAND_ORANGE = "#F0360A"  # naranja del logo: gráficos grandes, botón principal
BRAND_ORANGE_DARK = "#C22D07"  # naranja legible para texto sobre claro (5,6:1)
BRAND_ORANGE_LIGHT = "#FF8A65"  # naranja legible sobre oscuro (8:1)
BRAND_GRAY = "#646669"  # gris del logo
WHITE = "#FFFFFF"

# --- Roles de color (claro, oscuro) ----------------------------------------

SPLASH_BACKGROUND = ("#FFFFFF", "#141313")
SURFACE = ("#FFFBFA", "#141313")
ON_SURFACE = ("#1D1B1A", "#E8E1DF")
ON_SURFACE_VARIANT = ("#55575A", "#C4C6CA")
SURFACE_CONTAINER = ("#F6F0EE", "#211F1F")
SURFACE_CONTAINER_HIGH = ("#F3EDEB", "#2A2828")
SURFACE_CONTAINER_HIGHEST = ("#EDE7E5", "#353333")
OUTLINE = ("#85878A", "#8E9094")
OUTLINE_VARIANT = ("#D8D2D0", "#45474A")

# Rol activo (canción actual, controles, progreso). Para texto usa PRIMARY, no BRAND_ORANGE.
PRIMARY = ("#C22D07", "#FF8A65")
ON_PRIMARY = ("#FFFFFF", "#3C0800")
PRIMARY_CONTAINER = ("#FFDBD1", "#8C2000")
ON_PRIMARY_CONTAINER = ("#3C0800", "#FFDBD1")
SECONDARY = ("#646669", "#C6C6CA")
SECONDARY_CONTAINER = ("#E4E2E5", "#45474A")
ON_SECONDARY_CONTAINER = ("#1D1B1E", "#E2E2E6")
ERROR = ("#BA1A1A", "#FFB4AB")
# Estado «en línea» (aviso verde de la app Android; sin rol Material equivalente).
SUCCESS_CONTAINER = ("#B7F1B9", "#00531B")
ON_SUCCESS_CONTAINER = ("#002107", "#B7F1B9")

# --- Espaciado, radios y tamaños (escala de 4, en píxeles lógicos) ---------

SPACE = {"xxs": 2, "xs": 4, "s": 8, "m": 12, "l": 16, "xl": 24, "xxl": 32}
RADIUS = {"xs": 4, "s": 8, "m": 12, "l": 16, "xl": 28}
