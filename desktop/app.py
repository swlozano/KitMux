"""Ventana de KitMux para escritorio.

Pantallas:
- `SplashScreen`: el logo centrado, como el arranque de la app Android.
- `MainScreen`: las carpetas para sincronizar y, abajo, un carrusel con los dispositivos.
- `FolderScreen`: el detalle de una carpeta, con la lista de sus canciones.

Sigue automáticamente el modo claro/oscuro del sistema.
"""

from __future__ import annotations

import sys
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image, ImageChops, ImageDraw, ImageTk

import kitmux_theme as theme

ASSETS = Path(__file__).resolve().parent / "assets"

# Nombre del cursor de mano según la plataforma (CustomTkinter usa "pointinghand" en macOS).
HAND_CURSOR = "pointinghand" if sys.platform == "darwin" else "hand2"

CAROUSEL_HEIGHT = 150  # alto de la tarjeta seleccionada (el carrusel de dispositivos)

# --- Datos de ejemplo (aún no hay datos reales) ----------------------------

SAMPLE_DEVICES = [
    ("KitMux moto g(60)", True),
    ("Pixel 8 de Ana", False),
    ("Tablet del salón", True),
    ("Xiaomi de Marcos", False),
]

SAMPLE_FOLDERS = [
    ("Música", "~/Music/KitMux", 100, 100),
    ("Podcasts", "~/Música/Podcasts", 12, 40),
    ("Rap español", "~/Descargas/Rap", 0, 85),
    ("Rock clásico", "~/Música/Rock", 34, 34),
    ("Electrónica", "~/Música/Electrónica", 7, 120),
    ("Jazz", "~/Música/Jazz", 0, 26),
    ("Clásica", "~/Música/Clásica", 58, 60),
    ("Reggaetón", "~/Descargas/Reggaetón", 0, 45),
    ("Bandas sonoras", "~/Música/Bandas sonoras", 19, 30),
    ("Música compartida", "~/Compartida/Música", 0, 210),
]

SAMPLE_SONGS = [
    ("Sex on Fire", "Kings of Leon", "3:23"),
    ("Use Somebody", "Kings of Leon", "3:51"),
    ("La Camisa Negra", "Juanes", "3:36"),
    ("Bohemian Rhapsody", "Queen", "5:55"),
    ("Billie Jean", "Michael Jackson", "4:54"),
    ("Smells Like Teen Spirit", "Nirvana", "5:01"),
    ("Wonderwall", "Oasis", "4:18"),
    ("Vivir Mi Vida", "Marc Anthony", "4:12"),
]


# --- Recursos gráficos ------------------------------------------------------


def _asset(name: str) -> Image.Image:
    return Image.open(ASSETS / name).convert("RGBA")


def _wordmark() -> ctk.CTkImage:
    """Wordmark «KitMux» para la barra superior (alto 28, como en la app)."""
    width = round(28 * 223 / 88)
    return ctk.CTkImage(
        light_image=_asset("logo_wordmark.png"),
        dark_image=_asset("logo_wordmark_night.png"),
        size=(width, 28),
    )


_PHONE_BASE: Image.Image | None = None


def _phone_base() -> Image.Image:
    """Dibuja una sola vez el móvil en color y lo recorta a su contorno."""
    global _PHONE_BASE
    if _PHONE_BASE is not None:
        return _PHONE_BASE

    size = 512
    s = size / 512
    outline, body, band, shine = "#2B3A4A", "#2196F3", "#1E88E5", "#90CAF9"

    def box(values):
        return [v * s for v in values]

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(box([128, 34, 384, 478]), radius=int(46 * s), fill=outline)  # contorno
    screen = [152, 58, 360, 454]
    draw.rounded_rectangle(box(screen), radius=int(30 * s), fill=body)  # pantalla

    # banda inferior, recortada a la forma de la pantalla
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(screen), radius=int(30 * s), fill=255)
    bottom = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(bottom).rectangle(box([152, 372, 360, 454]), fill=band)
    bottom.putalpha(ImageChops.multiply(bottom.getchannel("A"), mask))
    img = Image.alpha_composite(img, bottom)
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(box([226, 76, 286, 94]), radius=int(9 * s), fill=outline)  # altavoz
    for x0, y0, x1, y1 in ((196, 312, 268, 222), (228, 330, 300, 240)):  # rayas
        draw.line(box([x0, y0, x1, y1]), fill=shine, width=int(15 * s))
        for cx, cy in ((x0, y0), (x1, y1)):  # extremos redondeados
            r = int(7.5 * s)
            draw.ellipse([cx * s - r, cy * s - r, cx * s + r, cy * s + r], fill=shine)

    _PHONE_BASE = img.crop(img.getbbox())  # recortado al móvil
    return _PHONE_BASE


