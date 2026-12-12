# KitMux para escritorio

App de escritorio de KitMux (macOS, Windows y Linux), con el mismo diseño que la app Android.

**Estado actual:** tres pantallas.

- **Splash**: el logotipo centrado, como el arranque de la app (se muestra ~1,5 s).
- **Principal** («Dispositivos»): el logo arriba, una línea divisoria y la lista de dispositivos
  vinculados. Por ahora con **datos de ejemplo**.
- **Dispositivo**: al pulsar un dispositivo. El logo, una línea, el nombre del dispositivo y la lista
  de carpetas añadidas para sincronizar. Un botón ← vuelve a la pantalla principal y un botón redondo
  **+** en la esquina inferior derecha (con el fondo de las tarjetas de la lista) añade una carpeta del
  PC (de momento en memoria, sin guardar).
- **Carpeta**: al pulsar una carpeta. El logo, una línea, el nombre de la carpeta **con un botón de
  sincronización a la derecha, alineado con el final de las filas de la lista**, y la lista de sus
  canciones (título, artista y un icono de sincronización a la derecha). Un botón ← vuelve al dispositivo.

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
| `assets/` | Logotipo en sus versiones clara y oscura (`*_night`) |

## Diseño

- Los colores son un espejo de `app/src/main/res/values/colors.xml` (claro) y `values-night/colors.xml`
  (oscuro). Ver [`docs/design-system.md`](../docs/design-system.md).
- Los roles de color se guardan como tuplas `(claro, oscuro)` y CustomTkinter los intercambia solo al
  cambiar el tema del sistema. **No uses colores sueltos ni valores de dp**: usa `kitmux_theme`.
- El logotipo usa `splash_logo` (versión `-night` en oscuro), igual que el arranque de Android.
