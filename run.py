import argparse
import json
import logging
import time
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )


def write_metrics(output_path, metrics):
    with open(output_path, "w") as f:
        json.dump(metrics, f, indent=2)


def load_config(config_path):
    if not Path(config_path).exists():
        raise FileNotFoundError("Config file not found")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError("Invalid config structure")

    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing config field: {field}")

    np.random.seed(config["seed"])

    return config


def load_data(input_path):
    if not Path(input_path).exists():
        raise FileNotFoundError("Input file not found")

    try:
        df = pd.read_csv(input_path)
    except Exception:
        raise ValueError("Invalid CSV format")

    if df.empty:
        raise ValueError("Input CSV is empty")

    if df.shape[1] == 1 and "," in df.columns[0]:
        df = pd.read_csv(input_path, header=None)

        df = df[0].str.split(",", expand=True)

        df.columns = [
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume_btc",
            "volume_usd"
        ]

        df = df.iloc[1:].reset_index(drop=True)

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    df["close"] = pd.to_numeric(df["close"], errors="coerce")

    if df["close"].isna().all():
        raise ValueError("close column contains no valid numeric values")

    return df


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    start_time = time.time()

    setup_logger(args.log_file)

    version = "v1"

    try:
        logging.info("Job started")

        config = load_config(args.config)

        version = config["version"]

        logging.info(
            f"Config loaded and validated | seed={config['seed']} | window={config['window']} | version={config['version']}"
        )

        df = load_data(args.input)

        logging.info(f"Rows loaded: {len(df)}")

        logging.info("Computing rolling mean")

        df["rolling_mean"] = (
            df["close"]
            .rolling(window=config["window"])
            .mean()
        )

        logging.info("Generating signal")

        valid_df = df.dropna(subset=["rolling_mean"]).copy()

        valid_df["signal"] = (
            valid_df["close"] > valid_df["rolling_mean"]
        ).astype(int)

        signal_rate = round(
            float(valid_df["signal"].mean()),
            4
        )

        latency_ms = int(
            (time.time() - start_time) * 1000
        )

        metrics = {
            "version": config["version"],
            "rows_processed": int(len(df)),
            "metric": "signal_rate",
            "value": signal_rate,
            "latency_ms": latency_ms,
            "seed": config["seed"],
            "status": "success"
        }

        write_metrics(args.output, metrics)

        logging.info(f"Metrics summary: {metrics}")
        logging.info("Job ended with status: success")

        print(json.dumps(metrics, indent=2))

        sys.exit(0)

    except Exception as e:
        metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }

        write_metrics(args.output, metrics)

        logging.exception(str(e))

        print(json.dumps(metrics, indent=2))

        sys.exit(1)


if __name__ == "__main__":
    main()