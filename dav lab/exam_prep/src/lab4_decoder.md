# LAB 4 DECODER: read the question → pick the tool → write the line

## If you freeze: do these 4 steps
1. **Underline the nouns.** Which columns does the question name? (Country, StockCode, Month, Revenue, Quantity)
2. **Find the clue word** in the table below. It tells you the tool.
3. **Write the matching line** from this sheet and change only the names and values.
4. **Print it.** If it looks wrong, add a `# comment` saying what you tried, then move on.

## Clue word → tool
| The question says… | Tool |
|---|---|
| "load", "file", "csv" | `pd.read_csv('file.csv', encoding='ISO-8859-1', dtype={'InvoiceNo': str, 'StockCode': str})` |
| "remove cancelled / negative / invalid" | make a True/False condition, then `df[condition]` |
| "make … the index", "hierarchical index" | `set_index([...])` |
| "total / average / count **per** A, B, C" | `groupby([...]).agg(Name=('col', 'sum'))` |
| "every combination", "including zero sales", "complete grid" | `from_product` + `reindex` + `fillna(0)` |
| "these specific pairs", "pairs of your choice" | `from_tuples` |
| "all rows for **one value of the FIRST level**" (one country) | `summary.loc['Germany']` |
| "this country **and** this product" | `summary.loc[('France', '85123A')]` |
| "a **range** or a list on a **middle/last** level", "**in one .loc call**" | `summary.loc[idx[ ... ], :]` |
| "one value of a level, **by name**", "cross-section", "without resetting" | `summary.xs(value, level='Name')` |
| "keep / without dropping the level" | add `drop_level=False` to `xs` |
| "error when slicing", "lexsorted", "why sort" | `summary.sort_index()` + `is_monotonic_increasing` |
| "flat", "before merge / export", "back to columns" | `reset_index()` |
| "map / lookup table / add region" | `pd.DataFrame({...})` + `merge(..., on='Country', how='left')` |
| "products **as columns**", "wide" | `unstack('StockCode')` |
| "back to long", "reverse the unstack" | `stack()` |
| "straight from df_clean", "rows = A, columns = B", "with totals" | `pivot_table(index=, columns=, values=, aggfunc='sum', margins=True)` |
| "reverse the pivot", "one row per (A, B, value)" | `reset_index().melt(id_vars=...)` |
| "several functions per column", "sum, mean and count" | `agg({'Revenue': ['sum', 'mean', 'count']})` |
| "flatten column names", "Revenue_sum" | `[f'{a}_{b}' for a, b in df.columns]` |
| "total per country (collapse the others)" | `groupby(level='Country').sum()` |
| "**percentage of** its group", "share", "for each row … of the total" | `groupby(level=[...])['col'].transform('sum')`, then divide |
| "which product / country is the **highest**" | `idxmax()` |
| "top N" | `nlargest(N, 'col')` or `.nlargest(N)` on a Series |

## Every Lab 4 task, as an exam question
Setup (always first):
```python
import pandas as pd
idx = pd.IndexSlice
```

### Task 0: load and clean
**Q:** Load the retail file, convert dates, add Month, remove cancelled orders and negative quantities, add Revenue.
```python
df = pd.read_csv('online_retail.csv', encoding='ISO-8859-1', dtype={'InvoiceNo': str, 'StockCode': str})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
df['Month'] = df['InvoiceDate'].dt.strftime('%Y-%m')

is_cancel = df['InvoiceNo'].str.startswith('C')
is_positive = df['Quantity'] > 0
df_clean = df[~is_cancel & is_positive].copy()
df_clean['Revenue'] = df_clean['Quantity'] * df_clean['UnitPrice']
```

### A1: set_index
**Q:** Make Country, StockCode and InvoiceDate the index. Show the number of levels and their names.
```python
a1 = df_clean.set_index(['Country', 'StockCode', 'InvoiceDate'])
print(a1.index.nlevels)
print(a1.index.names)
print(a1.index.get_level_values(0))
```

