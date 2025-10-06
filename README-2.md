
# 2026 Umsatz → Ressourcen Planer (Wohnungswirtschaft)

Interaktive **Streamlit**‑App zur Ableitung von **Mitarbeiterbedarf** und **Zeitplänen**
aus Zielumsatz, Ø‑Auftragswert und projektspezifischen Durchlaufzeiten.

## Start (lokal)

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Logik (Kurzfassung)
- **Projekte** = ceil(Zielumsatz / Ø‑Auftrag)
- **Durchlaufzeiten** pro Projekt: Vorarbeit (PM/ENG), Montage (Crew), Nacharbeit (QA/OPS)
- **Monatsverteilung**: wahlweise **gleichmäßig** oder **S‑Kurve**, optional Saisonalitätsfaktor
- **Montage‑Crews/Monat** = ceil( (Projekte_im_Monat × Montage‑Tage) / (Arbeitstage_pro_FTE/12) )
- **Montage‑Personal** = max(Crews) × Teamgröße
- **FTE je Rolle** (PM/ENG/PROC/QA/OPS) = (PT je Projekt × Projekte) / Arbeitstage_pro_FTE

## Annahmen (Default)
- Zielumsatz: 10 Mio € (2026)
- Ø‑Auftrag: 165.000 € → ca. 61 Projekte
- Projektzeiten: 5/12/5 AT (Vor/Montage/Nach)
- Arbeitstage/FTE/Jahr: 200
- Teamgröße Montage: 3 Personen

Alle Parameter sind in der App anpassbar.
