# -*- coding: utf-8 -*-
"""
EdgeClasif v2.0 - Interfaz grafica de escritorio (Tkinter)
Gestor de eventos clasificados en el borde - Proyecto IoT-Edge IA
Grupo 3 - Arquitectura y Organizacion de Computadora - UPSE 2026-2

Esta interfaz reutiliza la misma logica de los modulos edgeclasif/ (la misma
que usa la version de consola): registro y validacion (F-02), clasificacion
(F-03), consultas y reportes (F-04) y dashboard (F-05), con las mejoras de la
version 2.0 (M001 a M005).
"""

import os
import datetime as dt
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from edgeclasif import almacenamiento as alm
from edgeclasif import registro
from edgeclasif import clasificacion
from edgeclasif import consultas
from edgeclasif import dashboard

# --- Identidad visual UPSE ---
NAVY   = "#122447"
GOLD   = "#FAC823"
LIGHT  = "#F1F4F9"
DARKTX = "#1F2733"
GRAY   = "#6B7280"
WHITE  = "#FFFFFF"

BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_GRAFICOS = os.path.join(BASE, "graficos")
CARPETA_REPORTES = os.path.join(BASE, "reportes")


class EdgeClasifApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("EdgeClasif v2.0 - Gestor de eventos clasificados en el borde")
        self.geometry("1060x680")
        self.minsize(960, 620)
        self.configure(bg=LIGHT)
        self.datos = alm.cargar_todo()
        self._img_refs = []       # mantener referencias de imagenes del dashboard

        self._configurar_estilos()
        self._construir_menu()
        self._construir_encabezado()
        self._construir_pestanas()
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

    # ------------------------------------------------------------------ estilo
    def _configurar_estilos(self):
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure("TNotebook", background=LIGHT, borderwidth=0)
        st.configure("TNotebook.Tab", padding=(16, 8), font=("Segoe UI", 10, "bold"))
        st.map("TNotebook.Tab", background=[("selected", NAVY)],
               foreground=[("selected", WHITE)])
        st.configure("TFrame", background=LIGHT)
        st.configure("Card.TFrame", background=WHITE)
        st.configure("TLabel", background=LIGHT, foreground=DARKTX, font=("Segoe UI", 10))
        st.configure("Card.TLabel", background=WHITE, foreground=DARKTX, font=("Segoe UI", 10))
        st.configure("H2.TLabel", background=LIGHT, foreground=NAVY, font=("Segoe UI", 14, "bold"))
        st.configure("Hint.TLabel", background=WHITE, foreground=GRAY, font=("Segoe UI", 9))
        st.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(12, 6))
        st.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        st.map("Accent.TButton", background=[("!disabled", NAVY), ("active", "#1b3a6b")])
        st.configure("Treeview", rowheight=24, font=("Segoe UI", 9),
                     fieldbackground=WHITE, background=WHITE)
        st.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                     background=NAVY, foreground=WHITE)

    def _construir_menu(self):
        barra = tk.Menu(self)
        m = tk.Menu(barra, tearoff=0)
        m.add_command(label="Guardar datos", command=self._guardar)
        m.add_command(label="Recuperar desde respaldo (M005)", command=self._recuperar)
        m.add_separator()
        m.add_command(label="Salir", command=self._al_cerrar)
        barra.add_cascade(label="Archivo", menu=m)
        self.config(menu=barra)

    def _construir_encabezado(self):
        head = tk.Frame(self, bg=NAVY, height=62)
        head.pack(side="top", fill="x")
        head.pack_propagate(False)
        tk.Label(head, text="EdgeClasif", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 18, "bold")).pack(side="left", padx=18)
        tk.Label(head, text="Gestor de eventos clasificados en el borde  ·  IoT-Edge IA",
                 bg=NAVY, fg="#C7D2E8", font=("Segoe UI", 10)).pack(side="left")
        tk.Label(head, text="v2.0", bg=GOLD, fg=NAVY, font=("Segoe UI", 10, "bold"),
                 padx=10, pady=3).pack(side="right", padx=18)

    def _construir_pestanas(self):
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=12, pady=12)
        self._tab_inicio()
        self._tab_dispositivos()
        self._tab_eventos()
        self._tab_clasificacion()
        self._tab_consultas()
        self._tab_dashboard()

    # ----------------------------------------------------------------- helpers
    def _tabla(self, parent, columnas, anchos=None, altura=8):
        cont = ttk.Frame(parent, style="Card.TFrame")
        tv = ttk.Treeview(cont, columns=columnas, show="headings", height=altura)
        for i, c in enumerate(columnas):
            tv.heading(c, text=c)
            tv.column(c, width=(anchos[i] if anchos else 120), anchor="w")
        sb = ttk.Scrollbar(cont, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        cont.pack(fill="both", expand=True, padx=4, pady=4)
        return tv

    def _llenar(self, tv, filas):
        tv.delete(*tv.get_children())
        for f in filas:
            tv.insert("", "end", values=f)

    # ------------------------------------------------------------------ INICIO
    def _tab_inicio(self):
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="  Inicio  ")
        ttk.Label(f, text="Panel principal", style="H2.TLabel").pack(anchor="w", padx=16, pady=(16, 4))
        card = ttk.Frame(f, style="Card.TFrame")
        card.pack(fill="x", padx=16, pady=8)
        txt = ("EdgeClasif registra, valida, consulta y visualiza los eventos y los "
               "resultados de clasificacion del sistema IoT-Edge IA.\n\n"
               "Use las pestanas para registrar dispositivos y eventos, clasificar, "
               "generar consultas y reportes, y ver el dashboard de cinco graficos.")
        ttk.Label(card, text=txt, style="Card.TLabel", wraplength=820,
                  justify="left").pack(anchor="w", padx=16, pady=14)
        # tarjetas de indicadores
        row = ttk.Frame(f); row.pack(fill="x", padx=12, pady=6)
        self.kpi_labels = {}
        for key, titulo in [("disp", "Dispositivos"), ("evt", "Eventos"),
                            ("clasif", "Clasificaciones"), ("lat", "Latencia prom. (ms)")]:
            c = tk.Frame(row, bg=WHITE, highlightbackground="#E2E8F0", highlightthickness=1)
            c.pack(side="left", expand=True, fill="x", padx=6, ipady=10)
            val = tk.Label(c, text="-", bg=WHITE, fg=NAVY, font=("Segoe UI", 22, "bold"))
            val.pack()
            tk.Label(c, text=titulo, bg=WHITE, fg=GRAY, font=("Segoe UI", 9)).pack()
            self.kpi_labels[key] = val
        ttk.Button(f, text="Actualizar panel", command=self._refrescar_kpis).pack(pady=10)
        self._refrescar_kpis()

    def _refrescar_kpis(self):
        self.kpi_labels["disp"].config(text=str(len(self.datos["DISPOSITIVO"])))
        self.kpi_labels["evt"].config(text=str(len(self.datos["EVENTO"])))
        self.kpi_labels["clasif"].config(text=str(consultas.total_eventos_clasificados(self.datos)))
        self.kpi_labels["lat"].config(text=str(consultas.latencia_promedio(self.datos)))

    # ------------------------------------------------------------- DISPOSITIVOS
    def _tab_dispositivos(self):
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="  Dispositivos  ")
        ttk.Label(f, text="Dispositivos (F-02)", style="H2.TLabel").pack(anchor="w", padx=16, pady=(14, 2))
        self.tv_disp = self._tabla(f, ["ID", "Nombre", "Tipo", "Ubicacion", "Estado"],
                                   [50, 220, 110, 240, 90])
        form = ttk.Frame(f, style="Card.TFrame"); form.pack(fill="x", padx=16, pady=8)
        ttk.Label(form, text="Registrar dispositivo", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", padx=8, pady=6)
        self.d_nombre = self._entry(form, "Nombre", 1, 0)
        self.d_tipo = self._combo(form, "Tipo (M003)", registro.TIPOS_DISPOSITIVO, 1, 1)
        self.d_ubic = self._entry(form, "Ubicacion", 1, 2)
        self.d_estado = self._combo(form, "Estado", ["activo", "inactivo"], 1, 3)
        ttk.Button(form, text="Registrar", style="Accent.TButton",
                   command=self._add_dispositivo).grid(row=3, column=0, columnspan=4, pady=10)
        self._refrescar_disp()

    def _refrescar_disp(self):
        self._llenar(self.tv_disp, [[d["id_dispositivo"], d["nombre"], d["tipo"],
                     d["ubicacion"], d["estado"]] for d in self.datos["DISPOSITIVO"]])

    def _add_dispositivo(self):
        ok, msg, _ = registro.registrar_dispositivo(
            self.datos, self.d_nombre.get(), self.d_tipo.get(),
            self.d_ubic.get(), self.d_estado.get())
        if ok:
            messagebox.showinfo("Dispositivo", msg)
            self.d_nombre.delete(0, "end"); self.d_ubic.delete(0, "end")
            self._refrescar_disp(); self._refrescar_kpis()
        else:
            messagebox.showerror("Validacion", msg)

    # ------------------------------------------------------------------ EVENTOS
    def _tab_eventos(self):
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="  Eventos  ")
        ttk.Label(f, text="Eventos (F-02 · ALG-01/02)", style="H2.TLabel").pack(anchor="w", padx=16, pady=(14, 2))
        self.tv_evt = self._tabla(f, ["ID", "Dispositivo", "Fecha/hora", "Descriptor", "Estado"],
                                  [50, 90, 150, 300, 100])
        form = ttk.Frame(f, style="Card.TFrame"); form.pack(fill="x", padx=16, pady=8)
        ttk.Label(form, text="Registrar evento", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", padx=8, pady=6)
        self.e_disp = self._combo(form, "Dispositivo (ID)", [], 1, 0)
        self.e_fecha = self._entry(form, "Fecha/hora (AAAA-MM-DD HH:MM)", 1, 1)
        self.e_fecha.insert(0, dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.e_desc = self._entry(form, "Descriptor", 1, 2)
        ttk.Button(form, text="Registrar", style="Accent.TButton",
                   command=self._add_evento).grid(row=3, column=0, columnspan=3, pady=10)
        self._refrescar_evt()

    def _ids_disp(self):
        return ["%s - %s" % (d["id_dispositivo"], d["nombre"]) for d in self.datos["DISPOSITIVO"]]

    def _refrescar_evt(self):
        nombres = {d["id_dispositivo"]: d["nombre"] for d in self.datos["DISPOSITIVO"]}
        self._llenar(self.tv_evt, [[e["id_evento"], nombres.get(e["id_dispositivo"], e["id_dispositivo"]),
                     e["fecha_hora"], e["descriptor"], e["estado_validacion"]] for e in self.datos["EVENTO"]])
        self.e_disp["values"] = self._ids_disp()
        if self.e_disp["values"] and not self.e_disp.get(): self.e_disp.current(0)

    def _add_evento(self):
        idd = self.e_disp.get().split(" - ")[0].strip()
        ok, msg, ev = registro.registrar_evento(self.datos, idd, self.e_fecha.get(), self.e_desc.get())
        if ok:
            messagebox.showinfo("Evento", "%s (ID %s)" % (msg, ev["id_evento"]))
            self.e_desc.delete(0, "end")
            self._refrescar_evt(); self._refrescar_kpis(); self._refrescar_clasif_pend()
        else:
            messagebox.showerror("Validacion", msg)

    # ------------------------------------------------------------- CLASIFICACION
    def _tab_clasificacion(self):
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="  Clasificacion  ")
        ttk.Label(f, text="Clasificacion (F-03 · ALG-03)", style="H2.TLabel").pack(anchor="w", padx=16, pady=(14, 2))
        ttk.Label(f, text="Eventos sin clasificar:", style="TLabel").pack(anchor="w", padx=16)
        self.tv_pend = self._tabla(f, ["ID", "Fecha/hora", "Descriptor"], [60, 160, 360], altura=5)
        form = ttk.Frame(f, style="Card.TFrame"); form.pack(fill="x", padx=16, pady=8)
        ttk.Label(form, text="Registrar clasificacion", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", padx=8, pady=6)
        self.c_evt = self._combo(form, "Evento (ID)", [], 1, 0)
        self.c_clase = self._combo(form, "Clase", [], 1, 1)
        self.c_modelo = self._combo(form, "Modelo", [], 1, 2)
        self.c_conf = self._entry(form, "Confianza 0-100 (admite coma)", 3, 0)
        self.c_lat = self._entry(form, "Latencia (ms)", 3, 1)
        ttk.Button(form, text="Clasificar", style="Accent.TButton",
                   command=self._add_clasif).grid(row=3, column=2, pady=(22, 10))
        ttk.Label(form, text="M001: la confianza admite coma decimal y se rechaza si sale de 0-100.",
                  style="Hint.TLabel").grid(row=5, column=0, columnspan=3, sticky="w", padx=8, pady=(0, 8))
        self._refrescar_clasif_pend()

    def _refrescar_clasif_pend(self):
        pend = [e for e in self.datos["EVENTO"] if e["estado_validacion"] != "valido"]
        self._llenar(self.tv_pend, [[e["id_evento"], e["fecha_hora"], e["descriptor"]] for e in pend])
        self.c_evt["values"] = [e["id_evento"] for e in pend]
        self.c_clase["values"] = ["%s - %s" % (c["id_clase"], c["nombre_clase"]) for c in self.datos["CLASE"]]
        self.c_modelo["values"] = ["%s - %s" % (m["id_modelo"], m["nombre"]) for m in self.datos["MODELO"]]
        if self.c_clase["values"]: self.c_clase.current(0)
        if self.c_modelo["values"]: self.c_modelo.current(0)
        if self.c_evt["values"]: self.c_evt.current(0)

    def _add_clasif(self):
        ide = self.c_evt.get().split(" - ")[0].strip()
        idc = self.c_clase.get().split(" - ")[0].strip()
        idm = self.c_modelo.get().split(" - ")[0].strip()
        ok, msg, _ = clasificacion.registrar_clasificacion(
            self.datos, ide, idc, idm, self.c_conf.get(), self.c_lat.get())
        if ok:
            messagebox.showinfo("Clasificacion", msg)
            self.c_conf.delete(0, "end"); self.c_lat.delete(0, "end")
            self._refrescar_clasif_pend(); self._refrescar_evt(); self._refrescar_kpis()
        else:
            messagebox.showerror("Validacion", msg)

    # ------------------------------------------------------------- CONSULTAS
    def _tab_consultas(self):
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="  Consultas y reportes  ")
        ttk.Label(f, text="Consultas y reportes (F-04)", style="H2.TLabel").pack(anchor="w", padx=16, pady=(14, 2))
        bar = ttk.Frame(f, style="Card.TFrame"); bar.pack(fill="x", padx=16, pady=6)
        ttk.Button(bar, text="Reporte por clase R-01", command=self._reporte_r01).pack(side="left", padx=6, pady=8)
        ttk.Button(bar, text="Exportar R-01 a CSV (M004)", command=self._export_r01).pack(side="left", padx=6)
        ttk.Button(bar, text="Clasificaciones por clase (C-02)", command=self._consulta_c02).pack(side="left", padx=6)
        self.lbl_ind = ttk.Label(bar, text="", style="Card.TLabel")
        self.lbl_ind.pack(side="right", padx=10)
        self.tv_rep = self._tabla(f, ["Columna 1", "Columna 2", "Columna 3", "Columna 4"],
                                  [260, 160, 160, 160], altura=10)
        self._reporte_r01()

    def _reporte_r01(self):
        rep, total = consultas.reporte_por_clase(self.datos)
        self.tv_rep["columns"] = ["Clase", "Total", "Porcentaje"]
        for c, w in zip(["Clase", "Total", "Porcentaje"], [320, 160, 160]):
            self.tv_rep.heading(c, text=c); self.tv_rep.column(c, width=w)
        self._llenar(self.tv_rep, rep + [["TOTAL", total, ""]])
        self.lbl_ind.config(text="I-01 Latencia prom.: %s ms   |   I-02 Total: %s"
                            % (consultas.latencia_promedio(self.datos),
                               consultas.total_eventos_clasificados(self.datos)))
        self._ultimo_reporte = rep

    def _export_r01(self):
        rep, _ = consultas.reporte_por_clase(self.datos)
        if not rep:
            messagebox.showwarning("Reporte", "No hay datos para exportar."); return
        ruta = os.path.join(CARPETA_REPORTES,
                            "Reporte_R-01_por_clase_%s.csv" % dt.datetime.now().strftime("%Y%m%d_%H%M"))
        consultas.exportar_reporte_csv(rep, ruta)
        messagebox.showinfo("Exportacion (M004)", "Reporte exportado en:\n%s" % ruta)

    def _consulta_c02(self):
        win = tk.Toplevel(self); win.title("Clasificaciones por clase (C-02)"); win.configure(bg=LIGHT)
        ttk.Label(win, text="Seleccione la clase:", style="TLabel").pack(anchor="w", padx=12, pady=8)
        combo = ttk.Combobox(win, state="readonly",
                             values=["%s - %s" % (c["id_clase"], c["nombre_clase"]) for c in self.datos["CLASE"]])
        combo.pack(padx=12); combo.current(0)
        tv = ttk.Treeview(win, columns=["Evento", "Descriptor", "Confianza", "Latencia"], show="headings", height=10)
        for c, w in zip(["Evento", "Descriptor", "Confianza", "Latencia"], [80, 300, 100, 100]):
            tv.heading(c, text=c); tv.column(c, width=w)
        tv.pack(fill="both", expand=True, padx=12, pady=8)
        def buscar():
            idc = combo.get().split(" - ")[0]
            res = consultas.consultar_clasificaciones_por_clase(self.datos, idc)
            tv.delete(*tv.get_children())
            for r in res:
                tv.insert("", "end", values=[r["id_evento"], r["descriptor"], r["confianza"], r["latencia_ms"]])
        ttk.Button(win, text="Buscar", style="Accent.TButton", command=buscar).pack(pady=6)
        buscar()

    # ------------------------------------------------------------- DASHBOARD
    def _tab_dashboard(self):
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="  Dashboard  ")
        top = ttk.Frame(f); top.pack(fill="x", padx=16, pady=(12, 4))
        ttk.Label(top, text="Dashboard — 5 graficos (F-05)", style="H2.TLabel").pack(side="left")
        ttk.Button(top, text="Generar / actualizar", style="Accent.TButton",
                   command=self._generar_dashboard).pack(side="right")
        ttk.Button(top, text="Exportar PNG", command=self._exportar_dashboard).pack(side="right", padx=6)
        # area con scroll
        cont = ttk.Frame(f, style="Card.TFrame"); cont.pack(fill="both", expand=True, padx=16, pady=8)
        self.dash_canvas = tk.Canvas(cont, bg=WHITE, highlightthickness=0)
        sb = ttk.Scrollbar(cont, orient="vertical", command=self.dash_canvas.yview)
        self.dash_inner = tk.Frame(self.dash_canvas, bg=WHITE)
        self.dash_inner.bind("<Configure>",
                             lambda e: self.dash_canvas.configure(scrollregion=self.dash_canvas.bbox("all")))
        self.dash_canvas.create_window((0, 0), window=self.dash_inner, anchor="nw")
        self.dash_canvas.configure(yscrollcommand=sb.set)
        self.dash_canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        ttk.Label(self.dash_inner, text="Pulse «Generar / actualizar» para construir los graficos.",
                  background=WHITE, foreground=GRAY).pack(pady=20)

    def _generar_dashboard(self):
        self.config(cursor="watch"); self.update()
        rutas = dashboard.exportar_graficos(self.datos, CARPETA_GRAFICOS)
        for w in self.dash_inner.winfo_children():
            w.destroy()
        self._img_refs.clear()
        for ruta in rutas:
            try:
                img = tk.PhotoImage(file=ruta)
                if img.width() > 640:
                    img = img.subsample(max(1, img.width() // 640))
                self._img_refs.append(img)
                tk.Label(self.dash_inner, image=img, bg=WHITE).pack(pady=8)
            except Exception as e:
                tk.Label(self.dash_inner, text="No se pudo mostrar %s (%s)" % (os.path.basename(ruta), e),
                         bg=WHITE, fg=GRAY).pack()
        self.config(cursor="")

    def _exportar_dashboard(self):
        rutas = dashboard.exportar_graficos(self.datos, CARPETA_GRAFICOS)
        messagebox.showinfo("Dashboard", "5 graficos exportados en:\n%s" % CARPETA_GRAFICOS)

    # ------------------------------------------------------------- widgets util
    def _entry(self, parent, label, r, c):
        box = ttk.Frame(parent, style="Card.TFrame")
        box.grid(row=r, column=c, rowspan=2, padx=8, pady=4, sticky="we")
        ttk.Label(box, text=label, style="Hint.TLabel").pack(anchor="w")
        e = ttk.Entry(box, width=26); e.pack(fill="x")
        parent.columnconfigure(c, weight=1)
        return e

    def _combo(self, parent, label, values, r, c):
        box = ttk.Frame(parent, style="Card.TFrame")
        box.grid(row=r, column=c, rowspan=2, padx=8, pady=4, sticky="we")
        ttk.Label(box, text=label, style="Hint.TLabel").pack(anchor="w")
        cb = ttk.Combobox(box, width=24, state="readonly", values=values)
        if values:
            cb.current(0)
        cb.pack(fill="x")
        parent.columnconfigure(c, weight=1)
        return cb

    # ------------------------------------------------------------------ acciones
    def _guardar(self):
        alm.guardar_todo(self.datos)
        messagebox.showinfo("Guardar", "Datos guardados en los archivos CSV.")

    def _recuperar(self):
        if messagebox.askyesno("Recuperar (M005)",
                               "Esto reemplaza los datos actuales por la ultima copia de respaldo. Continuar?"):
            n = alm.recuperar()
            if n:
                self.datos = alm.cargar_todo()
                self._refrescar_disp(); self._refrescar_evt()
                self._refrescar_clasif_pend(); self._reporte_r01(); self._refrescar_kpis()
                messagebox.showinfo("Recuperar", "Se recuperaron %d tablas desde el respaldo." % n)
            else:
                messagebox.showwarning("Recuperar", "No existe respaldo para recuperar.")

    def _al_cerrar(self):
        alm.guardar_todo(self.datos)      # conservar informacion (RNF-04)
        alm.respaldar()                   # respaldo automatico al cerrar (M005)
        self.destroy()


def main():
    EdgeClasifApp().mainloop()


if __name__ == "__main__":
    main()
