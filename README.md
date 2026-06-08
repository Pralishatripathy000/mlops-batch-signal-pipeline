\# MLOps Batch Signal Pipeline



A reproducible, observable, and Dockerized batch-processing pipeline built in Python for generating simple trading-style signals from OHLCV market data.



\## Objective



This project demonstrates core MLOps engineering practices including:



\* Configuration-driven execution

\* Deterministic and reproducible runs

\* Data validation and fault handling

\* Structured logging

\* Machine-readable metrics reporting

\* Containerized deployment using Docker



The pipeline processes market data, computes a rolling average on closing prices, generates binary signals, and exports execution metrics suitable for monitoring and automation workflows.



\---



\## Architecture



```text

&#x20;               +----------------+

&#x20;               |  config.yaml   |

&#x20;               +-------+--------+

&#x20;                       |

&#x20;                       v

+----------+     +-------------+     +----------------+

| data.csv | --> | Validation  | --> | Feature Engine |

+----------+     +-------------+     +----------------+

&#x20;                                           |

&#x20;                                           v

&#x20;                                 +-------------------+

&#x20;                                 | Rolling Mean      |

&#x20;                                 | Signal Generation |

&#x20;                                 +-------------------+

&#x20;                                           |

&#x20;                                           v

&#x20;                     +----------------+    +----------------+

&#x20;                     | metrics.json   |    | run.log        |

&#x20;                     +----------------+    +----------------+

```



\---



\## Configuration



The pipeline is configured through a YAML file.



Example:



```yaml

seed: 42

window: 5

version: "v1"

```



| Parameter | Description                 |

| --------- | --------------------------- |

| seed      | Controls reproducibility    |

| window    | Rolling mean window size    |

| version   | Pipeline version identifier |



\---



\## Signal Logic



The rolling mean is calculated using the configured window size.



```python

rolling\_mean = close.rolling(window=window).mean()

```



Binary signals are generated using:



```python

signal = 1 if close > rolling\_mean else 0

```



Rows without sufficient history for rolling mean calculation are excluded from signal evaluation.



\---



\## Validation Layer



The pipeline validates both configuration and input data before processing.



\### Configuration Validation



\* Required fields present

\* Valid YAML structure

\* Seed validation

\* Window validation

\* Version validation



\### Dataset Validation



\* Input file exists

\* File is readable

\* Dataset is non-empty

\* Required `close` column exists

\* Numeric conversion validation

\* Handles non-standard quoted CSV format



\---



\## Metrics Output



Successful executions generate structured metrics:



```json

{

&#x20; "version": "v1",

&#x20; "rows\_processed": 10000,

&#x20; "metric": "signal\_rate",

&#x20; "value": 0.4991,

&#x20; "latency\_ms": 55,

&#x20; "seed": 42,

&#x20; "status": "success"

}

```



Error scenarios generate:



```json

{

&#x20; "version": "v1",

&#x20; "status": "error",

&#x20; "error\_message": "Description of failure"

}

```



\---



\## Logging



The pipeline produces detailed execution logs containing:



\* Job start timestamp

\* Configuration details

\* Dataset statistics

\* Processing stages

\* Metrics summary

\* Error traces

\* Job completion status



Logs are written to:



```text

run.log

```



\---



\## Local Execution



Install dependencies:



```bash

pip install -r requirements.txt

```



Run the pipeline:



```bash

python run.py \\

&#x20; --input data.csv \\

&#x20; --config config.yaml \\

&#x20; --output metrics.json \\

&#x20; --log-file run.log

```



\---



\## Docker Execution



Build image:



```bash

docker build -t mlops-task .

```



Run container:



```bash

docker run --rm mlops-task

```



The container automatically:



\* Loads configuration

\* Processes market data

\* Generates metrics

\* Produces logs

\* Prints final metrics JSON to stdout



\---



\## Technology Stack



\* Python 3.9

\* Pandas

\* NumPy

\* PyYAML

\* Docker

\* Python Logging



\---



\## Key MLOps Concepts Demonstrated



\* Reproducibility

\* Configuration Management

\* Data Validation

\* Observability

\* Structured Metrics

\* Logging

\* Batch Processing

\* Containerization

\* Error Handling

\* Deployment Readiness



\---



\## Author



Pralisha Tripathy



M.Tech Integrated – Computational \& Data Science

VIT Bhopal University



