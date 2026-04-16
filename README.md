# Sports Performance Analytics

![Sports Analytics Tests](https://github.com/Djones-qa/sports-performance-analytics/actions/workflows/analytics-tests.yml/badge.svg)

A Python-based sports analytics pipeline that generates player and team data, runs statistical analysis, and produces visualizations.

## Project Structure

```
sports-performance-analytics/
├── data/           # SQL queries
├── scripts/        # Core modules (data_generator, analytics, visualizations)
├── tests/          # Pytest test suite (43 tests)
├── visuals/        # Generated chart outputs
├── notebooks/      # Jupyter notebooks
├── main.py         # Entry point
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Running Tests

```bash
python -m pytest tests/ -v
```