def _phone_badge(display_height: int) -> ctk.CTkImage:
    """Icono del móvil al alto indicado (proporcional, sin deformar la imagen)."""
    img = _phone_base()
    return ctk.CTkImage(
        light_image=img,
        dark_image=img,
        size=(round(display_height * img.width / img.height), display_height),
    )


def _folder_icon(color: str) -> Image.Image:
    canvas = 96
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([16, 24, 46, 48], radius=6, fill=color)  # pestaña
    draw.rounded_rectangle([16, 34, 80, 74], radius=9, fill=color)  # cuerpo
    return img


def _note_icon(color: str) -> Image.Image:
    """Nota musical (corchea) para las canciones."""
    canvas = 96
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([20, 54, 52, 78], fill=color)  # cabeza de la nota
    draw.rectangle([46, 18, 54, 68], fill=color)  # pluma
    draw.polygon([(54, 18), (78, 28), (78, 42), (54, 32)], fill=color)  # corchete
    return img


def _sync_icon(color: str) -> Image.Image:
    """Icono de sincronización: se usa la silueta de `assets/sync.png`, teñida con el color del tema."""
    alpha = Image.open(ASSETS / "sync.png").convert("RGBA").getchannel("A")
    img = Image.new("RGBA", alpha.size, color)
    img.putalpha(alpha)
    return img


def _icon_image(draw_icon) -> ctk.CTkImage:
    return ctk.CTkImage(
        light_image=draw_icon(theme.ON_SURFACE_VARIANT[0]),
        dark_image=draw_icon(theme.ON_SURFACE_VARIANT[1]),
        size=(24, 24),
    )


_SYNC_IMAGES: dict[bool, ctk.CTkImage] = {}


def _sync_image(active: bool = False) -> ctk.CTkImage:
    """Icono de sincronización, cacheado. Con `active` va teñido para el fondo destacado."""
    if active not in _SYNC_IMAGES:
        color = theme.ON_PRIMARY_CONTAINER if active else theme.ON_SURFACE_VARIANT
        _SYNC_IMAGES[active] = ctk.CTkImage(
            light_image=_sync_icon(color[0]),
            dark_image=_sync_icon(color[1]),
            size=(24, 24),
        )
    return _SYNC_IMAGES[active]


_SOLID_SYNC_IMAGES: dict[bool, ctk.CTkImage] = {}


def _solid_sync_image(active: bool = False) -> ctk.CTkImage:
    """Segundo icono de sincronización, teñido según su estado (normal o marcado).

    Es más ancho que alto, así que se encaja en un cuadrado de 24 respetando la proporción.
    """
    if active not in _SOLID_SYNC_IMAGES:
        base = Image.open(ASSETS / "sync_solid.png").convert("RGBA")
        alpha = base.crop(base.getbbox()).getchannel("A")
        scale = 24 / max(alpha.size)  # cabe en 24x24 manteniendo la proporción

        color = theme.ON_PRIMARY_CONTAINER if active else theme.ON_SURFACE_VARIANT

        def tinted(channel: str) -> Image.Image:
            img = Image.new("RGBA", alpha.size, channel)
            img.putalpha(alpha)
            return img

        _SOLID_SYNC_IMAGES[active] = ctk.CTkImage(
            light_image=tinted(color[0]),
            dark_image=tinted(color[1]),
            size=(max(round(alpha.width * scale), 1), max(round(alpha.height * scale), 1)),
        )
    return _SOLID_SYNC_IMAGES[active]


# --- Utilidades de ratón ----------------------------------------------------


def set_hand_cursor(widget, recursive: bool = True) -> None:
    """Pone el cursor de mano. Hay que tocar también los widgets internos de CustomTkinter
    (su lienzo y su etiqueta), porque son los que reciben de verdad el puntero."""
    targets = [widget, getattr(widget, "_canvas", None), getattr(widget, "_text_label", None)]
    for target in targets:
        if target is None:
            continue
        try:
            target.configure(cursor=HAND_CURSOR)
        except Exception:
            pass  # no todos los widgets aceptan cursor
    if recursive:
        for child in widget.winfo_children():
            set_hand_cursor(child)


