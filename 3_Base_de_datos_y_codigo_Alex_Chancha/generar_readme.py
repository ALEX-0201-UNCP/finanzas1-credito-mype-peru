# generar_documentos.py  (script auxiliar: guardarlo en la raíz de la carpeta 3, ejecutarlo y BORRARLO)
# Escribe README.md, requirements.txt, diccionario_variables.md, incidencias_fuente.md,
# .env.example y .gitignore. El README lleva el hash SHA-256 real del CSV procesado y las
# versiones exactas de Python y de las librerías instaladas en esta PC.

import os
import sys
import hashlib
from importlib.metadata import version, PackageNotFoundError

BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_CSV = os.path.join(BASE, "datos_procesados", "datos_procesados_2024200492K.csv")

if not os.path.exists(RUTA_CSV):
    sys.exit("No se encontró el CSV procesado. Guarda este script en la raíz de la carpeta 3 y ejecuta antes 03_limpieza_datos.py")

# Hash SHA-256 del CSV oficial
h = hashlib.sha256()
with open(RUTA_CSV, "rb") as f:
    for bloque in iter(lambda: f.read(8192), b""):
        h.update(bloque)
SHA = h.hexdigest()

# Versiones instaladas (nombre en pip)
LIBRERIAS = ["pandas", "numpy", "requests", "openpyxl", "xlrd", "pdfplumber",
             "pillow", "statsmodels", "matplotlib", "scipy"]
versiones = {}
for lib in LIBRERIAS:
    try:
        versiones[lib] = version(lib)
    except PackageNotFoundError:
        versiones[lib] = None
faltan = [l for l, v in versiones.items() if v is None]
if faltan:
    print("AVISO: no están instaladas en este Python:", ", ".join(faltan))
PY = ".".join(map(str, sys.version_info[:3]))
lista_versiones = ", ".join(f"{l} {v}" for l, v in versiones.items() if v)

