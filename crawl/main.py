"""Download daily weather records for the location in config.yaml."""
import argparse
from pathlib import Path

import pandas as pd
import yaml

from src.power_api import PowerAPI

HERE = Path(__file__).resolve().parent
REQUIRED = ("lat", "lon", "start_date", "end_date")


def load_config(path: Path) -> dict:
    conf = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    missing = [key for key in REQUIRED if key not in conf]
    if missing:
        raise ValueError(f"Missing in {path.name}: {', '.join(missing)}")
    return conf


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=HERE / "config.yaml")
    conf = load_config(parser.parse_args().config)

    output_dir = HERE.parent / conf.get("output_dir", "data")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{conf['lon']};{conf['lat']}.csv"

    weather = PowerAPI(
        start=pd.Timestamp(str(conf["start_date"])), end=pd.Timestamp(str(conf["end_date"])),
        long=conf["lon"], lat=conf["lat"],
    ).get_weather()
    weather.to_csv(output_file)
    print(f"Saved {len(weather)} days to {output_file}")


if __name__ == "__main__":
    main()
