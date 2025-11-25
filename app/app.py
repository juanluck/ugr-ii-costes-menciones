import streamlit as st
import matplotlib.pyplot as plt

# -----------------------------
# Configuración general: layout intermedio + fuente 20px
# -----------------------------
st.set_page_config(
    page_title="Estimador de Costes (UAG)",
    layout="centered"
)

st.markdown(
    """
    <style>
      /* ===== Tipografía a 20px ===== */
      html, body, [class*="css"]  {
          font-size: 20px !important;
          line-height: 1.33 !important;
      }

      h1 { font-size: 2.4rem !important; }
      h2 { font-size: 2.0rem !important; }
      h3 { font-size: 1.6rem !important; }

      /* ✅ Centrar TODOS los títulos */
      h1, h2, h3 {
          text-align: center !important;
      }

      /* Sidebar intermedia */
      section[data-testid="stSidebar"] * { font-size: 18px !important; }
      section[data-testid="stSidebar"] h1,
      section[data-testid="stSidebar"] h2,
      section[data-testid="stSidebar"] h3 { font-size: 1.35rem !important; }

      /* Métricas intermedias */
      div[data-testid="metric-container"] * { font-size: 19px !important; }

      /* ===== Ancho intermedio ===== */
      .block-container {
          max-width: 1050px !important;
          padding-left: 2.2rem !important;
          padding-right: 2.2rem !important;
      }
    </style>
    """,
    unsafe_allow_html=True
)

# ============================================================
# 0) Título + intro
# ============================================================
st.title("Estimador interactivo de costes del nuevo plan (UAG)")
st.markdown(
    "Esta herramienta calcula la **Carga Docente en Unidades Asignatura-Grupo (UAG)** del plan nuevo "
    "comparándola con el plan actual (**248 UAG**)."
)

# ============================================================
# BARRA LATERAL (reorganizada)
# ============================================================

# 1) Oferta global de optativas
st.sidebar.header("Oferta global de optativas")
O = st.sidebar.number_input(
    "O = optativas globales base (bruto total)",
    min_value=0, max_value=500, value=48, step=1
)

# 2) Tercero - 2º semestre (5 slots)
st.sidebar.header("Tercero – 2º Semestre")

opciones_3_2 = [
    "Obligatoria común",
    "Troncal",
    "Obligatoria no común",
    "Optativa",
]

slots_3_2 = []
for i in range(5):
    sel = st.sidebar.selectbox(
        f"Asignatura {i+1} (3º-2º)",
        options=opciones_3_2,
        index=0,  # por defecto: obligatoria común
        key=f"slot_3_2_{i}"
    )
    slots_3_2.append(sel)

# Contadores derivados
C   = slots_3_2.count("Obligatoria común")
L_T = slots_3_2.count("Troncal")
L_M = slots_3_2.count("Obligatoria no común")
L_O = slots_3_2.count("Optativa")

# 3) Cuarto - 1º semestre (2 slots)
st.sidebar.header("Cuarto – 1er Semestre")

opciones_4_1 = ["Obligatoria no común", "Optativa"]
slots_4_1 = []
for i in range(2):
    sel = st.sidebar.selectbox(
        f"Asignatura {i+1} (4º-1º)",
        options=opciones_4_1,
        index=0,  # por defecto: no común
        key=f"slot_4_1_{i}"
    )
    slots_4_1.append(sel)

X4 = slots_4_1.count("Optativa")  # nº conversiones a optativa en 4º-1º

# ============================================================
# Restricción: huecos obligatorias de mención >= 8
# ============================================================
H_nc = 5 - X4 + L_M
H_mandatory_total = C + H_nc

if H_mandatory_total < 8:
    st.error(
        f"ERROR: Huecos de obligatorias de mención = comunes ({C}) + no comunes ({H_nc}) "
        f"= {H_mandatory_total} < 8.\n\n"
        "Ajusta el reparto en 3º-2º o reduce optativas en 4º-1º."
    )
    st.stop()

# ============================================================
# Cálculos de coste UAG
# ============================================================
COSTE_ACTUAL = 248
troncales_previas = 171
oblig_no_comunes_base_uag = 40  # fijo del bloque base de 4º-1º

coste_3_2 = 6*C + 6*L_T + 8*(L_O + L_M)
coste_nuevo = troncales_previas + oblig_no_comunes_base_uag + O + coste_3_2

delta = coste_nuevo - COSTE_ACTUAL
delta_pct = (delta / COSTE_ACTUAL) * 100

# ============================================================
# Proyección lineal 5 -> 8 menciones
# ============================================================
coste_menciones_actual = COSTE_ACTUAL - troncales_previas
coste_menciones_proy_8 = coste_menciones_actual * (8 / 5)
coste_total_proy_8 = troncales_previas + coste_menciones_proy_8

