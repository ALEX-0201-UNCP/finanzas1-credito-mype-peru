# Nombres y apellidos: Chancha Santiago Alex Omar
# Código de matrícula: 2024200492K
# Tema N.º 88: Restricción financiera y acceso al crédito de la micro y pequeña empresa peruana
# Fecha de extracción: SBS e INEI 2026-11-25; BCRP 2026-11-29  (datos de /datos_procesados)

# 04_analisis.py
# Genera TODAS las tablas y figuras del artículo a partir del panel procesado.
# Cada fuente aparece en al menos un resultado: SBS (crédito y depósitos), INEI (PBI y población)
# y BCRP-API (tasa mype: tabla 1, tabla 6, figura 6 y modelos de la tabla 5).
# Salidas en /salidas:
#   tabla_01_descriptivos.csv      tabla_02_correlaciones.csv     tabla_03_ranking_departamentos.csv
#   tabla_04_dispersion_anual.csv  tabla_05_modelos_panel.csv     tabla_06_tasas_y_credito_anual.csv
#   fig_01_evolucion_nacional.png  fig_02_lima_vs_resto.png       fig_03_credito_per_capita_2024.png
#   fig_04_dispersion.png          fig_05_coeficientes.png        fig_06_tasa_mype_y_credito.png
#   tabla_07_depositos_credito_departamento.csv  fig_07_credito_pc_2017_vs_2024.png
#   fig_08_depositos_vs_credito.png  fig_09_credito_por_departamento.png  (anexo del artículo)
#   anim_01_depositos_vs_credito.gif  anim_02_ranking_credito_pc.gif

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import statsmodels.formula.api as smf

# ---------------------------------------------------------------------------
# 1. PARÁMETROS
# ---------------------------------------------------------------------------
CODIGO_MATRICULA = "2024200492K"
SEMILLA = 492            # cuatro últimos dígitos de la matrícula (0492); el análisis no usa azar
np.random.seed(SEMILLA)

# Meses con programas de crédito con garantía del Estado (Reactiva Perú, FAE-Mype).
# Se controla con una variable ficticia para que ese salto del crédito no se atribuya a la tasa.
COVID_INICIO, COVID_FIN = "2020-04", "2021-12"
REZAGOS_DK = 6           # rezagos de los errores Driscoll-Kraay (robustez para la tasa nacional)

def obtener_directorio_base():
    try:
        dir_actual = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        dir_actual = os.getcwd()
    if os.path.basename(dir_actual).lower() == "codigo":
        return os.path.dirname(dir_actual)
    return dir_actual

DIR_BASE = obtener_directorio_base()
RUTA_DATOS = os.path.join(DIR_BASE, "datos_procesados", f"datos_procesados_{CODIGO_MATRICULA}.csv")
DIR_SAL = os.path.join(DIR_BASE, "salidas")
os.makedirs(DIR_SAL, exist_ok=True)

plt.rcParams.update({"figure.dpi": 120, "savefig.dpi": 200, "axes.grid": True,
                     "grid.alpha": 0.3, "axes.spines.top": False, "axes.spines.right": False})

def guardar_fig(nombre):
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_SAL, nombre), bbox_inches="tight")
    plt.close()

# ---------------------------------------------------------------------------
# 2. CARGA Y VARIABLES
# ---------------------------------------------------------------------------
df = pd.read_csv(RUTA_DATOS, dtype={"ubigeo": str})
df = df.sort_values(["ubigeo", "fecha"]).reset_index(drop=True)
df["fecha_dt"] = pd.to_datetime(df["fecha"] + "-01")
df["anio"] = df["fecha_dt"].dt.year

# Logaritmos (el crédito, los depósitos, el PBI y la población no tienen ceros en el panel)
df["ln_credito"] = np.log(df["credito_miles_soles"])
df["ln_depositos"] = np.log(df["depositos_miles_soles"])
df["ln_pbi"] = np.log(df["pbi_miles_soles_2007"])
df["ln_poblacion"] = np.log(df["poblacion"])