def paint_sync_button(button: ctk.CTkButton, active: bool, solid: bool = False) -> None:
    """Cambia el estado (marcado o no) de un botón de sync ya creado."""
    button.configure(
        image=_solid_sync_image(active) if solid else _sync_image(active),
        fg_color=theme.PRIMARY_CONTAINER if active else "transparent",
        hover_color=theme.PRIMARY_CONTAINER if active else theme.SURFACE_CONTAINER_HIGH,
    )


def make_clickable(widget: ctk.CTkBaseClass, on_click, skip=None) -> None:
    """Hace clicable una fila entera (marco y todos sus hijos) con efecto hover.

    `skip` es un widget (y su subárbol) que no debe heredar el clic; se usa cuando la fila lleva
    dentro un botón con su propia acción.
    """
    base_color = widget.cget("fg_color")  # se restaura al salir el ratón

    def descend(w):
        if w is skip:
            return
        yield w
        for child in w.winfo_children():
            yield from descend(child)

    def over(w) -> bool:
        x, y = w.winfo_pointerxy()
        rx, ry = w.winfo_rootx(), w.winfo_rooty()
        return rx <= x < rx + w.winfo_width() and ry <= y < ry + w.winfo_height()

    def enter(_event):
        widget.configure(fg_color=theme.SURFACE_CONTAINER_HIGHEST)

    def leave(_event):
        if not over(widget):
            widget.configure(fg_color=base_color)

    for w in descend(widget):
        w.bind("<Button-1>", lambda e: on_click())
        w.bind("<Enter>", enter)
        w.bind("<Leave>", leave)


def toolbar_button(master, text: str, command) -> ctk.CTkButton:
    """Botón redondeado sin fondo para acciones de barra (volver, flechas…)."""
    return ctk.CTkButton(
        master,
        text=text,
        width=36,
        height=36,
        corner_radius=theme.RADIUS["s"],
        fg_color="transparent",
        hover_color=theme.SURFACE_CONTAINER_HIGH,
        text_color=theme.ON_SURFACE_VARIANT,
        font=ctk.CTkFont(size=20),
        command=command,
    )


def sync_button(master, command=None, active: bool = False, solid: bool = False) -> ctk.CTkButton:
    """Botón de sincronización. `solid` usa el segundo icono; `active` le pone fondo (marcado)."""
    button = ctk.CTkButton(
        master,
        image=_solid_sync_image(active) if solid else _sync_image(active),
        text="",
        width=36,
        height=36,
        corner_radius=theme.RADIUS["s"],
        fg_color=theme.PRIMARY_CONTAINER if active else "transparent",
        hover_color=theme.PRIMARY_CONTAINER if active else theme.SURFACE_CONTAINER_HIGH,
        command=command,
    )
    set_hand_cursor(button)  # sin comando, CTk no le pone el cursor de mano solo
    return button


# --- Pantallas --------------------------------------------------------------


