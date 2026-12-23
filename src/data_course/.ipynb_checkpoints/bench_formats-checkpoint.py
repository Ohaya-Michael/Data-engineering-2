# src/data_course/bench_formats.py
import time
from pathlib import Path
import polars as pl

out = Path("lake/bench")
out.mkdir(parents=True, exist_ok=True)
df = pl.scan_parquet([f"raw/yellow_tripdata_2024-0{m}.parquet" for m in (1, 2, 3)]).collect()

def size(p: Path) -> float:
    return sum(f.stat().st_size for f in ([p] if p.is_file() else p.rglob("*") )) / 1e6

writers = {
    "csv"           : lambda p: df.write_csv(p),
    "parquet_snappy": lambda p: df.write_parquet(p, compression="snappy"),
    "parquet_zstd"  : lambda p: df.write_parquet(p, compression="zstd"),
}

readers = {
    "csv"            : pl.scan_csv, 
    "parquet_snappy" : pl.scan_parquet, 
    "parquet_zstd"   : pl.scan_parquet
}

for name, write in writers.items():
    p = out / f"trips.{name}"
    t = time.perf_counter()
    write(p)
    w = time.perf_counter() - t
    t = time.perf_counter()
    readers[name](p).select(pl.col("total_amount").sum()).collect()   # one-column query
    r = time.perf_counter() - t
    print(f"{name:15} {size(p):8.0f} MB  write {w:5.1f}s  one-column sum {r:5.2f}s")