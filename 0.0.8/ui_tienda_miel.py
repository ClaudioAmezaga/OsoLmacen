from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from juego_global import JuegoGlobal


class UITiendaMiel(tk.Toplevel):
    """Ventana avanzada para gestionar la tienda de miel."""

    def __init__(self, master: tk.Tk, juego: JuegoGlobal) -> None:
        super().__init__(master)
        self.juego = juego

        self.title("🍯 Tienda de Miel — Panel de Control")
        self.geometry("830x920")
        self.resizable(False, False)

        self.colors = {
            "bg": "#FFF9E6",
            "panel": "#FDEBD0",
            "accent": "#F5B041",
            "text": "#4A2502"
        }
        self.configure(bg=self.colors["bg"])

        # Entradas
        self.var_envio = tk.StringVar(value="0")
        self.var_ampliar_cap = tk.StringVar(value="0")
        self.var_precio = tk.StringVar(value=f"{self.juego.t_miel.precio:.2f}")

        self._crear_layout()
        self._refrescar()

    # ===============================
    # Construcción de la interfaz
    # ===============================
    def _crear_layout(self) -> None:
        self._crear_encabezado()
        self._crear_panel_estado()
        self._crear_panel_operaciones()
        self._crear_panel_reporte(self)

    def _crear_encabezado(self) -> None:
        frame = tk.Frame(self, bg=self.colors["bg"])
        frame.pack(pady=10)

        tk.Label(frame, text="🍯 Tienda de Miel — Panel de Control",
                 font=("Cooper Black", 20, "bold"),
                 bg=self.colors["bg"], fg=self.colors["text"]).pack()
        tk.Label(frame, text="Gestiona envíos, capacidad y precio dinámico.",
                 font=("Cooper Black", 11),
                 bg=self.colors["bg"], fg=self.colors["text"]).pack()

    def _crear_panel_estado(self) -> None:
        self.frame_estado = tk.LabelFrame(
            self,
            text="Estado actual",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 13)
        )
        self.frame_estado.pack(fill="x", padx=10, pady=10)

        self.lbl_semana = tk.Label(self.frame_estado, bg=self.colors["panel"],
                                   fg=self.colors["text"], font=("Cooper Black", 12))
        self.lbl_semana.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.lbl_eventos = tk.Label(self.frame_estado, bg=self.colors["panel"],
                                    fg=self.colors["text"], font=("Cooper Black", 10), justify="left")
        self.lbl_eventos.grid(row=1, column=0, padx=10, pady=5, sticky="w")

        self.lbl_stock = tk.Label(self.frame_estado, bg=self.colors["panel"],
                                  fg=self.colors["text"], font=("Cooper Black", 11), justify="left")
        self.lbl_stock.grid(row=0, column=1, padx=10, pady=5, sticky="w")

        self.lbl_finanzas = tk.Label(self.frame_estado, bg=self.colors["panel"],
                                     fg=self.colors["text"], font=("Cooper Black", 11), justify="left")
        self.lbl_finanzas.grid(row=1, column=1, padx=10, pady=5, sticky="w")

    # =========================================================
    # OPERACIONES
    # =========================================================
    def _crear_panel_operaciones(self) -> None:
        frame_ops = tk.LabelFrame(
            self,
            text="Operaciones",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 13)
        )
        frame_ops.pack(fill="both", expand=True, padx=10, pady=10)

        # --- Envío desde almacén ---
        f_envio = tk.LabelFrame(frame_ops, text="Envío desde almacén",
                                bg=self.colors["panel"], fg=self.colors["text"],
                                font=("Cooper Black", 11))
        f_envio.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        tk.Label(f_envio, text="Cantidad a enviar:", bg=self.colors["panel"],
                 fg=self.colors["text"]).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        tk.Entry(f_envio, textvariable=self.var_envio, width=10).grid(
            row=0, column=1, padx=5, pady=5, sticky="w"
        )

        # 💸 COSTE UNITARIO del envío
        tk.Label(
            f_envio,
            text=f"Coste por unidad: {self.juego.costes.transporte['miel']} €",
            bg=self.colors["panel"], fg=self.colors["text"],
            font=("Cooper Black", 9)
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=5)

        ttk.Button(f_envio, text="Enviar desde almacén",
                   command=self._accion_enviar_desde_almacen).grid(
            row=1, column=0, columnspan=2, padx=5, pady=5
        )

        # --- Ampliar capacidad tienda ---
        f_cap = tk.LabelFrame(frame_ops, text="Capacidad de tienda",
                              bg=self.colors["panel"], fg=self.colors["text"],
                              font=("Cooper Black", 11))
        f_cap.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        tk.Label(f_cap, text="Ampliar capacidad (unidades):", bg=self.colors["panel"],
                 fg=self.colors["text"]).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        tk.Entry(f_cap, textvariable=self.var_ampliar_cap, width=10).grid(
            row=0, column=1, padx=5, pady=5, sticky="w"
        )

        # 💸 COSTE UNITARIO ampliación
        tk.Label(
            f_cap,
            text=f"Coste por unidad: {self.juego.costes.coste_expandir_tienda_por_unidad['miel']} €",
            bg=self.colors["panel"], fg=self.colors["text"],
            font=("Cooper Black", 9)
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=5)

        ttk.Button(f_cap, text="Ampliar capacidad",
                   command=self._accion_ampliar_capacidad).grid(
            row=1, column=0, columnspan=2, padx=5, pady=5
        )

        # --- Precio dinámico ---
        f_precio = tk.LabelFrame(frame_ops, text="Precio dinámico (nivel ≥ 4)",
                                 bg=self.colors["panel"], fg=self.colors["text"],
                                 font=("Cooper Black", 11))
        f_precio.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        tk.Label(f_precio, text="Precio actual:", bg=self.colors["panel"],
                 fg=self.colors["text"]).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.lbl_precio_actual = tk.Label(f_precio, bg=self.colors["panel"],
                                          fg=self.colors["text"], font=("Cooper Black", 11))
        self.lbl_precio_actual.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        tk.Label(f_precio, text="Nuevo precio:", bg=self.colors["panel"],
                 fg=self.colors["text"]).grid(row=1, column=0, padx=5, pady=5, sticky="w")

        tk.Entry(f_precio, textvariable=self.var_precio, width=10).grid(
            row=1, column=1, padx=5, pady=5, sticky="w"
        )

        ttk.Button(f_precio, text="Actualizar precio",
                   command=self._accion_actualizar_precio).grid(
            row=2, column=0, columnspan=2, padx=5, pady=5
        )

        # --- ⭐ MEJORAS ---
        self._crear_panel_mejoras(frame_ops)

        ttk.Button(self, text="🔄 Refrescar datos", command=self._refrescar).pack(
            pady=5
        )

        for r in range(3):
            frame_ops.rowconfigure(r, weight=1)
        for c in range(2):
            frame_ops.columnconfigure(c, weight=1)

    # =========================================================
    # ⭐ NUEVO: PANEL DE MEJORAS
    # =========================================================
    def _crear_panel_mejoras(self, parent):
        f = tk.LabelFrame(
            parent,
            text="⭐ Mejoras de calidad",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 12)
        )
        f.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        tienda = self.juego.t_miel
        coste = 50 * tienda.nivel_calidad

        self.lbl_mejora = tk.Label(
            f,
            text=f"Nivel actual: {tienda.nivel_calidad} | Coste de mejora: {coste} €",
            bg=self.colors["panel"], fg=self.colors["text"],
            font=("Cooper Black", 10)
        )
        self.lbl_mejora.pack(pady=5)

        def mejorar():
            if self.juego.caja < coste:
                messagebox.showerror("Error", "No hay suficiente caja.")
                return
            tienda.mejorar_calidad()
            self.juego.caja -= coste
            messagebox.showinfo("Éxito", f"Nuevo nivel: {tienda.nivel_calidad}")
            self._refrescar()

        ttk.Button(f, text="⭐ Mejorar calidad", command=mejorar).pack(pady=5)

    # =========================================================
    # REPORTE SEMANAL (3 columnas)
    # =========================================================
    def _crear_panel_reporte(self, parent):
        frame = tk.LabelFrame(
            parent,
            text="📊 Reporte semanal — Miel",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 13)
        )
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("Concepto", "Número", "Valor (€)")

        self.tabla_miel = ttk.Treeview(frame, columns=cols, show="headings", height=12)

        for c in cols:
            self.tabla_miel.heading(c, text=c)
            self.tabla_miel.column(c, width=200 if c == "Concepto" else 120, anchor="center")

        self.tabla_miel.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tabla_miel.yview)
        self.tabla_miel.configure(yscroll=scroll.set)
        scroll.pack(side="right", fill="y")

    def _actualizar_reporte_miel(self):
        for item in self.tabla_miel.get_children():
            self.tabla_miel.delete(item)

        if not self.juego.historial:
            return

        reg = next(r for r in reversed(self.juego.historial) if r["tipo"] == "miel")

        coste_compra = self.juego.costes.compra["miel"]
        coste_envio  = self.juego.costes.transporte["miel"]
        coste_hold   = self.juego.costes.holding["miel"]
        pedido_uds = reg["pedido"]
        envio_uds  = reg["envio"]
        ventas_uds = reg["ventas"]
        stock_alm  = reg.get("stock_tienda", 0)
        pedido_coste  = reg.get("coste_pedido", pedido_uds * self.juego.costes.compra["miel"])
        envio_coste   = reg.get("coste_envio", envio_uds * self.juego.costes.transporte["miel"])
        almacen_coste = reg.get("coste_almacen", stock_alm * self.juego.costes.holding["miel"])
        

        ingresos      = reg["ingresos"]
        precio        = reg["precio"]
        caja          = reg["caja"]
        
        beneficio = ingresos - (pedido_coste + envio_coste + almacen_coste)

        filas = [
            ("Pedido al proveedor", pedido_uds, f"{pedido_coste:.2f}"),
            ("Envío desde almacén", envio_uds, f"{envio_coste:.2f}"),
            ("Ventas realizadas", ventas_uds, f"{ingresos:.2f}"),
            ("Coste de almacenaje", stock_alm, f"{almacen_coste:.2f}"),
            ("Precio por unidad", f"{precio:.2f}", "-"),
            ("Beneficio neto semana", "-", f"{beneficio:.2f}"),
            ("Caja final", "-", f"{caja:.2f}"),
        ]

        for concepto, numero, valor in filas:
            self.tabla_miel.insert("", "end", values=(concepto, numero, valor))

    # =========================================================
    # Callbacks operaciones
    # =========================================================
    def _accion_enviar_desde_almacen(self) -> None:
        try:
            cantidad = int(self.var_envio.get())
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un entero.")
            return

        if cantidad <= 0:
            messagebox.showwarning("Aviso", "La cantidad debe ser positiva.")
            return

        movido = self.juego.almacen.ejecutar_envio("miel", cantidad)
        # ⭐ ACUMULAR ENVIOS DE ESTA SEMANA
        self.juego.decisiones["miel"]["envio"] += movido

        if movido < cantidad:
            messagebox.showinfo(
                "Envío parcial",
                f"Solo se pudieron enviar {movido} unidades."
            )
        else:
            messagebox.showinfo(
                "Envío realizado",
                f"Se enviaron {movido} unidades de miel."
            )
        self._refrescar()

    def _accion_ampliar_capacidad(self) -> None:
        try:
            unidades = int(self.var_ampliar_cap.get())
        except ValueError:
            messagebox.showerror("Error", "Las unidades deben ser un entero.")
            return

        if unidades <= 0:
            messagebox.showwarning("Aviso", "Las unidades deben ser positivas.")
            return

        coste_unit = self.juego.costes.coste_expandir_tienda_por_unidad["miel"]
        coste_total = unidades * coste_unit

        if coste_total > self.juego.caja:
            messagebox.showerror("Fondos insuficientes", "No hay caja suficiente.")
            return

        nueva_cap = self.juego.almacen.expandir_tienda("miel", unidades)
        self.juego.caja -= coste_total

        messagebox.showinfo(
            "Capacidad ampliada",
            f"Nueva capacidad de tienda para miel: {nueva_cap}"
        )
        self._refrescar()

    def _accion_actualizar_precio(self) -> None:
        nivel = self.juego.t_miel.nivel_calidad
        if nivel < 4:
            messagebox.showwarning(
                "Bloqueado",
                "El precio dinámico se desbloquea a partir de nivel 4."
            )
            return

        try:
            nuevo = float(self.var_precio.get())
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser numérico.")
            return

        if nuevo < 0:
            messagebox.showwarning("Aviso", "El precio no puede ser negativo.")
            return

        self.juego.t_miel.set_precio(nuevo)
        self.juego.decisiones["miel"]["precio"] = nuevo

        messagebox.showinfo("Precio actualizado", f"Nuevo precio: {nuevo:.2f} €")
        self._refrescar()

    # =========================================================
    # Refresco completo de estado
    # =========================================================
    def _refrescar(self) -> None:
        snap = self.juego.snapshot_global()
        semana = snap["semana"]
        anio = snap["anio"]

        idx_est = self.juego.t_miel._estacion_idx(semana)
        estacion = self.juego.t_miel.Estaciones(idx_est)

        try:
            eventos = self.juego._eventos_para_producto("miel")
        except AttributeError:
            eventos = []
        nombres_evt = ", ".join(e.nombre for e in eventos if e.activo(semana, "miel")) or "Ninguno"

        self.lbl_semana.config(
            text=f"📅 Semana {semana} | Año {anio} | Estación: {estacion}"
        )
        self.lbl_eventos.config(text=f"🎉 Eventos activos (miel): {nombres_evt}")

        alm = snap["almacen"]
        stock_alm = alm["stock_almacen"]["miel"]
        stock_tienda = alm["stock_tienda"]["miel"]
        cap_tienda = alm["cap_tienda"]["miel"]

        self.lbl_stock.config(
            text=f"🍯 Stock en almacén: {stock_alm}\n"
                 f"🍯 Stock en tienda: {stock_tienda} / {cap_tienda}"
        )

        self.lbl_finanzas.config(
            text=f"💰 Caja: {self.juego.caja:.2f} €\n"
                 f"⭐ Nivel de calidad: {self.juego.t_miel.nivel_calidad}"
        )

        # Actualizar precio
        self.lbl_precio_actual.config(text=f"{self.juego.t_miel.precio:.2f}")
        self.var_precio.set(f"{self.juego.t_miel.precio:.2f}")

        # Actualizar mejoras
        coste_mejora = 50 * self.juego.t_miel.nivel_calidad
        self.lbl_mejora.config(
            text=f"Nivel actual: {self.juego.t_miel.nivel_calidad} | Coste de mejora: {coste_mejora} €"
        )

        # Actualizar tablero semanal
        self._actualizar_reporte_miel()
