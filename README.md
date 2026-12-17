\# TSX Stock Screener



A modular Python-based equity screener that automates market

data acquisition, technical indicator computation, and

multi-factor momentum scoring across 220+ Canadian equities.



\## Overview



The screener identifies and ranks stocks based on recent

price momentum, underlying trends, relative strength, and

trading volume.



Each stock receives a configurable score from 0 to 100.

The 15 highest-scoring stocks are displayed in a ranked

terminal report.



\## Features



\- Automated ticker retrieval from iShares XIC ETF holdings

\- Six months of historical daily market data via Yahoo Finance

\- Local CSV caching for offline analysis

\- Vectorized technical indicator calculations using Pandas

\- Configurable five-factor momentum scoring algorithm

\- Automated stock ranking

\- Basic download error handling



\## System Architecture



```mermaid

flowchart TD

&#x20;   A\[BlackRock XIC Holdings] --> B\[tickers.py]

&#x20;   B --> C\[collect\_data.py]

&#x20;   Y\[Yahoo Finance] --> D\[prices.py]

&#x20;   D --> C

&#x20;   C --> E\[(Local CSV Cache)]

&#x20;   E --> F\[run\_screener.py]

&#x20;   F --> G\[indicators.py]

&#x20;   G --> H\[scorer.py]

&#x20;   H --> I\[Ranked Top 15 Stocks]

```



\## Scoring Methodology



Each stock is evaluated using five criteria, with a

maximum of 20 points per criterion.



| Criterion | Maximum Score Condition | Weight |

|---|---|---:|

| Price vs. MA50 | 10% above the moving average | 20% |

| MA50 slope | 3% increase over 10 trading days | 20% |

| Recent momentum | 10% return over 10 trading days | 20% |

| Relative volume | 2x the 20-day average volume | 20% |

| RSI-14 | RSI equal to 60 | 20% |



The first four criteria use bounded linear scaling.

RSI uses a custom piecewise scoring function that

rewards values near 60.



The total momentum score is the sum of all five

individual scores. It is a ranking metric, not a

probability of future profitability.



\## Project Structure



```text

tsx-stock-screener/

├── tickers.py

├── prices.py

├── collect\_data.py

├── indicators.py

├── scorer.py

├── run\_screener.py

├── requirements.txt

├── .gitignore

└── README.md

```



| Module | Responsibility |

|---|---|

| tickers.py | Retrieves and cleans stock ticker symbols |

| prices.py | Downloads historical market data |

| collect\_data.py | Collects and caches stock data |

| indicators.py | Calculates technical indicators |

| scorer.py | Calculates individual and total scores |

| run\_screener.py | Processes, ranks, and displays stocks |



\## Installation



\### Prerequisites



\- Python 3

\- Git

\- Internet connection for initial data collection



Clone the repository:



```bash

git clone https://github.com/nadeef-talukder/tsx-stock-screener.git

cd tsx-stock-screener

```



Create a virtual environment on Windows:



```powershell

py -m venv venv

.\\venv\\Scripts\\Activate.ps1

```



Install dependencies:



```powershell

python -m pip install -r requirements.txt

```



\## Usage



Download historical market data:



```powershell

python collect\_data.py

```



Run the screener:



```powershell

python run\_screener.py

```



Downloaded data is stored in a locally generated

price\_cache directory, allowing repeated screening

without downloading data again.



\## Example Output



The following results were reproduced using an archived

dataset primarily dated September 22, 2026.



```text

\--- SCREEN SUMMARY ---

Scored: 222 / 222

Skipped: 0 / 222



\--- TOP RANKED STOCKS ---

Ticker     TotalScore

SXGC.TO          75.2

WDO.TO           68.6

TKO.TO           67.9

IAU.TO           67.9

SSRM.TO          66.9

SHOP.TO          66.3

```



The full terminal output includes individual rule scores

and supporting indicator values.



\## Technical Skills



\- Python

\- Pandas and numerical computation

\- HTTP requests and external data integration

\- Data preprocessing and validation fundamentals

\- File I/O and local data caching

\- Modular software architecture

\- Quantitative financial analysis



\## Known Limitations



\- Scoring weights and thresholds have not been historically

&#x20; validated through backtesting.

\- The stock universe is based on XIC holdings rather than

&#x20; every TSX-listed equity.

\- Unofficial data endpoints may change or become unavailable.

\- Cached data may be stale or contain incomplete records.

\- Intraday data may distort closing-price and volume measures.

\- RSI uses simple rolling averages instead of Wilder smoothing.

\- No transaction cost modelling, position sizing, or automated

&#x20; trade execution is implemented.



\## Future Development



\- Improve data freshness and validation

\- Implement historical backtesting

\- Evaluate scoring weights and thresholds

\- Incorporate volatility and risk metrics

\- Develop entry and exit evaluation

\- Benchmark indicator computation and performance



\## Project Status



Phase 1: Completed stock screening and ranking engine.



Developed as an independent educational project exploring

Python software engineering, financial data processing,

and quantitative research.



\## Disclaimer



This project is intended for educational and research

purposes only. It does not provide financial advice,

guarantee investment returns, or execute trades.



\## Author



Nadeef Talukder

GitHub: https://github.com/nadeef-talukder

