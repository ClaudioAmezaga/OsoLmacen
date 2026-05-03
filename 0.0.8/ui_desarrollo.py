from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from juego_global import JuegoGlobal
from typing import Dict


class UIDesarrollo(tk.Toplevel):
    """
    Panel de desarrollo:
    Muestra el cálculo de demanda desglosado paso a paso.
    Incluye:
      • Base (μ, σ, gauss)
      • Estacionalidad
      • Eventos (incluye publicidad)
      • Tendencia
      • Precio dinámico
      • Transformaciones intermedias siempre que estén disponibles
    """

    def __init__(self, master: tk.Tk, juego: JuegoGlobal):
        super().__init__(master)
        self.juego = juego

        self.title("🔧 Panel de Desarrollo — Análisis de Demanda")
        self.geometry("1000x850")
        self.resizable(True, True)

        self.colors = {
            "bg": "#FBFCFC",
            "panel": "#EAECEE",
            "text": "#1B2631",
        }
        self.configure(bg=self.colors["bg"])

        self._crear_encabezado()
        self._crear_panel_texto()
        self._crear_botones()

    # ============================================================
    def _crear_encabezado(self):
        f = tk.Frame(self, bg=self.colors["bg"])
        f.pack(pady=10)

        tk.Label(
            f, text="🔧 Panel de Desarrollo — Cálculo de Demanda (Debug)",
            font=("Cooper Black", 20),
            bg=self.colors["bg"], fg=self.colors["text"]
        ).pack()

        tk.Label(
            f, text="Desglose interno de la demanda generada esta semana",
            font=("Cooper Black", 11),
            bg=self.colors["bg"], fg=self.colors["text"]
        ).pack()

    # ============================================================
    def _crear_panel_texto(self):
        frame = tk.LabelFrame(
            self,
            text="Desglose de demanda",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Cooper Black", 13)
        )
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.text = tk.Text(frame, wrap="word", font=("Consolas", 11))
        self.text.pack(fill="both", expand=True, padx=10, pady=10)

    # ============================================================
    def _crear_botones(self):
        f = tk.Frame(self, bg=self.colors["bg"])
        f.pack(pady=10)

        ttk.Button(f, text="🔍 Analizar demanda actual", command=self._analizar).grid(row=0, column=0, padx=10)
        ttk.Button(f, text="🔄 Limpiar", command=self._limpiar).grid(row=0, column=1, padx=10)
        ttk.Button(f, text="❌ Cerrar", command=self.destroy).grid(row=0, column=2, padx=10)

    # ============================================================
    def _limpiar(self):
        self.text.delete("1.0", tk.END)

    # ============================================================
    def _analizar(self):
        """Ejecuta un cálculo de demanda en modo debug sin modificar el juego."""
        self._limpiar()

        semana = self.juego.semana

        # ================= MIEL =================
        eventos_miel = self.juego._eventos_para_producto("miel")
        debug_miel = self.juego.t_miel.calcular_demanda(semana, eventos_miel, debug=True)

        mu_miel = self.juego.t_miel.config.media_por_nivel[self.juego.t_miel.nivel_calidad]
        sigma_miel = self.juego.t_miel.config.sigma_por_nivel[self.juego.t_miel.nivel_calidad]

        self._print_bloque("🍯 MIEL", debug_miel, mu_miel, sigma_miel)

        # ================= PERIÓDICOS =================
        eventos_paper = self.juego._eventos_para_producto("papel")
        debug_paper = self.juego.t_paper.calcular_demanda(semana, eventos_paper)

        mu_paper = self.juego.t_paper.config.media_por_nivel[self.juego.t_paper.nivel_calidad]
        sigma_paper = self.juego.t_paper.config.sigma_por_nivel[self.juego.t_paper.nivel_calidad]

        self._print_bloque("🗞 PERIÓDICOS", debug_paper, mu_paper, sigma_paper)

    # ============================================================
    def _print_bloque(self, titulo: str, dbg: Dict, mu: float, sigma: float):
        """
        Imprime un desglose robusto: funciona tanto con el dict 'debug' de Miel
        (completo) como con el de Periódicos (más simple).
        """

        nivel = dbg.get("nivel_calidad", "-")
        semana = dbg.get("semana", "-")

        base = float(dbg.get("base", 0.0))
        estacion = dbg.get("estacion", "-")
        mult_est = float(dbg.get("mult_estacion", 1.0))

        # post_estacionalidad: si no viene, lo calculamos
        post_est = float(dbg.get("post_estacionalidad", base * mult_est))

        # eventos: compatibilidad miel/periódicos
        eventos = dbg.get("eventos_activos", dbg.get("eventos", []))
        mult_evt = float(dbg.get("mult_eventos", 1.0))
        post_evt = float(dbg.get("post_eventos", post_est * mult_evt))

        # tendencia: distintos nombres posibles
        tendencia = float(dbg.get("incremento_tendencia", dbg.get("tendencia", 0.0)))

        precio = float(dbg.get("precio", 0.0))

        # post_precio: si no viene, usamos demanda o post_evt
        post_precio = dbg.get("post_precio", None)
        demanda = float(dbg.get("demanda", 0.0))
        if post_precio is None:
            # Para miel ya viene post_precio;
            # para periódicos aproximamos con la demanda
            post_precio = demanda if demanda > 0 else post_evt
        post_precio = float(post_precio)

        # -------------------- Impresión --------------------
        self.text.insert(tk.END, "\n============================================================\n")
        self.text.insert(tk.END, f"{titulo}\n")
        self.text.insert(tk.END, "============================================================\n\n")

        self.text.insert(tk.END, f"Nivel de calidad............. {nivel}\n")
        self.text.insert(tk.END, f"Semana......................... {semana}\n\n")

        # Base
        self.text.insert(tk.END, "— Parámetros base:\n")
        self.text.insert(tk.END, f"     μ (media nivel).......... {mu}\n")
        self.text.insert(tk.END, f"     σ (volatilidad).......... {sigma}\n")
        self.text.insert(tk.END, f"     Base (gauss)............. {base:.2f}\n\n")

        # Estacionalidad
        self.text.insert(tk.END, "— Estacionalidad:\n")
        self.text.insert(tk.END, f"     Estación................. {estacion}\n")
        self.text.insert(tk.END, f"     Mult estacional.......... x{mult_est}\n")
        self.text.insert(tk.END, f"     Tras estacionalidad...... {post_est:.2f}\n\n")

        # Eventos
        self.text.insert(tk.END, "— Eventos activos:\n")
        if eventos:
            for ev in eventos:
                self.text.insert(tk.END, f"     • {ev}\n")
            self.text.insert(tk.END, f"     Mult total eventos....... x{mult_evt:.4f}\n")
            self.text.insert(tk.END, f"     Tras eventos............. {post_evt:.2f}\n\n")
        else:
            self.text.insert(tk.END, "     (ninguno)\n")
            self.text.insert(tk.END, f"     Tras eventos............. {post_evt:.2f}\n\n")

        # Tendencia
        self.text.insert(tk.END, "— Tendencia (si nivel 4):\n")
        self.text.insert(tk.END, f"     Incremento tendencia..... {tendencia:.4f}\n\n")

        # Precio
        self.text.insert(tk.END, "— Precio dinámico:\n")
        self.text.insert(tk.END, f"     Precio aplicado.......... {precio:.2f}\n")
        self.text.insert(tk.END, f"     Tras precio.............. {post_precio:.2f}\n")
        self.text.insert(tk.END, "     α (elasticidad).......... modelo interno\n\n")

        # Final
        self.text.insert(tk.END, "— DEMANDA FINAL:\n")
        self.text.insert(tk.END, f"     Demanda.................. {demanda}\n\n\n")

