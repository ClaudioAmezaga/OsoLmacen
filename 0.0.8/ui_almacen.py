from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from juego_global import JuegoGlobal


class UIAlmacen(tk.Toplevel):
    """
    Ventana avanzada para gestionar el almacén:
    - Ver visualmente la capacidad total como una cuadrícula 2D.
    - Ver cómo se reparte entre miel, papel y espacio libre.
    - Ampliar capacidad total del almacén.
    - Definir pedidos al proveedor (miel y papel) para la próxima semana.
    """

    def __init__(self, master: tk.Tk, juego: JuegoGlobal) -> None:
        super().__init__(master)
        self.juego = juego

        self.title("🏗️ Almacén — Panel de Control")
        self.geometry("900x900")
        self.resizable(False, False)

        self.colors = {
            "bg": "#F8F9F9",
            "panel": "#E5E7E9",
            "text": "#1B2631",
            "miel": "#F5B041",
            "papel": "#5DADE2",
            "empty": "#D5DBDB",
            "bg_cell": "#FDFEFE",
        }
        self.configure(bg=self.colors["bg"])

        self.canvas_size = 400
        self.canvas: Optional[tk.Canvas] = None

        # Entradas
        self.var_cap_extra = tk.StringVar(value="0")
        self.var_pedido_miel = tk.StringVar(value=str(self.juego.decisiones["miel"]["pedido"]))
        self.var_pedido_papel = tk.StringVar(value=str(self.juego.decisiones["papel"]["pedido"]))

        self._crear_layout()
        self._refrescar()

    # ============================
    # Construcción de layout
    # ============================
    def _crear_layout(self) -> None:
        self._crear_encabezado()
        self._crear_panel_estado()
        self._crear_panel_canvas()
        self._crear_panel_controles()

    def _crear_encabezado(self) -> None:
        frame = tk.Frame(self, bg=self.colors["bg"])
        frame.pack(pady=10)

        tk.Label(frame, text="🏗️ Almacén — Panel de Control",
                 font=("Cooper Black", 18, "bold"),
                 bg=self.colors["bg"], fg=self.colors["text"]).pack()
        tk.Label(frame,
                 text="Visualiza la capacidad total y define pedidos al proveedor.",
                 font=("Cooper Black", 10),
                 bg=self.colors["bg"], fg=self.colors["text"]).pack()

    def _crear_panel_estado(self) -> None:
        self.frame_estado = tk.LabelFrame(
            self,
            text="Estado del almacén",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 12)
        )
        self.frame_estado.pack(fill="x", padx=10, pady=10)

        self.lbl_capacidad = tk.Label(self.frame_estado, bg=self.colors["panel"],
                                      fg=self.colors["text"], font=("Cooper Black", 11), justify="left")
        self.lbl_capacidad.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.lbl_stock = tk.Label(self.frame_estado, bg=self.colors["panel"],
                                  fg=self.colors["text"], font=("Cooper Black", 10), justify="left")
        self.lbl_stock.grid(row=0, column=1, padx=10, pady=5, sticky="w")

        self.lbl_caja = tk.Label(self.frame_estado, bg=self.colors["panel"],
                                 fg=self.colors["text"], font=("Cooper Black", 11), justify="left")
        self.lbl_caja.grid(row=0, column=2, padx=10, pady=5, sticky="w")

    def _crear_panel_canvas(self) -> None:
        frame = tk.LabelFrame(
            self,
            text="Mapa del almacén (miel + papel + espacio libre)",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 12)
        )
        frame.pack(padx=10, pady=10)

        self.canvas = tk.Canvas(
            frame,
            width=self.canvas_size,
            height=self.canvas_size,
            bg=self.colors["bg_cell"],
            highlightthickness=1,
            highlightbackground=self.colors["text"]
        )
        self.canvas.pack(padx=10, pady=10)

        # Leyenda
        legend = tk.Frame(frame, bg=self.colors["panel"])
        legend.pack(pady=5)

        def _legend_box(parent, color, text):
            box = tk.Canvas(parent, width=20, height=20, bg=self.colors["panel"], highlightthickness=0)
            box.create_rectangle(2, 2, 18, 18, fill=color, outline=self.colors["text"])
            box.pack(side="left", padx=5)
            tk.Label(parent, text=text, bg=self.colors["panel"],
                     fg=self.colors["text"], font=("Cooper Black", 9)).pack(side="left", padx=5)

        l1 = tk.Frame(legend, bg=self.colors["panel"])
        l1.pack(side="left", padx=10)
        _legend_box(l1, self.colors["miel"], "Miel en almacén")

        l2 = tk.Frame(legend, bg=self.colors["panel"])
        l2.pack(side="left", padx=10)
        _legend_box(l2, self.colors["papel"], "Papel en almacén")

        l3 = tk.Frame(legend, bg=self.colors["panel"])
        l3.pack(side="left", padx=10)
        _legend_box(l3, self.colors["empty"], "Espacio libre")

    def _crear_panel_controles(self) -> None:
        frame = tk.LabelFrame(
            self,
            text="Acciones del almacén",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 12)
        )
        frame.pack(fill="x", padx=10, pady=10)

        # --- Ampliar capacidad total ---
        f_cap = tk.LabelFrame(frame, text="Capacidad total",
                              bg=self.colors["panel"], fg=self.colors["text"],
                              font=("Cooper Black", 11))
        f_cap.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        tk.Label(f_cap, text="Ampliar capacidad (unidades):",
                 bg=self.colors["panel"], fg=self.colors["text"]).grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(f_cap, textvariable=self.var_cap_extra, width=10).grid(
            row=0, column=1, padx=5, pady=5, sticky="w"
        )
        ttk.Button(f_cap, text="Ampliar capacidad",
                   command=self._accion_ampliar_capacidad).grid(
            row=1, column=0, columnspan=2, padx=5, pady=5
        )

        # --- Pedidos al proveedor ---
        f_ped = tk.LabelFrame(frame, text="Pedidos al proveedor (para próxima semana)",
                              bg=self.colors["panel"], fg=self.colors["text"],
                              font=("Cooper Black", 11))
        f_ped.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        tk.Label(f_ped, text="Pedido de miel:",
                 bg=self.colors["panel"], fg=self.colors["text"]).grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(f_ped, textvariable=self.var_pedido_miel, width=10).grid(
            row=0, column=1, padx=5, pady=5, sticky="w"
        )

        tk.Label(f_ped, text="Pedido de papel:",
                 bg=self.colors["panel"], fg=self.colors["text"]).grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(f_ped, textvariable=self.var_pedido_papel, width=10).grid(
            row=1, column=1, padx=5, pady=5, sticky="w"
        )

        ttk.Button(f_ped, text="Guardar pedidos (semana)",
                   command=self._accion_guardar_pedidos).grid(
            row=2, column=0, columnspan=2, padx=5, pady=5
        )

        ttk.Button(self, text="🔄 Refrescar datos", command=self._refrescar).pack(
            pady=5
        )

        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

    # ============================
    # Acciones
    # ============================
    def _accion_ampliar_capacidad(self) -> None:
        try:
            extra = int(self.var_cap_extra.get())
        except ValueError:
            messagebox.showerror("Error", "La capacidad extra debe ser un entero.")
            return

        if extra <= 0:
            messagebox.showwarning("Aviso", "La capacidad extra debe ser positiva.")
            return

        coste_unit = self.juego.costes.coste_expandir_almacen_por_unidad
        coste_total = extra * coste_unit

        if coste_total > self.juego.caja:
            messagebox.showerror(
                "Fondos insuficientes",
                f"No hay caja suficiente para ampliar el almacén.\n"
                f"Coste: {coste_total:.2f} €, Caja: {self.juego.caja:.2f} €"
            )
            return

        nueva_cap = self.juego.almacen.ampliar_capacidad(extra)
        self.juego.caja -= coste_total

        messagebox.showinfo(
            "Capacidad ampliada",
            f"Nueva capacidad total del almacén: {nueva_cap}.\n"
            f"Coste: {coste_total:.2f} € (Caja ahora: {self.juego.caja:.2f} €)."
        )
        self._refrescar()

    def _accion_guardar_pedidos(self) -> None:
        """Valida y guarda pedidos solo si CABEN físicamente en el almacén."""
        try:
            pedido_miel = int(self.var_pedido_miel.get())
            pedido_papel = int(self.var_pedido_papel.get())
        except ValueError:
            messagebox.showerror("Error", "Los pedidos deben ser enteros.")
            return

        if pedido_miel < 0 or pedido_papel < 0:
            messagebox.showwarning("Aviso", "Los pedidos no pueden ser negativos.")
            return

        # CAPACIDAD REAL
        espacio_libre = self.juego.almacen.capacidad_libre()
        pedido_total = pedido_miel + pedido_papel

        # ❌ No caben → Bloquea y no guarda
        if pedido_total > espacio_libre:
            messagebox.showerror(
                "Pedido inválido",
                f"El pedido total ({pedido_total}) excede el espacio libre del almacén ({espacio_libre}).\n"
                f"Debes reducir las cantidades antes de guardar."
            )
            return

        # ✔ Sí cabe → Guardamos
        self.juego.decisiones["miel"]["pedido"] = pedido_miel
        self.juego.decisiones["papel"]["pedido"] = pedido_papel

        messagebox.showinfo(
            "Pedidos guardados",
            f"Pedido de miel: {pedido_miel}\n"
            f"Pedido de papel: {pedido_papel}\n"
            f"Ambos pedidos CABEN y se aplicarán al avanzar la semana."
        )
        self._refrescar()

    # ============================
    # Refresco
    # ============================
    def _refrescar(self) -> None:
        snap = self.juego.snapshot_global()
        alm = snap["almacen"]

        cap_total = alm["cap_total"]
        libre = alm["libre"]
        stock_miel = alm["stock_almacen"]["miel"]
        stock_papel = alm["stock_almacen"]["papel"]
        ocupado = stock_miel + stock_papel

        self.lbl_capacidad.config(
            text=(
                f"Capacidad total: {cap_total}\n"
                f"Ocupado: {ocupado} | Libre: {libre}"
            )
        )
        self.lbl_stock.config(
            text=(
                f"🍯 Miel en almacén: {stock_miel}\n"
                f"🗞️ Papel en almacén: {stock_papel}"
            )
        )
        self.lbl_caja.config(
            text=f"💰 Caja: {self.juego.caja:.2f} €"
        )

        self.var_pedido_miel.set(str(self.juego.decisiones["miel"]["pedido"]))
        self.var_pedido_papel.set(str(self.juego.decisiones["papel"]["pedido"]))

        self._dibujar_grid(cap_total, stock_miel, stock_papel)

    def _dibujar_grid(self, cap_total: int, stock_miel: int, stock_papel: int) -> None:
        if self.canvas is None:
            return

        self.canvas.delete("all")

        if cap_total <= 0:
            return

        import math
        n = int(math.sqrt(cap_total))
        if n * n < cap_total:
            n += 1

        filas = cols = n
        total_celdas = filas * cols

        cell_size = self.canvas_size / max(filas, cols)

        for idx in range(total_celdas):
            fila = idx // cols
            col = idx % cols
            x0 = col * cell_size
            y0 = fila * cell_size
            x1 = x0 + cell_size
            y1 = y0 + cell_size

            if idx < stock_miel:
                color = self.colors["miel"]
            elif idx < stock_miel + stock_papel:
                color = self.colors["papel"]
            elif idx < cap_total:
                color = self.colors["empty"]
            else:
                color = self.colors["bg_cell"]

            self.canvas.create_rectangle(
                x0, y0, x1, y1,
                fill=color,
                outline=self.colors["text"]
            )
