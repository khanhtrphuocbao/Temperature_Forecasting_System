# Temperature forecasting for Ho Chi Minh City

Compares classical and neural time-series models on daily temperature from NASA POWER, with a crawler for the data and a sender that streams it to Azure Event Hubs.

```mermaid
flowchart LR
  N[NASA POWER API] --> C[crawl/main.py] --> F[data/*.csv]
  F --> M[model/*.ipynb]
  F --> S[sendtoehub/sendtoazure.py] --> A[Azure Event Hubs]
```

## Data

Daily records from 1 January 2000 to 30 November 2023 at 10.8767° N, 106.8099° E: temperature at 2 m (`T2M`), specific and relative humidity, precipitation, surface pressure and wind speed. Change the location or dates in `crawl/config.yaml`.

## Results saved in the notebooks

| Notebook | Model | Test RMSE | Test R² |
| --- | --- | ---: | ---: |
| `AR, MA and ARIMA.ipynb` | ARIMA | 0.628 °C | 0.912 |
| `RNN.ipynb` | RNN, 3 previous days | 0.049 (scaled) | 0.897 |
| `RNN.ipynb` | RNN, 5 previous days | 0.053 (scaled) | 0.882 |
| `RNN.ipynb` | RNN, 7 previous days | 0.073 (scaled) | 0.770 |

ARIMA(7,1,2) is refitted every day and tested one step ahead on 2020–2021. The RNNs are tested on the last 10% of their data, and their errors are on values scaled to 0–1. Compare the models by R² rather than RMSE, and only roughly, because the test sets differ. The RNN scaler was also fitted on the full series, test period included.

`Regression.ipynb` reports R² = 0.979, but it estimates temperature from humidity, rain and wind **of the same day**. That is not a forecast and should not be compared with the rows above.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python crawl/main.py                              # writes data/<lon>;<lat>.csv
```

To stream the file to Azure, copy `.env.example`, export both variables, then run:

```bash
python sendtoehub/sendtoazure.py "data/106.809947;10.876685.csv"
```

Each day is sent as one JSON event. Use a *Send*-only access policy and keep the connection string out of Git.

Tests: `pip install pytest && pytest`. They use fake services and do not call NASA or Azure.

## Limitations

- The notebooks were written for Google Colab and need their file paths changed to run locally.
- Models are compared on one location and one split, without a naive "same as yesterday" baseline.

## Publication

This work was published at IEEE COMNETSAT 2022. Bao-Khanh P. Truong, the owner of this repository, is a co-author.

> Quoc-Nam Nguyen, Chau-Thang Phan, Van-Nguyen Dinh, Bao-Khanh P. Truong, Thuy-Hong T. Dang, Trong-Hop Do. *A Small-Scale Temperature Forecasting System using Time Series Models Applied in Ho Chi Minh City.* [doi:10.1109/COMNETSAT56033.2022.9994437](https://ieeexplore.ieee.org/document/9994437)

## License

See [LICENSE](LICENSE).