delta_proy = coste_total_proy_8 - COSTE_ACTUAL
delta_proy_pct = (delta_proy / COSTE_ACTUAL) * 100

# ============================================================
# 1) Visión del plan para el alumno
# ============================================================
st.markdown("---")
st.subheader("Visión del plan para el alumno")

st.markdown(
    """
**Colores:**
- Azul: Troncales de carrera
- Naranja: Obligatorias comunes de mención (3º-2º)
- Verde: Obligatorias de mención no comunes
- Amarillo: Optativas
- Gris: TFG (no computa en UAG)
"""
)

N_TRONCALES_VISUAL = 5

def draw_semester(ax, title, segments, colors):
    left = 0
    for (name, value), color in zip(segments, colors):
        if value > 0:
            ax.barh([0], [value], left=left, color=color, edgecolor="white")
            ax.text(
                left + value/2, 0, f"{name}\n{value}",
                ha="center", va="center", fontsize=12, color="black"
            )
            left += value
    ax.set_xlim(0, max(5, left))
    ax.set_yticks([])
    ax.set_title(title, fontsize=13)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)

# Semestres pre-mención
sem_1_1 = [("Troncales", N_TRONCALES_VISUAL)]
sem_1_2 = [("Troncales", N_TRONCALES_VISUAL)]
sem_2_1 = [("Troncales", N_TRONCALES_VISUAL)]
sem_2_2 = [("Troncales", N_TRONCALES_VISUAL)]
sem_3_1 = [("Troncales", N_TRONCALES_VISUAL)]

# 3º-2º según elecciones
sem_3_2 = [
    ("Troncales", L_T),
    ("Comunes", C),
    ("Optativas", L_O),
    ("Oblig. no común", L_M),
]

# 4º-1º según elecciones
sem_4_1 = [
    ("Oblig. no común", 5 - X4),
    ("Optativas", X4),
]

# 4º-2º fijo
sem_4_2 = [("Optativas", 3), ("TFG", 2)]

blue = "#4C78A8"
orange = "#F58518"
green = "#54A24B"
yellow = "#ECA82C"
gray = "#9D9D9D"

fig3, axes = plt.subplots(4, 2, figsize=(11.2, 8.2))

draw_semester(axes[0, 0], "1º-1º", sem_1_1, [blue])
draw_semester(axes[0, 1], "1º-2º", sem_1_2, [blue])

draw_semester(axes[1, 0], "2º-1º", sem_2_1, [blue])
draw_semester(axes[1, 1], "2º-2º", sem_2_2, [blue])

draw_semester(axes[2, 0], "3º-1º", sem_3_1, [blue])
draw_semester(axes[2, 1], "3º-2º", sem_3_2, [blue, orange, yellow, green])

draw_semester(axes[3, 0], "4º-1º", sem_4_1, [green, yellow])
draw_semester(axes[3, 1], "4º-2º", sem_4_2, [yellow, gray])

plt.tight_layout()
st.pyplot(fig3)

# ============================================================
# 2) Comparativa global de costes
# ============================================================
st.markdown("---")
st.subheader("Comparativa global de costes")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Coste plan actual (UAG)", COSTE_ACTUAL)
with col2:
    st.metric("Coste plan nuevo (UAG)", coste_nuevo)