class Screen(ctk.CTkFrame):
    """Base de las pantallas: fondo de superficie y un tamaño de ventana sugerido.

    `shows_devices` indica si, con esta pantalla, se ve la banda de dispositivos de abajo.
    """

    window_size = (560, 640)
    shows_devices = True

    def __init__(self, master):
        super().__init__(master, fg_color=theme.SURFACE, corner_radius=0)
        self.app = self.winfo_toplevel()  # la ventana KitMuxApp (para navegar)

    def build_header(self) -> None:
        """Logo arriba y línea divisoria, común a las pantallas de contenido."""
        self.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self, image=_wordmark(), text="").grid(
            row=0, column=0, sticky="w", padx=theme.SPACE["xl"], pady=theme.SPACE["l"]
        )
        ctk.CTkFrame(self, height=1, fg_color=theme.OUTLINE_VARIANT, corner_radius=0).grid(
            row=1, column=0, sticky="ew"
        )

    def build_title_row(self, row: int, title: str, back_command, trailing_factory=None) -> ctk.CTkFrame:
        """Fila con el botón de volver, el nombre de lo que se ve y un elemento opcional a la derecha."""
        header = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=0)
        header.grid(row=row, column=0, sticky="ew", padx=theme.SPACE["l"], pady=(theme.SPACE["l"], 0))
        header.grid_columnconfigure(1, weight=1)
        toolbar_button(header, "←", back_command).grid(row=0, column=0, padx=(0, theme.SPACE["s"]))
        ctk.CTkLabel(header, text=title, text_color=theme.ON_SURFACE, font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=1, sticky="w"
        )
        if trailing_factory is not None:
            trailing_factory(header).grid(row=0, column=2, sticky="e")
        return header

    def build_list(self, row: int, bottom: int | None = None) -> ctk.CTkScrollableFrame:
        """Marco desplazable para el listado, con la columna ya lista para las filas."""
        frame = ctk.CTkScrollableFrame(self, fg_color=theme.SURFACE, corner_radius=0)
        frame.grid(
            row=row,
            column=0,
            sticky="nsew",
            padx=theme.SPACE["l"],
            pady=(theme.SPACE["l"], theme.SPACE["l"] if bottom is None else bottom),
        )
        frame.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(row, weight=1)
        return frame

    def align_placed_right(self, widget) -> None:
        """Ajusta un widget colocado con `place` (anclado a la derecha) para que acabe donde las filas.

        El listado lleva barra de desplazamiento, así que sus filas acaban antes que el borde de la
        pantalla; hay que medirlo con la ventana ya dibujada.
        """
        self._placed_right = widget
        self.after(60, self._apply_placed_right)

    def _apply_placed_right(self) -> None:
        widget = self._placed_right
        first = getattr(self, "_first_row", None)
        if not self.winfo_exists() or first is None or first.winfo_width() <= 1:
            self.after(80, self._apply_placed_right)  # aún no hay medidas; reintenta
            return
        outer = self._list._parent_frame  # marco con la barra de desplazamiento incluida
        list_right = outer.winfo_rootx() + outer.winfo_width()
        row_right = first.winfo_rootx() + first.winfo_width()
        inset = max(list_right - row_right, 0)
        widget.place(relx=1.0, rely=0.5, anchor="e", x=-(theme.SPACE["l"] + inset))

    def build_actions(self, row: int, add_button_factory=None) -> None:
        """Fila de acciones: «Iniciar sincronización» a la derecha y, si se pasa, el «+» centrado.

        El botón de iniciar acaba donde acaban las filas de la lista (se mide al dibujar).
        """
        actions = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=0, height=56)
        actions.grid(row=row, column=0, sticky="ew", pady=(0, theme.SPACE["m"]))
        actions.grid_propagate(False)
        if add_button_factory is not None:
            add_button_factory(actions).place(relx=0.5, rely=0.5, anchor="center")
        start = self.start_button(actions)
        start.place(relx=1.0, rely=0.5, anchor="e", x=-theme.SPACE["l"])
        self.align_placed_right(start)

    def start_button(self, master) -> ctk.CTkButton:
        """Botón para empezar la sincronización de lo que esté marcado."""
        return ctk.CTkButton(
            master,
            text="Iniciar sincronización",
            width=180,
            height=36,
            corner_radius=theme.RADIUS["s"],
            fg_color=theme.PRIMARY,
            hover_color=theme.BRAND_ORANGE,
            text_color=theme.ON_PRIMARY,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.start_sync,
        )

    def start_sync(self) -> None:
        """Inicia la sincronización (todavía sin conectar con el motor)."""
        # TODO: conectar con el motor de sincronización.

    def align_trailing(self, widget: ctk.CTkFrame, row: int, pady) -> None:
        """Recoloca `widget` para que su borde derecho coincida con el final de las filas del listado.

        Hay que medirlo con la ventana ya dibujada: el listado lleva barra de desplazamiento y sus
        filas acaban antes que el borde de la pantalla.
        """
        self._trailing = (widget, row, pady)
        self.after(60, self._place_trailing)

    def _place_trailing(self) -> None:
        widget, row, pady = self._trailing
        first = getattr(self, "_first_row", None)
        if not self.winfo_exists() or first is None or first.winfo_width() <= 1:
            self.after(80, self._place_trailing)  # aún no hay medidas; reintenta
            return
        outer = self._list._parent_frame  # marco con la barra de desplazamiento incluida
        row_right = first.winfo_rootx() + first.winfo_width()
        list_right = outer.winfo_rootx() + outer.winfo_width()
        inset = max(list_right - row_right, 0)
        widget.grid(row=row, column=0, sticky="ew", padx=(theme.SPACE["l"], theme.SPACE["l"] + inset), pady=pady)