### A2: groupby summary
**Q:** Total quantity and revenue per Country, StockCode and Month.
```python
summary = df_clean.groupby(['Country', 'StockCode', 'Month']).agg(TotalQty=('Quantity', 'sum'),
                                                                  TotalRevenue=('Revenue', 'sum'))
summary.index.names = ['Country', 'StockCode', 'Month']
summary = summary.sort_index()
```

### A3: every combination, zero for no sale
**Q:** Show every Country × StockCode × Month combination, with 0 where nothing was sold.
```python
countries = df_clean['Country'].unique()
stockcodes = df_clean['StockCode'].unique()
months = df_clean['Month'].unique()
full_idx = pd.MultiIndex.from_product([countries, stockcodes, months], names=['Country', 'StockCode', 'Month'])

summary_full = summary.reindex(full_idx)
summary_full = summary_full.fillna(0)
summary_full = summary_full.sort_index()
```

### A4: specific pairs
**Q:** Select 5 (Country, StockCode) pairs of your choice from the summary.
```python
pairs = pd.MultiIndex.from_tuples([('France', '85123A'), ('Germany', '22633'), ('Spain', '21730'),
                                   ('EIRE', '22752'), ('United Kingdom', '71053')], names=['Country', 'StockCode'])
is_my_pair = summary.index.droplevel('Month').isin(pairs)
a4 = summary.loc[is_my_pair]
```

### B1: one country
**Q:** All rows for Germany. What happened to the Country level?
```python
summary.loc['Germany']
# The Country level disappeared because every remaining row is Germany (only one value left).
```

### B2: country + product
**Q:** All months for France, product 85123A.
```python
summary.loc[('France', '85123A')]
```

### B3: a range on the middle level
**Q:** Every country, StockCodes 21730 to 22752, all months, in one .loc call.
```python
summary.loc[idx[:, '21730':'22752', :], :]
#               Country  StockCode  Month   columns
```

### B4: cross-section with xs
**Q:** All data for December 2010, with and without keeping the Month level. Then all data for product 22633.
```python
summary.xs('2010-12', level='Month', drop_level=False)   # Month kept
summary.xs('2010-12', level='Month')                     # Month dropped
summary.xs('22633', level='StockCode')
```

### C1 + C2: the sorting error
**Q:** Shuffle the summary, try the B3 slice. What error, and why? Fix it.
```python
shuffled = summary.sample(frac=1)
try:
    shuffled.loc[idx[:, '21730':'22752', :], :]
except Exception as e:
    print(type(e).__name__, e)      # UnsortedIndexError
# Range slicing on a MultiIndex uses binary search, which only works on a sorted (lexsorted) index.
fixed = shuffled.sort_index()
print(fixed.index.is_monotonic_increasing)   # True
```

### C3: flatten and merge a lookup
**Q:** Flatten the summary and add a Region column from a small Country → Region table.
```python
flat = fixed.reset_index()
region_map = pd.DataFrame({'Country': ['United Kingdom', 'EIRE', 'France', 'Germany', 'Netherlands', 'Spain'],
                           'Region': ['UK & Ireland', 'UK & Ireland', 'Continental Europe', 'Continental Europe',
                                      'Continental Europe', 'Continental Europe']})
merged = flat.merge(region_map, on='Country', how='left')
```

### C4: Region in the index or a column?
**Q:** Set the index back. Should Region be in it?
```python
c4 = merged.set_index(['Country', 'StockCode', 'Month'])
# Region stays a normal column: it depends only on Country, so it adds no new information to the index.
```

### D1 + D2: wide and back
**Q:** Products as columns (revenue). Then stack it back and prove it's the same.
```python
wide = summary['TotalRevenue'].unstack('StockCode')

long_back = wide.stack()
long_back = long_back.dropna()
long_back = long_back.reorder_levels(['Country', 'StockCode', 'Month'])
long_back = long_back.sort_index()
print(long_back.equals(summary['TotalRevenue'].sort_index()))   # True
```

