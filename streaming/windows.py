# streaming/windows.py
# uv run spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.13:<your pyspark version> streaming/windows.py
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("windows").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
schema = "ride_id STRING, zone INT, fare DOUBLE, event_time TIMESTAMP"
rides = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "rides")
    .option("startingOffsets", "earliest")
    .load()
    .select(F.from_json(F.col("value").cast("string"), schema).alias("r"))
    .select("r.*")
)

per_zone = (
    rides.withWatermark("event_time", "10 minutes")
    .groupBy(F.window("event_time", "5 minutes"), "zone")
    .agg(F.count("*").alias("rides"), F.round(F.sum("fare"), 2).alias("revenue"))
)

(
    per_zone.writeStream.outputMode("update")
    .format("console")
    .option("truncate", False)
    .option("numRows", 10)
    .option("checkpointLocation", "lake/_chk/windows")
    .start()
    .awaitTermination()
)
