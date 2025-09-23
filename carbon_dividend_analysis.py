from policyengine_uk import Microsimulation
from policyengine_uk import Scenario
import pandas as pd
import plotly.express as px

# Configuration for all scenarios
YEARS = [2026, 2027]
CARBON_TAX_RATES = [100, 200]  # £ per tonne of CO2
DATASET = "hf://policyengine/policyengine-uk-data/enhanced_frs_2023_24.h5"

# Store results for all scenarios
all_results = {}

def run_analysis(year, carbon_rate):
    """Run complete analysis for a single scenario"""

    print(f"\n{'='*60}")
    print(f"Running analysis for {year} with £{carbon_rate}/tonne carbon tax")
    print('='*60)

    # Create scenario
    scenario = Scenario(parameter_changes={
        "gov.contrib.ubi_center.carbon_tax.rate":{
            str(year): carbon_rate,
        }
    })

    # Create simulations
    baseline = Microsimulation(dataset=DATASET)
    reformed = Microsimulation(dataset=DATASET, scenario=scenario)

    # Calculate basic income impacts
    baseline_income = baseline.calculate("household_net_income", period=year)
    reformed_income = reformed.calculate("household_net_income", period=year)
    difference_income = reformed_income - baseline_income
    carbon_tax_revenue = -difference_income.sum()

    household_net_income = reformed.calculate("household_net_income", year, map_to="household")
    baseline_household_net_income = baseline.calculate("household_net_income", year, map_to="household")

    # Load person-level data
    vars_to_load = ['person_id', 'employment_income', 'household_net_income',
                    'person_weight', 'household_weight', 'household_id']

    people_dict = {}
    for var in vars_to_load:
        people_dict[var] = reformed.calculate(var, year, map_to="person").values

    people_df = pd.DataFrame(people_dict)

    # Calculate household sizes
    hh_sizes = people_df.groupby('household_id').size()
    people_df['calculated_hh_size'] = people_df['household_id'].map(hh_sizes)

    # Calculate per-person dividend
    per_person_dividend = -difference_income.sum() / people_df['person_weight'].sum()

    # Calculate carbon dividend per household
    people_df['carbon_dividend'] = people_df['calculated_hh_size'] * per_person_dividend
    people_df['household_net_income_with_dividend'] = people_df['household_net_income'] + people_df['carbon_dividend']

    # Create baseline data
    baseline_dict = {}
    for var in vars_to_load:
        baseline_dict[var] = baseline.calculate(var, year, map_to="person").values

    baseline_df = pd.DataFrame(baseline_dict)

    # Calculate household sizes for baseline
    baseline_hh_sizes = baseline_df.groupby('household_id').size()
    baseline_df['calculated_hh_size'] = baseline_df['household_id'].map(baseline_hh_sizes)

    # Create household-level comparison data
    baseline_households = baseline_df.groupby('household_id').agg({
        'household_net_income': 'first',
        'household_weight': 'first'
    }).reset_index()

    reform_households = people_df.groupby('household_id').agg({
        'household_net_income_with_dividend': 'first',
        'household_weight': 'first'
    }).reset_index()

    # Calculate income changes
    comparison_df = baseline_households.merge(reform_households, on='household_id', suffixes=('_baseline', '_reform'))

    comparison_df['income_change_pct'] = (
        (comparison_df['household_net_income_with_dividend'] -
         comparison_df['household_net_income']) /
        comparison_df['household_net_income'] * 100
    )

    comparison_df['income_change_abs'] = (
        comparison_df['household_net_income_with_dividend'] -
        comparison_df['household_net_income']
    )

    # Categorize changes
    def categorize_change(row):
        abs_change = abs(row['income_change_abs'])
        pct_change = row['income_change_pct']

        if abs_change < 10:  # Less than £10 change
            return 'No change'
        elif pct_change > 10:
            return 'Gain >10%'
        elif pct_change > 5:
            return 'Gain 5-10%'
        elif pct_change > 0:
            return 'Gain <5%'
        elif pct_change >= -5:
            return 'Lose <5%'
        elif pct_change >= -10:
            return 'Lose 5-10%'
        else:
            return 'Lose >10%'

    comparison_df['loss_category'] = comparison_df.apply(categorize_change, axis=1)

    # Calculate weighted proportions
    total_households = comparison_df['household_weight_baseline'].sum()

    # Income decile analysis
    comparison_df['income_decile'] = pd.qcut(
        comparison_df['household_net_income'],
        10,
        labels=[f'Decile {i}' for i in range(1, 11)]
    )

    # Store results
    results = {
        'carbon_tax_revenue': carbon_tax_revenue,
        'baseline_avg_income': baseline_household_net_income.mean(),
        'reform_avg_income': household_net_income.mean(),
        'per_person_dividend': per_person_dividend,
        'comparison_df': comparison_df,
        'total_households': total_households,
    }

    # Calculate summary statistics
    # Detailed categories with averages
    overall_stats = {}
    detailed_categories = ['Gain >10%', 'Gain 5-10%', 'Gain <5%', 'No change', 'Lose <5%', 'Lose 5-10%', 'Lose >10%']

    for category in detailed_categories:
        cat_households = comparison_df[comparison_df['loss_category'] == category]

        if len(cat_households) > 0:
            cat_count = cat_households['household_weight_baseline'].sum()
            cat_pct = (cat_count / total_households) * 100

            # Calculate average change for this category
            if 'Gain' in category or 'Lose' in category:
                avg_change = (cat_households['income_change_pct'] * cat_households['household_weight_baseline']).sum() / cat_households['household_weight_baseline'].sum()
            else:
                avg_change = 0

            overall_stats[category] = {
                'count': cat_count,
                'percentage': cat_pct,
                'avg_change': avg_change
            }

    # Gaining households average
    gaining = comparison_df[comparison_df['income_change_pct'] > 0]
    if len(gaining) > 0:
        avg_gain_pct = (gaining['income_change_pct'] * gaining['household_weight_baseline']).sum() / gaining['household_weight_baseline'].sum()
        avg_gain_abs = (gaining['income_change_abs'] * gaining['household_weight_baseline']).sum() / gaining['household_weight_baseline'].sum()
        overall_stats['avg_gain'] = {'percentage': avg_gain_pct, 'absolute': avg_gain_abs}

    # Losing households average
    losing = comparison_df[comparison_df['income_change_pct'] < 0]
    if len(losing) > 0:
        avg_loss_pct = (losing['income_change_pct'] * losing['household_weight_baseline']).sum() / losing['household_weight_baseline'].sum()
        avg_loss_abs = (losing['income_change_abs'] * losing['household_weight_baseline']).sum() / losing['household_weight_baseline'].sum()
        overall_stats['avg_loss'] = {'percentage': avg_loss_pct, 'absolute': avg_loss_abs}

    results['overall_stats'] = overall_stats

    # Decile 1 analysis
    decile1 = comparison_df[comparison_df['income_decile'] == 'Decile 1']
    decile1_stats = {}
    for category in ['Gain >10%', 'Gain 5-10%', 'Gain <5%', 'No change', 'Lose <5%', 'Lose 5-10%', 'Lose >10%']:
        cat_households = decile1[decile1['loss_category'] == category]
        if len(cat_households) > 0:
            cat_count = cat_households['household_weight_baseline'].sum()
            decile1_total = decile1['household_weight_baseline'].sum()
            cat_pct = (cat_count / decile1_total) * 100
            decile1_stats[category] = cat_pct
        else:
            decile1_stats[category] = 0

    results['decile1_stats'] = decile1_stats

    # Add decile-level average changes
    decile_avg_change = comparison_df.groupby('income_decile').apply(
        lambda x: (x['income_change_pct'] * x['household_weight_baseline']).sum() / x['household_weight_baseline'].sum()
    ).round(1)
    results['decile_avg_change'] = decile_avg_change.to_dict()

    # Average gain by decile (among gaining households only)
    decile_avg_gain = {}
    for decile_name in comparison_df['income_decile'].cat.categories:
        decile_data = comparison_df[comparison_df['income_decile'] == decile_name]
        gaining_households = decile_data[decile_data['income_change_pct'] > 0]

        if len(gaining_households) > 0:
            weighted_avg_gain = (gaining_households['income_change_pct'] * gaining_households['household_weight_baseline']).sum() / gaining_households['household_weight_baseline'].sum()
            decile_avg_gain[decile_name] = weighted_avg_gain
        else:
            decile_avg_gain[decile_name] = None
    results['decile_avg_gain'] = decile_avg_gain

    # Average loss by decile (among losing households only)
    decile_avg_loss = {}
    for decile_name in comparison_df['income_decile'].cat.categories:
        decile_data = comparison_df[comparison_df['income_decile'] == decile_name]
        losing_households = decile_data[decile_data['income_change_pct'] < 0]

        if len(losing_households) > 0:
            weighted_avg_loss = (losing_households['income_change_pct'] * losing_households['household_weight_baseline']).sum() / losing_households['household_weight_baseline'].sum()
            decile_avg_loss[decile_name] = weighted_avg_loss
        else:
            decile_avg_loss[decile_name] = None
    results['decile_avg_loss'] = decile_avg_loss

    # Create plot for this scenario
    decile_analysis = comparison_df.groupby(['income_decile', 'loss_category']).agg({
        'household_weight_baseline': 'sum'
    }).unstack(fill_value=0)

    decile_totals = comparison_df.groupby('income_decile')['household_weight_baseline'].sum()
    decile_proportions = decile_analysis.div(decile_totals, axis=0) * 100

    # Create the plot
    create_plot(decile_proportions, carbon_rate, year)

    return results