class SplashScreen(Screen):
    """El logo KitMux centrado, sobre `splash_background`."""

    window_size = (520, 360)
    shows_devices = False
    LOGO_SIZE = 320

    def __init__(self, master):
        super().__init__(master)
        self.configure(fg_color=theme.SPLASH_BACKGROUND)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.logo = ctk.CTkImage(
            light_image=_asset("splash_logo.png"),
            dark_image=_asset("splash_logo_night.png"),
            size=(self.LOGO_SIZE, self.LOGO_SIZE),
        )
        ctk.CTkLabel(self, image=self.logo, text="").grid(row=0, column=0)


class StatusPill(ctk.CTkFrame):
    """Etiqueta redondeada con el estado del dispositivo."""

    def __init__(self, master, online: bool):
        if online:
            bg, fg, text = theme.SUCCESS_CONTAINER, theme.ON_SUCCESS_CONTAINER, "En línea"
        else:
            bg, fg, text = theme.SURFACE_CONTAINER_HIGHEST, theme.ON_SURFACE_VARIANT, "Desconectado"
        super().__init__(master, fg_color=bg, corner_radius=999)
        ctk.CTkLabel(self, text=text, text_color=fg, font=ctk.CTkFont(size=12, weight="bold")).pack(
            padx=theme.SPACE["m"], pady=theme.SPACE["xs"]
        )


class ListRow(ctk.CTkFrame):
    """Fila de lista: icono, título, subtítulo opcional y un elemento a la derecha."""

    def __init__(self, master, icon: ctk.CTkImage, title: str, subtitle: str = "", trailing_factory=None):
        super().__init__(master, fg_color=theme.SURFACE_CONTAINER_HIGH, corner_radius=theme.RADIUS["l"])
        self.grid_columnconfigure(1, weight=1)

        box = ctk.CTkFrame(self, width=48, height=48, fg_color=theme.SURFACE_CONTAINER_HIGHEST, corner_radius=theme.RADIUS["m"])
        box.grid(row=0, column=0, rowspan=2 if subtitle else 1, padx=(theme.SPACE["l"], theme.SPACE["m"]), pady=theme.SPACE["m"])
        box.grid_propagate(False)
        ctk.CTkLabel(box, image=icon, text="").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(self, text=title, text_color=theme.ON_SURFACE, font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=1, sticky="w"
        )
        if subtitle:
            ctk.CTkLabel(self, text=subtitle, text_color=theme.ON_SURFACE_VARIANT, font=ctk.CTkFont(size=12)).grid(
                row=1, column=1, sticky="w"
            )
        if trailing_factory is not None:
            self.trailing = trailing_factory(self)
            self.trailing.grid(
                row=0, column=2, rowspan=2 if subtitle else 1, padx=(theme.SPACE["m"], theme.SPACE["l"])
            )
        else:
            self.trailing = None
        set_hand_cursor(self)


class DeviceCard(ctk.CTkFrame):
    """Tarjeta de un dispositivo: icono arriba, nombre debajo y, si está seleccionado, el estado.

    La tarjeta seleccionada es más grande; las vecinas van más pequeñas y atenuadas.
    """

    BIG_SIZE = (200, 150)
    SMALL_SIZE = (132, 116)

    def __init__(self, master, name: str, online: bool, icon: ctk.CTkImage, selected: bool = False):
        width, height = self.BIG_SIZE if selected else self.SMALL_SIZE
        super().__init__(
            master,
            width=width,
            height=height,
            fg_color="transparent",
            corner_radius=theme.RADIUS["l"],
        )
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)  # el hueco sobrante se reparte arriba y abajo,
        self.grid_rowconfigure(2, weight=1)  # así el contenido queda centrado en la tarjeta

        ctk.CTkLabel(self, image=icon, text="").grid(row=0, column=0)

        ctk.CTkLabel(
            self,
            text=name,
            text_color=theme.ON_SURFACE if selected else theme.ON_SURFACE_VARIANT,
            font=ctk.CTkFont(size=14 if selected else 12, weight="bold"),
            anchor="center",
            justify="center",
            wraplength=width - 24,
        ).grid(row=1, column=0)
        if selected:
            StatusPill(self, online).grid(row=2, column=0, pady=(0, theme.SPACE["m"]))


