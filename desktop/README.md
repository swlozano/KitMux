# KitMux para escritorio

App de escritorio de KitMux (macOS, Windows y Linux), con el mismo diseño que la app Android.

**Estado actual:** tres pantallas.

- **Splash**: el logotipo centrado, como el arranque de la app (se muestra ~1,5 s).
- **Principal**: encima de la lista, a la derecha, el **icono de sincronización** (alineado con el final
  de las filas). Al pulsarlo, cada carpeta cambia a la derecha su **contador** («34/34») por un **botón de
  sincronización** propio, y al volver a pulsarlo se recupera el contador. El listado muestra **todas las
  carpetas** para sincronizar. El **selector de dispositivos** va abajo, en la banda común (ver más abajo).
  Un botón **+** centrado debajo de la lista añade una carpeta del PC. Por ahora con **datos de ejemplo**.
- **Carpeta**: al pulsar una carpeta. El logo, una línea, el nombre de la carpeta **con un botón de
  sincronización a la derecha, alineado con el final de las filas de la lista**, y la lista de sus
  canciones (título, artista y un icono de sincronización a la derecha). Un botón ← vuelve a la principal.

La **banda de dispositivos** de abajo no pertenece a ninguna pantalla: vive en la ventana, así que se
mantiene (con la selección que tuvieras) al cambiar entre la principal y las carpetas. Solo se oculta en el
splash. En ella, el dispositivo seleccionado va en el centro, más grande, con flechas **◀ ▶** y la opción
de pulsar las tarjetas vecinas; es informativo (no cambia las carpetas de arriba).

Sigue automáticamente el modo claro/oscuro del sistema.

## Requisitos

- Python 3.10 o superior **con Tkinter**. Viene incluido en el instalador oficial de python.org
  (Windows/macOS). En macOS con Homebrew instala `brew install python-tk`; en Linux, `sudo apt install python3-tk`.

## Instalar y ejecutar

```bash
cd desktop
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt     # Windows: .venv\Scripts\pip
.venv/bin/python main.py                       # Windows: .venv\Scripts\python main.py
```

## Estructura

| Fichero | Contenido |
|---|---|
| `main.py` | Punto de entrada (`python main.py`) |
| `app.py` | Ventana (`KitMuxApp`) y las pantallas: `SplashScreen` y `MainScreen` |
| `kitmux_theme.py` | Tokens del sistema de diseño (colores, espaciado, radios) |
| `assets/` | Logotipo (`*_night` para el tema oscuro) y el icono de sincronización (`sync.png`, generado desde `sync.svg`) |

## Diseño

- Los colores son un espejo de `app/src/main/res/values/colors.xml` (claro) y `values-night/colors.xml`
  (oscuro). Ver [`docs/design-system.md`](../docs/design-system.md).
- Los roles de color se guardan como tuplas `(claro, oscuro)` y CustomTkinter los intercambia solo al
  cambiar el tema del sistema. **No uses colores sueltos ni valores de dp**: usa `kitmux_theme`.
- El logotipo usa `splash_logo` (versión `-night` en oscuro), igual que el arranque de Android.
- El **icono de sincronización** viene del SVG `assets/sync.svg` (de [SVG Repo](https://www.svgrepo.com)),
  rasterizado a `assets/sync.png` y **teñido en tiempo de ejecución** con el color del tema
  (`onSurfaceVariant`), así que se adapta solo al modo claro/oscuro. Para regenerar el PNG:

  ```bash
  .venv/bin/pip install cairosvg
  .venv/bin/python -c "import cairosvg; cairosvg.svg2png(url='assets/sync.svg', write_to='assets/sync.png', output_width=256, output_height=256)"
  ```
