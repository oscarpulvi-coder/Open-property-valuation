# Data

Raw data files are **not** committed to this repository.

## OMI quotations (Agenzia delle Entrate)

1. Log in to the Agenzia delle Entrate reserved area and open the OMI data download section ("Forniture dati OMI").
2. Download the quotations for the desired half-year: `QI_<period>_VALORI.csv` and `QI_<period>_ZONE.csv`.
3. Save them in `data/raw/`.
4. Run:

```bash
pip install -r requirements.txt
python scripts/load_omi.py \
    --valori data/raw/QI_20251_VALORI.csv \
    --zone   data/raw/QI_20251_ZONE.csv \
    --comune CATANIA \
    --out    data/processed/omi_catania.csv
```

The output is a clean CSV with one row per OMI zone and property type, including min, max and mid sale prices (EUR/m²) and rents (EUR/m² per month).

Check the Agenzia delle Entrate terms of use before redistributing OMI data.
