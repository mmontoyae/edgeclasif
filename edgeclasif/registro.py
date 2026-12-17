"""
Componente F-02: Registro y validacion.

Implementa los algoritmos ALG-01 (Registrar evento) y ALG-02 (Validar datos),
ademas del registro de dispositivos.

Incluye la intervencion M003 del Manual de Mantenimiento: el campo "tipo" de
DISPOSITIVO admite ahora la categoria "microfono" (audio), no solo sensor y camara.
"""

from datetime import datetime

# M003 - categorias de dispositivo admitidas (se agrego "microfono")
TIPOS_DISPOSITIVO = ["sensor", "camara", "microfono"]
ESTADOS_DISPOSITIVO = ["activo", "inactivo"]


def _fecha_valida(texto):
    """Comprueba que la fecha/hora tenga un formato valido."""
    formatos = ["%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"]
    for formato in formatos:
        try:
            datetime.strptime(texto.strip(), formato)
            return True
        except (ValueError, AttributeError):
            continue
    return False


# ---------------------------------------------------------------------------
# ALG-02 - Validar datos de entrada del evento
# ---------------------------------------------------------------------------

def validar_evento(id_dispositivo, fecha_hora, descriptor, dispositivos):
    """
    Aplica las reglas de validacion antes de guardar un evento.
    Devuelve (es_valido, lista_de_errores).
    """
    errores = []

    # Campos obligatorios
    if not str(id_dispositivo).strip():
        errores.append("El dispositivo de origen es obligatorio.")
    if not str(fecha_hora).strip():
        errores.append("La fecha y hora son obligatorias.")
    if not str(descriptor).strip():
        errores.append("El descriptor del evento es obligatorio.")

    # El dispositivo debe existir
    ids = [d["id_dispositivo"] for d in dispositivos]
    if str(id_dispositivo).strip() and str(id_dispositivo) not in ids:
        errores.append("El dispositivo indicado no existe.")

    # Fecha valida
    if str(fecha_hora).strip() and not _fecha_valida(fecha_hora):
        errores.append("La fecha/hora no tiene un formato valido (use AAAA-MM-DD HH:MM).")

    return (len(errores) == 0, errores)


def validar_dispositivo(nombre, tipo, ubicacion, estado):
    """Valida los datos de un dispositivo (incluye la categoria 'microfono' - M003)."""
    errores = []
    if not str(nombre).strip():
        errores.append("El nombre del dispositivo es obligatorio.")
    if str(tipo).strip().lower() not in TIPOS_DISPOSITIVO:
        errores.append("El tipo debe ser: sensor, camara o microfono.")
    if not str(ubicacion).strip():
        errores.append("La ubicacion es obligatoria.")
    if str(estado).strip().lower() not in ESTADOS_DISPOSITIVO:
        errores.append("El estado debe ser: activo o inactivo.")
    return (len(errores) == 0, errores)


# ---------------------------------------------------------------------------
# ALG-01 - Registrar evento
# ---------------------------------------------------------------------------

def registrar_evento(datos, id_dispositivo, fecha_hora, descriptor):
    """
    Registra un nuevo evento con estado 'pendiente' si pasa la validacion.
    Devuelve (ok, mensaje, evento_o_None).
    """
    from .almacenamiento import siguiente_id

    valido, errores = validar_evento(id_dispositivo, fecha_hora, descriptor,
                                     datos["DISPOSITIVO"])
    if not valido:
        return (False, " ".join(errores), None)

    evento = {
        "id_evento": str(siguiente_id(datos["EVENTO"], "id_evento")),
        "id_dispositivo": str(id_dispositivo).strip(),
        "fecha_hora": str(fecha_hora).strip(),
        "descriptor": str(descriptor).strip(),
        "estado_validacion": "pendiente",
    }
    datos["EVENTO"].append(evento)
    return (True, "Evento registrado con estado pendiente.", evento)


def registrar_dispositivo(datos, nombre, tipo, ubicacion, estado):
    """Registra un nuevo dispositivo si pasa la validacion."""
    from .almacenamiento import siguiente_id

    valido, errores = validar_dispositivo(nombre, tipo, ubicacion, estado)
    if not valido:
        return (False, " ".join(errores), None)

    dispositivo = {
        "id_dispositivo": str(siguiente_id(datos["DISPOSITIVO"], "id_dispositivo")),
        "nombre": str(nombre).strip(),
        "tipo": str(tipo).strip().lower(),
        "ubicacion": str(ubicacion).strip(),
        "estado": str(estado).strip().lower(),
    }
    datos["DISPOSITIVO"].append(dispositivo)
    return (True, "Dispositivo registrado.", dispositivo)
