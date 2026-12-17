"""
Componente F-05: Dashboard.

Prepara los indicadores (ALG-05) y construye los cinco graficos estadisticos
diferentes del panel de control:

  RD-01  Barras      - comparacion de eventos por clase
  RD-02  Lineas      - evolucion de eventos registrados por periodo (fecha)
  RD-03  Circular    - distribucion porcentual por dispositivo
  RD-04  Histograma  - frecuencia de la confianza por intervalos
  RD-05  Dispersion  - relacion entre confianza y latencia

Usa matplotlib como biblioteca de graficado (segun el Manual de Mantenimiento).
"""

from collections import Counter
from datetime import datetime

import matplotlib
# Paleta sobria para la presentacion
COLOR = "#2563eb"
PALETA = ["#2563eb", "#16a34a", "#f59e0b", "#dc2626", "#7c3aed", "#0891b2"]


def _fecha(texto):
    for formato in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"]:
        try:
            return datetime.strptime(str(texto).strip(), formato)
        except ValueError:
            continue
    return None


def _nombres_clase(datos):
    return {c["id_clase"]: c["nombre_clase"] for c in datos["CLASE"]}


def _nombres_dispositivo(datos):
    return {d["id_dispositivo"]: d["nombre"] for d in datos["DISPOSITIVO"]}


def construir_figuras(datos):
    """Construye las cinco figuras del dashboard y las devuelve como lista."""
    import matplotlib.pyplot as plt

    figuras = []
    nombres_clase = _nombres_clase(datos)
    nombres_disp = _nombres_dispositivo(datos)
    clasif = datos["CLASIFICACION"]
    eventos = datos["EVENTO"]

    # -- RD-01 Barras: eventos por clase ------------------------------------
    conteo_clase = Counter(nombres_clase.get(c["id_clase"], c["id_clase"])
                           for c in clasif)
    fig1, ax1 = plt.subplots(figsize=(7, 4.3))
    if conteo_clase:
        clases = list(conteo_clase.keys())
        valores = list(conteo_clase.values())
        ax1.bar(clases, valores, color=COLOR)
        ax1.set_ylabel("N.o de eventos")
        for i, v in enumerate(valores):
            ax1.text(i, v + 0.05, str(v), ha="center", va="bottom", fontsize=9)
    ax1.set_title("RD-01  Eventos por clase")
    ax1.set_xlabel("Clase")
    fig1.tight_layout()
    figuras.append(("RD-01_barras_eventos_por_clase", fig1))

    # -- RD-02 Lineas: eventos registrados por fecha ------------------------
    por_dia = Counter()
    for e in eventos:
        f = _fecha(e["fecha_hora"])
        if f:
            por_dia[f.strftime("%Y-%m-%d")] += 1
    fig2, ax2 = plt.subplots(figsize=(7, 4.3))
    if por_dia:
        dias = sorted(por_dia.keys())
        vals = [por_dia[d] for d in dias]
        ax2.plot(dias, vals, marker="o", color=COLOR)
        ax2.set_ylabel("Eventos registrados")
        plt.setp(ax2.get_xticklabels(), rotation=45, ha="right", fontsize=8)
    ax2.set_title("RD-02  Evolucion de eventos por periodo")
    ax2.set_xlabel("Fecha")
    fig2.tight_layout()
    figuras.append(("RD-02_lineas_eventos_por_periodo", fig2))

    # -- RD-03 Circular: porcentaje de eventos por dispositivo --------------
    conteo_disp = Counter(nombres_disp.get(e["id_dispositivo"], e["id_dispositivo"])
                          for e in eventos)
    fig3, ax3 = plt.subplots(figsize=(6, 4.6))
    if conteo_disp:
        etiquetas = list(conteo_disp.keys())
        tamanos = list(conteo_disp.values())
        ax3.pie(tamanos, labels=etiquetas, autopct="%1.1f%%", startangle=90,
                colors=PALETA[:len(etiquetas)])
        ax3.axis("equal")
    ax3.set_title("RD-03  Distribucion por dispositivo")
    fig3.tight_layout()
    figuras.append(("RD-03_circular_por_dispositivo", fig3))

    # -- RD-04 Histograma: frecuencia de la confianza -----------------------
    confianzas = []
    for c in clasif:
        try:
            confianzas.append(float(c["confianza"]))
        except (ValueError, TypeError):
            pass
    fig4, ax4 = plt.subplots(figsize=(7, 4.3))
    if confianzas:
        ax4.hist(confianzas, bins=[0, 20, 40, 60, 80, 100],
                 color=COLOR, edgecolor="white")
        ax4.set_ylabel("Frecuencia")
    ax4.set_title("RD-04  Frecuencia de la confianza")
    ax4.set_xlabel("Confianza (%)")
    fig4.tight_layout()
    figuras.append(("RD-04_histograma_confianza", fig4))

    # -- RD-05 Dispersion: confianza vs latencia ----------------------------
    puntos_x, puntos_y = [], []
    for c in clasif:
        try:
            puntos_x.append(float(c["confianza"]))
            puntos_y.append(float(c["latencia_ms"]))
        except (ValueError, TypeError):
            pass
    fig5, ax5 = plt.subplots(figsize=(7, 4.3))
    if puntos_x:
        ax5.scatter(puntos_x, puntos_y, color=COLOR, alpha=0.7, edgecolor="white")
    ax5.set_title("RD-05  Relacion confianza - latencia")
    ax5.set_xlabel("Confianza (%)")
    ax5.set_ylabel("Latencia (ms)")
    fig5.tight_layout()
    figuras.append(("RD-05_dispersion_confianza_latencia", fig5))

    return figuras


def mostrar_dashboard(datos):
    """Muestra los cinco graficos en pantalla (ventanas de matplotlib)."""
    import matplotlib.pyplot as plt
    figuras = construir_figuras(datos)
    if not figuras:
        return
    plt.show()


def exportar_graficos(datos, carpeta):
    """Guarda los cinco graficos como archivos PNG en la carpeta indicada."""
    import os
    # Backend sin ventana para poder guardar aunque no haya pantalla
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(carpeta, exist_ok=True)
    figuras = construir_figuras(datos)
    rutas = []
    for nombre, fig in figuras:
        ruta = os.path.join(carpeta, nombre + ".png")
        fig.savefig(ruta, dpi=130, bbox_inches="tight")
        plt.close(fig)
        rutas.append(ruta)
    return rutas
