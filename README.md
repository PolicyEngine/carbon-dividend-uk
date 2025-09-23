# UK Carbon Tax and Dividend Analysis

This repository contains analysis tools for evaluating the distributional impacts of carbon tax and dividend policies on UK households.

## Overview

The analysis examines how different carbon tax rates (£100/tonne and £200/tonne CO2) combined with universal per-person dividend redistribution affect household incomes across different income deciles. The project uses PolicyEngine UK's microsimulation model to estimate these impacts for the years 2026-27 and 2027-28.

## Key Findings

- Approximately 70% of UK households gain income under the carbon dividend policy
- The lowest income households show a bimodal distribution: some gain significantly (>10%) while many lose substantially
- Higher carbon tax rates (£200/tonne) produce both larger gains for winners and larger losses for losers
- The policy has regressive elements, with the poorest households facing the most extreme impacts

## Usage

### Running the Multi-Scenario Analysis

To generate analysis for all four scenarios (2026-27 and 2027-28, £100/tonne and £200/tonne):

```bash
python carbon_dividend_analysis.py
```

This will:
- Analyse all four scenarios
- Generate distribution tables comparing household impacts
- Create visualisation charts for each scenario
- Save results to `carbon_dividend_results.md`

## Output Files

### Markdown Reports
- **carbon_dividend_results.md**: Complete statistical tables for all scenarios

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
