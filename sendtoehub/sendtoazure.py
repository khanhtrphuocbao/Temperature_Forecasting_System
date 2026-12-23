"""Send the crawled weather records to Azure Event Hubs, one JSON event per day.

The connection string is read from the environment. Never write it in this file.
"""
import argparse
import json
import os
from pathlib import Path
from typing import Iterable, Iterator

import pandas as pd


def read_events(csv_path: Path) -> Iterator[str]:
    """Yield each CSV row as a complete JSON document."""
    for record in json.loads(pd.read_csv(csv_path).to_json(orient="records")):
        yield json.dumps(record)


def send_events(producer, events: Iterable[str], make_event) -> int:
    """Pack events into as few batches as possible and return how many were sent."""
    batch, in_batch, sent = producer.create_batch(), 0, 0
    for body in events:
        event = make_event(body)
        try:
            batch.add(event)
        except ValueError:  # the batch is full
            if in_batch == 0:
                raise
            producer.send_batch(batch)
            sent += in_batch
            batch, in_batch = producer.create_batch(), 0
            batch.add(event)
        in_batch += 1
    if in_batch:
        producer.send_batch(batch)
        sent += in_batch
    return sent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="file written by crawl/main.py")
    args = parser.parse_args()
    try:
        connection = os.environ["EVENTHUB_CONNECTION_STRING"]
        name = os.environ["EVENTHUB_NAME"]
    except KeyError as error:
        raise SystemExit(f"Set {error.args[0]} first (see .env.example)")

    from azure.eventhub import EventData, EventHubProducerClient

    with EventHubProducerClient.from_connection_string(connection, eventhub_name=name) as producer:
        print(f"Sent {send_events(producer, read_events(args.csv), EventData)} events to {name}")


if __name__ == "__main__":
    main()
