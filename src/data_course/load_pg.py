# src/data_course/load_pg.py   (uv add sqlalchemy "psycopg[binary]")
import io
import os
import sys
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sqlalchemy import create_engine

URL = os.getenv("PG_URL", "postgresql+psycopg://de:de@127.0.0.1:5432/course")
# keep integer columns as integers even when a batch has missing values
INT_TYPES = {pa.int64(): pd.Int64Dtype(), pa.int32(): pd.Int32Dtype()}


def load(path: str, table: str = "yellow_trips") -> None:
    """Bulk-load a Parquet file with Postgres COPY, 200,000 rows at a time."""
    eng = create_engine(URL)
    pf = pq.ParquetFile(path)
    for i, batch in enumerate(pf.iter_batches(batch_size=200_000)):
        df = batch.to_pandas(types_mapper=INT_TYPES.get)
        if i == 0:  # create an empty table with the right columns
            df.head(0).to_sql(table, eng, if_exists="replace", index=False)
        buf = io.StringIO()
        df.to_csv(
            buf, index=False, header=False
        )  # missing values become empty fields = NULL
        conn = eng.raw_connection()  # plain psycopg connection
        try:
            with (
                conn.cursor() as cur,
                cur.copy(f'COPY "{table}" FROM STDIN WITH (FORMAT csv)') as cp,
            ):
                cp.write(buf.getvalue())
            conn.commit()
        finally:
            conn.close()
        print(f"batch {i}: {len(df):,} rows loaded")


if __name__ == "__main__":
    load(sys.argv[1])
