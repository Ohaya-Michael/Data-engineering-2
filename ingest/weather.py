import dlt
from dlt.sources.helpers import requests


@dlt.resource(name="weather_hourly", write_disposition="merge", primary_key="time")
def weather(start="2024-01-01", end="2024-06-30"):
    r = requests.get(
        "https://archive-api.open-meteo.com/v1/archive",
        params={
            "latitude": 40.71,
            "longitude": -74.01,
            "start_date": start,
            "end_date": end,
            "hourly": "temperature_2m,precipitation",
            "timezone": "America/New_York",
        },
    )
    r.raise_for_status()
    h = r.json()["hourly"]
    for t, temp, rain in zip(h["time"], h["temperature_2m"], h["precipitation"]):
        yield {"time": t, "temp_c": temp, "precip_mm": rain}


if __name__ == "__main__":
    pipe = dlt.pipeline(
        pipeline_name="weather",
        dataset_name="raw",
        destination=dlt.destinations.duckdb("warehouse.duckdb"),
    )
    print(pipe.run(weather()))
