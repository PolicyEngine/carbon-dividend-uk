# UK Carbon Tax and Dividend Analysis

This repository contains analysis tools for evaluating the distributional impacts of carbon tax and dividend policies on UK households.

## Overview

The analysis examines how different carbon tax rates (£100/tonne and £200/tonne CO2) combined with universal per-person dividend redistribution affect household incomes across different income deciles. The project uses PolicyEngine UK's microsimulation model to estimate these impacts for the years 2026-27 and 2027-28.

## Key Findings

- Approximately 70% of UK households gain income under the carbon dividend policy
- The lowest income households show a bimodal distribution: some gain significantly (>10%) while many lose substantially
- Higher carbon tax rates (£200/tonne) produce both larger gains for winners and larger losses for losers
- The policy has regressive elements, with the poorest households facing the most extreme impacts

## Repository Structure

```
carbon-dividend-uk/
│
├── carbon_dividend_analysis.py         # Single scenario analysis (deprecated)
├── carbon_dividend_analysis2.py        # Original single-year analysis
├── carbon_dividend_analysis_multi.py   # Multi-scenario comparison analysis
├── carbon_dividend_analysis_report.md  # Comprehensive analysis report
├── carbon_dividend_results.md          # Detailed results tables
├── carbon_dividend_analysis.ipynb      # Jupyter notebook for exploration
└── *.png                               # Generated visualisation charts
```

## Installation

### Prerequisites

- Python 3.10+ (tested with Python 3.13)
- Anaconda or Miniconda (recommended)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/carbon-dividend-uk.git
cd carbon-dividend-uk
```

2. Create and activate a conda environment:
```bash
conda create -n carbon-dividend python=3.13
conda activate carbon-dividend
```

3. Install required packages:
```bash
pip install policyengine-uk pandas plotly kaleido==0.2.1
```

Note: Use kaleido version 0.2.1 for compatibility with the current plotly version.

## Usage

### Running the Multi-Scenario Analysis

To generate analysis for all four scenarios (2026-27 and 2027-28, £100/tonne and £200/tonne):

```bash
python carbon_dividend_analysis_multi.py
```

This will:
- Analyse all four scenarios
- Generate distribution tables comparing household impacts
- Create visualisation charts for each scenario
- Save results to `carbon_dividend_results.md`

### Running Single Scenario Analysis

To analyse a specific year and carbon tax rate:

```bash
python carbon_dividend_analysis2.py
```

Edit the configuration variables at the top of the file:
```python
YEAR = 2026
CARBON_TAX_RATE = 100  # £ per tonne of CO2
```

## Output Files

### Markdown Reports
- **carbon_dividend_results.md**: Complete statistical tables for all scenarios
- **carbon_dividend_analysis_report.md**: Formatted report with analysis and interpretation

### Visualisations
The analysis generates horizontal stacked bar charts showing income changes by decile:
- `carbon_dividend_100_2026.png`
- `carbon_dividend_200_2026.png`
- `carbon_dividend_100_2027.png`
- `carbon_dividend_200_2027.png`

### Key Tables Generated

1. **Revenue Generation and Household Income Impact**: Carbon tax revenue and average household incomes
2. **Overall Household Distribution**: Number and percentage of households in each gain/loss category
3. **Average Gains and Losses**: Mean income changes for gaining and losing households
4. **Decile Analysis**: Income changes by baseline income decile
5. **Lowest Income Impact**: Detailed breakdown for the poorest 10% of households

## Methodology

The analysis uses:
- **Data Source**: PolicyEngine UK Enhanced FRS 2023-24 dataset
- **Microsimulation**: PolicyEngine UK microsimulation model
- **Carbon Tax**: Applied at £100 or £200 per tonne CO2 equivalent
- **Dividend Distribution**: Equal per-person payment to all UK residents
- **Income Categories**: Changes categorised as Gain >10%, Gain 5-10%, Gain <5%, No change (<£10), Lose <5%, Lose 5-10%, Lose >10%
- **Weighting**: All statistics weighted to represent UK population

## Key Metrics

- **Carbon Tax Revenue**: £55.8-56.1bn (£100/tonne) or £111.7-112.1bn (£200/tonne)
- **Per-Person Dividend**: £789 (£100/tonne) or £1,577 (£200/tonne)
- **Households Gaining**: ~70% across all scenarios
- **Average Gain**: £1,061-1,062 (£100/tonne) or £2,122-2,125 (£200/tonne)
- **Average Loss**: £2,522-2,525 (£100/tonne) or £5,043-5,050 (£200/tonne)

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is open source. Please check with PolicyEngine regarding the use of their microsimulation model and data.

## Acknowledgements

- **PolicyEngine UK** for providing the microsimulation model and dataset
- **UBI Center** for initial carbon tax modelling framework
- Analysis conducted for policy research purposes

## Contact

For questions about this analysis, please open an issue in this repository.

## Citation

If you use this analysis in your research, please cite:
```
UK Carbon Tax and Dividend Analysis (2024)
https://github.com/yourusername/carbon-dividend-uk
```