import pandas as pd

RULES = {
    "positive_distance": "trip_distance > 0",
    "positive_total": "total_amount > 0",
    "has_passenger": "passenger_count >= 1",
}


def clean_trips(df: pd.DataFrame) -> pd.DataFrame:
    out = df.rename(columns=str.lower)
    for expr in RULES.values():
        out = out.query(expr)
    out = out.assign(
        pickup_hour=lambda d: d["tpep_pickup_datetime"].dt.hour,
        pickup_date=lambda d: d["tpep_pickup_datetime"].dt.date,
        duration_min=lambda d: (
            d["tpep_dropoff_datetime"] - d["tpep_pickup_datetime"]
        ).dt.total_seconds()
        / 60,
    )
    return out[out["duration_min"].between(1, 180)].reset_index(drop=True)


def rule_report(df: pd.DataFrame) -> pd.Series:
    """How many rows each rule would remove on its own."""
    d = df.rename(columns=str.lower)
    return pd.Series({name: int((~d.eval(expr)).sum()) for name, expr in RULES.items()})
