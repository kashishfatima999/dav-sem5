# %% [markdown]
# # LAB 4 — Advanced pandas & MultiIndex (fully explained)
# **How to use:** run top to bottom. Lines marked `# <-- EDIT` are the ONLY ones you normally change.
# Every task has 3 parts: **Situation** (what problem it solves) → **Functions** (what each one takes) → **Variants** (what to do if the question is slightly different).
#
# **The one mental model:** a MultiIndex is just "several columns glued together and moved to the left side as row labels".
# `set_index([...])` glues them on, `reset_index()` takes them off again. Everything else is selecting / reshaping those labels.

# %%
import pandas as pd      # pandas = tables (DataFrame) in Python. "pd" is the standard nickname.
import numpy as np       # numpy = fast numbers. Only used here to make fake practice data.
idx = pd.IndexSlice      # IndexSlice lets you write idx[a, b:c, :] inside .loc to slice several index levels at once.

# %% [markdown]
# ## Practice data (DELETE this cell in the exam)
# Makes a small CSV shaped exactly like UCI Online Retail (InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country) so you can practise without the real file.

# %%
rng = np.random.default_rng(0)                     # random generator with a fixed seed -> same data every run
n = 400
fake = pd.DataFrame({
    'InvoiceNo': [('C' if rng.random() < 0.08 else '') + str(536365 + i) for i in range(n)],   # ~8% start with 'C' (cancelled)
    'StockCode': rng.choice(['85123A', '21730', '22633', '22752', '84029E', '71053', '22423'], n),
    'Description': 'ITEM',
    'Quantity': rng.integers(1, 20, n),
    'InvoiceDate': pd.to_datetime('2010-12-01') + pd.to_timedelta(rng.integers(0, 70, n), unit='D'),
    'UnitPrice': rng.choice([1.25, 2.55, 3.39, 4.95], n),
    'CustomerID': 17850,
    'Country': rng.choice(['United Kingdom', 'France', 'Germany', 'EIRE', 'Spain', 'Netherlands'], n),
})
fake.loc[fake['InvoiceNo'].str.startswith('C'), 'Quantity'] *= -1        # cancellations have negative quantity
fake['InvoiceDate'] = fake['InvoiceDate'].dt.strftime('%m/%d/%Y %H:%M')   # store dates as TEXT like the real file
fake.to_csv('online_retail.csv', index=False)                            # write it to disk

# %% [markdown]
# ## Task 0 — Load & clean
# **Situation:** raw sales file has text dates, cancelled orders (InvoiceNo starts with "C", negative Quantity) and no revenue column.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `pd.read_csv(path, encoding=, dtype=)` | file path; `encoding='ISO-8859-1'` for non-UTF8 files; `dtype={'col': str}` forces a type | DataFrame |
# | `pd.to_datetime(series)` | text column of dates (optional `format='%d/%m/%Y'`) | real datetime column |
# | `.dt.date` / `.dt.strftime('%Y-%m')` / `.dt.year` / `.dt.month` | a datetime column | day / formatted text / numbers |
# | `.str.startswith('C')` | text column | True/False per row |
# | `df[mask]` | True/False series | only the True rows |
# | `~mask` | a mask | flips True↔False (NOT) |
# | `.copy()` | — | independent copy (avoids SettingWithCopyWarning) |
#
# **Variants:**
# - "Month as number" → `df['Month'] = df['InvoiceDate'].dt.month` ; "Year" → `.dt.year` ; "Weekday name" → `.dt.day_name()`
# - "Week" → `.dt.isocalendar().week` ; "Hour" → `.dt.hour`
# - "Remove missing CustomerID" → `df_clean = df_clean.dropna(subset=['CustomerID'])`
# - "Remove UnitPrice <= 0" → add `& (df['UnitPrice'] > 0)` to the mask
# - "Remove duplicates" → `df = df.drop_duplicates()`
# - Date parse error / wrong day-month → `pd.to_datetime(df['InvoiceDate'], dayfirst=True)` or give `format=`
# - Excel file instead of CSV → `pd.read_excel('file.xlsx', sheet_name=0)`