# Variables per cápita (soles por habitante)
df["depositos_pc"] = df["depositos_miles_soles"] * 1000 / df["poblacion"]
df["pbi_pc"] = df["pbi_miles_soles_2007"] * 1000 / df["poblacion"]

# Tasa mype (BCRP). Se usa con un mes de rezago: la tasa del mes anterior condiciona el crédito
# de este mes, y así se reduce la causalidad inversa (más crédito -> más competencia -> menor tasa).
for t in ["tasa_mype_cmac", "tasa_mype_banca"]:
    df[t + "_l1"] = df.groupby("ubigeo")[t].shift(1)
df["diferencial_cmac_banca"] = df["tasa_mype_cmac"] - df["tasa_mype_banca"]

# Tendencia lineal (1, 2, ..., 96) y ficticia de los programas de garantía estatal
meses = sorted(df["fecha"].unique())
df["tendencia"] = df["fecha"].map({m: i + 1 for i, m in enumerate(meses)})
df["covid"] = df["fecha"].between(COVID_INICIO, COVID_FIN).astype(int)

# PBI per cápita medio del departamento (fijo en el tiempo), centrado en la media de departamentos.
# Sirve para ver si la sensibilidad del crédito a la tasa cambia con el nivel de ingreso del departamento.
pbi_pc_medio = np.log(df.groupby("ubigeo")["pbi_pc"].mean())
df["ln_pbi_pc_medio_c"] = df["ubigeo"].map(pbi_pc_medio - pbi_pc_medio.mean())

print(f"Panel: {len(df)} observaciones | {df['ubigeo'].nunique()} departamentos | "
      f"{df['fecha'].nunique()} meses ({df['fecha'].min()} a {df['fecha'].max()})")
print(f"Meses sin tasa CMAC: {df.drop_duplicates('fecha')['tasa_mype_cmac'].isna().sum()}")

# ---------------------------------------------------------------------------
# 3. TABLA 1: ESTADÍSTICOS DESCRIPTIVOS
#    Las tasas son nacionales: se describen con los 96 meses, no con las 2 400 filas repetidas.
# ---------------------------------------------------------------------------
VARS = ["credito_miles_soles", "depositos_miles_soles", "pbi_miles_soles_2007",
        "poblacion", "credito_per_capita_soles"]