README = f"""# Restricción financiera y acceso al crédito de la micro y pequeña empresa peruana

**Nombres y apellidos:** Chancha Santiago Alex Omar
**Código de matrícula:** 2024200492K
**Curso:** Finanzas I (055D), Ciclo V. Escuela Profesional de Economía, Facultad de Economía, UNCP
**Docente:** Dr. Ciro Iván Machacuay Meza
**Periodo lectivo:** 2026-II, Unidad II
**Tema N.º 88 del temario**
**Repositorio:** https://github.com/ALEX-0201-UNCP/finanzas1-credito-mype-peru

## Pregunta de investigación
Analizar la evolución del crédito mype y sus determinantes por departamento.

## Panel de datos
- **Unidad:** 25 departamentos (el Callao separado de Lima).
- **Periodo:** enero de 2017 a diciembre de 2024 (`FECHA_INICIO = "2017-01"`, `FECHA_CORTE = "2024-12"`, iguales en los scripts 01, 02 y 03).
- **Tamaño:** 25 x 96 meses = 2 400 observaciones, 10 columnas.
- **Llave común:** `ubigeo` (código INEI de 2 dígitos) + `fecha` (AAAA-MM). Las tasas del BCRP son nacionales y se unen solo por `fecha`.
- **Variables del temario usadas (4 de 6, mínimo exigido 4):** crédito mype (aproximado), tasa mype, PBI departamental y población. Variable adicional: depósitos.
- **Fecha de extracción:** SBS e INEI, 24 y 25 de noviembre de 2026; BCRP (API), 29 de noviembre de 2026 (ver `log_ejecucion.txt`).

## Vías de extracción
- **Vía 1 (API):** BCRPData, tasa activa de la pequeña y microempresa (`01_extraccion_api.py`). No requiere clave.
- **Vía 2 (descarga programática):** Excel de la SBS y PDF del INEI (`02_scraping_web.py`).

## Fuentes y endpoints
| Fuente | Contenido | Formato | Dirección |
|---|---|---|---|
| BCRP (API) | Tasa activa promedio de las cajas municipales, MN, pequeña y microempresa, préstamos hasta 360 días (serie `PN07861NM`, % TEA) | JSON mensual | `https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN07861NM/json/2017-1/2024-12` |
| BCRP (API) | Tasa activa promedio de las empresas bancarias, MN, pequeña y microempresa, préstamos hasta 360 días (serie `PN07843NM`, % TEA) | JSON mensual | `https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN07843NM/json/2017-1/2024-12` |
| SBS | Créditos directos y depósitos por oficina, Cajas Municipales (`C-1234`) | XLS mensual | `https://intranet2.sbs.gob.pe/estadistica/financiera/{{año}}/{{Mes}}/C-1234-{{mes}}{{año}}.XLS` |
| SBS | Íd., Cajas Rurales (`C-2234`) | XLS mensual | `.../C-2234-{{mes}}{{año}}.XLS` |
| SBS | Íd., Empresas Financieras (`B-3241`) | XLS mensual | `.../B-3241-{{mes}}{{año}}.XLS` |
| SBS | Créditos directos por oficina, Empresas de Créditos (`C-4228`) | XLS mensual | `.../C-4228-{{mes}}{{año}}.XLS` |
| INEI | Perú: Producto Bruto Interno por Departamentos 2007-2024 (Cuadro N.º 1, pág. 101) | PDF | `https://cdn.www.gob.pe/uploads/document/file/9219775/7567597-peru-producto-bruto-interno-por-departamentos-2007-2024.pdf?v=1771442357` |
| INEI | Boletín de Análisis Demográfico N.º 39, Cuadro 3.68 (págs. 125 a 127) | PDF | `https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1702/libro.pdf` |

## Orden de ejecución
1. `pip install -r requirements.txt`
2. `python codigo/01_extraccion_api.py` (descarga las tasas del BCRP a `/datos_crudos/bcrp_tasas`)
3. `python codigo/02_scraping_web.py` (descarga los Excel de la SBS y los PDF del INEI a `/datos_crudos`; omite lo ya descargado)
4. `python codigo/03_limpieza_datos.py` (genera `/datos_procesados`)
5. `python codigo/04_analisis.py` (tablas, figuras y animaciones en `/salidas`)

## Archivos generados
- `datos_procesados/datos_procesados_2024200492K.csv`: panel oficial (el hash es de este archivo).
- `datos_procesados/datos_procesados_2024200492K_vista.xlsx`: copia en Excel solo para lectura.
- `salidas/`: tablas 1 a 6, figuras 1 a 6 y dos animaciones GIF.

## Entorno
- Python {PY} (entorno de Spyder 6).
- {lista_versiones}.
- No se requieren claves de API (BCRPData es pública).

## Verificación de integridad
- Archivo: `datos_procesados/datos_procesados_2024200492K.csv`
- **SHA-256:** `{SHA}`

Este hash se coteja contra el archivo entregado. Una reejecución puede diferir si el BCRP, la SBS o el INEI revisan sus series.

## Control de calidad en `03_limpieza_datos.py`
- La suma de oficinas de cada Excel se compara con la fila "Total general" publicada por la SBS.
- La suma de los departamentos se compara con el total nacional del INEI (PBI y población).
- Tasas del BCRP: se comprueba que el nombre de la serie diga "Pequeña y Microempresa", que estén los 96 meses y que los valores estén entre 0 y 100 %. Los meses "n.d." quedan vacíos (no se imputan).
- Atípicos: se marcan las variaciones mensuales del crédito con |z| > 4 dentro de cada departamento. Se informan en la consola y no se modifican, porque son datos oficiales.

## Notas metodológicas
- El crédito mype se aproxima con el crédito directo de las entidades microfinancieras (cajas municipales, cajas rurales, empresas financieras y empresas de créditos). La SBS no publica el crédito por tipo de empresa a nivel departamental con frecuencia mensual.
- La tasa mype del BCRP es nacional: se repite en los 25 departamentos de cada mes. En los modelos con efectos fijos de mes queda absorbida; por eso los modelos con tasa usan tendencia lineal y una ficticia para abril de 2020 a diciembre de 2021 (programas con garantía estatal), y el modelo (4) usa la interacción tasa x PBI per cápita medio del departamento. La tasa entra con un mes de rezago.
- El cuadro del INEI llamado PBI por departamento suma el valor agregado bruto nacional; los impuestos no se distribuyen por departamento. Los años 2022 a 2024 son cifras preliminares.
- En la tabla del INEI, "Lima" incluye al Callao. Para igualar a la SBS se calcula Lima = Región Lima + Provincia de Lima, y el Callao aparte.
- Las empresas de créditos no publican depósitos, por lo que `depositos_miles_soles` cubre las otras tres entidades.
- La población y el PBI son anuales y se repiten en los 12 meses de cada año. Desde 2020, la población es una proyección.
- Si un departamento no tiene oficinas de una entidad en un mes, su crédito se toma como 0.
- Semilla declarada: 492 (cuatro últimos dígitos de la matrícula); el análisis no usa procesos aleatorios.
"""

