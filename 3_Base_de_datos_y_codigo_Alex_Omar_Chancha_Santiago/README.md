# Restricción financiera y acceso al crédito de la micro y pequeña empresa peruana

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
| SBS | Créditos directos y depósitos por oficina, Cajas Municipales (`C-1234`) | XLS mensual | `https://intranet2.sbs.gob.pe/estadistica/financiera/{año}/{Mes}/C-1234-{mes}{año}.XLS` |
| SBS | Íd., Cajas Rurales (`C-2234`) | XLS mensual | `.../C-2234-{mes}{año}.XLS` |
| SBS | Íd., Empresas Financieras (`B-3241`) | XLS mensual | `.../B-3241-{mes}{año}.XLS` |
| SBS | Créditos directos por oficina, Empresas de Créditos (`C-4228`) | XLS mensual | `.../C-4228-{mes}{año}.XLS` |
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
- Python 3.12.11 (entorno de Spyder 6).
- pandas 3.0.5, numpy 2.5.2, requests 2.34.2, openpyxl 3.1.5, xlrd 2.0.2, pdfplumber 0.11.11, pillow 13.0.0, statsmodels 0.15.0, matplotlib 3.10.9, scipy 1.18.0.
- No se requieren claves de API (BCRPData es pública).

## Verificación de integridad
- Archivo: `datos_procesados/datos_procesados_2024200492K.csv`
- **SHA-256:** `1234bcb15d2f1f0f68abefedbf25fbc717e8225ef84a52a42ea21a9787cf93b4`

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