def create_plot(decile_proportions, carbon_rate, year):
    """Create and save plot for a single scenario"""

    categories = ['Gain >10%', 'Gain 5-10%', 'Gain <5%', 'No change', 'Lose <5%', 'Lose 5-10%', 'Lose >10%']

    if isinstance(decile_proportions.columns, pd.MultiIndex):
        baseline_df = decile_proportions.copy()
        baseline_df.columns = baseline_df.columns.get_level_values(1)
    else:
        baseline_df = decile_proportions.copy()

    baseline_df = baseline_df.reset_index()
    decile_column = baseline_df.columns[0]
    existing_categories = [cat for cat in categories if cat in baseline_df.columns]

    df_long = baseline_df.melt(
        id_vars=decile_column,
        value_vars=existing_categories,
        var_name='Income Change',
        value_name='Population Share'
    )

    df_long = df_long.rename(columns={decile_column: 'Income Decile'})

    color_map = {
        'Gain >10%': '#1f4e79',
        'Gain 5-10%': '#4472C4',
        'Gain <5%': '#8DB4E2',
        'No change': '#E7E6E6',
        'Lose <5%': '#AFABAB',
        'Lose 5-10%': '#7F7F7F',
        'Lose >10%': '#404040'
    }

    fig = px.bar(
        df_long,
        y='Income Decile',
        x='Population Share',
        color='Income Change',
        orientation='h',
        color_discrete_map=color_map,
        text='Population Share'
    )

    fig.update_layout(
        title=f"Household income change by decile under £{carbon_rate}/tonne carbon dividend, {year}-{str(year+1)[-2:]}",
        xaxis_title="Population share (%)",
        yaxis_title="Income decile",
        legend_title="Change in income",
        xaxis=dict(range=[0, 100]),
        yaxis=dict(autorange="reversed"),
        template="simple_white"
    )

    fig.update_traces(
        texttemplate='%{text:.0f}%',
        textposition='inside'
    )

    # Save figure
    fig.write_image(
        f"carbon_dividend_{carbon_rate}_{year}.png",
        width=1200,
        height=800,
        scale=2
    )
    print(f"Saved plot: carbon_dividend_{carbon_rate}_{year}.png")

