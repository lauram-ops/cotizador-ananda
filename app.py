# -*- coding: utf-8 -*-
"""
Cotizador de preventa · Ananda Kino
-----------------------------------
App de una sola pantalla para que los asesores generen cotizaciones
en PDF durante la cita. Corre en Streamlit Community Cloud.

Estructura del repositorio esperada:
    app.py              (este archivo)
    requirements.txt
    logo.png            (logo de Ananda, fondo transparente)
"""

import base64
from datetime import date, datetime

import streamlit as st
from fpdf import FPDF

with open("logo.png", "rb") as _f:
    LOGO_B64 = base64.b64encode(_f.read()).decode("ascii")

# ==============================================================================
# CONFIGURACIÓN DE PÁGINA
# ==============================================================================
st.set_page_config(page_title="Ananda Kino | Cotizador de preventa", page_icon="🏠", layout="wide")

# Paleta tomada del logo de Ananda
BRAND = "#4D6D80"       # botones / acentos
LOGO_C = "#658597"      # línea del logo
SOFT = "#E9F0F3"        # fondo de tarjetas
INK = "#16232C"
MUTED = "#5C6D78"
LINE = "#DDE5EA"
BAD = "#B3261E"

st.markdown(f"""
<style>
.stApp {{ background: #F3F6F8; }}
.badge-lista {{
    display:inline-block; background:{BRAND}; color:#fff; font-weight:800;
    font-size:15px; letter-spacing:.5px; padding:5px 14px; border-radius:8px;
}}
.doc-card {{
    background:#fff; border-radius:12px; padding:26px 30px; border:1px solid {LINE};
}}
.doc-head {{
    display:flex; justify-content:space-between; align-items:center;
    border-bottom:2px solid {LOGO_C}; padding-bottom:14px; margin-bottom:16px; flex-wrap:wrap; gap:10px;
}}
.kind {{ font-size:12px; font-weight:700; letter-spacing:1px; text-transform:uppercase; text-align:right; color:{INK}; }}
.sub {{ font-size:12px; color:{MUTED}; text-align:right; margin-top:4px; }}
.meta-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin-bottom:16px; }}
.meta-k {{ font-size:11px; text-transform:uppercase; letter-spacing:.8px; color:{MUTED}; }}
.meta-v {{ font-weight:600; color:{INK}; }}
.house-box {{ background:{SOFT}; border-radius:10px; padding:14px 16px; margin-bottom:16px; }}
.house-t {{ font-weight:700; color:{INK}; }}
.house-s {{ font-size:13px; color:{MUTED}; margin-top:3px; }}
table.eco {{ width:100%; border-collapse:collapse; margin-bottom:18px; }}
table.eco td {{ padding:10px 6px; border-bottom:1px solid {LINE}; vertical-align:top; color:{INK}; }}
table.eco td:last-child {{ text-align:right; font-weight:600; white-space:nowrap; }}
table.eco tr.final td {{ background:{SOFT}; font-weight:800; font-size:16px; }}
table.eco .small {{ display:block; font-size:12px; color:{MUTED}; font-weight:400; }}
.disc {{ color:{BAD}; }}
h3.sect {{ font-size:13px; text-transform:uppercase; letter-spacing:1px; color:{BRAND}; margin-bottom:6px; }}
.pays-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin-bottom:18px; }}
.pay-item {{ display:flex; justify-content:space-between; font-size:13px; border:1px solid {LINE}; border-radius:6px; padding:6px 10px; }}
.pay-item span:first-child {{ color:{MUTED}; }}
.fine {{ font-size:12px; color:{MUTED}; margin-top:14px; border-top:1px solid {LINE}; padding-top:10px; }}
.push-note {{ background:{BRAND}; color:#fff; border-radius:8px; padding:12px 14px; font-size:14px; margin-bottom:10px; }}
.warn-note {{ background:#FFF3DC; color:#8A5300; border-radius:8px; padding:10px 14px; font-size:13px; margin-bottom:10px; }}
.info-note {{ background:{SOFT}; color:{MUTED}; border-radius:8px; padding:10px 14px; font-size:13px; margin-bottom:10px; }}
.tip-note {{ background:{SOFT}; color:{INK}; border-left:4px solid {BRAND}; border-radius:8px; padding:10px 14px; font-size:14px; margin-bottom:10px; }}
table.tier {{ width:100%; border-collapse:collapse; font-size:12px; text-align:center; }}
table.tier th, table.tier td {{ padding:4px 2px; border-bottom:1px solid {LINE}; color:{INK}; }}
table.tier th {{ color:{MUTED}; font-weight:600; }}
table.tier tr.cur-row td {{ background:{SOFT}; }}
table.tier td.cur {{ background:{BRAND}; color:#fff; font-weight:700; border-radius:4px; }}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# DATOS DEL PROYECTO — LISTA DE PRECIOS 2 (TEMPORAL: excepción lote 24; la vigente es la Lista 3)
# ==============================================================================
# desplante = m² de planta baja del prototipo (Memorándum Ananda): A = 82.04, C = 74.12
# patio = privativo - desplante
GRUPOS = [
    # (desde, hasta, priv, terreno, constr, precio, activo, desplante)
    (1,  4,  147, 239.32, 128.8, 3518249, False, 82.04),
    (5,  11, 161, 262.11, 128.8, 3518249, False, 82.04),
    (23, 29, 161, 262.11, 128.8, 3518249, True,  82.04),
    (30, 33, 147, 239.32, 128.8, 3460569, True,  82.04),
    (34, 37, 133, 216.53, 120.8, 3299724, True,  74.12),
    (38, 44, 161, 262.11, 128.8, 3518249, True,  82.04),
]
VENDIDOS = {23, 26, 29, 33, 37, 44}  # 24 liberado temporalmente (se vendió a Lista 2)

# La lista cambia cada 3 ventas; la siguiente lista sube 3% sobre la actual.
VENDIDOS_AL_INICIO_DE_LISTA = 4   # TEMPORAL: hace que el lote 24 cuente como la 6ª venta (aviso '1 venta más')
VENTAS_POR_LISTA = 3
INCREMENTO_SIGUIENTE = 1.03
LISTA_TXT = "Lista de precios 2 (diciembre 2026)"
LISTA_BADGE = "LISTA 2 · DIC 2026"

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def entrega_de(n):
    if 23 <= n <= 33:
        return {"txt": "septiembre 2027", "y": 2027, "m": 9}
    if (34 <= n <= 44) or (1 <= n <= 11):
        return {"txt": "marzo 2028", "y": 2028, "m": 3}
    return {"txt": "septiembre 2028", "y": 2028, "m": 9}


LOTES = {}
for desde, hasta, priv, terreno, constr, precio, activo, desplante in GRUPOS:
    for n in range(desde, hasta + 1):
        LOTES[n] = {
            "n": n, "priv": priv, "terreno": terreno, "constr": constr,
            "patio": round(priv - desplante, 2), "precio": precio, "activo": activo,
            "vendido": n in VENDIDOS, "entrega": entrega_de(n),
        }

# Descuento (%) por tramo de enganche (fila) y plazo en meses (índice 0 = 1 mes).
# A mayor enganche, mayor descuento Y más meses disponibles: la longitud de cada
# fila es el plazo máximo con beneficio para ese tramo.
# Enganches intermedios (ej. 22%, 37%) aplican el tramo inferior inmediato.
# Enganche mínimo: 15%.
TIERS = [95, 90, 80, 70, 60, 50, 40, 30, 25, 20, 15]  # de mayor a menor
MATRIZ = {
    95: [10.5, 10.5, 10.5, 10, 9.5, 9, 8.5, 8, 7.5, 7, 6.75, 6.5, 6.25],
    90: [9.5, 9.5, 9.5, 9, 8.5, 8, 7.5, 7, 6.5, 6, 5.75, 5.5, 5.25],
    80: [8.5, 8.5, 8.5, 8, 7.5, 7, 6.5, 6, 5.5, 5, 4.75, 4.5, 4.25],
    70: [7.5, 7.5, 7.5, 7, 6.5, 6, 5.5, 5, 4.5, 4, 3.75, 3.5, 3.25],
    60: [6.5, 6.5, 6.5, 6, 5.5, 5, 4.5, 4, 3.5, 3, 2.75, 2.5, 2.25],
    50: [5.5, 5.5, 5.5, 5, 4.5, 4, 3.5, 3, 2.5, 2, 1.75, 1.5, 1.25],
    40: [4.5, 4.5, 4.5, 4, 3.5, 3, 2.5, 2, 1.5, 1, 0.75, 0.5, 0.25],
    30: [3.5, 3.5, 3.5, 3, 2.5, 2, 1.5, 1, 0.5],
    25: [2.5, 2.5, 2.5, 2, 1.5, 1, 0.5],
    20: [2, 2, 2, 1.5, 1, 0.5],
    15: [1.5, 1.5, 1.5, 1, 0.5],
}
ENGANCHE_MIN = 15
PLAZO_MAX = 13

ACABADOS_TXT = ("Se entrega con pisos, closets, carpintería de cocina con barra de granito, "
                "horno, campana, parrilla eléctrica y cancelería.")

# Estancia (Prototipo B, Memorándum Ananda): agrega recámara/estancia en planta alta.
# Solo disponible para lotes de 161 y 147 m² privativos (no para los de 133 m², lotes 34-37).
ESTANCIA_PRECIO = 450000
ESTANCIA_CONSTR_EXTRA = 18.15  # 146.95 - 128.80 m² (planta baja / patio no cambian)


def money(n):
    return "${:,.0f}".format(n)


def pct_txt(p):
    return f"{p:g}%"


def m2_txt(n):
    return f"{n:g} m²"


def fecha_larga(d):
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def pct_fmt(p):
    """Porcentaje con hasta 2 decimales, sin ceros sobrantes (23.47, 30, 22.5)."""
    return f"{p:.2f}".rstrip("0").rstrip(".")


def tramo_de(enganche_pct):
    """Enganches intermedios aplican el beneficio del tramo inferior inmediato."""
    aplicables = [t for t in TIERS if t <= enganche_pct]
    return max(aplicables) if aplicables else None


def plazo_max_tramo(tramo):
    return len(MATRIZ[tramo])


def descuento_de(tramo, plazo):
    """% de descuento del tramo para ese plazo (None si el plazo excede la fila)."""
    fila = MATRIZ.get(tramo, [])
    return fila[plazo - 1] if 1 <= plazo <= len(fila) else None


def precio_final_de(lista, tramo, plazo):
    d = descuento_de(tramo, plazo) or 0.0
    return lista - round(lista * d / 100)


def tramo_por_monto(monto, lista, plazo):
    """Tramo más alto que el monto en pesos alcanza para ese plazo.

    El % de enganche se mide sobre el precio final (ya con descuento), y el
    descuento depende del tramo; por eso se prueba cada tramo de mayor a menor.
    """
    for t in TIERS:
        if plazo <= plazo_max_tramo(t):
            minimo = round(precio_final_de(lista, t, plazo) * t / 100)
            if monto >= minimo:
                return t
    return None


def siguiente_tramo(tramo, plazo):
    """Primer tramo superior que ofrece beneficio para ese plazo."""
    for t in sorted(TIERS):
        if t > tramo and plazo <= plazo_max_tramo(t):
            return t
    return None


# ==============================================================================
# BARRA LATERAL — DATOS DE LA COTIZACIÓN
# ==============================================================================
st.sidebar.image("logo.png", use_container_width=True)
st.sidebar.markdown("### Datos de la cotización")

cliente = st.sidebar.text_input("Cliente", value="")
asesor = st.sidebar.text_input("Asesor", value="")
fecha_cot = st.sidebar.date_input("Fecha", value=date.today(), format="DD/MM/YYYY")

st.sidebar.markdown("---")

lotes_activos = [n for n in sorted(LOTES) if LOTES[n]["activo"]]
if not lotes_activos:
    st.error("No hay lotes activos configurados en GRUPOS. Revisa la lista de precios en el código.")
    st.stop()


def fmt_lote(n):
    l = LOTES[n]
    txt = l["entrega"]["txt"].replace("septiembre 20", "sep ").replace("marzo 20", "mar ")
    extra = " (vendido)" if l["vendido"] else ""
    return f'Lote {n} · {l["priv"]:g} m² · {money(l["precio"])} · {txt}{extra}'


lote_sel = st.sidebar.selectbox("Lote", lotes_activos, format_func=fmt_lote, index=0)
lote = LOTES[lote_sel]
vendido = lote["vendido"]

estancia_disponible = lote["priv"] in (147, 161)
if estancia_disponible:
    con_estancia = st.sidebar.checkbox(f"Agregar estancia en planta alta (+{money(ESTANCIA_PRECIO)})",
                                        key="con_estancia")
    st.sidebar.caption("Prototipo B: +18.15 m² de construcción en planta alta. El patio no cambia.")
else:
    con_estancia = False
    st.sidebar.caption("La estancia no está disponible para este lote (prototipo C, lotes 34-37).")

# Precio base (necesario antes del enganche cuando se captura por monto)
precio_casa = lote["precio"]  # precio de lista oficial, el que sube cada 3 ventas
monto_estancia = ESTANCIA_PRECIO if con_estancia else 0
precio_lista = precio_casa + monto_estancia  # base sobre la que se calcula el descuento

# --- Enganche: por porcentaje o por monto en pesos ---
st.sidebar.markdown("**Enganche**")
modo_enganche = st.sidebar.radio("Definir enganche por", ["Porcentaje", "Monto en pesos"],
                                 horizontal=True, label_visibility="collapsed")
error_enganche = None

if modo_enganche == "Porcentaje":
    enganche_in = st.sidebar.number_input("% de enganche", min_value=ENGANCHE_MIN, max_value=100,
                                          value=30, step=1)
    tramo_aplicado = tramo_de(enganche_in)
    opciones_plazo = list(range(1, plazo_max_tramo(tramo_aplicado) + 1))
else:
    monto_in = st.sidebar.number_input("Monto de enganche (MXN)", min_value=0,
                                       max_value=int(precio_lista), value=1000000, step=10000,
                                       format="%d")
    opciones_plazo = [p for p in range(1, PLAZO_MAX + 1)
                      if tramo_por_monto(monto_in, precio_lista, p) is not None]
    if not opciones_plazo:
        minimo = round(precio_final_de(precio_lista, ENGANCHE_MIN, 1) * ENGANCHE_MIN / 100)
        error_enganche = (f"El monto es menor al enganche mínimo ({ENGANCHE_MIN}%, "
                          f"aprox. {money(minimo)}). Aumenta el monto para cotizar.")
        opciones_plazo = [1]

# Plazo: solo los meses que tienen descuento para ese enganche (a mayor enganche, más meses)
if "plazo_sel" not in st.session_state:
    st.session_state.plazo_sel = 6
plazo_ajustado_desde = None
if st.session_state.plazo_sel not in opciones_plazo:
    plazo_ajustado_desde = st.session_state.plazo_sel
    st.session_state.plazo_sel = opciones_plazo[-1]
plazo_meses = st.sidebar.selectbox("Plazo (meses)", opciones_plazo, key="plazo_sel")

# --- Resolución del descuento, enganche y equivalencias ---
if modo_enganche == "Porcentaje":
    enganche_pct = float(enganche_in)
    descuento_pct = descuento_de(tramo_aplicado, plazo_meses)
    precio_final = precio_final_de(precio_lista, tramo_aplicado, plazo_meses)
    monto_enganche = round(precio_final * enganche_pct / 100)
else:
    tramo_aplicado = None if error_enganche else tramo_por_monto(monto_in, precio_lista, plazo_meses)
    descuento_pct = descuento_de(tramo_aplicado, plazo_meses) if tramo_aplicado else None
    precio_final = precio_final_de(precio_lista, tramo_aplicado, plazo_meses) if tramo_aplicado else precio_lista
    monto_enganche = int(monto_in)
    enganche_pct = monto_enganche / precio_final * 100
    if not error_enganche and monto_enganche > precio_final:
        error_enganche = "El enganche no puede ser mayor al precio final de la casa."

if modo_enganche == "Porcentaje":
    st.sidebar.caption(f"Equivale a **{money(monto_enganche)}** de enganche.")
elif not error_enganche:
    st.sidebar.caption(f"Equivale a **{pct_fmt(enganche_pct)}%** del precio final.")
if plazo_ajustado_desde:
    st.sidebar.caption(f"Plazo ajustado: con este enganche el máximo con descuento es {plazo_meses} meses.")
st.sidebar.caption(
    "A mayor enganche, mayor descuento y más meses con descuento. Los enganches entre "
    f"tramos aplican el tramo inferior inmediato. Enganche mínimo: {ENGANCHE_MIN}%."
)

# Fecha de liquidación: se llena sola con la entrega del lote seleccionado,
# y el asesor puede editarla. Se reinicia solo cuando cambia el lote.
if "last_lote" not in st.session_state:
    st.session_state.last_lote = None
if st.session_state.last_lote != lote_sel:
    st.session_state.fliq = LOTES[lote_sel]["entrega"]["txt"]
    st.session_state.last_lote = lote_sel

fliq = st.sidebar.text_input("Fecha estimada de liquidación", key="fliq")
st.sidebar.caption('Se llena con la entrega estimada del lote. Edítala si el acuerdo es distinto.')

# ==============================================================================
# CÁLCULOS
# ==============================================================================
hay_desc = descuento_pct is not None
descuento_pct_val = descuento_pct or 0.0
tramo_distinto = tramo_aplicado is not None and abs(tramo_aplicado - enganche_pct) > 0.005
enganche_txt = pct_fmt(enganche_pct)

constr_mostrada = lote["constr"] + (ESTANCIA_CONSTR_EXTRA if con_estancia else 0)
monto_descuento = precio_lista - precio_final
saldo_final = precio_final - monto_enganche

# Aviso de siguiente tramo: cuánto más de enganche sube el descuento
aviso_tramo = None
t_sig = siguiente_tramo(tramo_aplicado, plazo_meses) if tramo_aplicado else None
if t_sig:
    final_sig = precio_final_de(precio_lista, t_sig, plazo_meses)
    extra_sig = round(final_sig * t_sig / 100) - monto_enganche
    if extra_sig > 0:
        d_sig = descuento_de(t_sig, plazo_meses)
        meses_sig = plazo_max_tramo(t_sig)
        aviso_tramo = (
            f"Con <strong>{money(extra_sig)} más de enganche</strong> (llegando al {t_sig}%), el descuento "
            f"sube de {pct_txt(descuento_pct_val)} a {pct_txt(d_sig)} y el precio final baja "
            f"{money(precio_final - final_sig)}"
        )
        if meses_sig > plazo_max_tramo(tramo_aplicado):
            aviso_tramo += f". Además, el plazo con descuento llega hasta {meses_sig} meses."
        else:
            aviso_tramo += "."

base_pago = monto_enganche // plazo_meses
pagos = [base_pago] * plazo_meses
pagos[-1] = monto_enganche - base_pago * (plazo_meses - 1)

fliq_txt = fliq.strip() or lote["entrega"]["txt"]

# Escalón a la siguiente lista (Lista 3 = Lista 2 + 3%)
restantes = VENTAS_POR_LISTA - (len(VENDIDOS) - VENDIDOS_AL_INICIO_DE_LISTA)
mostrar_escalon = 1 <= restantes <= VENTAS_POR_LISTA
if mostrar_escalon:
    precio_casa_prox = round(precio_casa * INCREMENTO_SIGUIENTE)  # la estancia no escala con la lista
    precio_prox = precio_casa_prox + monto_estancia
    final_prox = precio_prox - round(precio_prox * descuento_pct_val / 100)

# ==============================================================================
# CUERPO PRINCIPAL
# ==============================================================================
st.markdown(
    f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;flex-wrap:wrap;gap:10px">'
    f'<h2 style="margin:0;color:{INK}">Cotizador de preventa · Ananda Kino</h2>'
    f'<span class="badge-lista">{LISTA_BADGE}</span></div>',
    unsafe_allow_html=True,
)

if vendido:
    st.error("⛔ Este lote ya está vendido. Selecciona otro en la barra lateral.")

meta_html = f"""
<div class="meta-grid">
  <div><div class="meta-k">Cliente</div><div class="meta-v">{cliente or '—'}</div></div>
  <div><div class="meta-k">Asesor</div><div class="meta-v">{asesor or '—'}</div></div>
  <div><div class="meta-k">Fecha</div><div class="meta-v">{fecha_larga(fecha_cot)}</div></div>
</div>
"""

pagos_html = "".join(
    f'<div class="pay-item"><span>Pago {i+1}</span><span>{money(p)}</span></div>'
    for i, p in enumerate(pagos)
)

tramo_nota = f" · tramo aplicado: {tramo_aplicado}%" if tramo_distinto else ""

if hay_desc:
    base_desc_txt = "el subtotal (casa + estancia)" if con_estancia else "el precio de lista"
    desc_label = f'Descuento por enganche y plazo <span class="small">{pct_txt(descuento_pct_val)} sobre {base_desc_txt}{tramo_nota}</span>'
    desc_val = f'<span class="disc">-{money(monto_descuento)}</span>'
else:
    desc_label = f'Descuento por enganche y plazo <span class="small">Enganche mínimo para acceder a beneficios: {ENGANCHE_MIN}%</span>'
    desc_val = "$0"

if plazo_meses == 1:
    resumen_pagos = f"1 pago de {money(pagos[-1])}"
elif base_pago == pagos[-1]:
    resumen_pagos = f"{plazo_meses} pagos mensuales de {money(base_pago)}"
else:
    resumen_pagos = f"{plazo_meses} pagos mensuales de {money(base_pago)} (el último de {money(pagos[-1])})"

doc_html = f"""
<div class="doc-card">
  <div class="doc-head">
    <img src="data:image/png;base64,{LOGO_B64}" style="height:56px">
    <div>
      <div class="kind">Cotización de preventa</div>
      <div style="text-align:right;margin-top:4px"><span class="badge-lista">{LISTA_BADGE}</span></div>
      <div class="sub">44 casas · Kino Nuevo</div>
    </div>
  </div>
  {meta_html}
  <div class="house-box">
    <div class="house-t">Lote {lote['n']} · 3 recámaras · 2.5 baños · Doble cochera{' + Estancia' if con_estancia else ''}</div>
    <div class="house-s">Privativo {m2_txt(lote['priv'])} · Construcción {m2_txt(constr_mostrada)} · Patio {m2_txt(lote['patio'])}</div>
    <div class="house-s">Terreno total {m2_txt(lote['terreno'])} · Entrega estimada: {lote['entrega']['txt']}{' · Incluye estancia (+' + m2_txt(ESTANCIA_CONSTR_EXTRA) + ')' if con_estancia else ''}</div>
    <div class="house-s">{ACABADOS_TXT}</div>
  </div>
  <table class="eco">
    <tr><td>Precio de lista</td><td>{money(precio_casa)}</td></tr>
    {'<tr><td>+ Estancia <span class="small">Prototipo B, planta alta</span></td><td>' + money(monto_estancia) + '</td></tr>' if con_estancia else ''}
    {'<tr style="background:var(--soft); font-weight:700"><td>Subtotal (casa + estancia)</td><td>' + money(precio_lista) + '</td></tr>' if con_estancia else ''}
    <tr><td>{desc_label}</td><td>{desc_val}</td></tr>
    <tr class="final"><td>Precio final</td><td>{money(precio_final)}</td></tr>
    <tr><td>Enganche <span class="small">{enganche_txt}% del precio final</span></td><td>{money(monto_enganche)}</td></tr>
    <tr><td>Saldo a liquidar</td><td>{money(saldo_final)}</td></tr>
  </table>
  <h3 class="sect">Plan de pago del enganche</h3>
  <p>{resumen_pagos}</p>
  <div class="pays-grid">{pagos_html}</div>
  <h3 class="sect">Liquidación del saldo</h3>
  <p>Fecha estimada de liquidación: <strong>{fliq_txt}</strong></p>
  <p>El saldo se cubre con recursos propios o con crédito hipotecario a través de brokers aliados. El crédito está sujeto a aprobación de la institución financiera.</p>
  <div class="fine">{LISTA_TXT}. Precios en pesos mexicanos (MXN). Precios sujetos a cambios sin previo aviso; la lista de precios cambia cada 3 ventas. Cotización informativa, sujeta a disponibilidad de la unidad al formalizar la compra.</div>
</div>
"""

col_izq, col_der = st.columns([1, 1.4])

with col_izq:
    st.markdown("#### Avisos para el asesor")
    st.caption("Esta columna no se imprime ni se incluye en el PDF.")

    if mostrar_escalon:
        st.markdown(
            f'<div class="push-note"><strong>Al cerrar {restantes} '
            f'{"venta más" if restantes == 1 else "ventas más"}, este lote sube a {money(precio_prox)}</strong> '
            f'(+{money(precio_prox - precio_lista)} en precio de lista).<br>'
            f'Con esta misma forma de pago, el precio final pasaría de {money(precio_final)} a {money(final_prox)} '
            f'(+{money(final_prox - precio_final)}).</div>',
            unsafe_allow_html=True,
        )

    if error_enganche:
        st.markdown(f'<div class="warn-note">{error_enganche}</div>', unsafe_allow_html=True)

    if aviso_tramo:
        st.markdown(f'<div class="tip-note">{aviso_tramo}</div>', unsafe_allow_html=True)

    with st.expander("Ver tabla de descuentos por enganche y plazo"):
        encabezado = "".join(f"<th>{m}</th>" for m in range(1, PLAZO_MAX + 1))
        filas_tabla = ""
        for t in TIERS:
            celdas = ""
            for m in range(1, PLAZO_MAX + 1):
                d = descuento_de(t, m)
                actual = (t == tramo_aplicado and m == plazo_meses)
                celdas += (f'<td class="{"cur" if actual else ""}">{pct_txt(d) if d is not None else "·"}</td>')
            fila_cls = "cur-row" if t == tramo_aplicado else ""
            filas_tabla += f'<tr class="{fila_cls}"><th>{t}%</th>{celdas}</tr>'
        st.markdown(
            f'<table class="tier"><tr><th>Enganche</th>{encabezado}</tr>{filas_tabla}</table>'
            '<div style="font-size:12px;color:#5C6D78;margin-top:6px">Columnas = meses de plazo. '
            'El punto (·) indica que ese plazo ya no tiene descuento para ese enganche.</div>',
            unsafe_allow_html=True,
        )

    fin = datetime(fecha_cot.year, fecha_cot.month, 1)
    mm = fin.month - 1 + plazo_meses
    fin_y = fin.year + mm // 12
    fin_m = mm % 12 + 1
    fin_key = fin_y * 12 + fin_m
    ent_key = lote["entrega"]["y"] * 12 + lote["entrega"]["m"]
    fin_txt = f"{MESES[fin_m - 1]} {fin_y}"
    if fin_key > ent_key:
        st.markdown(
            f'<div class="warn-note">Con pagos mensuales desde la fecha de la cotización, el enganche '
            f'terminaría en {fin_txt}, después de la entrega estimada de este lote ({lote["entrega"]["txt"]}). '
            f'Reduce el plazo o confirma el esquema con dirección comercial.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="info-note">El enganche termina hacia {fin_txt}, antes o en la entrega estimada '
            f'del lote ({lote["entrega"]["txt"]}).</div>',
            unsafe_allow_html=True,
        )

    faltan = []
    if not cliente.strip():
        faltan.append("cliente")
    if not asesor.strip():
        faltan.append("asesor")
    puede_descargar = not faltan and not vendido and not error_enganche

    if faltan:
        st.info("Para descargar falta: " + " y ".join(faltan) + ".")

with col_der:
    # Quitamos la sangría de cada línea: si no, un renglón condicional vacío
    # (sin estancia) deja espacios al inicio y Markdown lo confunde con un
    # bloque de código, mostrando el HTML crudo en vez de la tabla.
    st.markdown("\n".join(line.strip() for line in doc_html.split("\n")), unsafe_allow_html=True)


# ==============================================================================
# GENERADOR DE PDF
# ==============================================================================
class CotizacionPDF(FPDF):
    pass


def nombre_archivo():
    import re
    c = re.sub(r"[^A-Za-z0-9]+", "_", cliente.strip()).strip("_")
    return f"Cotizacion_Ananda_Kino_Lote{lote['n']}" + (f"_{c}" if c else "") + ".pdf"


def crear_pdf():
    pdf = CotizacionPDF(format="Letter")
    # Sin salto automático: el contenido se posiciona a mano y siempre debe
    # quedar en UNA hoja (con 13 pagos + estancia llega cerca del margen inferior).
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()
    W = pdf.w
    M = 18
    R = W - M

    def hexrgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    blue = hexrgb(BRAND)
    logoc = hexrgb(LOGO_C)
    ink = hexrgb(INK)
    gray = hexrgb(MUTED)
    line = hexrgb(LINE)
    soft = hexrgb(SOFT)

    # --- Encabezado con logo + insignia de lista ---
    pdf.image("logo.png", M, 9, 54)
    pdf.set_text_color(*ink)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_xy(M, 10)
    pdf.cell(R - M, 6, "COTIZACION DE PREVENTA", align="R")
    pdf.set_fill_color(*blue)
    pdf.set_xy(R - 56, 16)
    pdf.set_draw_color(*blue)
    pdf.rect(R - 56, 16, 56, 9.5, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_xy(R - 56, 18.6)
    pdf.cell(56, 5, "LISTA 2 - DIC 2026", align="C")
    pdf.set_text_color(*gray)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_xy(M, 26)
    pdf.cell(R - M, 5, "44 casas - Kino Nuevo, Bahia de Kino, Sonora - www.anandakino.mx", align="R")
    pdf.set_draw_color(*logoc)
    pdf.set_line_width(0.8)
    pdf.line(M, 31, R, 31)

    # --- Datos del cliente ---
    y = 44
    cols = [("CLIENTE", cliente or "-", M), ("ASESOR", asesor or "-", M + 78), ("FECHA", fecha_larga(fecha_cot), M + 128)]
    for k, v, x in cols:
        pdf.set_xy(x, y)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*gray)
        pdf.cell(46, 5, k)
        pdf.set_xy(x, y + 6)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(*ink)
        pdf.cell(72 if k == "CLIENTE" else 46, 6, str(v)[:38])

    # --- Casa ---
    y = 58
    pdf.set_fill_color(*soft)
    pdf.rect(M, y, R - M, 38, style="F")
    pdf.set_xy(M + 5, y + 4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*ink)
    titulo_casa = f"Lote {lote['n']} - 3 recamaras - 2.5 banos - Doble cochera"
    if con_estancia:
        titulo_casa += " + Estancia"
    pdf.cell(0, 6, titulo_casa)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*gray)
    pdf.set_xy(M + 5, y + 11)
    pdf.cell(0, 5, f"Privativo {lote['priv']:g} m2 - Construccion {constr_mostrada:g} m2 - Patio {lote['patio']:g} m2")
    pdf.set_xy(M + 5, y + 17)
    entrega_linea = f"Terreno total {lote['terreno']:g} m2 - Entrega estimada: {lote['entrega']['txt']}"
    if con_estancia:
        entrega_linea += f" - Incluye estancia (+{ESTANCIA_CONSTR_EXTRA:g} m2)"
    pdf.cell(0, 5, entrega_linea)
    pdf.set_xy(M + 5, y + 23)
    pdf.multi_cell(R - M - 10, 5, "Se entrega con pisos, closets, carpinteria de cocina con barra de "
                                    "granito, horno, campana, parrilla electrica y canceleria.")

    # --- Condiciones económicas: renglones simples, igual que la vista previa ---
    red = hexrgb("#DC3545")

    y = 106
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*blue)
    pdf.cell(0, 6, "CONDICIONES ECONOMICAS - LISTA DE PRECIOS 2")
    y += 8

    rh = 8.5
    filas_eco = [("Precio de lista", money(precio_casa), False, None)]
    if con_estancia:
        filas_eco.append(("+ Estancia (Prototipo B, planta alta)", money(monto_estancia), False, None))
        filas_eco.append(("Subtotal (casa + estancia)", money(precio_lista), True, None))
    if hay_desc:
        label_desc = f"Descuento por enganche y plazo ({descuento_pct_val:g}%)"
        if tramo_distinto:
            label_desc += f" - tramo aplicado: {tramo_aplicado}%"
    else:
        label_desc = f"Descuento por enganche y plazo (enganche menor al minimo de {ENGANCHE_MIN}%)"
    filas_eco.append((label_desc, ("-" + money(monto_descuento)) if hay_desc else "$0", False, red))
    filas_eco.append(("Precio final", money(precio_final), True, None))
    filas_eco.append((f"Enganche ({enganche_txt}% del precio final)", money(monto_enganche), False, None))
    filas_eco.append(("Saldo a liquidar", money(saldo_final), False, None))

    for label, val, strong, color in filas_eco:
        if strong:
            pdf.set_fill_color(*soft)
            pdf.rect(M, y, R - M, rh, style="F")
        pdf.set_draw_color(*line)
        pdf.set_line_width(0.3)
        pdf.line(M, y + rh, R, y + rh)
        pdf.set_font("Helvetica", "B" if strong else "", 11.5 if strong else 10)
        pdf.set_text_color(*(color or ink))
        pdf.set_xy(M + 2, y + 1.2)
        pdf.cell(R - M - 62, rh - 2, label)
        pdf.set_xy(R - 60, y + 1.2)
        pdf.cell(58, rh - 2, val, align="R")
        y += rh
    y += 5

    # --- Plan de pago ---
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*blue)
    pdf.cell(0, 6, "PLAN DE PAGO DEL ENGANCHE")
    y += 6
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "", 10.5)
    pdf.set_text_color(*ink)
    pdf.cell(0, 6, resumen_pagos)
    y += 5

    ncols = 5  # hasta 13 pagos = 3 renglones
    cw = (R - M) / ncols
    ch = 8
    for i, p in enumerate(pagos):
        col = i % ncols
        row = i // ncols
        cx = M + col * cw
        cy = y + row * ch
        pdf.set_draw_color(*line)
        pdf.set_line_width(0.3)
        pdf.rect(cx + 0.5, cy, cw - 3, ch - 1.5)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*gray)
        pdf.set_xy(cx + 3, cy + 1.2)
        pdf.cell(cw - 10, ch - 3, f"Pago {i + 1}")
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*ink)
        pdf.set_xy(cx + 3, cy + 1.2)
        pdf.cell(cw - 8, ch - 3, money(p), align="R")
    import math
    y += math.ceil(len(pagos) / ncols) * ch + 6

    # --- Liquidación ---
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*blue)
    pdf.cell(0, 6, "LIQUIDACION DEL SALDO")
    y += 6
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "", 10.5)
    pdf.set_text_color(*ink)
    pdf.multi_cell(R - M, 5.5, f"Saldo de {money(saldo_final)}. Fecha estimada de liquidacion: {fliq_txt}.")
    y = pdf.get_y() + 2
    pdf.set_xy(M, y)
    pdf.multi_cell(R - M, 5, "El saldo se cubre con recursos propios o con credito hipotecario a "
                              "traves de brokers aliados. El credito esta sujeto a aprobacion de la "
                              "institucion financiera.")

    # --- Pie (posición dinámica: con enganches largos el contenido de arriba crece) ---
    fy = pdf.get_y() + 6
    pdf.set_draw_color(*line)
    pdf.line(M, fy, R, fy)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(*gray)
    pdf.set_xy(M, fy + 4)
    pdf.multi_cell(R - M, 4, f"{LISTA_TXT}. Precios en pesos mexicanos (MXN). Precios sujetos a cambios "
                              "sin previo aviso; la lista de precios cambia cada 3 ventas. Cotizacion "
                              "informativa, sujeta a disponibilidad de la unidad al formalizar la compra.")
    pdf.set_xy(M, pdf.get_y() + 2)
    pdf.cell(0, 4, "www.anandakino.mx - @anandakinomx")

    return bytes(pdf.output())


st.markdown("---")
pdf_bytes = crear_pdf() if puede_descargar else None
st.download_button(
    "📥 Descargar cotización en PDF",
    data=pdf_bytes if pdf_bytes else b"",
    file_name=nombre_archivo(),
    mime="application/pdf",
    disabled=not puede_descargar,
    use_container_width=True,
)