# %%
df = pd.read_csv('online_retail.csv',                       # <-- EDIT file name
                 encoding='ISO-8859-1',                     # real UCI file is NOT utf-8; without this -> UnicodeDecodeError
                 dtype={'InvoiceNo': str, 'StockCode': str})  # keep codes as text (else '85123A' vs 21730 mixed types)
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])       # text '12/1/2010 8:26' -> real datetime
df['Date'] = df['InvoiceDate'].dt.date                      # just the calendar day (no time)
df['Month'] = df['InvoiceDate'].dt.strftime('%Y-%m')        # '2010-12' (text). %Y=year, %m=month number, %d=day

is_cancel = df['InvoiceNo'].str.startswith('C')             # True for cancelled invoices
df_cancelled = df[is_cancel].copy()                         # keep returns separately (question says don't discard)
df_clean = df[~is_cancel & (df['Quantity'] > 0)].copy()     # NOT cancelled AND positive qty. Use & | ~ with brackets, never 'and'
df_clean['Revenue'] = df_clean['Quantity'] * df_clean['UnitPrice']   # new column = row-by-row multiplication

print(df_clean.shape, df_cancelled.shape)                   # (rows, columns)
print('negative qty left:', (df_clean['Quantity'] < 0).sum())   # sum of True values = count -> should be 0
df_clean.head()                                             # first 5 rows

# %% [markdown]
# ## Task A1 — set_index (build a MultiIndex from columns)
# **Situation:** you want rows labelled by several columns at once (Country → StockCode → InvoiceDate).
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `df.set_index(['a','b','c'])` | list of column names (order = level order) | same data, those columns become the row index |
# | `.index.nlevels` | — | number of levels (3) |
# | `.index.names` | — | list of level names |
# | `.index.get_level_values(0)` | level number OR name (`'Country'`) | the labels of that level for every row |
#
# **Variants:** keep the columns too → `set_index([...], drop=False)` ; add a level to an existing index → `set_index('x', append=True)` ; swap level order → `.swaplevel(0, 1)` or `.reorder_levels([...])` ; remove one level → `.droplevel('InvoiceDate')`.

# %%
a1 = df_clean.copy().set_index(['Country', 'StockCode', 'InvoiceDate'])   # 3 columns -> 3 index levels
print(a1.index.nlevels)                      # 3
print(a1.index.names)                        # ['Country', 'StockCode', 'InvoiceDate']
print(a1.index.get_level_values(0)[:5])      # first 5 Country labels (0 = first level)

# %% [markdown]
# ## Task A2 — groupby + named aggregation (the most important line in the lab)
# **Situation:** "total X per A, B, C" → groupby makes one row per combination and the group columns become a MultiIndex automatically.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `df.groupby([cols])` | list of columns to group by | a "grouped" object (nothing computed yet) |
# | `.agg(NewName=('col','func'))` | named pairs: output name = (input column, 'sum'/'mean'/'count'/'max'/'min'/'nunique') | one row per group |
# | `.index.set_names([...])` | list of new level names | a new index (assign it back!) |
#
# **Variants:**
# - "average price" → `AvgPrice=('UnitPrice','mean')` ; "number of invoices" → `Orders=('InvoiceNo','nunique')` ; "number of rows" → `('InvoiceNo','count')`
# - Group by only 2 things → just shorten the list.
# - Want flat columns instead of index → `.groupby([...], as_index=False)` or add `.reset_index()`
# - Sort biggest first → `.sort_values('TotalRevenue', ascending=False)` ; top 10 → `.nlargest(10, 'TotalRevenue')`

# %%
summary = df_clean.groupby(['Country', 'StockCode', 'Month']).agg(
    TotalQty=('Quantity', 'sum'),            # new column TotalQty = sum of Quantity in each group
    TotalRevenue=('Revenue', 'sum'))         # new column TotalRevenue = sum of Revenue in each group