def create_comparison_tables():
    """Create comparison tables for all scenarios"""

    # Table 1: Revenue and Income Impact
    revenue_table = []
    for year in YEARS:
        for rate in CARBON_TAX_RATES:
            key = f"{year}_{rate}"
            if key in all_results:
                res = all_results[key]
                revenue_table.append({
                    'Scenario': f"£{rate}/tonne",
                    'Year': f"{year}-{str(year+1)[-2:]}",
                    'Carbon tax revenue': f"£{res['carbon_tax_revenue']/1e9:.1f}bn",
                    'Baseline avg HH income': f"£{res['baseline_avg_income']/1000:.1f}k",
                    'Reform avg HH income': f"£{res['reform_avg_income']/1000:.1f}k",
                    'Per-person dividend': f"£{res['per_person_dividend']:.0f}"
                })

    revenue_df = pd.DataFrame(revenue_table)

    # Table 2: Detailed Household Distribution with averages
    distribution_detailed = []
    for year in YEARS:
        for rate in CARBON_TAX_RATES:
            key = f"{year}_{rate}"
            if key in all_results:
                stats = all_results[key]['overall_stats']
                row_data = {
                    'Scenario': f"£{rate}/tonne {year}-{str(year+1)[-2:]}"
                }

                # Add each category with counts, percentages, and average changes
                for category in ['Gain >10%', 'Gain 5-10%', 'Gain <5%', 'No change', 'Lose <5%', 'Lose 5-10%', 'Lose >10%']:
                    if category in stats:
                        count = stats[category]['count']
                        pct = stats[category]['percentage']
                        avg_change = stats[category].get('avg_change', 0)

                        if category == 'No change':
                            row_data[category] = f"{count/1000:.0f}k ({pct:.1f}%)"
                        else:
                            row_data[category] = f"{count/1e6:.2f}M ({pct:.1f}%), avg: {avg_change:+.1f}%"

                # Add totals for gaining and losing households
                if 'avg_gain' in stats:
                    row_data['All gaining HHs'] = f"{stats['avg_gain']['percentage']:.1f}%"
                if 'avg_loss' in stats:
                    row_data['All losing HHs'] = f"{stats['avg_loss']['percentage']:.1f}%"

                distribution_detailed.append(row_data)

    distribution_detailed_df = pd.DataFrame(distribution_detailed)

    # Table 3: Average Gains and Losses
    gains_losses_table = []
    for year in YEARS:
        for rate in CARBON_TAX_RATES:
            key = f"{year}_{rate}"
            if key in all_results:
                stats = all_results[key]['overall_stats']
                gains_losses_table.append({
                    'Scenario': f"£{rate}/tonne",
                    'Year': f"{year}-{str(year+1)[-2:]}",
                    'Avg gain (gaining HHs)': f"£{stats.get('avg_gain', {}).get('absolute', 0):.0f}",
                    'Avg loss (losing HHs)': f"£{abs(stats.get('avg_loss', {}).get('absolute', 0)):.0f}"
                })

    gains_losses_df = pd.DataFrame(gains_losses_table)

    # Table 4: Decile 1 Distribution
    decile1_table = []
    for year in YEARS:
        for rate in CARBON_TAX_RATES:
            key = f"{year}_{rate}"
            if key in all_results:
                d1_stats = all_results[key]['decile1_stats']
                decile1_table.append({
                    'Scenario': f"£{rate}/tonne {year}-{str(year+1)[-2:]}",
                    'Gain >10%': f"{d1_stats.get('Gain >10%', 0):.1f}%",
                    'Gain 5-10%': f"{d1_stats.get('Gain 5-10%', 0):.1f}%",
                    'Gain <5%': f"{d1_stats.get('Gain <5%', 0):.1f}%",
                    'No change': f"{d1_stats.get('No change', 0):.1f}%",
                    'Lose <5%': f"{d1_stats.get('Lose <5%', 0):.1f}%",
                    'Lose 5-10%': f"{d1_stats.get('Lose 5-10%', 0):.1f}%",
                    'Lose >10%': f"{d1_stats.get('Lose >10%', 0):.1f}%"
                })

    decile1_df = pd.DataFrame(decile1_table)

    # Table 5: Average Income Change by Decile
    decile_change_table = []
    for decile_num in range(1, 11):
        decile_name = f"Decile {decile_num}"
        row = {'Decile': decile_name}
        for year in YEARS:
            for rate in CARBON_TAX_RATES:
                key = f"{year}_{rate}"
                if key in all_results and 'decile_avg_change' in all_results[key]:
                    change = all_results[key]['decile_avg_change'].get(decile_name, 0)
                    col_name = f"£{rate}/tonne {year}-{str(year+1)[-2:]}"
                    row[col_name] = f"{change:+.1f}%"
        decile_change_table.append(row)

    decile_change_df = pd.DataFrame(decile_change_table)

    # Table 6: Average Gain by Decile (among gaining households)
    decile_gain_table = []
    for decile_num in range(1, 11):
        decile_name = f"Decile {decile_num}"
        row = {'Decile': decile_name}
        for year in YEARS:
            for rate in CARBON_TAX_RATES:
                key = f"{year}_{rate}"
                if key in all_results and 'decile_avg_gain' in all_results[key]:
                    gain = all_results[key]['decile_avg_gain'].get(decile_name)
                    col_name = f"£{rate}/tonne {year}-{str(year+1)[-2:]}"
                    if gain is not None:
                        row[col_name] = f"+{gain:.1f}%"
                    else:
                        row[col_name] = "No gaining HHs"
        decile_gain_table.append(row)

    decile_gain_df = pd.DataFrame(decile_gain_table)

    # Table 7: Average Loss by Decile (among losing households)
    decile_loss_table = []
    for decile_num in range(1, 11):
        decile_name = f"Decile {decile_num}"
        row = {'Decile': decile_name}
        for year in YEARS:
            for rate in CARBON_TAX_RATES:
                key = f"{year}_{rate}"
                if key in all_results and 'decile_avg_loss' in all_results[key]:
                    loss = all_results[key]['decile_avg_loss'].get(decile_name)
                    col_name = f"£{rate}/tonne {year}-{str(year+1)[-2:]}"
                    if loss is not None:
                        row[col_name] = f"{loss:.1f}%"
                    else:
                        row[col_name] = "No losing HHs"
        decile_loss_table.append(row)

    decile_loss_df = pd.DataFrame(decile_loss_table)

    return revenue_df, distribution_detailed_df, gains_losses_df, decile1_df, decile_change_df, decile_gain_df, decile_loss_df