with col3:
    arrow = "↑" if delta_pct >= 0 else "↓"
    green = "#00a36c"  # verde tipo Streamlit
    st.markdown(
        f"""
        <div style="padding-top: 0.25rem;">
          <div style="font-size: 0.95rem; color: rgba(49,51,63,0.8); font-weight: 600;">
            Diferencia (UAG)
          </div>

          <div style="font-size: 2.1rem; font-weight: 700; line-height: 1.2;">
            {delta}
          </div>

          <div style="display: flex; align-items: baseline; gap: 6px; margin-top: 2px;">
            <span style="color: {green}; font-size: 1.0rem; font-weight: 600;">
              {arrow} {delta_pct:.1f}%
            </span>
            <span style="color: red; font-size: 1.0rem; font-weight: 600;">
              (proy {delta_proy_pct:.1f}%)
            </span>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )



# Argumento sintético de proyección
st.markdown(
    f"""
**Proyección lineal 5→8 menciones:**
Menciones actuales: **248 − 171 = 77 UAG**.
Escalando a 8 menciones: **77 · (8/5) = 123.2 UAG**.
Total proyectado: **171 + 123.2 = {coste_total_proy_8:.1f} UAG**.
"""
)

fig1, ax1 = plt.subplots(figsize=(6.2, 4.2))
ax1.bar(["Plan actual", "Plan nuevo"], [COSTE_ACTUAL, coste_nuevo])

# Línea de proyección (roja, fina, sin leyenda)
ax1.axhline(
    y=coste_total_proy_8,
    linestyle="--",
    linewidth=1,
    color="red"
)

ax1.set_ylabel("UAG", fontsize=14)
ax1.set_title("Coste total: actual vs nuevo", fontsize=16)
ax1.tick_params(axis="both", labelsize=13)
ax1.set_ylim(0, max(coste_nuevo, coste_total_proy_8, COSTE_ACTUAL) * 1.15)

# Texto junto a la línea de proyección
x_right = ax1.get_xlim()[1]
ax1.text(
    x_right,
    coste_total_proy_8,
    f"Proyección 8 menciones ({coste_total_proy_8:.1f} UAG)",
    color="red",
    ha="right",
    va="bottom",
    fontsize=11
)

st.pyplot(fig1)

# ============================================================
# 3) Desglose apilado del plan nuevo
# ============================================================
st.markdown("---")
st.subheader("Desglose apilado del plan nuevo (por tipos de asignatura)")

troncales_total = troncales_previas + 6*L_T
comunes_total = 6*C
oblig_no_comunes_total = oblig_no_comunes_base_uag + 8*L_M - 8*X4
optativas_total = O + 8*L_O + 8*X4

fig2, ax2 = plt.subplots(figsize=(6.2, 4.6))
bottom = 0
ax2.bar(["Plan nuevo"], [troncales_total], bottom=bottom, label="Troncales")
bottom += troncales_total
ax2.bar(["Plan nuevo"], [comunes_total], bottom=bottom, label="Obligatorias comunes")
bottom += comunes_total
ax2.bar(["Plan nuevo"], [oblig_no_comunes_total], bottom=bottom, label="Obligatorias no comunes")
bottom += oblig_no_comunes_total
ax2.bar(["Plan nuevo"], [optativas_total], bottom=bottom, label="Optativas")

# Línea de proyección (roja, fina, sin leyenda)
ax2.axhline(
    y=coste_total_proy_8,
    linestyle="--",
    linewidth=1,
    color="red",
    label="_nolegend_"
)

ax2.set_ylabel("UAG", fontsize=14)
ax2.set_title("Componentes de coste acumuladas por tipo", fontsize=16)
ax2.tick_params(axis="both", labelsize=13)
ax2.set_ylim(0, max(coste_nuevo, coste_total_proy_8) * 1.15)

# Texto junto a la línea de proyección
x_right2 = ax2.get_xlim()[1]
ax2.text(
    x_right2,
    coste_total_proy_8,
    f"Proyección 8 menciones ({coste_total_proy_8:.1f} UAG)",
    color="red",
    ha="right",
    va="bottom",
    fontsize=11
)

# Leyenda solo de barras
ax2.legend(fontsize=11)
st.pyplot(fig2)

# ============================================================
# 4) Ratios por tipo y esperanza de alumnos
# ============================================================
st.markdown("---")
st.subheader("Ratios por tipo y esperanza de alumnos")

H_BASE_OPT = 3
H_opt = H_BASE_OPT + L_O + X4
K = 8

ratio_troncal = 1.0
ratio_comunes = 1.0
ratio_no_comunes = None if H_nc == 0 else (K / H_nc)

G_opt = O + 8*L_O + 8*X4
if H_opt == 0:
    ratio_opt = None
elif G_opt == 0:
    ratio_opt = 0.0
else:
    ratio_opt = G_opt / (5.0 * H_opt)

def esperanza(r):
    if r is None or r == 0:
        return None
    return 30.0 / r

data = [
    ("Troncales", ratio_troncal, esperanza(ratio_troncal)),
    ("Obligatorias comunes", ratio_comunes, esperanza(ratio_comunes)),
    ("Obligatorias no comunes", ratio_no_comunes, esperanza(ratio_no_comunes)),
    ("Optativas (reales)", ratio_opt, esperanza(ratio_opt)),
]

st.write("**Tabla de ratios y alumnos esperados por grupo real:**")
for nombre, r, e in data:
    r_txt = "No definido" if r is None else f"{r:.3f}"
    e_txt = "No definido" if e is None else f"{e:.2f} alumnos/grupo"
    st.write(f"- **{nombre}** → ratio = **{r_txt}**, esperanza = **{e_txt}**")

labels, values = [], []
for nombre, _, e in data:
    if e is not None:
        labels.append(nombre)
        values.append(e)

if values:
    fig4, ax4 = plt.subplots(figsize=(7.6, 4.4))
    ax4.bar(labels, values)
    ax4.set_ylabel("Alumnos esperados/grupo", fontsize=14)
    ax4.set_title("Esperanza de alumnos según ratio", fontsize=16)
    ax4.tick_params(axis="both", labelsize=13)
    plt.xticks(rotation=18, ha="right")
    st.pyplot(fig4)
else:
    st.warning("No hay valores numéricos para graficar.")
