
import streamlit as st
import pandas as pd
import numpy as np
import math
import plotly.graph_objects as go

st.set_page_config(page_title="Qrauts AG – Umsatz→Ressourcen Planer 2026", layout="wide")

st.title("Qrauts AG – Planer: Zielumsatz → Mitarbeiter & Zeitplan (Wohnungswirtschaft, 2026)")

with st.expander("📌 Annahmen & Erläuterungen", expanded=False):
    st.markdown("""
    **Ziel:** Vom Zielumsatz 2026 und der Ø-Auftragssumme wird die
    notwendige Anzahl Projekte, die erforderlichen parallelen Montage-Crews sowie FTE je Rolle abgeleitet.
    
    **Projektdurchlaufzeiten (pro Kunde/Projekt):**
    - Vorarbeit/Planung: *default* 5 Arbeitstage
    - Montage vor Ort: *default* 12 Arbeitstage
    - Nacharbeit/Abnahme/Dokumentation: *default* 5 Arbeitstage
    
    **Rollenmodell (anpassbar):**
    PM (Projektmanagement), ENG (Engineering/Planung), PROC (Beschaffung/Logistik),
    QA (Abnahme/Dokumentation), OPS (Administration/Backoffice), Montage-Crew (Größe n).
    
    **Verteilung über 2026:** Gleichmäßig oder S-Kurve, optional Saisonalitätsfaktor.
    """)

with st.sidebar:
    st.header("🔢 Basisparameter 2026")
    target_rev = st.number_input("Zielumsatz 2026 [€]", value=10_000_000, step=100_000, min_value=0)
    avg_order = st.number_input("Ø Auftragswert pro Kunde [€]", value=165_000, step=5_000, min_value=1)
    wd_per_year = st.number_input("Arbeitstage je FTE/Jahr", value=200, step=1, min_value=180, max_value=240)
    crew_size = st.number_input("Montage-Teamgröße (Personen)", value=3, min_value=1, max_value=10, step=1)
    st.caption("**Arbeitstage je FTE/Jahr** sind bereits netto (inkl. Urlaub/Krankheit abgezogen).")
    
    st.header("🧱 Durchlaufzeiten (AT/Projekt)")
    pre_days = st.number_input("Vorarbeit/Planung [AT]", value=5, min_value=0, max_value=60, step=1)
    install_days = st.number_input("Montage vor Ort [AT]", value=12, min_value=1, max_value=90, step=1)
    post_days = st.number_input("Nacharbeit/Abnahme [AT]", value=5, min_value=0, max_value=60, step=1)
    
    st.header("👤 FTE-Tage/Projekt je Rolle [PT]")
    pm_pt = st.number_input("PM [PT/Projekt]", value=2.0, step=0.25, min_value=0.0)
    eng_pt = st.number_input("Engineering [PT/Projekt]", value=3.5, step=0.25, min_value=0.0)
    proc_pt = st.number_input("Beschaffung/Logistik [PT/Projekt]", value=1.5, step=0.25, min_value=0.0)
    qa_pt = st.number_input("QA/Abnahme [PT/Projekt]", value=1.0, step=0.25, min_value=0.0)
    ops_pt = st.number_input("Administration [PT/Projekt]", value=1.0, step=0.25, min_value=0.0)

    st.header("📈 Verteilungsprofil 2026")
    profile = st.selectbox("Lastprofil", ["Gleichmäßig (flat)", "S-Kurve (ramp-up/-down)"])
    flat_bias = st.slider("Saisonalität (Sommer stärker)", 0.5, 1.5, 1.0, 0.05)
    
    st.header("📦 Exporte")
    autosave_name = st.text_input("Dateiname Prefix", value="plan_2026")

# 1) Projekte aus Umsatz ableiten
projects_float = target_rev / avg_order if avg_order > 0 else 0
projects = math.ceil(projects_float)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Erforderliche Projekte (ceil)", projects, help=f"= ceil({target_rev:,.0f} € / {avg_order:,.0f} €)")
with col2:
    st.metric("Durchlaufzeit je Projekt (AT)", pre_days + install_days + post_days)
with col3:
    st.metric("Crew-Tage Montage (gesamt)", f"{projects*install_days:,}")

# 2) Monatsverteilung
months_dt = pd.date_range("2026-01-01", "2026-12-01", freq="MS")
months_lbl = months_dt.strftime("%b").tolist()

if profile.startswith("Gleich"):
    base_weights = np.ones(12)
else:
    x = np.linspace(0.001, 0.999, 12)
    base_weights = (x**2) * ((1-x)**2)
    base_weights = base_weights / base_weights.sum()

