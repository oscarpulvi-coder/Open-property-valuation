"""
Load and clean OMI property quotations (Osservatorio del Mercato Immobiliare,
Agenzia delle Entrate) for one municipality.

The OMI files must be downloaded manually from the Agenzia delle Entrate
reserved area (free, login required). Each half-year release contains:
  - QI_<period>_VALORI.csv  -> price ranges by zone and property type
  - QI_<period>_ZONE.csv    -> description of each OMI zone

Usage:
  python scripts/load_omi.py \
      --valori data/raw/QI_20251_VALORI.csv \
      --zone   data/raw/QI_20251_ZONE.csv \
      --comune CATANIA \
      --out    data/processed/omi_catania.csv
"""

import argparse
import io
import sys
from pathlib import Path

import pandas as pd

# Canonical column names used in the rest of the project.
VALORI_COLUMNS = {
    "comune_istat": "comune_istat",
    "comune_descrizione": "comune",
    "prov": "provincia",
    "fascia": "fascia",
    "zona": "zona",
    "linkzona": "link_zona",
    "cod_tip": "cod_tipologia",
    "descr_tipologia": "tipologia",
    "stato": "stato",
    "compr_min": "compr_min",
    "compr_max": "compr_max",
    "loc_min": "loc_min",
    "loc_max": "loc_max",
}

ZONE_COLUMNS = {
    "linkzona": "link_zona",
    "zona_descr": "zona_descrizione",
    "microzona": "microzona",
}

NUMERIC = ["compr_min", "compr_max", "loc_min", "loc_max"]


def read_omi_csv(path: Path) -> pd.DataFrame:
    """Read an OMI CSV. Handles the title line above the header,
    ';' separators, latin-1 encoding and trailing separators."""
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    lines = text.splitlines()

    # The header is the first line containing both 'Comune' and 'Zona'.
    header_idx = next(
        (i for i, line in enumerate(lines[:10])
         if "comune" in line.lower() and "zona" in line.lower()),
        0,
    )
    df = pd.read_csv(
        io.StringIO("\n".join(lines[header_idx:])),
        sep=";",
        dtype=str,
        keep_default_na=False,
    )
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.loc[:, [c for c in df.columns if c and not c.startswith("unnamed")]]
    return df.apply(lambda s: s.str.strip())


def to_number(series: pd.Series) -> pd.Series:
    """Convert Italian-formatted numbers ('1.250,50') to floats."""
    cleaned = (series.str.replace(".", "", regex=False)
                     .str.replace(",", ".", regex=False))
    return pd.to_numeric(cleaned, errors="coerce")


def select(df: pd.DataFrame, mapping: dict, name: str) -> pd.DataFrame:
    missing = [c for c in mapping if c not in df.columns]
    if missing:
        sys.exit(f"{name}: missing columns {missing}. Found: {list(df.columns)}")
    return df[list(mapping)].rename(columns=mapping)


def load(valori_path: Path, zone_path: Path | None, comune: str) -> pd.DataFrame:
    valori = select(read_omi_csv(valori_path), VALORI_COLUMNS, "VALORI")
    valori = valori[valori["comune"].str.upper() == comune.upper()].copy()
    if valori.empty:
        sys.exit(f"No rows found for comune '{comune}'.")

    for col in NUMERIC:
        valori[col] = to_number(valori[col])

    # Drop rows without a sale price and inconsistent ranges.
    valori = valori.dropna(subset=["compr_min", "compr_max"])
    valori = valori[valori["compr_max"] >= valori["compr_min"]]

    valori["compr_medio"] = (valori["compr_min"] + valori["compr_max"]) / 2
    valori["loc_medio"] = (valori["loc_min"] + valori["loc_max"]) / 2

    if zone_path:
        zone = select(read_omi_csv(zone_path), ZONE_COLUMNS, "ZONE")
        zone = zone.drop_duplicates(subset="link_zona")
        valori = valori.merge(zone, on="link_zona", how="left")

    return valori.drop_duplicates().reset_index(drop=True)


def summarize(df: pd.DataFrame) -> None:
    residential = df[df["tipologia"].str.contains("abitazion", case=False)]
    print(f"Rows: {len(df)} | Zones: {df['link_zona'].nunique()} | "
          f"Property types: {df['tipologia'].nunique()}")
    if residential.empty:
        return
    print("\nResidential sale price (EUR/m2), average of zone mid-values:")
    by_fascia = (residential.groupby("fascia")["compr_medio"]
                 .agg(["count", "mean", "min", "max"]).round(0))
    print(by_fascia.to_string())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--valori", type=Path, required=True)
    parser.add_argument("--zone", type=Path)
    parser.add_argument("--comune", default="CATANIA")
    parser.add_argument("--out", type=Path, default=Path("data/processed/omi.csv"))
    args = parser.parse_args()

    df = load(args.valori, args.zone, args.comune)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    summarize(df)
    print(f"\nSaved {len(df)} rows to {args.out}")


if __name__ == "__main__":
    main()
