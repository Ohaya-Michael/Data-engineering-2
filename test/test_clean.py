import pandas as pd
import pytest
from data_course.clean import clean_trips


@pytest.fixture
def trips():
    t0 = pd.Timestamp("2024-01-01 10:00")
    return pd.DataFrame(
        {
            "trip_distance": [0.0, 2.5, 3.0],
            "total_amount": [10, 12, -5],
            "passenger_count": [1, 1, 1],
            "tpep_pickup_datetime": [t0] * 3,
            "tpep_dropoff_datetime": [t0 + pd.Timedelta(minutes=15)] * 3,
        }
    )


def test_removes_bad_rows(trips):
    assert len(clean_trips(trips)) == 1


def test_adds_duration(trips):
    assert clean_trips(trips)["duration_min"].iloc[0] == 15