print(summary.index.nlevels, summary.index.names)     # proves it is already a 3-level MultiIndex
summary.index = summary.index.set_names(['Country', 'StockCode', 'Month'])   # rename levels by hand (must assign back)
summary.head()

# %% [markdown]
# ## Task A3 — from_product + reindex (make "no sale" an explicit 0)
# **Situation:** groupby only creates rows for combinations that HAPPENED. To see every Country×Product×Month (including zero sales) build the full grid and reindex.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `.unique()` | a column | array of distinct values |
# | `pd.MultiIndex.from_product([list1, list2, list3], names=[...])` | lists of values per level | every combination (cartesian product) |
# | `df.reindex(new_index)` | an index | rows in that exact order; missing ones filled with NaN |
# | `.fillna(0)` | value to put into NaN cells | filled DataFrame |
# | `.sort_index()` | — | rows sorted by index labels |
#
# **Variants:** only 2 levels → give 2 lists ; fill with something else → `fillna(-1)` ; count how many combos had no sale → `(summary_full['TotalQty'] == 0).sum()`.

# %%
countries  = df_clean['Country'].unique()     # every distinct country
stockcodes = df_clean['StockCode'].unique()   # every distinct product
months     = df_clean['Month'].unique()       # every distinct month
full_idx = pd.MultiIndex.from_product([countries, stockcodes, months],
                                      names=['Country', 'StockCode', 'Month'])   # all combinations
summary_full = summary.reindex(full_idx).fillna(0).sort_index()   # missing combos -> NaN -> 0
print(len(summary), '->', len(summary_full))   # more rows now (the zero-sale ones)
summary_full.head()

# %% [markdown]
# ## Task A4 — from_tuples (hand-picked combinations)
# **Situation:** select a few specific (Country, StockCode) pairs.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `pd.MultiIndex.from_tuples([(a,b),...], names=[...])` | list of tuples | a MultiIndex of exactly those pairs |
# | `.index.droplevel('Month')` | level to remove | index without that level |
# | `.isin(other)` | list / index | True where the label is in `other` |
#
# **Variants:** if your summary has exactly 2 levels (Country, StockCode) you can simply do `summary2.loc[pairs]` ; for full 3-level tuples use `summary.loc[[('France','85123A','2010-12'), ...]]`.
# If a pair doesn't exist you get nothing for it (isin) — `.loc[list]` would raise KeyError instead.

# %%
pairs = pd.MultiIndex.from_tuples([('France', '85123A'), ('Germany', '22633'),     # <-- EDIT pairs (must exist in data)
                                   ('Spain', '21730'), ('EIRE', '22752'),
                                   ('United Kingdom', '71053')],
                                  names=['Country', 'StockCode'])
summary_sorted = summary.sort_index()
a4 = summary_sorted[summary_sorted.index.droplevel('Month').isin(pairs)]   # keep rows whose (Country,StockCode) is in pairs
a4

# %% [markdown]
# ## Task B — Selecting from a MultiIndex
# **Rule #1: run `.sort_index()` first. Always.**
#
# | Way | Syntax | Use when |
# |---|---|---|
# | Partial (first level) | `s.loc['Germany']` | one value of the FIRST level; that level disappears from the result |
# | Tuple (first N levels) | `s.loc[('France','85123A')]` | values for the first 2 levels |
# | Full tuple (one row) | `s.loc[('France','85123A','2010-12')]` | exactly one row |
# | IndexSlice | `s.loc[idx[:, 'a':'b', :], :]` | range / list on a MIDDLE or LAST level. `:` = everything, `'a':'b'` = range INCLUDING both ends, `['x','y']` = list |
# | xs | `s.xs('2010-12', level='Month', drop_level=False)` | one value of ANY level by name |
#
# **Variants:**
# - Several countries → `s.loc[['France','Germany']]` or `s.loc[idx[['France','Germany'], :, :], :]`
# - One product, all countries → `s.xs('22633', level='StockCode')` or `s.loc[idx[:, '22633', :], :]`
# - Only one column → put it as the second part: `s.loc[idx[:, :, '2010-12'], 'TotalRevenue']`
# - Two levels at once with xs → `s.xs(('France','2010-12'), level=['Country','Month'])`
# - Condition on values (not labels) → `s[s['TotalRevenue'] > 100]`

