# Sales Data Analysis & Prediction

**Retail planning case study · Python · 2015–2018**

A retailer wants to know where sales translate into profit and how much revenue to plan for next year. This project audits a multi-table CSV, compares product and regional performance, and tests a 12-month revenue forecast against repeating the previous year.

[Executed notebook](notebooks/sales_analysis.ipynb) · [Data dictionary](data/README.md) · [Test predictions](reports/test_predictions.csv) · [2019 scenario](reports/forecast_2019.csv)

| Recorded revenue | Recorded profit | Profit margin | Orders | Average order |
|---:|---:|---:|---:|---:|
| $2,297,200.86 | $286,397.02 | 12.47% | 5,009 | $458.61 |

## What deserves attention?

**Furniture is second in revenue and last in profit.** It brought in $742,000 but kept only 2.49% as profit. Office Supplies generated slightly less revenue and earned $122,491 in profit. Tables lost $17,725. Review table pricing, discounts and fulfillment costs before expanding that line. The data cannot identify the cause of the losses.

![Revenue and profit by category](visualizations/categories.png)

Technology leads with $836,154 in sales and $145,455 in profit. [Category results](reports/categories.csv)

**Plan for a strong finish to the year.** November averaged $88,115 and February averaged $14,938. The annual maximum fell in September, November or December. Running one uniform monthly inventory plan would ignore this variation.

![Monthly sales in thousands by year](visualizations/seasonality.png)

| Question | Finding |
|---|---|
| [Which product led?](visualizations/products.png) | Canon imageCLASS 2200 Advanced Copier earned $61,599.82 in revenue. [Top ten](reports/top_products.csv) |
| [Which region led?](visualizations/regions.png) | West recorded $725,457.82, ahead of East by $46,676.58. [Region breakdown](reports/regions.csv) |
| [Does quantity explain sales?](visualizations/quantity.png) | Line quantity and sales have a weak positive Pearson correlation of 0.201. Unit prices vary widely. |

## Data and workflow

[Tableau describes Superstore](https://help.tableau.com/current/guides/get-started-tutorial/en-us/get-started-tutorial-connect.htm) as a fictional retailer. The [pinned CSV mirror](https://github.com/leonism/sample-superstore/blob/1daa6302c8ec9c9f1ef4f4bf7eeb251e53aa3eff/data/superstore.csv) has 10,800 records and 21 columns. The loader downloads and verifies the source on first use. This project treats financial values as USD.

1. **Inspect** the schema and separate 9,994 order lines from two extra headers, four staff entries and 800 return flags. Membership matching avoids multiplying sales. Refund amounts are unavailable. Totals use recorded line values.
2. **Clean** US dates and numbers. Mark 11 missing postal codes as unknown. There are zero exact sales duplicates. Retain one apparent repeat with a distinct row ID. Keep negative profits and large sales. The 1,167 high-value lines above the upper IQR fence contribute 64.3% of revenue.
3. **Analyze** with Pandas and NumPy. Compute realized unit revenue, aggregate margins and 48 continuous monthly totals. Plot seven views with Matplotlib and Seaborn.
4. **Forecast** with scikit-learn. All twelve predictions are made at the preceding December cutoff. No within-year updates.

## Can the models beat last year?

The target is monthly sales. A linear time trend and eleven month indicators are known at forecast time. Actual quantities, discounts, profits and prices for future orders are unavailable then. Random splitting would let later trends influence earlier forecasts.

Fit on 2015–16 and compare on 2017. **Ridge** had the lowest [validation MAE](reports/validation.csv) at $9,784.75, versus $12,699.01 for Linear Regression and $12,519.92 for repeating last year. Freeze that choice, refit through 2017 and evaluate the full 2018 holdout.

| 2018 model | MAE (USD) ↓ | RMSE (USD) ↓ | R² ↑ |
|---|---:|---:|---:|
| Linear Regression | **10,793.89** | 14,557.85 | 0.681 |
| Ridge, alpha 1 | 11,010.09 | **14,214.32** | **0.696** |
| Same month last year | 15,467.89 | 18,985.70 | 0.457 |

![2018 observed sales compared with three forecasts](visualizations/holdout.png)

Linear Regression had the lowest average absolute miss. Ridge penalizes large coefficients, tempering month effects estimated from only three observations each. It reduced errors in January and October but missed November by **$34,330**. Its lower RMSE reflects the balance of squared errors across all twelve months. R² measures variance explained relative to the test mean. It is not an accuracy percentage.

Linear Regression’s training MAE was $5,555, about half its test MAE. A flexible seasonal fit can overfit short histories. Excessive shrinkage can also underfit real peaks. More backtests would help distinguish these effects from a changing market.

## Next-year scenario

![Historical monthly sales and the 2019 scenario](visualizations/forecast.png)

Refitting the validation winner on all four years yields **$828,400.49 for 2019**. This is a historical scenario. The sample ends in 2018 and provides no 2019 actuals. Four annual cycles and no campaign calendar limit reliability. For operational use, collect more history, run rolling annual backtests, estimate prediction intervals and incorporate known promotion dates.

## Run locally

Tested on Windows with Python 3.14.8 and JupyterLab. Use Python 3.14 for the pinned environment. In the project directory run

~~~sh
python -m venv .venv
~~~

Activate with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS/Linux. Then run

~~~sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m jupyterlab notebooks/sales_analysis.ipynb
~~~

Choose the environment's Python kernel and **Run All Cells**. Tests and notebook share the same download cache. For offline setup see [data instructions](data/README.md). A headless run is also available.

~~~sh
python -m nbconvert --to notebook --execute --inplace notebooks/sales_analysis.ipynb --ExecutePreprocessor.timeout=180
~~~

The notebook regenerates the charts in **visualizations/** and small summary tables in **reports/**. [Preprocessing](src/preprocessing.py) and [forecasting](src/forecast.py) are separate modules. Models fit in memory in seconds. No binary model is required. [Seven tests](tests/test_sales.py) check source totals, cleaning rules, calendar continuity and prediction independence from test values.

MIT license for project code. The original data remains subject to its source terms.
