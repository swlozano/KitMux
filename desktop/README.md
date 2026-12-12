# KitMux para escritorio

App de escritorio de KitMux (macOS, Windows y Linux), con el mismo diseño que la app Android.

**Estado actual:** tres pantallas.

- **Splash**: el logotipo centrado, como el arranque de la app (se muestra ~1,5 s).
- **Principal**: encima de la lista, a la derecha, el **icono de sincronización** (alineado con el final
  de las filas). Al pulsarlo, aparece **a su derecha** un segundo icono y cada carpeta cambia a la derecha su
  **contador** («34/34») por un **botón de sincronización** propio; al volver a pulsarlo se recupera el
  contador. Mientras el modo está activo, el icono de sync se queda con un **fondo destacado** para
  indicar que está pulsado; cada botón de sync de la lista se puede **marcar y desmarcar por separado**, y
  el segundo icono marca o desmarca **todos** de una vez. El listado muestra **todas las carpetas** para
  sincronizar. El **selector de dispositivos** va
  abajo, en la banda común (ver más abajo). Debajo de la lista hay un botón **+** centrado que añade una
  carpeta del PC y, a su derecha y a la misma altura, un botón **Iniciar sincronización** para lanzar la
  sincronización de las carpetas marcadas, acabando donde acaban las filas de la lista. Por ahora con **datos de ejemplo**.
- **Carpeta**: al pulsar una carpeta. El logo, una línea, el nombre de la carpeta con el **icono de
  sincronización** a la derecha (alineado con el final de las filas) y la lista de sus canciones (título,
  artista y un icono de sincronización). Esa columna de iconos funciona **igual que en la principal**: el
  icono de sync activa el modo (se queda con fondo), aparece a su derecha el de **marcar todas**, y cada
  canción pasa a tener un **botón de sync que se marca y desmarca por separado**. Debajo de la lista, el
  botón **Iniciar sincronización** (acabando también donde acaban las filas). Un botón ← vuelve a la
  principal.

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
| `assets/` | Logotipo (`*_night` para el tema oscuro) y los iconos de sincronización (`sync.png`/`sync.svg` y `sync_solid.png`) |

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
- Al activar el modo sync aparece, **a la derecha del icono de sync**, el segundo icono (`assets/sync_solid.png`),
  teñido con el color del tema y encajado respetando su proporción (es más ancho que alto). Es un **botón**
  que marca o desmarca de golpe los botones de sync de la lista (y refleja si están todos marcados).
