import argparse
import logging
import pandas as pd
from .clean import clean_trips, rule_report

log = logging.getLogger("data_course")


def main() -> None:
    p = argparse.ArgumentParser(description="Clean a TLC trips file")
    p.add_argument("src")
    p.add_argument("dst")
    a = p.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    df = pd.read_parquet(a.src)
    log.info("loaded %s rows", f"{len(df):,}")
    log.info("rule report:\n%s", rule_report(df))
    out = clean_trips(df)
    out.to_parquet(a.dst, index=False)
    log.info("wrote %s rows to %s", f"{len(out):,}", a.dst)