season = np.array([0.9,0.95,1.0,1.05,1.1,1.15,1.15,1.1,1.05,1.0,0.95,0.9])
season = season ** (flat_bias - 1.0)
weights = base_weights * season
weights = weights / weights.sum()

proj_per_month_float = projects * weights
proj_per_month = np.maximum(0, np.round(proj_per_month_float)).astype(int)

diff = projects - proj_per_month.sum()
for _ in range(abs(int(diff))):
    idx = np.argmax(proj_per_month_float - proj_per_month) if diff>0 else np.argmax(proj_per_month - proj_per_month_float)
    proj_per_month[idx] += 1 if diff>0 else -1

df = pd.DataFrame({
    "Monat": months_lbl,
    "Start": months_dt,
    "Projekte": proj_per_month,
})
wd_month = wd_per_year / 12.0
df["Installations-Crew-Tage"] = df["Projekte"] * install_days
df["Benötigte Crews"] = np.ceil(df["Installations-Crew-Tage"] / wd_month).astype(int)

# 3) FTE je Rolle (Jahr)
role_pt = {"PM": pm_pt, "ENG": eng_pt, "PROC": proc_pt, "QA": qa_pt, "OPS": ops_pt}
role_days_total = {r: projects * pt for r, pt in role_pt.items()}
role_fte = {r: round(role_days_total[r] / wd_per_year, 2) for r in role_days_total}

fte_table = pd.DataFrame({
    "Rolle": list(role_fte.keys()) + ["Montage (Personen)"],
    "Benötigte FTE (Jahr)": list(role_fte.values()) + [np.ceil(df["Benötigte Crews"].max() * crew_size)]
})

st.subheader("🔭 Monatsplanung 2026")
st.dataframe(df[["Monat","Projekte","Installations-Crew-Tage","Benötigte Crews"]], use_container_width=True)

st.subheader("👥 FTE-Bedarf je Rolle (Jahr)")
st.table(fte_table)

# 4) Visualisierungen (Plotly)
st.subheader("📊 Visualisierungen")
fig1 = go.Figure()
fig1.add_trace(go.Scatter(x=df["Monat"], y=df["Projekte"], mode="lines+markers", name="Projekte"))
fig1.update_layout(title="Projekte pro Monat (2026)", xaxis_title="Monat", yaxis_title="Anzahl Projekte")
st.plotly_chart(fig1, use_container_width=True)

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=df["Monat"], y=df["Installations-Crew-Tage"], mode="lines+markers", name="Crew-Tage"))
fig2.update_layout(title="Installations-Crew-Tage pro Monat", xaxis_title="Monat", yaxis_title="Crew-Tage")
st.plotly_chart(fig2, use_container_width=True)

fig3 = go.Figure()
fig3.add_trace(go.Scatter(x=df["Monat"], y=df["Benötigte Crews"], mode="lines+markers", name="Crews"))
fig3.update_layout(title="Erforderliche parallele Crews pro Monat", xaxis_title="Monat", yaxis_title="Crews")
st.plotly_chart(fig3, use_container_width=True)

# 5) Export-Buttons
csv_monthly = df[["Monat","Projekte","Installations-Crew-Tage","Benötigte Crews"]].to_csv(index=False).encode("utf-8")
st.download_button("📥 Monatsplanung als CSV", data=csv_monthly, file_name=f"{autosave_name}_monatsplanung.csv", mime="text/csv")

fte_df = pd.DataFrame(fte_table)
csv_fte = fte_df.to_csv(index=False).encode("utf-8")
st.download_button("📥 FTE je Rolle als CSV", data=csv_fte, file_name=f"{autosave_name}_fte_rollen.csv", mime="text/csv")

# 6) Aktivitäten/Verantwortlichkeiten (Leitfaden)
st.subheader("🧭 Aktivitäten & Verantwortlichkeiten (Leitfaden)")
st.markdown(f"""
**Vorarbeit (⟂ Pre-Install, ~{pre_days} AT/Projekt)**  
- Lead/Angebot (Sales/PM)  
- Technische Klärung, Begehung, Statik/Netz (PM/ENG)  
- Genehmigungen, Materialdispo (PROC), Terminierung (PM)  

**Montage (On-Site, ~{install_days} AT/Projekt)**  
- Dachmontage, DC/AC-Installation (Montage-Crew {crew_size} Pers.)  
- Inbetriebnahme-Vorbereitung (ENG/QA)  

**Nacharbeit (Post-Install, ~{post_days} AT/Projekt)**  
- Messkonzept/Übergabe, Dokumentation, As-Built (QA/PM)  
- Abrechnung, Gewährleistungsstart, CRM-Pflege (OPS)
""")
