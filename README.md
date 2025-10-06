
# Qrauts AG – Umsatz → Ressourcen Planer (Plotly/Streamlit)

Interaktive **Streamlit**-App (mit **Plotly** Charts) zur Ableitung von **Mitarbeiterbedarf** und **Zeitplänen**
aus Zielumsatz, Ø-Auftragswert und projektspezifischen Durchlaufzeiten.

## Start (lokal)

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Kernformeln
- **Projekte** = ceil(Zielumsatz / Ø-Auftrag)
- **Monatsverteilung**: flat oder S-Kurve, optional Saisonalität
- **Crew-Tage (Monat)** = Projekte_im_Monat × Montage-AT
- **Crews (Monat)** = ceil( Crew-Tage / (Arbeitstage pro FTE / 12) )
- **Montage-Personal** = max(Crews) × Teamgröße
- **FTE je Rolle** = (PT je Projekt × Projekte) / Arbeitstage pro FTE

Alle Parameter sind in der App anpassbar.