class DeviceCarousel(ctk.CTkFrame):
    """Selector de dispositivo: el elegido en el centro (más grande) y flechas ◀ ▶ para cambiar."""

    def __init__(self, master, devices: list[tuple[str, bool]], on_select=None):
        super().__init__(master, fg_color=theme.SURFACE, corner_radius=0, height=CAROUSEL_HEIGHT)
        self.devices = devices
        self.index = 0
        self._on_select = on_select
        self._icon = _phone_badge(44)  # el seleccionado
        self._icon_small = _phone_badge(30)  # los vecinos
        self._render()

    def select(self, index: int) -> None:
        self.index = index % len(self.devices)  # da la vuelta en los extremos
        if self._on_select:
            self._on_select(self.index, self.devices[self.index])
        self._render()

    def _render(self) -> None:
        for child in self.winfo_children():
            child.destroy()
        for column, weight in enumerate((0, 1, 0, 1, 0)):  # las columnas 1 y 3 reparten el hueco
            self.grid_columnconfigure(column, weight=weight)

        count = len(self.devices)
        if count > 1:
            toolbar_button(self, "◀", lambda: self.select(self.index - 1)).grid(row=0, column=0, padx=theme.SPACE["m"])
            toolbar_button(self, "▶", lambda: self.select(self.index + 1)).grid(row=0, column=4, padx=theme.SPACE["m"])

        DeviceCard(self, *self.devices[self.index], self._icon, selected=True).grid(row=0, column=2)
        if count >= 3:
            gap = theme.SPACE["xl"]  # separación con el dispositivo seleccionado
            previous = DeviceCard(self, *self.devices[(self.index - 1) % count], self._icon_small)
            previous.grid(row=0, column=1, sticky="e", padx=(0, gap))
            follow = DeviceCard(self, *self.devices[(self.index + 1) % count], self._icon_small)
            follow.grid(row=0, column=3, sticky="w", padx=(gap, 0))
            for card, step in ((previous, -1), (follow, 1)):
                make_clickable(card, lambda step=step: self.select(self.index + step))
                set_hand_cursor(card)


class MainScreen(Screen):
    """Carpetas para sincronizar y, abajo, el carrusel de dispositivos."""

    def __init__(self, master):
        super().__init__(master)
        self.build_header()

        # Icono de sincronización, a la derecha y antes de la lista de carpetas.
        self._sync_row = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=0)
        self._sync_row.grid(row=2, column=0, sticky="ew", padx=theme.SPACE["l"], pady=(theme.SPACE["m"], 0))
        self._sync_row.grid_columnconfigure(0, weight=1)
        sync_button(self._sync_row, command=self._toggle_sync_mode, active=self.app.sync_mode).grid(
            row=0, column=2, sticky="e"
        )
        self._folder_buttons: dict[int, ctk.CTkButton] = {}
        self._select_all_button: ctk.CTkButton | None = None
        if self.app.sync_mode:  # al activar el modo, aparece a la derecha del icono de sync
            self._select_all_button = sync_button(
                self._sync_row,
                command=self._toggle_mark_all,
                active=self.app.all_marked(),
                solid=True,
            )
            self._select_all_button.grid(row=0, column=3, sticky="w", padx=(theme.SPACE["s"], 0))

        list_frame = self.build_list(row=3, bottom=theme.SPACE["m"])
        self._list = list_frame
        icon = _icon_image(_folder_icon)
        self._first_row = None
        for i, (name, path, synced, total) in enumerate(self.app.folders):
            row = ListRow(
                list_frame,
                icon,
                name,
                subtitle=path,
                trailing_factory=self._folder_trailing_factory(i, synced, total),
            )
            row.grid(row=i, column=0, sticky="ew", pady=(0 if i == 0 else theme.SPACE["s"], 0))
            make_clickable(
                row,
                lambda name=name: self.app.show(FolderScreen, name),
                skip=row.trailing if self.app.sync_mode else None,
            )
            self._first_row = self._first_row or row

        # Debajo de la lista: añadir carpeta (centrado) e iniciar (a la derecha).
        self._actions_row(row=4)
        self.align_trailing(self._sync_row, row=2, pady=(theme.SPACE["m"], 0))

    def _folder_trailing_factory(self, index: int, synced: int, total: int):
        """A la derecha de cada carpeta: su contador o, en modo sync, su propio botón de sync."""
        if self.app.sync_mode:
            def make(row):
                button = sync_button(row, active=index in self.app.marked)
                button.configure(command=lambda: self._toggle_mark(index))
                self._folder_buttons[index] = button
                return button
            return make
        return lambda row: ctk.CTkLabel(
            row, text=f"{synced}/{total}", text_color=theme.ON_SURFACE_VARIANT, font=ctk.CTkFont(size=13)
        )

    def _toggle_sync_mode(self) -> None:
        """Cambia entre mostrar el contador de cada carpeta y su botón de sincronización."""
        self.app.sync_mode = not self.app.sync_mode
        self.app.show(MainScreen)  # repinta la lista

    def _toggle_mark(self, index: int) -> None:
        """Marca o desmarca el botón de sync de una carpeta."""
        if index in self.app.marked:
            self.app.marked.discard(index)
        else:
            self.app.marked.add(index)
        self._paint_marks()

    def _toggle_mark_all(self) -> None:
        """Marca (o desmarca) los botones de sync de todas las carpetas."""
        if self.app.all_marked():
            self.app.marked.clear()
        else:
            self.app.marked = set(range(len(self.app.folders)))
        self._paint_marks()

    def _paint_marks(self) -> None:
        """Refresca el estado de los botones, sin volver a montar la pantalla."""
        for index, button in self._folder_buttons.items():
            paint_sync_button(button, index in self.app.marked)
        if self._select_all_button is not None:
            paint_sync_button(self._select_all_button, self.app.all_marked(), solid=True)

    def _actions_row(self, row: int) -> None:
        """Debajo de la lista: el botón de añadir (centrado) y el de iniciar (a la derecha)."""
        self.build_actions(row, add_button_factory=self._add_button)

    def _add_button(self, master) -> ctk.CTkButton:
        """Botón redondo para añadir carpetas, sin fondo."""
        return ctk.CTkButton(
            master,
            text="+",
            width=56,
            height=56,
            corner_radius=28,
            fg_color="transparent",
            hover_color=theme.SURFACE_CONTAINER_HIGH,
            text_color=theme.ON_SURFACE,
            font=ctk.CTkFont(size=26, weight="bold"),
            command=self._add_folder,
        )

    def _add_folder(self) -> None:
        """Añade una carpeta del PC a la lista (en memoria por ahora)."""
        chosen = filedialog.askdirectory(title="Elige la carpeta a sincronizar")
        if not chosen:
            return
        self.app.add_folder(chosen)
        self.app.show(MainScreen)  # repinta la lista


