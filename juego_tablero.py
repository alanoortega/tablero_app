import tkinter as tk
from tkinter import ttk

# ----- Configuración del tablero -----
NUM_JUGADORES = 5
MAX_POS = 100              # casillas de 0 a 100
CELL_W = 30                # ancho de cada casilla
CELL_H = 60                # alto por jugador
LEFT_MARGIN = 120          # espacio para nombres de jugadores
TOP_MARGIN = 70            # espacio para encabezados con números
RIGHT_MARGIN = 40
BOTTOM_MARGIN = 20

PLAYER_NAMES = [f"Jugador {i+1}" for i in range(NUM_JUGADORES)]
PLAYER_COLORS = ["#e74c3c", "#3498db", "#2ecc71", "#f1c40f", "#9b59b6"]

# Atajos de teclado
KEY_BINDINGS = {
    "a": 0,  # Jugador 1
    "s": 1,  # Jugador 2
    "d": 2,  # Jugador 3
    "f": 3,  # Jugador 4
    "g": 4,  # Jugador 5
}
KEY_RESET = "z"
KEY_ALL = "space"  # tecla espacio

class TableroApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tablero 0–100 | 5 jugadores")

        # Estado de posiciones por jugador (0..100)
        self.posiciones = [0 for _ in range(NUM_JUGADORES)]

        # ---- Layout principal: panel de control + canvas scrollable ----
        root = ttk.Frame(self)
        root.pack(fill="both", expand=True)

        # Panel de control (izquierda)
        control = ttk.Frame(root, padding=10)
        control.pack(side="left", fill="y")

        ttk.Label(control, text="Controles", font=("TkDefaultFont", 12, "bold")).pack(anchor="w", pady=(0,8))

        self.labels_pos = []
        for idx, name in enumerate(PLAYER_NAMES):
            frame = ttk.Frame(control)
            frame.pack(anchor="w", pady=4, fill="x")
            btn = ttk.Button(frame, text=f"Avanzar {name}", command=lambda i=idx: self.avanzar(i))
            btn.pack(side="left")
            lbl = ttk.Label(frame, text="pos: 0", width=8, anchor="e")
            lbl.pack(side="right", padx=(8,0))
            self.labels_pos.append(lbl)

        # Botones extra
        sep = ttk.Separator(control, orient="horizontal")
        sep.pack(fill="x", pady=8)
        ttk.Button(control, text="Reset", command=self.reset).pack(anchor="w")
        ttk.Button(control, text="Avanzar todos", command=self.avanzar_todos).pack(anchor="w", pady=(6,0))

        # Recordatorio de atajos
        ttk.Label(control, text="Atajos de teclado:", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(10,2))
        shortcuts = [
            "J1: A   J2: S   J3: D",
            "J4: F   J5: G",
            "Avanzar todos: Espacio",
            "Reset: Z",
        ]
        for line in shortcuts:
            ttk.Label(control, text=line).pack(anchor="w")

        # Área del canvas con scroll horizontal
        canvas_frame = ttk.Frame(root)
        canvas_frame.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=0)
        self.hscroll = ttk.Scrollbar(canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=self.hscroll.set)

        self.canvas.pack(fill="both", expand=True)
        self.hscroll.pack(fill="x")

        # Dimensiones del lienzo lógico
        self.board_width = LEFT_MARGIN + (MAX_POS + 1) * CELL_W + RIGHT_MARGIN
        self.board_height = TOP_MARGIN + NUM_JUGADORES * CELL_H + BOTTOM_MARGIN
        self.canvas.config(scrollregion=(0, 0, self.board_width, self.board_height))

        # Dibujar tablero y fichas
        self._draw_board()
        self._create_tokens()

        # Ajuste inicial de tamaño ventana
        self.geometry("1100x480")

        # --- Atajos de teclado ---
        self._setup_key_bindings()

    # ---------------- Atajos de teclado ----------------
    def _setup_key_bindings(self):
        # Enlazamos todas las teclas a un manejador común
        self.bind_all("<KeyPress>", self._on_keypress)
        # Forzar foco para captar teclas al iniciar
        self.after(200, self.focus_force)

    def _on_keypress(self, event: tk.Event):
        key = (event.keysym or "").lower()
        # Avanzar jugador según mapeo
        if key in KEY_BINDINGS:
            self.avanzar(KEY_BINDINGS[key])
            return
        # Reset
        if key == KEY_RESET:
            self.reset()
            return
        # Avanzar todos (espacio)
        if key == KEY_ALL or key == "space":
            self.avanzar_todos()
            return

    # ---------------- Dibujo del tablero ----------------
    def _draw_board(self):
        c = self.canvas

        # Banda de encabezado
        c.create_rectangle(
            LEFT_MARGIN, 0,
            self.board_width, TOP_MARGIN - 2,
            fill="#f5f7fb", outline="#e6e9ef"
        )

        # Fondo de filas alternadas
        for r in range(NUM_JUGADORES):
            y0 = TOP_MARGIN + r * CELL_H
            y1 = y0 + CELL_H
            if r % 2 == 0:
                c.create_rectangle(0, y0, self.board_width, y1, fill="#fafafa", outline="")

        # Líneas verticales (incluye borde final de la casilla 100)
        for col in range(MAX_POS + 2):   # +2 para cerrar la casilla 100
            x = LEFT_MARGIN + col * CELL_W
            c.create_line(x, TOP_MARGIN, x, TOP_MARGIN + NUM_JUGADORES * CELL_H, fill="#e0e0e0")

        # Etiquetas superiores: número en cada casilla
        for col in range(MAX_POS + 1):
            x_center = LEFT_MARGIN + col * CELL_W + CELL_W / 2
            c.create_text(
                x_center,
                TOP_MARGIN - 10,
                text=str(col),
                font=("TkDefaultFont", 10),
                anchor="s",
                fill="black",
                tags=("col_label",)
            )

        # Línea base superior
        c.create_line(LEFT_MARGIN, TOP_MARGIN, LEFT_MARGIN + (MAX_POS + 1) * CELL_W, TOP_MARGIN, fill="#333")

        # Nombres de jugadores y separadores
        for r, name in enumerate(PLAYER_NAMES):
            y_mid = TOP_MARGIN + r * CELL_H + CELL_H / 2
            c.create_text(
                LEFT_MARGIN - 10, y_mid,
                text=name,
                anchor="e",
                font=("TkDefaultFont", 11, "bold"),
                fill="black"
            )
            y_line = TOP_MARGIN + (r + 1) * CELL_H
            c.create_line(LEFT_MARGIN, y_line, LEFT_MARGIN + (MAX_POS + 1) * CELL_W, y_line, fill="#d0d0d0")

        # Título
        c.create_text(
            LEFT_MARGIN, 16,
            text="Tablero 0–100",
            anchor="w",
            font=("TkDefaultFont", 12, "bold"),
            fill="black"
        )

        # Leyenda
        c.create_text(
            LEFT_MARGIN - 10, TOP_MARGIN - 10,
            text="Posiciones",
            anchor="e",
            font=("TkDefaultFont", 9, "italic"),
            fill="black"
        )

        c.tag_raise("col_label")

    # ---------------- Creación de fichas ----------------
    def _create_tokens(self):
        self.tokens = []
        radius = min(CELL_H, CELL_W) * 0.3
        for r in range(NUM_JUGADORES):
            x_center = self._x_for_pos(0)
            y_center = self._y_for_row(r)
            color = PLAYER_COLORS[r % len(PLAYER_COLORS)]
            token = self.canvas.create_oval(
                x_center - radius, y_center - radius,
                x_center + radius, y_center + radius,
                fill=color, outline="#333"
            )
            self.canvas.itemconfig(token, width=2)
            self.tokens.append(token)

    # ---------------- Utilidades de coordenadas ----------------
    def _x_for_pos(self, pos: int) -> float:
        return LEFT_MARGIN + pos * CELL_W + CELL_W / 2

    def _y_for_row(self, row: int) -> float:
        return TOP_MARGIN + row * CELL_H + CELL_H / 2

    # ---------------- Lógica de movimiento ----------------
    def avanzar(self, jugador_idx: int):
        if self.posiciones[jugador_idx] >= MAX_POS:
            return
        self.posiciones[jugador_idx] += 1
        self._move_token_to(jugador_idx, self.posiciones[jugador_idx])
        self.labels_pos[jugador_idx].config(text=f"pos: {self.posiciones[jugador_idx]}")

        token_x = self._x_for_pos(self.posiciones[jugador_idx])
        self._autoscroll_to_x(token_x)

    def avanzar_todos(self):
        for i in range(NUM_JUGADORES):
            self.avanzar(i)

    def reset(self):
        self.posiciones = [0 for _ in range(NUM_JUGADORES)]
        for i in range(NUM_JUGADORES):
            self._move_token_to(i, 0)
            self.labels_pos[i].config(text="pos: 0")
        self.canvas.xview_moveto(0)

    def _move_token_to(self, jugador_idx: int, pos: int):
        token = self.tokens[jugador_idx]
        x_target = self._x_for_pos(pos)
        y_target = self._y_for_row(jugador_idx)
        x0, y0, x1, y1 = self.canvas.coords(token)
        current_x = (x0 + x1) / 2
        current_y = (y0 + y1) / 2
        dx = x_target - current_x
        dy = y_target - current_y
        self.canvas.move(token, dx, dy)

    # ---------------- Auto-scroll suave ----------------
    def _autoscroll_to_x(self, x_target: float, margin_px: int = 200):
        x0 = self.canvas.canvasx(0)
        x1 = self.canvas.canvasx(self.canvas.winfo_width())
        if x_target > x1 - margin_px:
            new_left = max(0, x_target - self.canvas.winfo_width() + margin_px)
            self.canvas.xview_moveto(new_left / self.board_width)
        elif x_target < x0 + margin_px:
            new_left = max(0, x_target - margin_px)
            self.canvas.xview_moveto(new_left / self.board_width)

if __name__ == "__main__":
    TableroApp().mainloop()