REQUIREMENTS = (f"# Chancha Santiago Alex Omar (2024200492K) - Finanzas I - Tema 88\n# Python {PY}\n"
                + "".join(f"{l}=={v}\n" for l, v in versiones.items() if v))


DICCIONARIO = '''# Diccionario de variables

**Archivo:** `datos_procesados/datos_procesados_2024200492K.csv` (2 400 filas, 10 columnas)
**Autor:** Chancha Santiago Alex Omar (2024200492K)

| Variable | Definición | Unidad | Frecuencia | Fuente exacta | URL o endpoint |
|---|---|---|---|---|---|
| `ubigeo` | Código INEI del departamento (01 a 25). Callao = 07, Lima = 15 | texto (2 dígitos) | - | INEI | https://www.inei.gob.pe |
| `departamento` | Nombre del departamento | texto | - | INEI (codificación) | - |
| `fecha` | Mes de la observación | AAAA-MM | Mensual | SBS | https://intranet2.sbs.gob.pe/estadistica/financiera/ |
| `credito_miles_soles` | Créditos directos de las entidades microfinancieras en el departamento. **Variable endógena** (aproximación al crédito mype) | miles de S/ | Mensual | SBS: reportes C-1234, C-2234, B-3241 y C-4228 | https://intranet2.sbs.gob.pe/estadistica/financiera/{año}/{Mes}/{código}-{mes}{año}.XLS |
| `depositos_miles_soles` | Depósitos totales captados por cajas municipales, cajas rurales y empresas financieras (sin empresas de créditos) | miles de S/ | Mensual | SBS: reportes C-1234, C-2234 y B-3241 | Íd. |
| `tasa_mype_cmac` | Tasa de interés activa promedio de las cajas municipales, moneda nacional, pequeña y microempresa, préstamos hasta 360 días. Nacional (igual para los 25 departamentos en cada mes) | % TEA | Mensual | BCRP, BCRPData, serie PN07861NM | https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN07861NM/json/2017-1/2024-12 |
| `tasa_mype_banca` | Íd., empresas bancarias | % TEA | Mensual | BCRP, BCRPData, serie PN07843NM | https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN07843NM/json/2017-1/2024-12 |
| `pbi_miles_soles_2007` | PBI departamental (valor agregado bruto), a precios constantes de 2007. 2022 a 2024 preliminar | miles de S/ de 2007 | Anual, repetido en los 12 meses | INEI, Perú: PBI por Departamentos 2007-2024, Cuadro N.º 1 | https://cdn.www.gob.pe/uploads/document/file/9219775/7567597-peru-producto-bruto-interno-por-departamentos-2007-2024.pdf?v=1771442357 |
| `poblacion` | Población total al 30 de junio. Estimaciones y proyecciones | habitantes | Anual, repetido en los 12 meses | INEI, Boletín de Análisis Demográfico N.º 39, Cuadro 3.68 | https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1702/libro.pdf |
| `credito_per_capita_soles` | Variable derivada: `credito_miles_soles * 1000 / poblacion` | S/ por habitante | Mensual | Cálculo propio (SBS e INEI) | - |

## Rol en el modelo
- **Endógena:** `credito_miles_soles`.
- **Exógenas:** `depositos_miles_soles`, `tasa_mype_cmac`, `tasa_mype_banca`, `pbi_miles_soles_2007`, `poblacion`.
- **Derivada:** `credito_per_capita_soles`.

## Tratamiento de datos
- No se imputan datos. Los meses que el BCRP publica como "n.d." quedan vacíos.
- Las tasas del BCRP se unen por `fecha` (armonización de una serie nacional al panel departamental).
- Si un departamento no tiene oficinas de una entidad en un mes, su crédito se toma como 0.
- Lima (15) = Región Lima + Provincia de Lima del INEI; el Callao (07) se toma por separado.
'''

