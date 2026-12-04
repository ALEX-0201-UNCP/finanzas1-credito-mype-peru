# Registro de incidencias de fuente y decisiones metodológicas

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
Indicación del docente: en clase de la Unidad II, el docente indicó buscar alternativas justificadas cuando los datos no existan en la forma requerida. Esta aproximación se justifica en el artículo (secciones Variables y Limitaciones) con el dato de COPEME (2026): alrededor del 80 % de la cartera de las entidades microfinancieras corresponde a créditos a pequeña y microempresa.

## 3. Variables del temario que no se incluyeron
El temario exige como mínimo 4 variables sustantivas de las 6 indicadas para el tema 88. Se usan 4:
crédito mype (aproximado), tasa mype, PBI departamental y población. No se incluyen:
- **Número de deudores:** solo disponible de forma semestral y en PDF con gráficos (CIIF-0001).
- **Morosidad:** no se encontró por departamento y por mes en fuentes oficiales descargables.

**Variable añadida:** depósitos por departamento (SBS), medidos en los mismos archivos que el crédito.
Indicación del docente: en clase de la Unidad II, el docente indicó buscar alternativas justificadas. Los depósitos se incluyen como variable adicional porque provienen de los mismos reportes de la SBS y miden la captación local de ahorro.

## 4. Cobertura de datos
- **Periodo:** enero de 2017 a diciembre de 2024 (96 meses). El PBI departamental del INEI llega solo hasta 2024.
- **Empresas de créditos:** no publican depósitos; la variable de depósitos cubre las otras tres entidades.
- **PBI y población:** anuales, repetidos en los 12 meses de cada año.

## 5. Ética de rastreo
- Solo información pública, sin datos personales (Ley N.º 29733).
- Pausa de 1 segundo entre solicitudes y User-Agent identificable en `01_extraccion_api.py` y `02_scraping_web.py`.


## 6. Rangos de fechas en log_ejecucion.txt
- Las primeras corridas del script 02 (24 y 25 de noviembre de 2026) usaron rangos distintos al final
  (desde 2018-01 o 2017-01 hasta 2025-12); por eso `log_ejecucion.txt` registra descargas de 2025.
- Después la fecha de corte se fijó en `FECHA_CORTE = "2024-12"`, porque el PBI departamental del INEI
  solo llega a 2024, y los archivos de 2025 se retiraron de `/datos_crudos`.
- El log se conserva completo, sin editar, como registro de todas las extracciones.
