from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    raw_dir: Path = ROOT / "raw"
    lake_dir: Path = ROOT / "lake"
    months: list[str] = field(default_factory=lambda: ["2024-01"])

    def trip_files(self):
        """Yield the Parquet file for each configured month that exists."""
        for m in self.months:
            path = self.raw_dir / f"yellow_tripdata_{m}.parquet"
            if path.exists():
                yield path


SETTINGS = Settings()
