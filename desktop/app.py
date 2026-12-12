"""Ventana de KitMux para escritorio.

Pantallas:
- `SplashScreen`: el logo centrado, como el arranque de la app Android.
- `MainScreen`: la lista de dispositivos vinculados.
- `DeviceScreen`: el detalle de un dispositivo, con las carpetas añadidas para sincronizar.
- `FolderScreen`: el detalle de una carpeta, con la lista de sus canciones.

Sigue automáticamente el modo claro/oscuro del sistema.
"""

from __future__ import annotations

import sys
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

import kitmux_theme as theme

ASSETS = Path(__file__).resolve().parent / "assets"

# Nombre del cursor de mano según la plataforma (CustomTkinter usa "pointinghand" en macOS).
HAND_CURSOR = "pointinghand" if sys.platform == "darwin" else "hand2"

# --- Datos de ejemplo (aún no hay dispositivos ni carpetas reales) ---------

SAMPLE_DEVICES = [
    ("KitMux moto g(60)", True),
    ("Pixel 8 de Ana", False),
    ("Tablet del salón", True),
    ("Xiaomi de Marcos", False),
]

SAMPLE_FOLDERS = [
    ("Música", "~/Music/KitMux"),
    ("Podcasts", "~/Música/Podcasts"),
    ("Rap español", "~/Descargas/Rap"),
    ("Rock clásico", "~/Música/Rock"),
    ("Electrónica", "~/Música/Electrónica"),
    ("Jazz", "~/Música/Jazz"),
    ("Clásica", "~/Música/Clásica"),
    ("Reggaetón", "~/Descargas/Reggaetón"),
    ("Bandas sonoras", "~/Música/Bandas sonoras"),
    ("Música compartida", "~/Compartida/Música"),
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


def _phone_icon(color: str) -> Image.Image:
    """Icono de móvil dibujado a mano (sin dependencias de iconos externos)."""
    canvas = 96
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([32, 14, 64, 82], radius=9, outline=color, width=7)
    draw.ellipse([44, 70, 52, 78], fill=color)  # indicador inferior
    return img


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
    """Icono de sincronización: dos arcos con punta de flecha."""
    canvas = 96
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    box = [20, 20, 76, 76]
    draw.arc(box, start=210, end=330, fill=color, width=9)  # arco de arriba
    draw.arc(box, start=30, end=150, fill=color, width=9)  # arco de abajo
    draw.polygon([(66, 22), (82, 34), (62, 42)], fill=color)  # punta derecha
    draw.polygon([(30, 74), (14, 62), (34, 54)], fill=color)  # punta izquierda
    return img


def _icon_image(draw_icon) -> ctk.CTkImage:
    return ctk.CTkImage(
        light_image=draw_icon(theme.ON_SURFACE_VARIANT[0]),
        dark_image=draw_icon(theme.ON_SURFACE_VARIANT[1]),
        size=(24, 24),
    )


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


def make_clickable(widget: ctk.CTkBaseClass, on_click) -> None:
    """Hace clicable una fila entera (marco y todos sus hijos) con efecto hover."""

    def descend(w):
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
            widget.configure(fg_color=theme.SURFACE_CONTAINER_HIGH)

    for w in descend(widget):
        w.bind("<Button-1>", lambda e: on_click())
        w.bind("<Enter>", enter)
        w.bind("<Leave>", leave)


class Screen(ctk.CTkFrame):
    """Base de las pantallas: fondo de superficie y un tamaño de ventana sugerido."""

    window_size = (560, 640)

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
        self.toolbar_button(header, "←", back_command).grid(row=0, column=0, padx=(0, theme.SPACE["s"]))
        ctk.CTkLabel(header, text=title, text_color=theme.ON_SURFACE, font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=1, sticky="w"
        )
        if trailing_factory is not None:
            trailing_factory(header).grid(row=0, column=2, sticky="e")
        return header

    @staticmethod
    def toolbar_button(master, text: str, command) -> ctk.CTkButton:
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


class SplashScreen(Screen):
    """El logo KitMux centrado, sobre `splash_background`."""

    window_size = (520, 360)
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
            trailing_factory(self).grid(
                row=0, column=2, rowspan=2 if subtitle else 1, padx=(theme.SPACE["m"], theme.SPACE["l"])
            )
        set_hand_cursor(self)


class MainScreen(Screen):
    """Pantalla principal: el logo, una línea divisoria y la lista de dispositivos."""

    def __init__(self, master):
        super().__init__(master)
        self.build_header()
        list_frame = self.build_list(row=2)

        icon = _icon_image(_phone_icon)
        for i, (name, online) in enumerate(SAMPLE_DEVICES):
            row = ListRow(list_frame, icon, name, trailing_factory=lambda r: StatusPill(r, online))
            row.grid(row=i, column=0, sticky="ew", pady=(0 if i == 0 else theme.SPACE["s"], 0))
            make_clickable(row, lambda name=name: self.app.show(DeviceScreen, name))


class DeviceScreen(Screen):
    """Detalle de un dispositivo: logo, línea, nombre y carpetas para sincronizar."""

    def __init__(self, master, device_name: str):
        super().__init__(master)
        self.device_name = device_name
        self.build_header()
        self.build_title_row(row=2, title=device_name, back_command=lambda: self.app.show(MainScreen))
        # Hueco abajo para que el botón flotante no tape la última carpeta.
        list_frame = self.build_list(row=3, bottom=96)

        icon = _icon_image(_folder_icon)
        for i, (name, path) in enumerate(self.app.folders_for(device_name)):
            row = ListRow(list_frame, icon, name, subtitle=path)
            row.grid(row=i, column=0, sticky="ew", pady=(0 if i == 0 else theme.SPACE["s"], 0))
            make_clickable(row, lambda name=name: self.app.show(FolderScreen, device_name, name))

        self._fab().place(relx=1.0, rely=1.0, anchor="se", x=-theme.SPACE["xl"], y=-theme.SPACE["xl"])

    def _fab(self) -> ctk.CTkButton:
        """Botón flotante redondo para añadir carpetas, con el fondo de las filas de la lista."""
        return ctk.CTkButton(
            self,
            text="+",
            width=56,
            height=56,
            corner_radius=28,
            fg_color=theme.SURFACE_CONTAINER_HIGH,
            hover_color=theme.SURFACE_CONTAINER_HIGHEST,
            text_color=theme.ON_SURFACE,
            font=ctk.CTkFont(size=26, weight="bold"),
            command=self._add_folder,
        )

    def _add_folder(self) -> None:
        """Añade una carpeta del PC a la lista de este dispositivo (en memoria por ahora)."""
        chosen = filedialog.askdirectory(title="Elige la carpeta a sincronizar")
        if not chosen:
            return
        self.app.add_folder(self.device_name, chosen)
        self.app.show(DeviceScreen, self.device_name)  # repinta la lista


class FolderScreen(Screen):
    """Detalle de una carpeta: logo, línea, nombre y la lista de sus canciones."""

    def __init__(self, master, device_name: str, folder_name: str):
        super().__init__(master)
        self.device_name = device_name
        self.folder_name = folder_name
        self.build_header()
        self._header = self.build_title_row(
            row=2,
            title=folder_name,
            back_command=lambda: self.app.show(DeviceScreen, device_name),
            trailing_factory=self._sync_button,
        )
        list_frame = self.build_list(row=3)
        self._list = list_frame

        icon = _icon_image(_note_icon)
        sync = _icon_image(_sync_icon)
        self._first_row = None
        for i, (title, artist, _duration) in enumerate(SAMPLE_SONGS):
            row = ListRow(
                list_frame,
                icon,
                title,
                subtitle=artist,
                trailing_factory=lambda r: ctk.CTkLabel(r, image=sync, text=""),
            )
            row.grid(row=i, column=0, sticky="ew", pady=(0 if i == 0 else theme.SPACE["s"], 0))
            self._first_row = self._first_row or row

        self.after(60, self._align_sync_button)

    def _align_sync_button(self) -> None:
        """Alinea el botón de sync con el final del fondo de las filas (que acaba antes por la barra)."""
        if self._first_row is None or self._first_row.winfo_width() <= 1:
            self.after(80, self._align_sync_button)  # aún no hay medidas; reintenta
            return
        outer = self._list._parent_frame  # marco con la barra de desplazamiento incluida
        row_right = self._first_row.winfo_rootx() + self._first_row.winfo_width()
        list_right = outer.winfo_rootx() + outer.winfo_width()
        inset = max(list_right - row_right, 0)
        self._header.grid(row=2, column=0, sticky="ew", padx=(theme.SPACE["l"], theme.SPACE["l"] + inset), pady=(theme.SPACE["l"], 0))

    @staticmethod
    def _sync_button(master) -> ctk.CTkButton:
        """Botón con el icono de sincronización, a la derecha del nombre de la carpeta."""
        button = ctk.CTkButton(
            master,
            image=_icon_image(_sync_icon),
            text="",
            width=36,
            height=36,
            corner_radius=theme.RADIUS["s"],
            fg_color="transparent",
            hover_color=theme.SURFACE_CONTAINER_HIGH,
        )
        set_hand_cursor(button)  # sin comando, CTk no le pone el cursor de mano solo
        return button


class KitMuxApp(ctk.CTk):
    SPLASH_MS = 1500  # tiempo del splash antes de la pantalla principal

    def __init__(self):
        super().__init__(fg_color=theme.SURFACE)
        self.title("KitMux")
        self.minsize(420, 360)
        self._set_icon()

        self._container = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=0)
        self._container.pack(fill="both", expand=True)
        self._screen: Screen | None = None

        # Carpetas por dispositivo (en memoria; todavía no hay datos reales).
        self.folders: dict[str, list[tuple[str, str]]] = {name: list(SAMPLE_FOLDERS) for name, _ in SAMPLE_DEVICES}

        self.show(SplashScreen)
        self.after(self.SPLASH_MS, lambda: self.show(MainScreen))

    def folders_for(self, device_name: str) -> list[tuple[str, str]]:
        return self.folders.setdefault(device_name, [])

    def add_folder(self, device_name: str, path: str) -> None:
        self.folders_for(device_name).append((Path(path).name or path, path))

    def show(self, screen_cls: type[Screen], *args) -> None:
        """Muestra una pantalla, sustituyendo la actual."""
        if self._screen is not None:
            self._screen.destroy()
        self._center(*screen_cls.window_size)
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
