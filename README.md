# Bank Transaction Risk Analyzer

A comprehensive console-based application for analyzing banking transaction data to detect fraudulent activities and assess customer risk profiles. This tool provides a step-by-step pipeline for data loading, cleaning, feature engineering, risk scoring, and reporting.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Data Requirements](#data-requirements)
- [Pipeline Overview](#pipeline-overview)
- [Dependencies](#dependencies)
- [Testing](#testing)
- [Contributing](#contributing)

## Features

- **Data Loading and Validation**: Load transaction datasets from CSV files with automatic validation of required columns.
- **Data Cleaning**: Remove duplicates, handle missing values, fix data types, and validate transaction amounts based on balance consistency rules.
- **Feature Engineering**: Generate customer-level features including transaction counts, amount statistics, daily velocity, and rolling statistics.
- **Risk Scoring**: Compute statistical risk scores using z-score analysis and classify customers into risk bands (Low, Medium, High).
- **Transaction Flagging**: Extract and flag suspicious transactions based on fraud indicators.
- **Reporting**: Generate comprehensive text reports summarizing high-risk customers and overall fraud statistics.
- **Interactive Console Interface**: User-friendly menu-driven interface with arrow key navigation.
- **Modular Architecture**: Well-structured codebase with separate modules for data management, feature engineering, risk analysis, and reporting.

## Project Structure

```
bank-transaction-risk/
├── src/
│   └── bank_transaction_risk/
│       ├── __init__.py
│       ├── app/
│       │   ├── __init__.py
│       │   └── console_app.py          # Main console application
│       ├── data/
│       │   ├── __init__.py
│       │   ├── data_manager.py         # Data loading and validation
│       │   └── transaction_cleaner.py  # Data cleaning utilities
│       ├── features/
│       │   ├── __init__.py
│       │   └── features_builder.py     # Feature engineering
│       ├── reporting/
│       │   ├── __init__.py
│       │   └── report_generator.py     # Report generation
│       └── risk/
│           ├── __init__.py
│           ├── risk_score.py           # Risk scoring algorithms
│           └── transaction_flagger.py  # Fraud transaction extraction
├── data/                              # (not uploaded)
│   ├── raw/
│   │   └── raw_data.csv               # Input transaction data
│   └── processed/
│       ├── transactions_cleaned.csv   # Cleaned transaction data
│       └── features.csv               # Engineered features
├── reports/                           # (not uploaded)
│   ├── customer_risk_summary.csv      # Customer risk scores
│   ├── flagged_transactions.csv       # Flagged fraudulent transactions
│   └── report.txt                     # Summary report
├── tests/                             # Unit tests (not uploaded)
├── notebooks/                         # Draft notebooks (not uploaded)
├── main.py                            # Application entry point
├── setup.py                           # Package configuration
├── requirements.txt                   # Python dependencies
└── README.md                          # This file
```

## Installation

### Prerequisites

- Linux 20.04 or higher
- Python 3.8 or higher
- pip package manager

### Install from Source

1. Clone or download the project repository:
   ```bash
   git clone https://github.com/H-Elsherbiny/bank-transaction-risk.git
   cd bank-transaction-risk
   ```

2. Create a python virtual environment and activate it
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the package and its dependencies:
   ```bash
   pip3 install -r requirements.txt
   pip3 install -e .
   ```

## Usage

### Running the Application

Execute the main script:
```bash
python3 main.py
```

Or use the installed console script:
```bash
bank-risk-analyzer
```

### Interactive Menu

The application provides an interactive console interface with the following options:

1. **Load Dataset**: Load transaction data from a CSV file (defaults to `data/raw/raw_data.csv`)
2. **Clean & Validate Data**: Remove duplicates, handle missing values, and validate transaction consistency
3. **Build Features**: Engineer customer-level features for risk analysis
4. **Score Customers**: Compute risk scores using statistical methods
5. **Flag Suspicious Transactions**: Extract transactions marked as fraudulent
6. **Export Reports**: Generate summary reports and CSV exports
7. **Display Summary in Console**: View the generated risk report
8. **Exit**: Close the application

Navigate using arrow keys and press Enter to select an option.

### Programmatic Usage

You can also use individual components programmatically:

```python
from bank_transaction_risk.data import DataManager, TransactionCleaner
from bank_transaction_risk.features import FeaturesBuilder
from bank_transaction_risk.risk import RiskScorer, TransactionFlagger
from bank_transaction_risk.reporting import ReportGenerator

# Load data
manager = DataManager()
df = manager.load_transactions('path/to/transactions.csv')

# Clean data
cleaner = TransactionCleaner(df)
cleaned_df = cleaner.clean()

# Build features
builder = FeaturesBuilder(cleaned_df)
features_df = builder.engineer()

# Score risk
scorer = RiskScorer(features_df)
risk_df = scorer.score()

# Generate report
reporter = ReportGenerator(risk_df)
reporter.generate()
```

## Data Requirements

The data used in developing this application is [PaySim – Mobile Money Transactions](https://www.kaggle.com/datasets/ealaxi/paysim1).

The application expects transaction data in CSV format with the following required columns:

- `step`: Transaction step (integer)
- `type`: Transaction type (string)
- `amount`: Transaction amount (float)
- `nameOrig`: Origin account identifier (string)
- `nameDest`: Destination account identifier (string)
- `oldbalanceOrg`: Origin account balance before transaction (float)
- `newbalanceOrig`: Origin account balance after transaction (float)
- `oldbalanceDest`: Destination account balance before transaction (float)
- `newbalanceDest`: Destination account balance after transaction (float)
- `isFraud`: Fraud indicator (0 or 1, integer)
- `isFlaggedFraud`: Flagged fraud indicator (0 or 1, integer)

## Pipeline Overview

1. **Data Loading**: Validates and loads CSV transaction data
2. **Data Cleaning**:
   - Removes duplicate transactions
   - Handles missing values (drops rows with NaN)
   - Fixes data types
   - Validates amounts using balance consistency rules
3. **Feature Engineering**:
   - Transaction count per customer
   - Amount statistics (total, average, maximum)
   - Daily transaction velocity
   - Rolling statistics (mean, sum, standard deviation)
4. **Risk Scoring**:
   - Computes z-scores for all features
   - Calculates composite risk scores
   - Classifies customers into risk bands
5. **Transaction Flagging**: Extracts transactions with fraud indicators
6. **Reporting**: Generates summary reports with top-risk customers

## Dependencies

- `pandas`: Data manipulation and analysis
- `numpy`: Numerical computing
- `scipy`: Statistical functions (z-score calculations)
- `colorama`: Console text coloring

## Testing

The project includes comprehensive unit tests for all major components.

Test files cover:
- Data loading and validation
- Transaction cleaning
- Feature engineering
- Risk scoring
- Report generation
- Transaction flagging

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---