"""
Componente F-03: Clasificacion y resultados.

Implementa el algoritmo ALG-03 (Registrar clasificacion): guarda el resultado
del modelo (clase, confianza, latencia) y lo asocia a un evento ya validado.

Incluye la intervencion M001 del Manual de Mantenimiento: la confianza se
normaliza (se quitan espacios y la coma decimal se cambia por punto) antes de
comparar, y solo se guarda si queda entre 0 y 100.
"""

from datetime import datetime


# ---------------------------------------------------------------------------
# M001 - Normalizacion y validacion de la confianza
# ---------------------------------------------------------------------------

def normalizar_confianza(valor):
    """
    Limpia el dato de confianza: quita espacios y cambia la coma decimal por
    punto, y lo convierte a numero. Lanza ValueError si no es convertible.
    """
    return float(str(valor).strip().replace(",", "."))


def validar_clasificacion(confianza, latencia):
    """Valida confianza (0 a 100) y latencia (no negativa). Devuelve (ok, msg, c, l)."""
    try:
        c = normalizar_confianza(confianza)
    except ValueError:
        return (False, "La confianza no es un numero valido.", None, None)
    try:
        lat = float(str(latencia).strip().replace(",", "."))
    except ValueError:
        return (False, "La latencia no es un numero valido.", None, None)

    if c < 0 or c > 100:
        return (False, "La confianza debe estar entre 0 y 100.", None, None)
    if lat < 0:
        return (False, "La latencia no puede ser negativa.", None, None)
    return (True, "", c, lat)


# ---------------------------------------------------------------------------
# ALG-03 - Registrar clasificacion
# ---------------------------------------------------------------------------

def registrar_clasificacion(datos, id_evento, id_clase, id_modelo, confianza,
                            latencia):
    """
    Asocia una clasificacion a un evento existente y validado.
    Devuelve (ok, mensaje, clasificacion_o_None).
    """
    from .almacenamiento import siguiente_id

    # El evento debe existir
    evento = next((e for e in datos["EVENTO"]
                   if e["id_evento"] == str(id_evento)), None)
    if evento is None:
        return (False, "El evento indicado no existe; no se puede asociar.", None)

    # La clase y el modelo deben existir
    if str(id_clase) not in [c["id_clase"] for c in datos["CLASE"]]:
        return (False, "La clase indicada no existe.", None)
    if str(id_modelo) not in [m["id_modelo"] for m in datos["MODELO"]]:
        return (False, "El modelo indicado no existe.", None)

    # Validar confianza y latencia (M001)
    ok, msg, c, lat = validar_clasificacion(confianza, latencia)
    if not ok:
        return (False, msg, None)

    clasificacion = {
        "id_clasificacion": str(siguiente_id(datos["CLASIFICACION"], "id_clasificacion")),
        "id_evento": str(id_evento),
        "id_clase": str(id_clase),
        "id_modelo": str(id_modelo),
        "confianza": ("%.2f" % c),
        "latencia_ms": ("%.2f" % lat),
        "fecha_hora_proceso": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    datos["CLASIFICACION"].append(clasificacion)

    # Al clasificarse, el evento queda validado
    evento["estado_validacion"] = "valido"

    return (True, "Clasificacion almacenada y asociada al evento.", clasificacion)
