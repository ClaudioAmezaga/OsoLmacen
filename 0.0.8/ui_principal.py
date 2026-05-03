from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox

from juego_global import JuegoGlobal
from ui_tienda_miel import UITiendaMiel
from ui_tienda_periodicos import UITiendaPeriodicos
from ui_almacen import UIAlmacen
from ui_desarrollo import UIDesarrollo


class UIPrincipal(tk.Tk):
    """Interfaz principal del juego completo."""

    def __init__(self, juego: JuegoGlobal | None = None) -> None:
        super().__init__()
        self.juego = juego or JuegoGlobal()

        self.colors = {
            "bg": "#FFF3CD",
            "panel": "#FAE5D3",
            "accent": "#E59866",
            "text": "#4A2502"
        }

        self.title("🐻 El Oso Comerciante — Panel Global")
        self.geometry("1200x820")
        self.configure(bg=self.colors["bg"])
        self.resizable(False, False)

        self._crear_encabezado()
        self._crear_panel_botones()
        self._crear_panel_estado()
        self._crear_tabla_reporte()

    # -----------------------------------------------------------
    def _crear_encabezado(self):
        f = tk.Frame(self, bg=self.colors["bg"])
        f.pack(pady=10)

        tk.Label(
            f, text="🐻 El Oso Comerciante — Gestión General",
            font=("Cooper Black", 22, "bold"),
            bg=self.colors["bg"], fg=self.colors["text"]
        ).pack()

    # -----------------------------------------------------------
    def _crear_panel_botones(self):
        f = tk.Frame(self, bg=self.colors["bg"])
        f.pack(pady=10)

        ttk.Button(f, text="🍯 Tienda de Miel", command=self._abrir_miel).grid(row=0, column=0, padx=15)
        ttk.Button(f, text="🗞️ Tienda de Periódicos", command=self._abrir_periodicos).grid(row=0, column=1, padx=15)
        ttk.Button(f, text="🏗️ Almacén", command=self._abrir_almacen).grid(row=0, column=2, padx=15)
        ttk.Button(f, text="⏩ Avanzar Semana", command=self._avanzar_semana).grid(row=0, column=3, padx=15)
        ttk.Button(f, text="🔧 Desarrollo", command=self._abrir_desarrollo).grid(row=0, column=5, padx=15)

    # -----------------------------------------------------------
    def _crear_panel_estado(self):
        f = tk.LabelFrame(self, text="Estado Global", bg=self.colors["panel"],
                          font=("Cooper Black", 13))
        f.pack(padx=10, pady=10, fill="x")

        self.label_semana = tk.Label(f, bg=self.colors["panel"], fg=self.colors["text"], font=("Cooper Black", 11))
        self.label_semana.grid(row=0, column=0, padx=10, sticky="w")

        self.label_caja = tk.Label(f, bg=self.colors["panel"], fg=self.colors["text"], font=("Cooper Black", 11))
        self.label_caja.grid(row=0, column=1, padx=10, sticky="w")

        self.label_estacion = tk.Label(f, bg=self.colors["panel"], fg=self.colors["text"],
                                       font=("Cooper Black", 11))
        self.label_estacion.grid(row=1, column=0, padx=10, sticky="w")

        self.label_eventos = tk.Label(f, bg=self.colors["panel"], fg=self.colors["text"],
                                      font=("Cooper Black", 11), justify="left")
        self.label_eventos.grid(row=1, column=1, padx=10, sticky="w")

        ttk.Button(f, text="🔄 Actualizar", command=self._actualizar_estado).grid(row=0, column=2, rowspan=2, padx=15)

        self._actualizar_estado()

    # -----------------------------------------------------------
    def _crear_tabla_reporte(self):
        wrapper = ttk.LabelFrame(self, text="Historial Global", padding=10)
        wrapper.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("Semana", "Miel (€)", "Periódicos (€)", "Total (€)", "Caja (€)")
        self.tabla = ttk.Treeview(wrapper, columns=cols, show="headings", height=14)

        for c in cols:
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=160, anchor="center")

        self.tabla.pack(fill="both", expand=True)
        self._actualizar_tabla()

    # -----------------------------------------------------------
    def _actualizar_estado(self):
        snap = self.juego.snapshot_global()
        self.label_semana.config(text=f"📅 Semana {snap['semana']} | Año {snap['anio']}")
        self.label_caja.config(text=f"💰 Caja total: {snap['caja']:.2f} €")

        estacion = self.juego.obtener_estacion()
        self.label_estacion.config(text=f"⛅ Estación: {estacion}")

        activos = []
        sem = self.juego.semana
        for ev in self.juego.eventos:
            if ev.activo(sem):
                restantes = ev.fin - sem + 1 if hasattr(ev, "fin") else 1
                activos.append(f"• {ev.nombre} ({restantes} semanas restantes)")

        if activos:
            txt = "🎉 Eventos activos:\n" + "\n".join(activos)
        else:
            txt = "Sin eventos activos"

        self.label_eventos.config(text=txt)

    # -----------------------------------------------------------
    def _actualizar_tabla(self):
        # limpiar tabla
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        if len(self.juego.historial) < 2:
            return

        # Tomar los dos registros más recientes (miel + periodicos)
        r_miel = self.juego.historial[-2]
        r_paper = self.juego.historial[-1]

        if r_miel["tienda"] == "periodicos":
            r_miel, r_paper = r_paper, r_miel

        semana = r_miel["semana"]

        # --- Calcular profits desde los datos reales ---
        profit_miel = r_miel["ingresos"] - (
            r_miel["pedido"] * self.juego.costes.compra["miel"]
            + r_miel["envio"] * self.juego.costes.transporte["miel"]
        )

        coste_impresion = r_paper["ventas"] * self.juego.costes.impresion_por_periodico
        coste_publi = r_paper.get("publi_bloques", 0) * self.juego.costes.publicidad_bloque

        profit_paper = r_paper["ingresos"] - (
            r_paper["pedido"] * self.juego.costes.compra["papel"]
            + r_paper["envio"] * self.juego.costes.transporte["papel"]
            + coste_impresion
            + coste_publi
        )

        profit_total = profit_miel + profit_paper

        # Insertar fila
        self.tabla.insert(
            "",
            "end",
            values=(
                semana,
                f"{profit_miel:.2f}",
                f"{profit_paper:.2f}",
                f"{profit_total:.2f}",
                f"{self.juego.caja:.2f}",
            )
        )

    # -----------------------------------------------------------
    def _abrir_miel(self):
        UITiendaMiel(self, self.juego)

    def _abrir_periodicos(self):
        UITiendaPeriodicos(self, self.juego)

    def _abrir_almacen(self):
        UIAlmacen(self, self.juego)

    def _abrir_desarrollo(self):
        UIDesarrollo(self, self.juego)

    # -----------------------------------------------------------
    def _avanzar_semana(self):
        self.juego.avanzar_semana()
        self._actualizar_tabla()
        self._actualizar_estado()

    # -----------------------------------------------------------
    def _mostrar_reporte(self):
        if len(self.juego.historial) < 2:
            messagebox.showinfo("Reporte", "Todavía no hay semanas jugadas.")
            return

        UIReporteSemanal(self, self.juego)
