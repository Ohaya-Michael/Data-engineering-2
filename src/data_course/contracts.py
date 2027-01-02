# src/data_course/contracts.py   (uv add pandera)
import pandera.pandas as pa
from pandera.typing import Series


class Trips(pa.DataFrameModel):
    trip_distance: Series[float] = pa.Field(ge=0, le=200)
    total_amount: Series[float] = pa.Field(ge=-500, le=5000)
    PULocationID: Series[int] = pa.Field(ge=1, le=265)
    passenger_count: Series[float] = pa.Field(ge=0, le=9, nullable=True)

    @pa.dataframe_check
    def dropoff_after_pickup(cls, df) -> Series[bool]:
        return df["tpep_dropoff_datetime"] >= df["tpep_pickup_datetime"]

    class Config:
        strict = False
        coerce = True