def save_results_to_markdown():
    """Save all results to a markdown file"""

    revenue_df, distribution_detailed_df, gains_losses_df, decile1_df, decile_change_df, decile_gain_df, decile_loss_df = create_comparison_tables()

    with open('carbon_dividend_results.md', 'w') as f:
        f.write("# Carbon Tax and Dividend Analysis Results\n\n")
        f.write("Analysis of carbon tax and dividend policies for UK households\n\n")

        f.write("## Scenarios Analyzed\n")
        f.write("- Years: 2026-27 and 2027-28\n")
        f.write("- Carbon tax rates: £100/tonne and £200/tonne\n\n")

        f.write("## Revenue Generation and Household Income Impact\n\n")
        f.write(revenue_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Overall Household Distribution by Income Change (Detailed)\n\n")
        f.write("Shows household counts, percentages, and average income change for each category.\n\n")
        f.write(distribution_detailed_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Average Gains and Losses by Scenario\n\n")
        f.write(gains_losses_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Average Income Change by Baseline Income Decile\n\n")
        f.write("Shows the average percentage change in income for all households in each decile.\n\n")
        f.write(decile_change_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Average Percentage Gain by Decile (Among Gaining Households Only)\n\n")
        f.write("Shows the average gain for households that experience an income increase.\n\n")
        f.write(decile_gain_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Average Percentage Loss by Decile (Among Losing Households Only)\n\n")
        f.write("Shows the average loss for households that experience an income decrease.\n\n")
        f.write(decile_loss_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Lowest Income Households (Decile 1) Impact Distribution\n\n")
        f.write(decile1_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Notes\n\n")
        f.write("- All households are weighted to represent the UK population\n")
        f.write("- Income changes less than £10 are categorized as 'No change'\n")
        f.write("- Deciles are based on baseline household income (before carbon tax)\n")
        f.write("- Carbon dividend is distributed equally per person\n")
        f.write("- M = millions, k = thousands\n")
        f.write("- 'avg' shows the average percentage change within each category\n")

    print("\nResults saved to carbon_dividend_results.md")

# Main execution
if __name__ == "__main__":
    # Run analysis for all scenarios
    for year in YEARS:
        for carbon_rate in CARBON_TAX_RATES:
            results = run_analysis(year, carbon_rate)
            all_results[f"{year}_{carbon_rate}"] = results

    # Save comparison tables to markdown
    save_results_to_markdown()

    # Print summary
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)
    print(f"Generated {len(YEARS) * len(CARBON_TAX_RATES)} plots:")
    for year in YEARS:
        for rate in CARBON_TAX_RATES:
            print(f"  - carbon_dividend_{rate}_{year}.png")
    print("\nAll results saved to: carbon_dividend_results.md")