INCIDENCIAS = '''# Registro de incidencias de fuente y decisiones metodológicas

**Autor:** Chancha Santiago Alex Omar (2024200492K)
**Tema N.º 88:** Restricción financiera y acceso al crédito de la micro y pequeña empresa peruana
**Unidad II, periodo 2026-II**

## 1. Vía API
Se incorporó la vía API (BCRPData) para la tasa mype, de modo que el trabajo usa las dos vías que pide la
consigna escrita para la Unidad II. La API del BCRP es pública y no exige clave.
Limitación: la tasa mype del BCRP es nacional, no departamental. Se armoniza uniéndola al panel por la fecha
(la misma tasa para los 25 departamentos en cada mes) y se declara en el artículo.

## 2. No se encontró el crédito mype por departamento con frecuencia mensual
El temario indica como fuente "SBS: créditos directos por tipo y departamento". Al revisar el portal de la SBS:

| Reporte revisado | Qué contiene | Por qué no sirve para el panel |
|---|---|---|
| B-2349, Estructura de los Créditos Directos por Departamento (banca múltiple) | Porcentaje de cada banco por departamento, todos los tipos de crédito juntos | No separa microempresa ni pequeña empresa |
| Créditos Directos y Depósitos por Oficina (cajas municipales, cajas rurales, financieras) | Crédito total y depósitos por oficina | No separa por tipo de crédito, pero sí es mensual y por departamento |
| CIIF-0001, Reporte de Indicadores de Inclusión Financiera | Indicadores MYPE por departamento | Es semestral y en PDF con gráficos |
| Series Estadísticas (aplicativo web de la SBS) | Crédito por tipo y crédito por zona geográfica, por separado | La descarga exige escribir un captcha, por lo que no puede automatizarse |

**Decisión:** aproximar el crédito mype con el crédito directo de las entidades microfinancieras
(cajas municipales, cajas rurales, empresas financieras y empresas de créditos), que son las entidades
especializadas en microfinanzas. La aproximación se declara en el artículo.
Confirmación del docente: **pendiente**.

## 3. Variables del temario que no se incluyeron
El temario exige como mínimo 4 variables sustantivas de las 6 indicadas para el tema 88. Se usan 4:
crédito mype (aproximado), tasa mype, PBI departamental y población. No se incluyen:
- **Número de deudores:** solo disponible de forma semestral y en PDF con gráficos (CIIF-0001).
- **Morosidad:** no se encontró por departamento y por mes en fuentes oficiales descargables.

**Variable añadida:** depósitos por departamento (SBS), medidos en los mismos archivos que el crédito.
Confirmación del docente: **pendiente**.

## 4. Cobertura de datos
- **Periodo:** enero de 2017 a diciembre de 2024 (96 meses). El PBI departamental del INEI llega solo hasta 2024.
- **Empresas de créditos:** no publican depósitos; la variable de depósitos cubre las otras tres entidades.
- **PBI y población:** anuales, repetidos en los 12 meses de cada año.

## 5. Ética de rastreo
- Solo información pública, sin datos personales (Ley N.º 29733).
- Pausa de 1 segundo entre solicitudes y User-Agent identificable en `01_extraccion_api.py` y `02_scraping_web.py`.
'''

ENV_EXAMPLE = '''# Plantilla de variables de entorno.
# Este proyecto no requiere claves de API: BCRPData (vía 1) es pública,
# y la SBS y el INEI (vía 2) se descargan sin clave.
# Si se añadiera una API con clave, declarar aquí su nombre, sin el valor, por ejemplo:
# NOMBRE_API_KEY=
'''

GITIGNORE = '''.spyproject/
__pycache__/
*.pyc
'''

ARCHIVOS = {"README.md": README, "requirements.txt": REQUIREMENTS,
            "diccionario_variables.md": DICCIONARIO, "incidencias_fuente.md": INCIDENCIAS,
            ".env.example": ENV_EXAMPLE, ".gitignore": GITIGNORE}
for nombre, texto in ARCHIVOS.items():
    with open(os.path.join(BASE, nombre), "w", encoding="utf-8") as f:
        f.write(texto)
    print("Escrito:", nombre)

print("SHA-256 del CSV:", SHA)
print("Python", PY, "|", lista_versiones)
print("Ahora borra este script (generar_documentos.py).")