class FolderScreen(Screen):
    """Detalle de una carpeta: logo, línea, nombre y la lista de sus canciones."""

    def __init__(self, master, folder_name: str):
        super().__init__(master)
        self.folder_name = folder_name
        self._song_buttons: dict[int, ctk.CTkButton] = {}
        self._select_all_button: ctk.CTkButton | None = None
        self.build_header()
        self._header = self.build_title_row(
            row=2,
            title=folder_name,
            back_command=lambda: self.app.show(MainScreen),
            trailing_factory=self._header_actions,
        )
        list_frame = self.build_list(row=3)
        self._list = list_frame

        icon = _icon_image(_note_icon)
        self._first_row = None
        for i, (title, artist, _duration) in enumerate(SAMPLE_SONGS):
            row = ListRow(
                list_frame,
                icon,
                title,
                subtitle=artist,
                trailing_factory=self._song_trailing(i),
            )
            row.grid(row=i, column=0, sticky="ew", pady=(0 if i == 0 else theme.SPACE["s"], 0))
            self._first_row = self._first_row or row

        self.build_actions(row=4)  # botón de iniciar sincronización
        self.align_trailing(self._header, row=2, pady=(theme.SPACE["l"], 0))

    def _header_actions(self, header) -> ctk.CTkFrame:
        """Icono de sync (activa el modo) y, si está activo, el de marcar todas las canciones."""
        group = ctk.CTkFrame(header, fg_color="transparent")
        sync_button(group, command=self._toggle_sync_mode, active=self.app.sync_mode).pack(side="left")
        if self.app.sync_mode:
            self._select_all_button = sync_button(
                group, command=self._toggle_mark_all, active=self.app.all_songs_marked(), solid=True
            )
            self._select_all_button.pack(side="left", padx=(theme.SPACE["s"], 0))
        return group

    def _song_trailing(self, index: int):
        """A la derecha de cada canción: su icono de sync o, en modo sync, su propio botón."""
        if self.app.sync_mode:
            def make(row):
                button = sync_button(row, active=index in self.app.marked_songs)
                button.configure(command=lambda: self._toggle_mark(index))
                self._song_buttons[index] = button
                return button
            return make
        sync = _sync_image()
        return lambda row: ctk.CTkLabel(row, image=sync, text="")

    def _toggle_sync_mode(self) -> None:
        """Activa o desactiva el modo sync en la lista de canciones."""
        self.app.sync_mode = not self.app.sync_mode
        self.app.show(FolderScreen, self.folder_name)

    def _toggle_mark(self, index: int) -> None:
        """Marca o desmarca el botón de sync de una canción."""
        if index in self.app.marked_songs:
            self.app.marked_songs.discard(index)
        else:
            self.app.marked_songs.add(index)
        self._paint_marks()

    def _toggle_mark_all(self) -> None:
        """Marca (o desmarca) los botones de sync de todas las canciones."""
        if self.app.all_songs_marked():
            self.app.marked_songs.clear()
        else:
            self.app.marked_songs = set(range(len(SAMPLE_SONGS)))
        self._paint_marks()

    def _paint_marks(self) -> None:
        """Refresca el estado de los botones, sin volver a montar la pantalla."""
        for index, button in self._song_buttons.items():
            paint_sync_button(button, index in self.app.marked_songs)
        if self._select_all_button is not None:
            paint_sync_button(self._select_all_button, self.app.all_songs_marked(), solid=True)


