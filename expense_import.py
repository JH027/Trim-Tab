import math
import pandas as pd

COLUMNS = ["Date", "Category", "Place", "Amount"]

def parse_upload(upload):
    if upload.name.lower().endswith(".csv"):
        df = pd.read_csv(upload)
    else:
        df = pd.read_excel(upload, engine="openpyxl")

    df.columns = [str(column).strip().lower() for column in df.columns]
    missing = [column for column in COLUMNS if column.lower() not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")

    df = df[["date", "category", "place", "amount"]].dropna(how="all").copy()
    if df.empty:
        raise ValueError("The spreadsheet has no expense rows.")

    dates = pd.to_datetime(df["date"], errors="coerce")
    amounts = pd.to_numeric(df["amount"], errors="coerce")
    categories = df["category"].fillna("").astype(str).str.strip()
    places = df["place"].fillna("").astype(str).str.strip()

    invalid = (
        dates.isna()
        | ~amounts.map(math.isfinite)
        | categories.eq("")
        | places.eq("")
    )
    if invalid.any():
        rows = ", ".join(str(i + 2) for i in df.index[invalid][:5])
        raise ValueError(
            f"Check spreadsheet row(s) {rows}. Use valid dates, plain numeric "
            "amounts, and nonempty categories and places."
        )

    return pd.DataFrame({
        "Date": dates.dt.strftime("%Y-%m-%d"),
        "Category": categories,
        "Place": places,
        "Amount": amounts,
    })