# %%
summary = summary.sort_index()       # ALWAYS sort before slicing
# B1 - partial indexing: only first level given -> Country level is DROPPED from the result (it would be the same value everywhere)
summary.loc['Germany'].head()

# %%
# B2 - tuple for first two levels -> returns every month for that country+product
summary.loc[('France', '85123A')]

# %%
# B3 - IndexSlice: ':' all countries, '21730':'22752' product range (inclusive, alphabetical), ':' all months ; final ':' = all columns
summary.loc[idx[:, '21730':'22752', :], :].head(10)

# %%
# B4 - xs = "cross-section": pick one value of a level by name
print(summary.xs('2010-12', level='Month', drop_level=False).head())   # keeps the Month level in the result
print(summary.xs('2010-12', level='Month').head())                     # default drop_level=True -> Month removed

# %%
# B4 - same idea on a middle level, no reset_index needed
summary.xs('22633', level='StockCode').head()

# %% [markdown]
# ## Task C — Sorting & index management
# **Situation C1/C2:** label slicing on a MultiIndex needs a sorted (lexsorted) index → shuffled index gives `UnsortedIndexError`. Fix with `sort_index()`.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `.sample(frac=1, random_state=1)` | fraction of rows (1 = all), seed | rows in random order |
# | `try: ... except Exception as e:` | — | catches the error so the notebook keeps running; print it |
# | `.sort_index(level=, ascending=)` | optional level / direction | sorted rows |
# | `.index.is_monotonic_increasing` | — | True if sorted |
# | `.reset_index()` | (optional `level='Month'` to remove only one) | index levels become normal columns |
# | `a.merge(b, on='key', how='left')` | other DataFrame, key column, join type (`inner`/`left`/`right`/`outer`) | joined table |
#
# **Variants:** key has different names → `merge(b, left_on='Country', right_on='Nation')` ; sort descending → `sort_index(ascending=False)` ; sort by values → `sort_values('TotalRevenue')` ; dictionary instead of table → `flat['Region'] = flat['Country'].map(my_dict)`.

# %%
# C1 - shuffle then try to slice -> error, caught and printed
shuffled = summary.sample(frac=1, random_state=1)
try:
    shuffled.loc[idx[:, '21730':'22752', :], :]
except Exception as e:
    print(type(e).__name__, ':', e)
# Why: label slicing on a MultiIndex uses binary search, which only works when the
# index is lexsorted; an unsorted index has no defined "start" and "end" position.

# %%
# C2 - fix
fixed = shuffled.sort_index()
print(fixed.index.is_monotonic_increasing)                 # True = sorted
fixed.loc[idx[:, '21730':'22752', :], :].head()            # now works

# %%
# C3 - flatten + merge with a small lookup table
flat = fixed.reset_index()                                 # Country/StockCode/Month become normal columns
region_map = pd.DataFrame({
    'Country': ['United Kingdom', 'EIRE', 'France', 'Germany', 'Netherlands', 'Spain'],      # <-- EDIT
    'Region':  ['UK & Ireland', 'UK & Ireland', 'Continental Europe', 'Continental Europe',
                'Continental Europe', 'Continental Europe']})
merged = flat.merge(region_map, on='Country', how='left')  # left = keep every summary row; unknown countries get NaN Region
merged.head()

# %%
# C4 - back to MultiIndex; Region stays a normal column
c4 = merged.set_index(['Country', 'StockCode', 'Month'])
# Region is kept as a column, not an index level: it is fully determined by Country,
# so adding it to the index adds no new uniqueness and only makes selection harder.
c4.head()