class KitMuxApp(ctk.CTk):
    SPLASH_MS = 1500  # tiempo del splash antes de la pantalla principal

    def __init__(self):
        super().__init__(fg_color=theme.SURFACE)
        self.title("KitMux")
        self.minsize(400, 320)
        self._set_icon()
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._container = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=0)
        self._container.grid(row=0, column=0, sticky="nsew")
        self._screen: Screen | None = None
        self._applied_size: tuple[int, int] | None = None  # tamaño que fijamos por última vez

        # Carpetas para sincronizar (en memoria; todavía no hay datos reales).
        self.folders: list[tuple[str, str, int, int]] = list(SAMPLE_FOLDERS)
        # Con el modo sync activo, cada carpeta muestra su propio botón en vez del contador.
        self.sync_mode = False
        # Índices de las carpetas marcadas (botones de sync seleccionados).
        self.marked: set[int] = set()
        # Índices de las canciones marcadas (pantalla de una carpeta).
        self.marked_songs: set[int] = set()

        # Banda de dispositivos: vive en la ventana, así se mantiene al cambiar de pantalla.
        self._footer = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=0)
        self._footer.grid(row=1, column=0, sticky="ew")
        ctk.CTkFrame(self._footer, height=1, fg_color=theme.OUTLINE_VARIANT, corner_radius=0).pack(fill="x")
        self.carousel = DeviceCarousel(self._footer, SAMPLE_DEVICES)
        self.carousel.pack(fill="x", padx=theme.SPACE["l"], pady=theme.SPACE["l"])

        self.show(SplashScreen)
        self.after(self.SPLASH_MS, lambda: self.show(MainScreen))

    def add_folder(self, path: str) -> None:
        self.folders.append((Path(path).name or path, path, 0, 0))

    def all_marked(self) -> bool:
        """¿Están marcadas todas las carpetas?"""
        return bool(self.folders) and len(self.marked) == len(self.folders)

    def all_songs_marked(self) -> bool:
        """¿Están marcadas todas las canciones?"""
        return bool(SAMPLE_SONGS) and len(self.marked_songs) == len(SAMPLE_SONGS)

    def show(self, screen_cls: type[Screen], *args) -> None:
        """Muestra una pantalla, sustituyendo la actual (la banda de dispositivos no se toca)."""
        if self._screen is not None:
            self._screen.destroy()
        # Solo ajustamos la ventana si la pantalla pide un tamaño distinto: así no se pierde
        # el tamaño al que la haya redimensionado el usuario al hacer cualquier acción.
        if screen_cls.window_size != self._applied_size:
            self._center(*screen_cls.window_size)
            self._applied_size = screen_cls.window_size
        if screen_cls.shows_devices:
            self._footer.grid()
        else:
            self._footer.grid_remove()
        self._screen = screen_cls(self._container, *args)
        self._screen.pack(fill="both", expand=True)

    def _center(self, width: int, height: int) -> None:
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _set_icon(self) -> None:
        try:
            self._icon = ImageTk.PhotoImage(_asset("splash_logo.png").resize((256, 256), Image.LANCZOS))
            self.iconphoto(True, self._icon)
        except Exception:
            pass  # el icono es opcional


def run() -> None:
    ctk.set_appearance_mode("system")  # claro/oscuro según el sistema
    KitMuxApp().mainloop()