STATS = ["count", "mean", "std", "min", "median", "max"]
desc_panel = df[VARS].agg(STATS).T
nac_mes = df.drop_duplicates("fecha").set_index("fecha")
desc_tasas = nac_mes[["tasa_mype_cmac", "tasa_mype_banca", "diferencial_cmac_banca"]].agg(STATS).T
desc = pd.concat([desc_panel, desc_tasas]).round(2)
desc["nivel"] = ["departamento-mes"] * len(VARS) + ["nacional-mes"] * 3
desc.to_csv(os.path.join(DIR_SAL, "tabla_01_descriptivos.csv"), encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# 4. TABLA 2: CORRELACIONES (logaritmos; la tasa en niveles, % TEA)
# ---------------------------------------------------------------------------
corr = df[["ln_credito", "ln_depositos", "ln_pbi", "ln_poblacion", "tasa_mype_cmac"]].corr().round(3)
corr.to_csv(os.path.join(DIR_SAL, "tabla_02_correlaciones.csv"), encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# 5. TABLA 3: RANKING Y CRECIMIENTO POR DEPARTAMENTO
# ---------------------------------------------------------------------------
f0, f1 = df["fecha"].min(), df["fecha"].max()
a = df[df["fecha"] == f0].set_index("departamento")
b = df[df["fecha"] == f1].set_index("departamento")
anios = (df["fecha_dt"].max() - df["fecha_dt"].min()).days / 365.25
rank = pd.DataFrame({
    "credito_inicial_miles": a["credito_miles_soles"],
    "credito_final_miles": b["credito_miles_soles"],
    "crecimiento_total_pct": ((b["credito_miles_soles"] / a["credito_miles_soles"] - 1) * 100),
    "crecimiento_anual_pct": ((b["credito_miles_soles"] / a["credito_miles_soles"]) ** (1 / anios) - 1) * 100,
    "credito_per_capita_final": b["credito_per_capita_soles"],
}).round(2).sort_values("credito_per_capita_final", ascending=False)
rank["puesto_per_capita"] = range(1, len(rank) + 1)
rank.to_csv(os.path.join(DIR_SAL, "tabla_03_ranking_departamentos.csv"), encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# 6. TABLA 4: DISPERSIÓN ANUAL DEL CRÉDITO PER CÁPITA (coef. de variación entre departamentos)
# ---------------------------------------------------------------------------
disp = (df.groupby(["anio", "ubigeo"])["credito_per_capita_soles"].mean().groupby("anio")
          .agg(media="mean", desviacion="std")
          .assign(coef_variacion=lambda x: x["desviacion"] / x["media"]).round(4))
disp.to_csv(os.path.join(DIR_SAL, "tabla_04_dispersion_anual.csv"), encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# 7. TABLA 6: TASA MYPE Y CRÉDITO NACIONAL POR AÑO
#    Tasas: promedio de los 12 meses. Crédito: saldo de diciembre y su crecimiento frente a diciembre previo.
# ---------------------------------------------------------------------------
nac = df.groupby("fecha_dt")[["credito_miles_soles", "depositos_miles_soles"]].sum()
nac = nac.join(nac_mes.set_index(pd.to_datetime(nac_mes.index + "-01"))[["tasa_mype_cmac", "tasa_mype_banca"]])
nac["crec_interanual_pct"] = nac["credito_miles_soles"].pct_change(12) * 100
anual = nac.groupby(nac.index.year).agg(
    tasa_cmac_promedio=("tasa_mype_cmac", "mean"),
    tasa_banca_promedio=("tasa_mype_banca", "mean"),
    credito_dic_millones=("credito_miles_soles", "last"))
anual["diferencial_cmac_banca"] = anual["tasa_cmac_promedio"] - anual["tasa_banca_promedio"]
anual["credito_dic_millones"] = anual["credito_dic_millones"] / 1000
anual["crec_credito_dic_pct"] = anual["credito_dic_millones"].pct_change() * 100
anual.index.name = "anio"
anual.round(2).to_csv(os.path.join(DIR_SAL, "tabla_06_tasas_y_credito_anual.csv"), encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# 8. FIGURAS 1 A 4 y 6
# ---------------------------------------------------------------------------
# Fig. 1: evolución nacional del crédito y de los depósitos
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(nac.index, nac["credito_miles_soles"] / 1e6, label="Crédito", lw=2)
ax.plot(nac.index, nac["depositos_miles_soles"] / 1e6, label="Depósitos", lw=2)
ax.set_ylabel("Miles de millones de soles")
ax.set_title("Crédito y depósitos de las entidades microfinancieras, 2017-2024")
ax.legend()
guardar_fig("fig_01_evolucion_nacional.png")

# Fig. 2: Lima frente al resto (índice, enero 2017 = 100)
df["es_lima"] = np.where(df["ubigeo"] == "15", "Lima", "Resto del país")
g = df.groupby(["fecha_dt", "es_lima"])["credito_miles_soles"].sum().unstack()
g = g / g.iloc[0] * 100
fig, ax = plt.subplots(figsize=(8, 4.2))
g.plot(ax=ax, lw=2)
ax.set_ylabel("Índice (enero 2017 = 100)")
ax.set_xlabel("")
ax.set_title("Crecimiento del crédito: Lima y resto del país")
guardar_fig("fig_02_lima_vs_resto.png")

# Fig. 3: crédito per cápita por departamento, último mes
orden = rank["credito_per_capita_final"].sort_values()
fig, ax = plt.subplots(figsize=(7, 7))
ax.barh(orden.index, orden.values)
ax.set_xlabel("Soles por habitante")
ax.set_title(f"Crédito microfinanciero per cápita por departamento ({f1})")
ax.grid(axis="y", alpha=0)
guardar_fig("fig_03_credito_per_capita_2024.png")

# Fig. 4: dispersión (coeficiente de variación) del crédito per cápita
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(disp.index, disp["coef_variacion"], marker="o", lw=2)
ax.set_ylabel("Coeficiente de variación")
ax.set_title("Dispersión del crédito per cápita entre departamentos")
guardar_fig("fig_04_dispersion.png")

# Fig. 6: tasa mype (BCRP) y crecimiento del crédito (SBS), en dos paneles con su propio eje
# (no se usa doble eje: son magnitudes distintas). La franja gris marca los meses COVID_INICIO-COVID_FIN.
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
ax1.plot(nac.index, nac["tasa_mype_cmac"], lw=2, label="Cajas municipales")
ax1.plot(nac.index, nac["tasa_mype_banca"], lw=2, label="Banca múltiple")
ax1.set_ylabel("% TEA")
ax1.set_title("a) Tasa activa mype en moneda nacional (BCRP)")
ax1.legend()
ax2.plot(nac.index, nac["crec_interanual_pct"], lw=2, color="tab:green")
ax2.axhline(0, color="gray", lw=1)
ax2.set_ylabel("% interanual")
ax2.set_title("b) Crecimiento del crédito microfinanciero nacional (SBS)")
for ax in (ax1, ax2):
    ax.axvspan(pd.Timestamp(COVID_INICIO + "-01"), pd.Timestamp(COVID_FIN + "-01") + pd.offsets.MonthEnd(0),
               color="gray", alpha=0.12)
guardar_fig("fig_06_tasa_mype_y_credito.png")

# ---------------------------------------------------------------------------
# 9. MODELOS DE PANEL
#    Errores estándar agrupados por departamento. Como la tasa es la misma para todos los
#    departamentos en un mes, también se calcula su p-valor con errores Driscoll-Kraay
#    (robustos a shocks comunes entre departamentos y a autocorrelación).
#    OJO: con efectos fijos de MES la tasa nacional desaparece (es colineal con esos efectos);
#    por eso los modelos con tasa usan tendencia + ficticia COVID, y el modelo (4) usa la interacción.
# ---------------------------------------------------------------------------
def estimar(formula, datos, nombre):
    d = datos.dropna(subset=[v for v in ["tasa_mype_cmac_l1", "tasa_mype_banca_l1"] if v in formula])
    m = smf.ols(formula, data=d).fit(cov_type="cluster", cov_kwds={"groups": d["ubigeo"]})
    m.datos_usados = d
    print(f"{nombre}: N = {int(m.nobs)} | R2 = {m.rsquared:.3f}")
    return m

def pvalor_dk(m, var):
    """p-valor Driscoll-Kraay del coeficiente 'var' (mismo modelo, otra matriz de varianzas)."""
    d = m.datos_usados
    dk = smf.ols(m.model.formula, data=d).fit(
        cov_type="nw-groupsum", cov_kwds={"time": d["tendencia"].astype(int).values, "maxlags": REZAGOS_DK})
    return dk.pvalues[var]

BASE = "ln_credito ~ ln_depositos + ln_pbi + ln_poblacion"
CONTROLES_T = " + tendencia + covid + C(ubigeo)"
sin_lima = df[df["ubigeo"] != "15"]
modelos = {
    "(1) MCO agrupado": estimar(BASE + " + tasa_mype_cmac_l1", df, "(1)"),
    "(2) EF depto. + tendencia": estimar(BASE + " + tasa_mype_cmac_l1" + CONTROLES_T, df, "(2)"),
    "(3) EF depto. y mes": estimar(BASE + " + C(ubigeo) + C(fecha)", df, "(3)"),
    "(4) Interacción tasa x ingreso": estimar(BASE + " + tasa_mype_cmac_l1:ln_pbi_pc_medio_c + C(ubigeo) + C(fecha)", df, "(4)"),
    "(5) Sin Lima": estimar(BASE + " + tasa_mype_cmac_l1" + CONTROLES_T, sin_lima, "(5)"),
    "(6) Tasa de la banca": estimar(BASE + " + tasa_mype_banca_l1" + CONTROLES_T, df, "(6)"),
}

def estrellas(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""

NOMBRES_VAR = {"ln_depositos": "ln(Depósitos)", "ln_pbi": "ln(PBI departamental)",
               "ln_poblacion": "ln(Población)",
               "tasa_mype_cmac_l1": "Tasa mype CMAC (t-1)",
               "tasa_mype_banca_l1": "Tasa mype banca (t-1)",
               "tasa_mype_cmac_l1:ln_pbi_pc_medio_c": "Tasa CMAC (t-1) x ln(PBI pc medio)",
               "covid": "Ficticia garantía estatal"}
filas = []
for var, etiqueta in NOMBRES_VAR.items():
    fila_c, fila_e = {"Variable": etiqueta}, {"Variable": ""}
    for nom, m in modelos.items():
        if var in m.params.index:
            fila_c[nom] = f"{m.params[var]:.3f}{estrellas(m.pvalues[var])}"
            fila_e[nom] = f"({m.bse[var]:.3f})"
        else:
            fila_c[nom], fila_e[nom] = "", ""
    filas += [fila_c, fila_e]
fila_dk = {"Variable": "p-valor de la tasa, Driscoll-Kraay"}
for nom, m in modelos.items():
    var = next((v for v in m.params.index if v.startswith("tasa_")), None)
    fila_dk[nom] = f"{pvalor_dk(m, var):.3f}" if var else ""
filas.append(fila_dk)
filas.append({"Variable": "Observaciones", **{n: int(m.nobs) for n, m in modelos.items()}})
filas.append({"Variable": "R2", **{n: round(m.rsquared, 3) for n, m in modelos.items()}})
filas.append({"Variable": "EF departamento", **{n: ("Sí" if "ubigeo" in m.model.formula else "No") for n, m in modelos.items()}})
filas.append({"Variable": "EF mes", **{n: ("Sí" if "C(fecha)" in m.model.formula else "No") for n, m in modelos.items()}})
filas.append({"Variable": "Tendencia y ficticia COVID", **{n: ("Sí" if "tendencia" in m.model.formula else "No") for n, m in modelos.items()}})
tabla_modelos = pd.DataFrame(filas)
tabla_modelos.to_csv(os.path.join(DIR_SAL, "tabla_05_modelos_panel.csv"), index=False, encoding="utf-8-sig")

# Fig. 5: coeficientes del modelo (2) con intervalo de confianza al 95 %
# Depósitos, PBI y población son elasticidades; la tasa es semielasticidad (cambio en ln por 1 punto de TEA).
m2 = modelos["(2) EF depto. + tendencia"]
vars2 = ["ln_depositos", "ln_pbi", "ln_poblacion", "tasa_mype_cmac_l1"]
ic = m2.conf_int().loc[vars2]
fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.errorbar(m2.params[vars2], range(len(vars2)),
            xerr=[m2.params[vars2] - ic[0], ic[1] - m2.params[vars2]], fmt="o", capsize=4)
ax.axvline(0, color="gray", lw=1)
ax.set_yticks(range(len(vars2)))
ax.set_yticklabels([NOMBRES_VAR[v] for v in vars2])
ax.set_xlabel("Coeficiente e IC 95 %")
ax.set_title("Determinantes del crédito: modelo (2), EF de departamento")
guardar_fig("fig_05_coeficientes.png")

print("\n=== TABLA DE MODELOS ===")
print(tabla_modelos.to_string(index=False))
b_tasa = m2.params["tasa_mype_cmac_l1"]
print(f"\nLectura del modelo (2): 1 punto más de TEA en el mes previo se asocia con "
      f"{(np.exp(b_tasa) - 1) * 100:.2f} % de variación del crédito.")
print("Listo: tablas y figuras guardadas en", DIR_SAL)

# ---------------------------------------------------------------------------
# 9b. MATERIAL COMPLEMENTARIO PARA EL ANEXO DEL ARTÍCULO
#     tabla_07_depositos_credito_departamento.csv
#     fig_07_credito_pc_2017_vs_2024.png
#     fig_08_depositos_vs_credito.png
#     fig_09_credito_por_departamento.png
# ---------------------------------------------------------------------------
# Tabla 7: depósitos sobre crédito y participación de cada departamento, enero 2017 y diciembre 2024
t7 = pd.DataFrame({
    "dep_sobre_credito_ene2017": a["depositos_miles_soles"] / a["credito_miles_soles"],
    "dep_sobre_credito_dic2024": b["depositos_miles_soles"] / b["credito_miles_soles"],
    "participacion_credito_ene2017_pct": a["credito_miles_soles"] / a["credito_miles_soles"].sum() * 100,
    "participacion_credito_dic2024_pct": b["credito_miles_soles"] / b["credito_miles_soles"].sum() * 100,
    "credito_pc_ene2017": a["credito_per_capita_soles"],
    "credito_pc_dic2024": b["credito_per_capita_soles"],
}).round(2).sort_values("dep_sobre_credito_dic2024", ascending=False)
t7.index.name = "departamento"
t7.to_csv(os.path.join(DIR_SAL, "tabla_07_depositos_credito_departamento.csv"), encoding="utf-8-sig")

# Fig. 7: crédito per cápita al inicio y al final del periodo (una fila por departamento)
o7 = t7.sort_values("credito_pc_dic2024")
fig, ax = plt.subplots(figsize=(7, 7.5))
y = range(len(o7))
ax.hlines(y, o7["credito_pc_ene2017"], o7["credito_pc_dic2024"], color="lightgray", lw=2)
ax.plot(o7["credito_pc_ene2017"], y, "o", ms=6, label=f"Enero {f0[:4]}")
ax.plot(o7["credito_pc_dic2024"], y, "s", ms=6, label=f"Diciembre {f1[:4]}")
ax.set_yticks(list(y))
ax.set_yticklabels(o7.index)
ax.set_xlabel("Soles por habitante")
ax.set_title("Crédito microfinanciero per cápita: inicio y final del periodo")
ax.grid(axis="y", alpha=0)
ax.legend(loc="lower right")
guardar_fig("fig_07_credito_pc_2017_vs_2024.png")

# Fig. 8: relación entre depósitos y crédito (todas las observaciones, escala logarítmica)
fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(df["depositos_miles_soles"] / 1000, df["credito_miles_soles"] / 1000, s=6, alpha=0.25, color="gray",
           label="Departamento-mes")
ax.scatter(b["depositos_miles_soles"] / 1000, b["credito_miles_soles"] / 1000, s=28, label=f"Diciembre {f1[:4]}")
for dpto in ["Lima", "Arequipa", "Madre de Dios", "Loreto", "Callao", "Tumbes"]:
    ax.annotate(dpto, (b.loc[dpto, "depositos_miles_soles"] / 1000, b.loc[dpto, "credito_miles_soles"] / 1000),
                xytext=(4, 4), textcoords="offset points", fontsize=8)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("Depósitos (millones de soles, escala log.)")
ax.set_ylabel("Crédito (millones de soles, escala log.)")
ax.set_title("Depósitos y crédito de las entidades microfinancieras por departamento")
ax.legend(loc="lower right")
guardar_fig("fig_08_depositos_vs_credito.png")

# Fig. 9: índice del crédito de cada departamento (enero 2017 = 100), un panel por departamento
idx = df.pivot(index="fecha_dt", columns="departamento", values="credito_miles_soles")
idx = idx / idx.iloc[0] * 100
orden9 = idx.iloc[-1].sort_values(ascending=False).index
fig, axes = plt.subplots(5, 5, figsize=(10, 9), sharex=True, sharey=True)
for ax, dpto in zip(axes.flat, orden9):
    ax.plot(idx.index, idx[dpto], lw=1.5)
    ax.axhline(100, color="gray", lw=0.8)
    ax.set_title(dpto, fontsize=9)
    ax.tick_params(labelsize=7)
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
fig.suptitle("Índice del crédito microfinanciero por departamento (enero 2017 = 100)")
guardar_fig("fig_09_credito_por_departamento.png")
print("Material del anexo guardado en", DIR_SAL)

# ---------------------------------------------------------------------------
# 10. ANIMACIONES (GIF) PARA LA EXPOSICIÓN
#    anim_01_depositos_vs_credito.gif : cada burbuja es un departamento; recorre los 96 meses
#    anim_02_ranking_credito_pc.gif   : ranking del crédito per cápita mes a mes
#    Poner GENERAR_ANIMACIONES = False si solo se quieren tablas y figuras (es más rápido).
# ---------------------------------------------------------------------------
GENERAR_ANIMACIONES = True
FPS = 8

if GENERAR_ANIMACIONES:
    from matplotlib.animation import FuncAnimation, PillowWriter
    meses = sorted(df["fecha"].unique())
    por_mes = {m: d.set_index("departamento") for m, d in df.groupby("fecha")}
    deptos = sorted(df["departamento"].unique())
    lim_x = (df["depositos_pc"].min() * 0.85, df["depositos_pc"].max() * 1.15)
    lim_y = (df["credito_per_capita_soles"].min() * 0.85, df["credito_per_capita_soles"].max() * 1.15)

    # --- Animación 1: depósitos per cápita (x) vs crédito per cápita (y), tamaño = población
    fig, ax = plt.subplots(figsize=(8.5, 6))
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(lim_x); ax.set_ylim(lim_y)
    ax.set_xlabel("Depósitos per cápita (soles por habitante, escala log)")
    ax.set_ylabel("Crédito per cápita (soles por habitante, escala log)")
    ax.set_title("Depósitos y crédito microfinanciero por departamento")
    reloj = ax.text(0.97, 0.05, "", transform=ax.transAxes, ha="right", fontsize=26,
                    color="gray", alpha=0.6)
    d0 = por_mes[meses[0]].loc[deptos]
    puntos = ax.scatter(d0["depositos_pc"], d0["credito_per_capita_soles"],
                        s=d0["poblacion"] / 12000, alpha=0.6, edgecolor="k")
    etiquetas = [ax.text(0, 0, d, fontsize=7) for d in deptos]

    def actualizar_1(i):
        d = por_mes[meses[i]].loc[deptos]
        puntos.set_offsets(np.c_[d["depositos_pc"], d["credito_per_capita_soles"]])
        puntos.set_sizes(d["poblacion"] / 12000)
        for t, (_, fila) in zip(etiquetas, d.iterrows()):
            t.set_position((fila["depositos_pc"] * 1.02, fila["credito_per_capita_soles"] * 1.02))
        reloj.set_text(meses[i])
        return [puntos, reloj] + etiquetas

    FuncAnimation(fig, actualizar_1, frames=len(meses), blit=False).save(
        os.path.join(DIR_SAL, "anim_01_depositos_vs_credito.gif"), writer=PillowWriter(fps=FPS))
    plt.close(fig)

    # --- Animación 2: ranking del crédito per cápita
    fig, ax = plt.subplots(figsize=(7.5, 8))
    maximo = df["credito_per_capita_soles"].max() * 1.08

    def actualizar_2(i):
        ax.clear()
        d = por_mes[meses[i]]["credito_per_capita_soles"].sort_values()
        colores = ["tab:red" if n == "Junín" else "tab:blue" for n in d.index]   # resalta Junín
        ax.barh(d.index, d.values, color=colores)
        ax.set_xlim(0, maximo)
        ax.set_xlabel("Soles por habitante")
        ax.set_title("Crédito microfinanciero per cápita por departamento")
        ax.text(0.97, 0.05, meses[i], transform=ax.transAxes, ha="right", fontsize=26, color="gray", alpha=0.6)
        ax.grid(axis="y", alpha=0)

    FuncAnimation(fig, actualizar_2, frames=len(meses), blit=False).save(
        os.path.join(DIR_SAL, "anim_02_ranking_credito_pc.gif"), writer=PillowWriter(fps=FPS))
    plt.close(fig)
    print("Animaciones guardadas en", DIR_SAL)
    