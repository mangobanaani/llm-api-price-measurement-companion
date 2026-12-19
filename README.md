# Weekly LLM API prices

Compare price changes for continuing listings with the lowest price available at a fixed benchmark score. The data cover nine sellers and an OpenRouter comparison from archived pricing pages in 2023–2026.

With recent observations at both ends of a week, 28 of 5,042 comparisons show a price change under the snapshot rule (0.56%). Following model names across versions gives 31 of 4,654 (0.67%). At the May 2024 GPT-4o benchmark threshold, the lowest listed price fell from $5.25 to $0.175 per million tokens in the last week of December 2024.

[Contributing](CONTRIBUTING.md)

## Run the analysis

Tested with Python 3.10 and pandas 2.2 and 2.3. Run these commands from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
make install
make
```

`make test` checks the archive counts, weekly repricing frequencies, minimum prices, the OpenRouter comparison and the eleven equal-input-price successions. `make results` prints the results. After installation, both run offline. Without Make, run `python -m unittest -v test_analysis` and `python analysis.py`.

To explore the data in pandas, for example, change the benchmark threshold or inspect the weekly prices directly.

```python
import pandas as pd
from analysis import minima

weekly = pd.read_csv("data/weekly.csv.gz", parse_dates=["week"])
print(weekly.query("rule == 'snapshot' and staleness_days <= 6").head())
print(minima(cutoff=129.05).loc["2024-12-23":"2024-12-30"])
```

## Data and scope

The analysis starts with processed weekly observations. It runs locally without downloading archived HTML. The sensitivity endpoints are supplied estimates. The script calculates their price ratios directly.

| File under `data/` | Contents |
| --- | --- |
| `captures.csv.gz` | 4,451 [Wayback Machine](https://web.archive.org/) records for nine sellers. Each row gives the seller, UTC timestamp, source URL and SHA-256 of the archived file. |
| `weekly.csv.gz` | Weekly input and output prices in USD per million tokens. A listing is identified by host and model key within each product rule. Staleness is the age in days of the capture on that Monday. |
| `offers.csv.gz` | Scored offers on the tracked menu and OpenRouter. The columns `pin` and `pout` give input and output prices. The blended price is `(3 * pin + pout) / 4`. |
| `frontier.csv` | Reference weekly minima and the models offering them, used to check the recalculated series. |
| `endpoints.csv` | First and last prices and dates for each capture, eligibility and channel comparison. |
| `successions.csv` | 28 predecessor and successor pairs. Ratios divide successor prices by predecessor prices. A blank denotes an unavailable value in the score comparison. |

Pandas reads the compressed CSVs directly. The snapshot rule separates dated OpenAI versions. The alias rule follows a posted name across upgrades. Repricing requires consecutive Mondays and a change in at least one of the two prices. A gap contributes no comparison.

## License

The original code and derived data are available under [CC BY 4.0](LICENSE). Third-party materials retain their own terms. Benchmark scores are extracted from the [Epoch Capabilities Index](https://epoch.ai/eci), October 2026 vintage, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The scores have been matched to weekly listings and succession pairs.