### D3: pivot_table with totals
**Q:** Revenue by Country (rows) and Month (columns) straight from df_clean, with totals. What is margins?
```python
pt = df_clean.pivot_table(index='Country', columns='Month', values='Revenue', aggfunc='sum', margins=True)
# margins=True adds an 'All' row (total per month) and 'All' column (total per country); bottom-right = grand total.
```

### D4: melt back to long
**Q:** Turn the pivot table back into one row per (Country, Month, Revenue).
```python
pt_flat = pt.reset_index()
melted = pt_flat.melt(id_vars='Country', var_name='Month', value_name='Revenue')
```

### E1: several functions per column
**Q:** Per Country and Month: revenue sum, mean and count; quantity sum and max.
```python
e1 = df_clean.groupby(['Country', 'Month']).agg({'Revenue': ['sum', 'mean', 'count'],
                                                 'Quantity': ['sum', 'max']})
print(e1.columns)   # pairs like ('Revenue', 'sum')
```

### E2: get one column, two ways
```python
e1[('Revenue', 'mean')]
e1.xs('mean', axis=1, level=1)      # axis=1 = columns, level=1 = second header row
```

### E3: flatten the headers
```python
e3 = e1.copy()
e3.columns = [f'{a}_{b}' for a, b in e3.columns]   # ('Revenue', 'sum') -> 'Revenue_sum'
```

### E4: three header rows, pick sum + Germany
```python
e4 = e1.unstack('Country')
e4.xs(('sum', 'Germany'), axis=1, level=[1, 2])
```

### F1 + F2: level totals
```python
summary.groupby(level='Country').sum()                 # per country
summary.groupby(level=['Country', 'Month']).sum()      # per country per month
```

### F3: share of the group (most likely exam question)
**Q:** For each row, what % of its country's revenue that month came from that product?
```python
f3 = summary.copy()
groups = f3.groupby(level=['Country', 'Month'])
f3['CountryMonthTotal'] = groups['TotalRevenue'].transform('sum')
f3['RevenueShare'] = f3['TotalRevenue'] / f3['CountryMonthTotal'] * 100
```

### F4: best product per country in December
```python
dec = f3.xs('2010-12', level='Month', drop_level=False)
best = dec.groupby(level='Country')['RevenueShare'].idxmax()
dec.loc[best.tolist(), ['TotalRevenue', 'RevenueShare']]
```

### G1: tidy long table
```python
flat = f3.reset_index()
tidy = flat[['Country', 'Month', 'StockCode', 'TotalRevenue', 'RevenueShare']]
```

### G2: Country on top, months underneath, top 5 products
```python
is_two_months = df_clean['Month'].isin(['2010-12', '2011-01'])
two = df_clean[is_two_months]
top5 = two.groupby('StockCode')['Revenue'].sum().nlargest(5).index
is_top5 = two['StockCode'].isin(top5)
top_rows = two[is_top5]
g2 = top_rows.pivot_table(index='StockCode', columns=['Country', 'Month'], values='Revenue', aggfunc='sum', fill_value=0)
g2 = g2.rename(columns={'2010-12': 'Dec_2010', '2011-01': 'Jan_2011'}, level='Month')
```

### G3: top 2 countries, Dec + Jan, one .loc
```python
top2 = summary.groupby(level='Country')['TotalRevenue'].sum().nlargest(2).index.tolist()
summary.loc[idx[top2, :, ['2010-12', '2011-01']], :]
```

## The 6 theory answers (write as # comments)
- **Why sort?** Range slicing uses binary search, which needs a sorted index; otherwise you get `UnsortedIndexError`.
- **Where did the level go?** It was dropped because only one value remained.
- **margins=True?** Adds All row and column totals; bottom-right is the grand total.
- **Why from_product?** groupby skips combinations with no sale; from_product + reindex shows them as 0.
- **transform vs agg?** agg gives one row per group; transform repeats the group value on every row, so each row can be divided by it.
- **Region in index?** No, it's a normal column, because it depends only on Country.
