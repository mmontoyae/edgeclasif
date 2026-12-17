# EdgeClasif v2.0 — Gestor de eventos clasificados en el borde

Aplicación de apoyo al prototipo del **Proyecto 3: Línea IoT-Edge IA**.
Registra, valida, consulta y visualiza los eventos y los resultados de
clasificación que entrega el sistema IoT-Edge IA, y los presenta en un
**dashboard de cinco gráficos estadísticos**.

Materia: **Arquitectura y Organización de Computadora** — UPSE 2026-2
Proyecto grupal del **Grupo 3**.

## Tecnologías
- **Python** — lógica de la aplicación
- **Tkinter** — interfaz gráfica de escritorio (incluida con Python)
- **Archivos CSV** — almacenamiento local de las cinco tablas
- **matplotlib** — biblioteca de graficado del dashboard

Se ejecuta de forma local y conserva la información entre sesiones.

## Cómo ejecutar (Windows)
1. Instalar **Python** desde python.org (marcar *Add Python to PATH*).
2. Doble clic en **`ejecutar_EdgeClasif.bat`** → abre la **interfaz gráfica**.
   (La primera vez instala `matplotlib` automáticamente.)

Alternativas desde una terminal en esta carpeta:
```
pip install -r requirements.txt
python app_gui.py      # interfaz gráfica
python main.py         # versión de consola (menú en terminal)
```


## Versión online (Streamlit)

Además de la versión de escritorio existe una **versión web** (`streamlit_app.py`)
con la **misma lógica** (Python + CSV + matplotlib); solo cambia la interfaz a web.

Para probarla localmente:
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Para publicarla con enlace público (gratis): desplegar este repositorio en
**Streamlit Community Cloud** (share.streamlit.io) indicando el archivo
`streamlit_app.py`. Nota: en el entorno online el almacenamiento es temporal
(los datos se reinician al reiniciar la app).

## Interfaz
La aplicación tiene una ventana con pestañas:
- **Inicio** — panel con indicadores (dispositivos, eventos, clasificaciones, latencia).
- **Dispositivos** — tabla y registro (tipo: sensor, cámara o micrófono).
- **Eventos** — tabla y registro con validación.
- **Clasificación** — asigna clase, confianza y latencia a un evento.
- **Consultas y reportes** — reporte R-01, exportación a CSV, consulta C-02 e indicadores.
- **Dashboard** — los cinco gráficos del sistema.

## Estructura
```
EdgeClasif/
  app_gui.py            Interfaz gráfica de escritorio (Tkinter)
  main.py               Versión de consola (menú en terminal)
  edgeclasif/
    almacenamiento.py   Tablas CSV + respaldo/recuperación (M005)
    registro.py         F-02  Registro y validación (ALG-01, ALG-02, M003)
    clasificacion.py    F-03  Clasificación (ALG-03, M001)
    consultas.py        F-04  Consultas, reportes R-01, indicadores (ALG-04 M002, M004)
    dashboard.py        F-05  Dashboard de 5 gráficos (ALG-05)
  datos/                Las cinco tablas en CSV
  graficos/             Gráficos del dashboard exportados a PNG
  reportes/             Reportes R-01 exportados a CSV (M004)
  respaldo/             Copia de seguridad de las tablas (M005)
  evidencias/           Capturas de la aplicación funcionando
```

## Componentes
- **F-01** Menú / navegación principal
- **F-02** Registro y validación de eventos y dispositivos
- **F-03** Registro y asociación de clasificaciones
- **F-04** Consultas (C-01, C-02), reporte R-01 e indicadores (I-01, I-02)
- **F-05** Dashboard con 5 gráficos (barras, líneas, circular, histograma, dispersión)

## Mejoras de mantenimiento (versión 2.0)
- **M001** Correctivo: normaliza la confianza (coma → punto) y rechaza valores fuera de 0–100.
- **M002** Perfectivo: la consulta filtra por dispositivo y ordena por fecha antes de recorrer.
- **M003** Adaptativo: el tipo de dispositivo admite ahora "micrófono" (audio).
- **M004** Aditivo: exportación del Reporte R-01 a un archivo CSV.
- **M005** Preventivo: respaldo automático de las cinco tablas al cerrar y recuperación.

## Integrantes (Grupo 3)
Derek Baque · Emily Cruz · Marisa Matías · Miguel Montoya · Daniel Parrales · Daniel Tomalá · Leonardo Valdivieso