# %% [markdown]
# ## Task D — Reshaping (long ↔ wide)
# **Long** = one row per (Country, Product, Month). **Wide** = one column per product/month.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `series.unstack('Level')` | level name to move to COLUMNS | wide table |
# | `.stack()` | — | last column level moves back into rows (long) |
# | `.dropna()` | — | removes NaN rows (stack in new pandas keeps them) |
# | `.reorder_levels([...])` | new level order | same data, levels reordered |
# | `a.equals(b)` | other object | True if identical |
# | `df.pivot_table(index=, columns=, values=, aggfunc=, margins=, fill_value=)` | rows, columns, value column, 'sum'/'mean'/'count', totals?, value for empty cells | wide summary straight from raw data |
# | `df.melt(id_vars=, var_name=, value_name=)` | columns to keep, name for old column headers, name for values | long table (reverse of pivot) |
#
# **Variants:** quantity instead of revenue → `summary['TotalQty'].unstack(...)` ; months as columns → `.unstack('Month')` ; average → `aggfunc='mean'` ; fill empty cells with 0 → `fill_value=0` or `.unstack(fill_value=0)` ; several values → `values=['Revenue','Quantity']`.

# %%
# D1 - StockCode level moves to columns; rows stay (Country, Month)
wide = summary['TotalRevenue'].unstack('StockCode')
wide.head()

# %%
# D2 - stack back (StockCode returns as LAST level), drop NaN, put levels in the original order, compare
long_back = (wide.stack().dropna()
                 .reorder_levels(['Country', 'StockCode', 'Month'])
                 .sort_index())
print(long_back.equals(summary['TotalRevenue'].sort_index()))   # True = same as where we started

# %%
# D3 - pivot_table straight from raw rows
pt = df_clean.pivot_table(index='Country', columns='Month', values='Revenue',
                          aggfunc='sum', margins=True)
# margins=True adds an 'All' row (total per month over all countries)
# and an 'All' column (total per country over all months); bottom-right = grand total.
pt

# %%
# D4 - melt back to long: Country kept, the month headers become a 'Month' column, cells become 'Revenue'
melted = pt.reset_index().melt(id_vars='Country', var_name='Month', value_name='Revenue')
melted.head()
# Difference vs D2: melt keeps the 'All' totals and NaN for no-sale cells, and has no StockCode level.

# %% [markdown]
# ## Task E — MultiIndex on COLUMNS
# **Situation:** dictionary aggregation with several functions per column → column headers become 2 levels (`('Revenue','sum')`).
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `.agg({'col': ['sum','mean'], 'col2': ['max']})` | dict column → list of functions | 2-level columns |
# | `df[('Revenue','mean')]` | tuple = (top, bottom) header | that one column |
# | `df.xs('mean', axis=1, level=1)` | value, axis=1 means COLUMNS, which level (0=top,1=second) | all columns with that label |
# | `[f'{a}_{b}' for a, b in df.columns]` | — | list of flat names like 'Revenue_sum' |
# | `.unstack('Country')` | row level | moves it onto columns (now 3 column levels) |
#
# **Variants:** all sums → `e1.xs('sum', axis=1, level=1)` ; only Revenue block → `e1['Revenue']` ; flatten with 3 levels → `['_'.join(map(str, c)) for c in df.columns]` ; France means → `e4.xs(('mean','France'), axis=1, level=[1,2])`.

# %%
# E1
e1 = df_clean.groupby(['Country', 'Month']).agg({'Revenue': ['sum', 'mean', 'count'],
                                                 'Quantity': ['sum', 'max']})
print(e1.columns)          # MultiIndex of (column, function) pairs
e1.head()

# %%
# E2 - two ways to get ('Revenue','mean')
print(e1[('Revenue', 'mean')].head())          # tuple indexing -> a Series
print(e1.xs('mean', axis=1, level=1).head())   # every column whose 2nd header is 'mean' -> a DataFrame

