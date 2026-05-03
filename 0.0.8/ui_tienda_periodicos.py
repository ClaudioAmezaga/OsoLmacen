from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from juego_global import JuegoGlobal


class UITiendaPeriodicos(tk.Toplevel):
    """Ventana avanzada para gestionar la tienda de periódicos."""

    COSTE_BLOQUE_PUBLI_EXTRA = 10  # Se mantiene para compatibilidad

    def __init__(self, master: tk.Tk, juego: JuegoGlobal) -> None:
        super().__init__(master)
        self.juego = juego

        self.title("📰 Tienda de Periódicos — Panel de Control")
        self.geometry("830x980")
        self.resizable(False, False)

        self.colors = {
            "bg": "#E8F8F5",
            "panel": "#D1F2EB",
            "text": "#0E6251",
            "accent": "#1ABC9C"
        }
        self.configure(bg=self.colors["bg"])

        # Entradas
        self.var_envio = tk.StringVar(value="0")
        self.var_ampliar_cap = tk.StringVar(value="0")
        self.var_publi = tk.StringVar(value="0")
        self.var_precio = tk.StringVar(value=f"{self.juego.t_paper.precio:.2f}")

        self._crear_layout()
        self._refrescar()

    # ============================================================
    # LAYOUT
    # ============================================================
    def _crear_layout(self) -> None:
        self._crear_encabezado()
        self._crear_panel_estado()
        self._crear_panel_operaciones()
        self._crear_panel_reporte(self)

    def _crear_encabezado(self) -> None:
        frame = tk.Frame(self, bg=self.colors["bg"])
        frame.pack(pady=10)

        tk.Label(
            frame,
            text="📰 Tienda de Periódicos — Panel de Control",
            font=("Cooper Black", 20, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["text"]
        ).pack()

        tk.Label(
            frame,
            text="Gestiona envíos, capacidad, precio y publicidad.",
            font=("Cooper Black", 11),
            bg=self.colors["bg"],
            fg=self.colors["text"]
        ).pack()

    # ============================================================
    # PANEL DE ESTADO
    # ============================================================
    def _crear_panel_estado(self) -> None:
        f = tk.LabelFrame(
            self,
            text="Estado actual",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 13)
        )
        f.pack(fill="x", padx=10, pady=10)

        self.lbl_semana = tk.Label(
            f,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 12)
        )
        self.lbl_semana.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.lbl_eventos = tk.Label(
            f,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 10),
            justify="left"
        )
        self.lbl_eventos.grid(row=1, column=0, padx=10, pady=5, sticky="w")

        self.lbl_stock = tk.Label(
            f,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 11),
            justify="left"
        )
        self.lbl_stock.grid(row=0, column=1, padx=10, pady=5, sticky="w")

        self.lbl_finanzas = tk.Label(
            f,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 11),
            justify="left"
        )
        self.lbl_finanzas.grid(row=1, column=1, padx=10, pady=5, sticky="w")

    # ============================================================
    # OPERACIONES
    # ============================================================
    def _crear_panel_operaciones(self) -> None:
        f_ops = tk.LabelFrame(
            self,
            text="Operaciones",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 13)
        )
        f_ops.pack(fill="both", expand=True, padx=10, pady=10)

        # --- ENVÍO DESDE ALMACÉN ---
        f_envio = tk.LabelFrame(
            f_ops,
            text="Envío desde almacén",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 11)
        )
        f_envio.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        tk.Label(
            f_envio,
            text="Cantidad a enviar:",
            bg=self.colors["panel"],
            fg=self.colors["text"]
        ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        tk.Entry(
            f_envio,
            textvariable=self.var_envio,
            width=10
        ).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(
            f_envio,
            text=f"Coste por unidad: {self.juego.costes.transporte['papel']} €",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 9)
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=5)

        ttk.Button(
            f_envio,
            text="Enviar desde almacén",
            command=self._accion_enviar_desde_almacen
        ).grid(row=1, column=0, columnspan=2, padx=5, pady=5)

        # --- AMPLIAR CAPACIDAD ---
        f_cap = tk.LabelFrame(
            f_ops,
            text="Capacidad tienda",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 11)
        )
        f_cap.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        tk.Label(
            f_cap,
            text="Ampliar capacidad (uds):",
            bg=self.colors["panel"],
            fg=self.colors["text"]
        ).grid(row=0, column=0, padx=5, pady=5)

        tk.Entry(
            f_cap,
            textvariable=self.var_ampliar_cap,
            width=10
        ).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(
            f_cap,
            text=f"Coste por unidad: {self.juego.costes.coste_expandir_tienda_por_unidad['papel']} €",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 9)
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=5)

        ttk.Button(
            f_cap,
            text="Ampliar capacidad",
            command=self._accion_ampliar_capacidad
        ).grid(row=1, column=0, columnspan=2, padx=5, pady=5)

        # --- PUBLICIDAD ---
        f_pub = tk.LabelFrame(
            f_ops,
            text="Publicidad",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 11)
        )
        f_pub.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        tk.Label(
            f_pub,
            text="Bloques a usar:",
            bg=self.colors["panel"],
            fg=self.colors["text"]
        ).grid(row=0, column=0, padx=5, pady=5)

        tk.Entry(
            f_pub,
            textvariable=self.var_publi,
            width=10
        ).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(
            f_pub,
            text=f"Coste por bloque: {self.juego.costes.publicidad_bloque} €",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 9)
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=5)
        
        

        self.btn_publi = ttk.Button(
            f_pub,
            text="Aplicar publicidad",
            command=self._accion_aplicar_publi
        )
        self.btn_publi.grid(row=1, column=0, columnspan=2, pady=5)

        
        
        

        # --- PRECIO UNITARIO ---
        f_precio = tk.LabelFrame(
            f_ops,
            text="Precio unitario",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 11)
        )
        f_precio.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

        tk.Label(
            f_precio,
            text="Precio actual:",
            bg=self.colors["panel"],
            fg=self.colors["text"]
        ).grid(row=0, column=0, padx=5, pady=5)

        self.lbl_precio_actual = tk.Label(
            f_precio,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 11)
        )
        self.lbl_precio_actual.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(
            f_precio,
            text="Nuevo precio:",
            bg=self.colors["panel"],
            fg=self.colors["text"]
        ).grid(row=1, column=0, padx=5, pady=5)

        tk.Entry(
            f_precio,
            textvariable=self.var_precio,
            width=10
        ).grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(
            f_precio,
            text="Actualizar precio",
            command=self._accion_actualizar_precio
        ).grid(row=2, column=0, columnspan=2, padx=5, pady=5)

        # --- ⭐ SECCIÓN DE MEJORAS ---
        self._crear_panel_mejoras(f_ops)

        ttk.Button(
            self,
            text="🔄 Refrescar datos",
            command=self._refrescar
        ).pack(pady=5)

        for r in range(3):
            f_ops.rowconfigure(r, weight=1)
        for c in range(2):
            f_ops.columnconfigure(c, weight=1)

    # ============================================================
    # ⭐ NUEVO: PANEL DE MEJORAS
    # ============================================================
    def _crear_panel_mejoras(self, parent):
        f = tk.LabelFrame(
            parent,
            text="⭐ Mejoras de calidad",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 12)
        )
        f.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        tienda = self.juego.t_paper
        coste = 50 * tienda.nivel_calidad

        self.lbl_mejora = tk.Label(
            f,
            text=f"Nivel actual: {tienda.nivel_calidad} | Coste de mejora: {coste} €",
            bg=self.colors["panel"],
            fg=self.colors["text"],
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

    # ============================================================
    # REPORTE SEMANAL
    # ============================================================
    def _crear_panel_reporte(self, parent):
        f = tk.LabelFrame(
            parent,
            text="📊 Reporte semanal — Periódicos",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 13)
        )
        f.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("Concepto", "Número", "Valor (€)")
        self.tabla = ttk.Treeview(f, columns=cols, show="headings", height=15)

        for c in cols:
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=200 if c == "Concepto" else 120, anchor="center")

        self.tabla.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(f, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=scroll.set)
        scroll.pack(side="right", fill="y")

    def _actualizar_reporte(self):
        for i in self.tabla.get_children():
            self.tabla.delete(i)

        if not self.juego.historial:
            return

        reg = next(r for r in reversed(self.juego.historial) if r["tipo"] == "periodicos")

        coste_compra = self.juego.costes.compra["papel"]
        coste_envio  = self.juego.costes.transporte["papel"]
        coste_imp    = self.juego.costes.impresion_por_periodico
        coste_publi  = self.juego.costes.publicidad_bloque

        pedido_uds  = reg["pedido"]
        envio_uds   = reg["envio"]
        ventas_uds  = reg["ventas"]
        precio      = reg["precio"]
        ingresos    = reg["ingresos"]
        caja        = reg["caja"]
        publi_used  = reg.get("publi_bloques", 0)
        stock_alm   = reg.get("stock_tienda", 0)

        # >>>> NUEVO: leer del registro si existe (correcto)
        pedido_coste = reg.get("coste_pedido", pedido_uds * coste_compra)
        envio_coste  = reg.get("coste_envio", envio_uds * coste_envio)
        almacen_coste = reg.get("coste_almacen", stock_alm * self.juego.costes.holding["papel"])
        imp_coste    = reg.get("coste_impresion", ventas_uds * coste_imp)
        publi_coste  = reg.get("coste_publicidad", publi_used * coste_publi)
        
  
        beneficio = ingresos - (pedido_coste + envio_coste + almacen_coste + imp_coste + publi_coste)

        filas = [
            ("Pedido al proveedor", pedido_uds, f"{pedido_coste:.2f}"),
            ("Envío desde almacén", envio_uds, f"{envio_coste:.2f}"),
            ("Impresión realizada", ventas_uds, f"{imp_coste:.2f}"),
            ("Publicidad usada (bloques)", publi_used, f"{publi_coste:.2f}"),
            ("Ventas realizadas", ventas_uds, f"{ingresos:.2f}"),
            ("Precio unidad", f"{precio:.2f}", "-"),
            ("Beneficio neto semana", "-", f"{beneficio:.2f}"),
            ("Caja final", "-", f"{caja:.2f}"),
        ]

        for concepto, numero, valor in filas:
            self.tabla.insert("", "end", values=(concepto, numero, valor))

    # ============================================================
    # CALLBACKS
    # ============================================================
    def _accion_enviar_desde_almacen(self):
        try:
            uds = int(self.var_envio.get())
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser entera.")
            return

        if uds <= 0:
            messagebox.showwarning("Aviso", "La cantidad debe ser positiva.")
            return

        movido = self.juego.almacen.ejecutar_envio("papel", uds)
        # ⭐ ACUMULAR ENVIOS DE ESTA SEMANA
        self.juego.decisiones["papel"]["envio"] += movido
        if movido < uds:
            messagebox.showinfo("Envío parcial", f"Solo se enviaron {movido} unidades.")
        else:
            messagebox.showinfo("Éxito", f"Enviadas {movido} unidades.")

        self._refrescar()

    def _accion_ampliar_capacidad(self):
        try:
            uds = int(self.var_ampliar_cap.get())
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser entera.")
            return

        if uds <= 0:
            messagebox.showwarning("Aviso", "Debe ser positivo.")
            return

        coste = uds * self.juego.costes.coste_expandir_tienda_por_unidad["papel"]

        if coste > self.juego.caja:
            messagebox.showerror("Error", "Fondos insuficientes.")
            return

        nueva = self.juego.almacen.expandir_tienda("papel", uds)
        self.juego.caja -= coste

        messagebox.showinfo(
            "Capacidad ampliada",
            f"Nueva capacidad: {nueva} (coste {coste:.2f} €)."
        )
        self._refrescar()

    def _accion_aplicar_publi(self):
        """Aplica publicidad en periódicos y genera un evento diferido para miel."""
        try:
            bloques = int(self.var_publi.get())
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un número entero.")
            return

        if bloques <= 0:
            messagebox.showwarning("Aviso", "Debes introducir una cantidad positiva.")
            return

        semana = self.juego.semana
        coste = bloques * self.juego.costes.publicidad_bloque

        if self.juego.caja < coste:
            messagebox.showerror("Error", "No hay suficiente caja.")
            return

        self.juego.caja -= coste

        evento = self.juego.t_paper.aplicar_publicidad(bloques, semana)
        self.juego.eventos_diferidos.append(evento)

        messagebox.showinfo(
            "Publicidad aplicada",
            f"Has invertido {bloques} bloques de publicidad.\n"
            f"El efecto aparecerá en la semana {semana + 1}."
        )

        self.var_publi.set("0")
        self._refrescar()

    def _accion_actualizar_precio(self):
        try:
            nuevo = float(self.var_precio.get())
        except ValueError:
            messagebox.showerror("Error", "Debe ser número.")
            return

        if nuevo < 0:
            messagebox.showwarning("Aviso", "No puede ser negativo.")
            return

        self.juego.t_paper.set_precio(nuevo)
        self.juego.decisiones["papel"]["precio"] = nuevo

        messagebox.showinfo("Precio actualizado", f"Nuevo precio: {nuevo:.2f} €")
        self._refrescar()

    # ============================================================
    # REFRESCO COMPLETO
    # ============================================================
    def _refrescar(self):
        snap = self.juego.snapshot_global()
        semana = snap["semana"]
        anio = snap["anio"]

        self.lbl_semana.config(text=f"📅 Semana {semana} | Año {anio}")

        try:
            eventos = self.juego._eventos_para_producto("papel")
        except Exception:
            eventos = []

        nombres_evt = ", ".join(
            e.nombre for e in eventos if e.activo(semana, "papel")
        ) or "Ninguno"

        self.lbl_eventos.config(text=f"🎉 Eventos: {nombres_evt}")

        alm = snap["almacen"]
        stock_alm = alm["stock_almacen"]["papel"]
        stock_tienda = alm["stock_tienda"]["papel"]
        cap_tienda = alm["cap_tienda"]["papel"]

        self.lbl_stock.config(
            text=(
                f"📦 Stock almacén: {stock_alm}\n"
                f"🛒 Stock tienda: {stock_tienda} / {cap_tienda}"
            )
        )

        self.lbl_finanzas.config(
            text=(
                f"💰 Caja: {self.juego.caja:.2f} €\n"
                f"📣 Publicidad usada: {self.juego.t_paper.bloques_usados}"
            )
        )

        self.lbl_precio_actual.config(text=f"{self.juego.t_paper.precio:.2f}")
        self.var_precio.set(f"{self.juego.t_paper.precio:.2f}")

        coste_mejora = 50 * self.juego.t_paper.nivel_calidad
        self.lbl_mejora.config(
            text=f"Nivel actual: {self.juego.t_paper.nivel_calidad} | Coste de mejora: {coste_mejora} €"
        )

        self._actualizar_reporte()
        # ---------------------------------------------
        # Activar / desactivar publicidad según nivel
        # ---------------------------------------------
        if self.juego.t_paper.nivel_calidad < 2:
            self.btn_publi.state(["disabled"])
        else:
            self.btn_publi.state(["!disabled"])
