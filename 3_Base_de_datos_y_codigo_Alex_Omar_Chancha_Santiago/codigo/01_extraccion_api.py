# Nombres y apellidos: Chancha Santiago Alex Omar
# Código de matrícula: 2024200492K
# Tema N.º 88: Restricción financiera y acceso al crédito de la micro y pequeña empresa peruana
# Fecha de extracción: 2026-11-29  (actualizar si se vuelve a extraer)

# 01_extraccion_api.py - Vía 1: API de BCRPData (Banco Central de Reserva del Perú)
# Descarga la tasa de interés activa de la pequeña y microempresa (variable "tasa mype" del temario).
# La API de BCRPData es pública y no requiere clave. El JSON se guarda TAL COMO SALE de la fuente
# en /datos_crudos/bcrp_tasas; 03_limpieza_datos.py lo lee y lo une al panel por fecha.
#
# Formato de la consulta (documentado en la sección "API para Desarrolladores" de BCRPData):
#   https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{codigo}/json/{AAAA-M inicio}/{AAAA-M fin}

import os
import time
import requests

# ---------------------------------------------------------------------------
# 1. PARÁMETROS CONGELADOS (no usar fechas dinámicas tipo "hoy")
# ---------------------------------------------------------------------------
FECHA_INICIO = "2017-01"
FECHA_CORTE = "2024-12"
URL_BASE = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api"

# {código de serie BCRPData: nombre de la variable en el panel}
SERIES = {
    "PN07861NM": "tasa_mype_cmac",    # Cajas municipales, MN, pequeña y microempresa, préstamos hasta 360 días (% TEA)
    "PN07843NM": "tasa_mype_banca",   # Empresas bancarias, MN, pequeña y microempresa, préstamos hasta 360 días (% TEA)
}

PAUSA_SEG = 1
HEADERS = {"User-Agent": "Mozilla/5.0 (investigacion academica UNCP - Finanzas I - "
                         "Chancha Santiago Alex Omar - 2024200492K)"}

# ---------------------------------------------------------------------------
# 2. RUTAS RELATIVAS
# ---------------------------------------------------------------------------
def obtener_directorio_base():
    try:
        dir_actual = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        dir_actual = os.getcwd()
    if os.path.basename(dir_actual).lower() == "codigo":
        return os.path.dirname(dir_actual)
    return dir_actual

DIR_BASE = obtener_directorio_base()
DIR_DESTINO = os.path.join(DIR_BASE, "datos_crudos", "bcrp_tasas")
RUTA_LOG = os.path.join(DIR_BASE, "log_ejecucion.txt")

def periodo_api(fecha):
    """'2017-01' -> '2017-1' (formato mensual de la API)."""
    anio, mes = fecha.split("-")
    return f"{int(anio)}-{int(mes)}"

# ---------------------------------------------------------------------------
# 3. CONSUMO DE LA API
# ---------------------------------------------------------------------------
def descargar_serie(codigo):
    """Pide una serie a la API y guarda el JSON sin editar. Registra el código HTTP en el log."""
    url = f"{URL_BASE}/{codigo}/json/{periodo_api(FECHA_INICIO)}/{periodo_api(FECHA_CORTE)}"
    ruta = os.path.join(DIR_DESTINO, f"{codigo}.json")
    marca = time.strftime("%Y-%m-%d %H:%M:%S")
    try:
        r = requests.get(url, headers=HEADERS, timeout=60)
    except requests.RequestException as e:
        print(f"ERROR  {codigo} | {e}")
        with open(RUTA_LOG, "a", encoding="utf-8") as log:
            log.write(f"{marca} | {url} | ERROR: {e}\n")
        return False
    n_periodos = ""
    if r.status_code == 200:
        try:
            n_periodos = len(r.json().get("periods", []))
        except ValueError:
            print(f"AVISO  {codigo} | la respuesta no es JSON válido (revisar el código de la serie)")
            n_periodos = 0
        if n_periodos:
            with open(ruta, "wb") as f:
                f.write(r.content)           # se guarda tal cual, sin editar
    print(f"{'OK    ' if n_periodos else 'FALLO '} {codigo} | HTTP {r.status_code} | periodos: {n_periodos}")
    with open(RUTA_LOG, "a", encoding="utf-8") as log:
        log.write(f"{marca} | {url} | HTTP {r.status_code} | periodos: {n_periodos}\n")
    return bool(n_periodos)

if __name__ == "__main__":
    os.makedirs(DIR_DESTINO, exist_ok=True)
    with open(RUTA_LOG, "a", encoding="utf-8") as log:
        log.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} | API BCRPData | {FECHA_INICIO} a {FECHA_CORTE} ===\n")
    correctas = 0
    for codigo in SERIES:
        correctas += descargar_serie(codigo)
        time.sleep(PAUSA_SEG)               # pausa obligatoria entre solicitudes
    print(f"RESUMEN API: {correctas} de {len(SERIES)} series descargadas en {DIR_DESTINO}")