# %%
# E3 - flatten column names (needed before to_csv / plotting libraries)
e3 = e1.copy()
e3.columns = [f'{a}_{b}' for a, b in e3.columns]   # ('Revenue','sum') -> 'Revenue_sum'
e3.head()

# %%
# E4 - unstack Country -> columns now (Variable, Function, Country) = 3 levels; pick sum + Germany
e4 = e1.unstack('Country')
print(e4.columns.nlevels)                              # 3
e4.xs(('sum', 'Germany'), axis=1, level=[1, 2])       # level 1 = function, level 2 = country

# %% [markdown]
# ## Task F — Level-wise analysis
# | Function | Takes | Gives back |
# |---|---|---|
# | `.groupby(level='Country').sum()` | index level name(s) instead of columns | totals per level value |
# | `.groupby(...)['col'].transform('sum')` | function name | SAME number of rows as input; each row gets its group's total |
# | `.idxmax()` | — | the INDEX LABEL (full tuple) of the biggest value (per group if grouped) |
#
# **Why transform not agg?** agg shrinks to one row per group; transform repeats the group value on every row so you can divide row ÷ group total.
#
# **Variants:** share of the country's TOTAL (all months) → `groupby(level='Country')` ; share of product across countries → `groupby(level=['StockCode','Month'])` ; lowest → `idxmin()` ; top 3 per group → `dec.sort_values('RevenueShare', ascending=False).groupby(level='Country').head(3)` ; rank → `groupby(level='Country')['TotalRevenue'].rank(ascending=False)`.

# %%
# F1 - collapse product and month, keep country
summary.groupby(level='Country').sum()

# %%
# F2 - keep country and month
summary.groupby(level=['Country', 'Month']).sum().head()

# %%
# F3 - share of country's monthly revenue
f3 = summary.copy()
f3['CountryMonthTotal'] = f3.groupby(level=['Country', 'Month'])['TotalRevenue'].transform('sum')
f3['RevenueShare'] = f3['TotalRevenue'] / f3['CountryMonthTotal'] * 100     # percentage
f3.head()

# %%
# F4 - top product per country in Dec 2010
dec = f3.xs('2010-12', level='Month', drop_level=False)       # <-- EDIT month
best = dec.groupby(level='Country')['RevenueShare'].idxmax()  # one full index tuple per country
dec.loc[best.tolist(), ['TotalRevenue', 'RevenueShare']]      # pull those rows

# %% [markdown]
# ## Task G — Final deliverables (combining everything)
# **Variants:** other months → change the list in `isin([...])` and in `rename` ; top 3 → `nlargest(3)` ; top countries by quantity → use `'TotalQty'`.

# %%
# G1 - tidy long table = reset_index + choose column order
tidy = f3.reset_index()[['Country', 'Month', 'StockCode', 'TotalRevenue', 'RevenueShare']]
tidy.head()

# %%
# G2 - wide table: Country on top, Dec_2010/Jan_2011 underneath, top-5 products
two = df_clean[df_clean['Month'].isin(['2010-12', '2011-01'])]                 # only the 2 months
top5 = two.groupby('StockCode')['Revenue'].sum().nlargest(5).index            # 5 best products
g2 = two[two['StockCode'].isin(top5)].pivot_table(index='StockCode',
                                                  columns=['Country', 'Month'],   # 2 column levels
                                                  values='Revenue', aggfunc='sum', fill_value=0)
g2 = g2.rename(columns={'2010-12': 'Dec_2010', '2011-01': 'Jan_2011'}, level='Month')   # rename only inside Month level
g2

# %%
# G3 - one IndexSlice call: Dec + Jan rows for top-2 countries
top2 = summary.groupby(level='Country')['TotalRevenue'].sum().nlargest(2).index.tolist()   # list of 2 names
summary.loc[idx[top2, :, ['2010-12', '2011-01']], :]     # list on level 1, all products, list on level 3
