# %% [markdown]
# # DAV EXAM REFERENCE: Cleaning + MultiIndex + JSON (Lab 6)
# **How to use:** press **Ctrl+F** and search for a word from the question, e.g. `SCENARIO: share`, `SCENARIO: missing`, `ERROR:`.
# Every block = **SCENARIO** (how the question is worded) → **code** → **what changes for a variant**.
# Lines marked `# <-- EDIT` are the ones you change (file names, column names, values).
#
# | Part | Search for |
# |---|---|
# | 0. Setup + practice data | `PART 0` |
# | 1. Data cleaning | `PART 1` |
# | 2. MultiIndex (biggest part) | `PART 2` |
# | 2.11 Error messages → fix | `ERROR:` |
# | 2.12 Theory answers | `THEORY` |
# | 3. JSON (Lab 6) | `PART 3` |
#
# **The 4 patterns that make up almost all pandas code**
# | Pattern | Looks like | Means |
# |---|---|---|
# | Pick columns | `df['a']`, `df[['a', 'b']]` | names inside the brackets |
# | Filter rows | `df[condition]` | a True/False condition inside the brackets |
# | Create column | `df['new'] = ...` | name on the LEFT of `=` |
# | Chain | `df.a().b().c()` | do a, then b on the result, then c; read left to right |
#
# **Golden rules**
# 1. A table only changes when you assign back: `df = df.something()` or `df['c'] = ...`
# 2. Split long lines: make the condition first (`is_x = ...`), then use it (`df[is_x]`).
# 3. Print after every step. If stuck > 5 min: write your idea as a `# comment` and move on.

# %% [markdown]
# # PART 0: Setup + practice data

# %%
import pandas as pd
import numpy as np
import json
idx = pd.IndexSlice          # needed for MultiIndex slicing: idx[level1, level2, level3]

# %% [markdown]
# ### Practice data (SKIP this cell in the exam: you will load the real files)
# Creates `online_retail.csv` (Lab 4 shape), `students.csv` (messy, for cleaning), `users.json` and `products.json` (Lab 6 shape).

# %%
rng = np.random.default_rng(0)
n = 400
fake = pd.DataFrame({
    'InvoiceNo': [('C' if rng.random() < 0.08 else '') + str(536365 + i) for i in range(n)],
    'StockCode': rng.choice(['85123A', '21730', '22633', '22752', '84029E', '71053', '22423'], n),
    'Description': 'ITEM',
    'Quantity': rng.integers(1, 20, n),
    'InvoiceDate': pd.to_datetime('2010-12-01') + pd.to_timedelta(rng.integers(0, 70, n), unit='D'),
    'UnitPrice': rng.choice([1.25, 2.55, 3.39, 4.95], n),
    'CustomerID': 17850,
    'Country': rng.choice(['United Kingdom', 'France', 'Germany', 'EIRE', 'Spain', 'Netherlands'], n)})
fake.loc[fake['InvoiceNo'].str.startswith('C'), 'Quantity'] *= -1
fake['InvoiceDate'] = fake['InvoiceDate'].dt.strftime('%m/%d/%Y %H:%M')
fake.to_csv('online_retail.csv', index=False)

pd.DataFrame({
    ' Student ID ': ['S01', 'S02', 'S03', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09'],
    'Name': [' ali khan', 'Sara', 'Usman ', 'Usman ', 'hina', None, 'Bilal', 'ZARA', 'Omar', 'Ayesha'],
    'City': ['Lahore', 'lahore ', 'Karachi', 'Karachi', 'KHI', 'Islamabad', 'isb', 'Lahore', None, 'Karachi'],
    'Marks': ['85', '92', 'absent', 'absent', '78', '64', '101', '55', '88', ''],
    'Age': [20, 21, 22, 22, np.nan, 19, 20, 250, 21, 22],
    'Fee': ['Rs 50,000', 'Rs 52,000', 'Rs 48,000', 'Rs 48,000', 'Rs 51,000', None, 'Rs 50,000', 'Rs 49,000', 'Rs 53,000', '-1'],
    'Join Date': ['15/01/2025', '01/02/2025', '20/01/2025', '20/01/2025', 'not known', '05/03/2025',
                  '11/02/2025', '30/01/2025', '15/03/2025', '31/02/2025']}).to_csv('students.csv', index=False)

users = {'results': [
    {'gender': 'female', 'name': {'title': 'Ms', 'first': 'Eliane', 'last': 'Lopez'},
     'location': {'street': {'number': 12, 'name': 'Rue X'}, 'city': 'Hagneck', 'country': 'Switzerland'},
     'email': 'eliane.lopez@example.com', 'login': {'uuid': 'a1', 'username': 'eli99'},
     'dob': {'date': '1990-01-01T00:00:00Z', 'age': 35}, 'phone': '077 746 05 01', 'nat': 'CH'},
    {'gender': 'male', 'name': {'title': 'Mr', 'first': 'Leandro', 'last': 'Roy'},
     'location': {'street': {'number': 5, 'name': 'Main'}, 'city': 'Grenoble', 'country': 'France'},
     'email': 'leandro.roy@example.com', 'login': {'uuid': 'b2', 'username': 'leo'},
     'dob': {'date': '1985-05-05T00:00:00Z', 'age': 40}, 'phone': '02-42-54-78-23', 'nat': 'FR'},
    {'gender': 'female', 'name': {'title': 'Mrs', 'first': 'Ayesha', 'last': 'Khan'},
     'location': {'street': {'number': 9, 'name': 'Mall Rd'}, 'city': 'Lahore', 'country': 'Pakistan'},
     'email': 'ayesha.khan@example.com', 'login': {'uuid': 'c3', 'username': 'ayk'},
     'dob': {'date': '1999-03-03T00:00:00Z', 'age': 26}, 'phone': '0300 1234567', 'nat': 'PK'}],
    'info': {'seed': 'abc', 'results': 3, 'page': 1, 'version': '1.4'}}
with open('users.json', 'w', encoding='utf-8') as f:
    json.dump(users, f, indent=2)

products = {'products': [
    {'id': 1, 'title': 'Mascara', 'category': 'beauty', 'price': 9.99, 'discountPercentage': 7.17, 'rating': 4.94, 'stock': 5,
     'tags': ['beauty', 'mascara'], 'dimensions': {'width': 23.2, 'height': 14.4},
     'reviews': [{'rating': 2, 'comment': 'Bad', 'reviewerName': 'John'}, {'rating': 5, 'comment': 'Great', 'reviewerName': 'Ann'}]},
    {'id': 2, 'title': 'Palette', 'category': 'beauty', 'price': 19.99, 'discountPercentage': 5, 'rating': 3.28, 'stock': 44,
     'tags': ['beauty'], 'dimensions': {'width': 12.4, 'height': 8.6}, 'reviews': []},
    {'id': 3, 'title': 'iPhone 9', 'category': 'smartphones', 'price': 549, 'discountPercentage': 12.96, 'rating': 4.69, 'stock': 94,
     'tags': ['phone'], 'dimensions': {'width': 7, 'height': 14}, 'reviews': [{'rating': 4, 'comment': 'Ok', 'reviewerName': 'Sam'}]},
    {'id': 4, 'title': 'Galaxy', 'category': 'smartphones', 'price': 1249, 'discountPercentage': 15.46, 'rating': 4.5, 'stock': 0,
     'tags': ['phone'], 'dimensions': {'width': 8, 'height': 15}, 'reviews': []},
    {'id': 5, 'title': 'Sofa', 'category': 'furniture', 'price': 499, 'discountPercentage': 3, 'rating': 4.8, 'stock': 7,
     'tags': ['home'], 'dimensions': {'width': 200, 'height': 90}, 'reviews': []},
    {'id': 6, 'title': 'Lipstick', 'category': 'beauty', 'price': 12.5, 'discountPercentage': 10, 'rating': 4.6, 'stock': 20,
     'tags': ['beauty'], 'dimensions': {'width': 2, 'height': 8}, 'reviews': []}],
    'total': 6, 'skip': 0, 'limit': 6}
with open('products.json', 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2)
print('practice files written')

# %% [markdown]
# # PART 1: DATA CLEANING
# **The recipe (always in this order):** 1 look → 2 column names → 3 duplicates → 4 types → 5 text → 6 missing → 7 invalid values → 8 new columns → 9 check again + save + report.
#
# | Question says | Section |
# |---|---|
# | load / read / file | 1.1 |
# | describe / inspect / how many missing / duplicates | 1.2 |
# | KeyError on a column / spaces in names | 1.3 |
# | duplicate / repeated rows | 1.4 |
# | numbers stored as text / "Rs 1,200" / dates as text | 1.5 |
# | spelling / spaces / upper-lower case | 1.6 |
# | missing / null / NaN / fill / drop | 1.7 |
# | impossible / negative / outlier | 1.8 |
# | add a column / category / grade / pass-fail / year | 1.9 |
# | rows where / only / between / contains | 1.10 |
# | per / total / average / top N / count of each | 1.11 |
# | join / merge / combine / lookup / stack two files | 1.12 |
# | save / export / report | 1.13 |

# %% [markdown]
# ## 1.1 SCENARIO: load the file
# | Problem | Fix |
# |---|---|
# | `UnicodeDecodeError` | `encoding='ISO-8859-1'` |
# | separator is `;` | `sep=';'` |
# | codes like 85123A / leading zeros lost | `dtype={'StockCode': str}` |
# | Excel file | `pd.read_excel('file.xlsx', sheet_name='Sales')` (needs openpyxl) |
# | file not found | file must be in the notebook's folder (check `import os; os.listdir()`), or use `r'D:\path\file.csv'` |

# %%
st = pd.read_csv('students.csv')                       # <-- EDIT file name
st.head()

# %% [markdown]
# ## 1.2 SCENARIO: inspect / describe the dataset

# %%
print(st.shape)                                        # (rows, columns)
st.info()                                              # column types + non-null counts
print(st.isna().sum())                                 # missing per column
print((st.isna().mean() * 100).round(1))               # % missing per column
print('duplicate rows:', st.duplicated().sum())
print(st.describe(include='all'))                      # stats for every column
print(st['City'].value_counts(dropna=False))           # every value + how often (shows spelling problems)

# %% [markdown]
# ## 1.3 SCENARIO: fix column names (spaces, capitals, KeyError)

# %%
st.columns = st.columns.str.strip().str.lower().str.replace(' ', '_')   # ' Student ID ' -> 'student_id'
st = st.rename(columns={'join_date': 'joined'})                          # <-- EDIT any rename
print(st.columns.tolist())

# %% [markdown]
# ## 1.4 SCENARIO: duplicates
# Variants: by one column → `subset=['id']` ; keep the newest → `keep='last'` ; show all copies → `st[st.duplicated(keep=False)]`

# %%
print(st[st.duplicated(subset=['student_id'], keep=False)])               # see them first
before = len(st)
st = st.drop_duplicates(subset=['student_id'], keep='first').reset_index(drop=True)   # <-- EDIT key column / keep
print('removed', before - len(st), 'duplicates')

# %% [markdown]
# ## 1.5 SCENARIO: wrong types (numbers as text, money text, dates as text)
# `errors='coerce'` = values that can't be converted become NaN / NaT instead of crashing.
# Day-first dates (31/01/2025) → `format='%d/%m/%Y'` or `dayfirst=True`.

# %%
st['marks'] = pd.to_numeric(st['marks'], errors='coerce')                          # 'absent' -> NaN
st['fee'] = st['fee'].str.replace(r'[^0-9.\-]', '', regex=True)                    # 'Rs 50,000' -> '50000'
st['fee'] = pd.to_numeric(st['fee'], errors='coerce')
st['joined'] = pd.to_datetime(st['joined'], format='%d/%m/%Y', errors='coerce')    # 'not known', 31/02 -> NaT
print(st.dtypes)
print('invalid dates:', st['joined'].isna().sum())

# %% [markdown]
# ## 1.6 SCENARIO: text cleaning (spaces, case, spellings)

# %%
st['name'] = st['name'].str.strip().str.title()                            # ' ali khan' -> 'Ali Khan'
st['city'] = st['city'].str.strip().str.title()                            # 'lahore ' -> 'Lahore'
st['city'] = st['city'].replace({'Khi': 'Karachi', 'Isb': 'Islamabad'})    # <-- EDIT spelling map
print(st['city'].value_counts(dropna=False))

# %% [markdown]
# ## 1.7 SCENARIO: missing values
# | Column type | Fill with | Why (write as comment) |
# |---|---|---|
# | number with outliers | median | not pulled by extreme values |
# | normal number | mean | |
# | category / text | mode `s.mode()[0]` or `'Unknown'` | most common / honest placeholder |
# | time series | `ffill()` | carry the previous value |
# | ID / target column | drop the row | can't guess it |
# **Always assign back.** `df['c'].fillna(0, inplace=True)` does NOTHING in new pandas.

# %%
st['name'] = st['name'].fillna('Unknown')
st['city'] = st['city'].fillna(st['city'].mode()[0])
st['fee'] = st['fee'].fillna(st['fee'].median())
st = st.dropna(subset=['marks'])                                           # can't grade without marks
print(st.isna().sum())

# %% [markdown]
# ## 1.8 SCENARIO: impossible values / outliers
# Options: delete the row (`st[cond]`), mark as missing then fill, or cap with `clip`.

# %%
is_bad_age = ~st['age'].between(15, 60)                    # 250 is impossible (NaN also counts as outside)
st.loc[is_bad_age, 'age'] = np.nan                         # mark as missing...
st['age'] = st['age'].fillna(st['age'].median())           # ...then fill
st['marks'] = st['marks'].clip(upper=100)                  # 101 -> 100
st = st[st['fee'] > 0].copy()                              # remove fee -1

q1 = st['fee'].quantile(0.25)                              # IQR outlier rule
q3 = st['fee'].quantile(0.75)
iqr = q3 - q1
is_outlier = (st['fee'] < q1 - 1.5 * iqr) | (st['fee'] > q3 + 1.5 * iqr)
print('outliers:', is_outlier.sum())
st = st.reset_index(drop=True)

# %% [markdown]
# ## 1.9 SCENARIO: new columns
# | Want | Code |
# |---|---|
# | maths | `df['c'] = df['a'] * df['b']` |
# | if / else | `np.where(cond, 'Yes', 'No')` |
# | 3+ cases | `np.select([c1, c2], ['A', 'B'], default='C')` |
# | ranges → groups | `pd.cut(s, bins=[...], labels=[...])` (labels = bins − 1) |
# | lookup | `s.map({'a': 1, 'b': 2})` |
# | date parts | `.dt.year`, `.dt.month`, `.dt.month_name()`, `.dt.day_name()`, `.dt.strftime('%Y-%m')` |
# | join text | `df['a'] + ' ' + df['b']` |

# %%
st['result'] = np.where(st['marks'] >= 60, 'Pass', 'Fail')
st['grade'] = pd.cut(st['marks'], bins=[0, 59, 69, 79, 100], labels=['F', 'C', 'B', 'A'])
st['level'] = np.select([st['marks'] >= 85, st['marks'] >= 60], ['High', 'Mid'], default='Low')
st['join_month'] = st['joined'].dt.month_name()
st[['name', 'marks', 'result', 'grade', 'level', 'join_month']]

# %% [markdown]
# ## 1.10 SCENARIO: filter rows (where / only / between / contains)
# Brackets around each condition; `&` = AND, `|` = OR, `~` = NOT. Never `and` / `or`.

# %%
is_lahore = st['city'] == 'Lahore'
is_pass = st['result'] == 'Pass'
print(st[is_lahore & is_pass])                                       # AND
print(st[st['city'].isin(['Lahore', 'Karachi'])])                    # one of a list
print(st[st['marks'].between(60, 90)])                               # range (inclusive)
print(st[st['name'].str.contains('a', case=False, na=False)])        # text contains
print(st.loc[st['marks'] > 80, ['name', 'marks']])                   # rows + columns together

# %% [markdown]
# ## 1.11 SCENARIO: per group / top N / counts / sort

# %%
print(st.groupby('city')['marks'].mean())                                          # average per city
city_summary = st.groupby('city').agg(AvgMarks=('marks', 'mean'),
                                      Students=('student_id', 'count'),
                                      MaxFee=('fee', 'max')).round(1).reset_index()
print(city_summary)
print(st.sort_values('marks', ascending=False).head(3))                            # top 3
print(st.nlargest(3, 'marks'))                                                     # same
print(st['city'].value_counts(normalize=True) * 100)                               # % per city
print(pd.crosstab(st['city'], st['result']))                                       # count table

# %% [markdown]
# ## 1.12 SCENARIO: join / combine tables
# `how=`: 'left' keep all left rows (LEFT JOIN), 'inner' only matches (default), 'outer' everything.
# Different key names → `left_on='city', right_on='City'`. Find unmatched → `indicator=True`.

# %%
provinces = pd.DataFrame({'city': ['Lahore', 'Karachi', 'Islamabad'],
                          'province': ['Punjab', 'Sindh', 'Capital']})
st = st.merge(provinces, on='city', how='left')
stacked = pd.concat([st.head(2), st.tail(2)])           # stack rows of 2 tables with the same columns
st.head()

# %% [markdown]
# ## 1.13 SCENARIO: save + cleaning report

# %%
st.to_csv('students_clean.csv', index=False)
raw = pd.read_csv('students.csv')
print('rows before:', len(raw), 'after:', len(st))
# Report (1 line per step, with numbers):
# 1. Column names stripped/lowercased. 2. Removed 1 duplicate student ID.
# 3. marks/fee/joined converted; unreadable values -> NaN/NaT. 4. City spellings unified.
# 5. Missing: name -> 'Unknown', city -> mode, fee -> median, rows without marks dropped.
# 6. Invalid: age 250 -> median, marks capped at 100, fee -1 removed.

# %% [markdown]
# # PART 2: MULTIINDEX (Lab 4)
# **Mental model:** a MultiIndex = several columns glued together and moved to the LEFT as row labels.
# `set_index` / `groupby` glue them on; `reset_index` takes them off. Each row label is a tuple: `('France', '85123A', '2010-12')`.
#
# ## 2.0 DECODER: question words → tool
# | The question says… | Tool | Section |
# |---|---|---|
# | "make A, B, C the index", "hierarchical index" | `set_index([...])` | 2.1 |
# | "total / average / count **per** A, B, C" | `groupby([...]).agg(...)` | 2.1 |
# | "every combination", "including zero sales", "complete grid" | `from_product` + `reindex` + `fillna(0)` | 2.1 |
# | "specific pairs", "pairs of your choice" | `from_tuples` + `isin` | 2.1 / 2.3 |
# | "number / names of levels", "values of level X" | `.index.nlevels`, `.index.names`, `get_level_values` | 2.2 |
# | "all rows for one value of the FIRST level" | `.loc['Germany']` | 2.3 |
# | "this country AND this product" | `.loc[('France', '85123A')]` | 2.3 |
# | "range / list on a middle or last level", "in one .loc call" | `.loc[idx[...], :]` | 2.3 |
# | "one value of a level BY NAME", "cross-section", "without resetting" | `.xs(value, level='Name')` | 2.3 |
# | "keep / without dropping the level" | `drop_level=False` | 2.3 |
# | "error when slicing", "lexsorted", "why sort" | `sort_index()` | 2.4 |
# | "flat table", "before merge / export" | `reset_index()` | 2.5 |
# | "swap / reorder levels", "remove a level" | `swaplevel`, `reorder_levels`, `droplevel` | 2.5 |
# | "X as columns", "wide" | `unstack('X')` | 2.6 |
# | "back to long" | `stack()` | 2.6 |
# | "rows = A, columns = B", "with totals", "straight from raw data" | `pivot_table(..., margins=True)` | 2.6 |
# | "reverse the pivot", "one row per (A, B, value)" | `melt` | 2.6 |
# | "several functions per column", "sum, mean and count" | `agg({'col': ['sum', 'mean']})` | 2.7 |
# | "flatten column names" | `[f'{a}_{b}' for a, b in df.columns]` | 2.7 |
# | "total per level (collapse others)" | `groupby(level=...).sum()` | 2.8 |
# | "% of its group", "share", "contribution" | `transform('sum')` then divide | 2.8 |
# | "highest / best per group" | `idxmax()` | 2.8 |
# | "top N per group", "rank within group" | sort + `groupby().head(N)`, `rank()` | 2.8 |
# | "change from previous month", "running total" | `groupby().diff()`, `groupby().cumsum()` | 2.8 |

# %% [markdown]
# ## Lab 4 data: load + clean (always first)

# %%
df = pd.read_csv('online_retail.csv',                       # <-- EDIT file name
                 encoding='ISO-8859-1',                     # real UCI file is not UTF-8
                 dtype={'InvoiceNo': str, 'StockCode': str})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
df['Month'] = df['InvoiceDate'].dt.strftime('%Y-%m')        # '2010-12'

is_cancel = df['InvoiceNo'].str.startswith('C')             # cancelled invoices start with C
is_positive = df['Quantity'] > 0
df_cancelled = df[is_cancel].copy()                         # keep returns separately if asked
df_clean = df[~is_cancel & is_positive].copy()              # .copy() avoids SettingWithCopyWarning
df_clean['Revenue'] = df_clean['Quantity'] * df_clean['UnitPrice']
print(df_clean.shape)
df_clean.head()

# %% [markdown]
# ## 2.1 CREATE a MultiIndex
# ### SCENARIO: "make Country, StockCode, InvoiceDate the index" (keeps every row)

# %%
a1 = df_clean.set_index(['Country', 'StockCode', 'InvoiceDate'])   # order of the list = order of levels
# variants: keep the columns too -> set_index([...], drop=False) ; add a level -> set_index('x', append=True)
a1.head()

# %% [markdown]
# ### SCENARIO: "total quantity and revenue per Country, StockCode, Month" (one row per combination)

# %%
summary = df_clean.groupby(['Country', 'StockCode', 'Month']).agg(
    TotalQty=('Quantity', 'sum'),               # NewName=('column', 'function')
    TotalRevenue=('Revenue', 'sum'))            # functions: sum mean count nunique min max median
summary = summary.sort_index()                  # sort ONCE, right after creating
# variants: number of invoices -> Orders=('InvoiceNo', 'nunique') ; average price -> AvgPrice=('UnitPrice', 'mean')
summary.head()

# %% [markdown]
# ### SCENARIO: "show every combination, with 0 where nothing was sold"
# groupby only creates rows that HAD a sale. from_product makes ALL combinations; reindex puts the data on them.

# %%
countries = df_clean['Country'].unique()        # unique() = the values (nunique() = how many -> WRONG here)
stockcodes = df_clean['StockCode'].unique()
months = df_clean['Month'].unique()
full_idx = pd.MultiIndex.from_product([countries, stockcodes, months],
                                      names=['Country', 'StockCode', 'Month'])
summary_full = summary.reindex(full_idx)        # existing combos keep numbers, missing ones -> NaN
summary_full = summary_full.fillna(0)           # NaN -> 0 = "no sale"
summary_full = summary_full.sort_index()
print(len(summary), '->', len(summary_full))
print('combinations with no sale:', (summary_full['TotalQty'] == 0).sum())

# %% [markdown]
# ### SCENARIO: "build an index of specific (Country, StockCode) pairs and select them"
# The summary has 3 levels, the pairs 2 → hide Month with droplevel, compare with isin, select with .loc.

# %%
pairs = pd.MultiIndex.from_tuples([('France', '85123A'), ('Germany', '22633'), ('Spain', '21730'),   # <-- EDIT
                                   ('EIRE', '22752'), ('United Kingdom', '71053')],
                                  names=['Country', 'StockCode'])
is_my_pair = summary.index.droplevel('Month').isin(pairs)
a4 = summary.loc[is_my_pair]
a4.head()

# %% [markdown]
# ### Other ways to build a MultiIndex

# %%
arr_idx = pd.MultiIndex.from_arrays([['France', 'France', 'Spain'], ['2010-12', '2011-01', '2010-12']],
                                    names=['Country', 'Month'])                 # from parallel lists
pt_multi = df_clean.pivot_table(index=['Country', 'Month'], values='Revenue', aggfunc='sum')   # pivot with 2 index cols
print(arr_idx)
pt_multi.head()

# %% [markdown]
# ## 2.2 INSPECT a MultiIndex

# %%
print(summary.index.nlevels)                                  # 3
print(summary.index.names)                                    # ['Country', 'StockCode', 'Month']
print(summary.index.get_level_values('Country')[:5])          # level values on every row (name or number 0)
print(summary.index.levels[0])                                # distinct values of level 0
print(summary.index.get_level_values('Month').unique())       # distinct months
summary.index.names = ['Country', 'StockCode', 'Month']       # rename levels (or .set_names([...]) and assign back)

# %% [markdown]
# ## 2.3 SELECT from a MultiIndex
# Shape: `table.loc[ ROWS , COLUMNS ]`. Levels are given from the LEFT. A level you fix disappears from the result.
#
# | Want | Code |
# |---|---|
# | one value of level 1 | `summary.loc['Germany']` |
# | several values of level 1 | `summary.loc[['France', 'Germany']]` |
# | level 1 + level 2 | `summary.loc[('France', '85123A')]` |
# | one exact row | `summary.loc[('France', '85123A', '2010-12')]` |
# | one value of ANY level by name | `summary.xs('2010-12', level='Month')` |
# | range / list / all on any level | `summary.loc[idx[ L1 , L2 , L3 ], :]`, with `:` = all, `'a':'b'` = range, `['a','b']` = list |
# | condition on a level | `summary[summary.index.get_level_values('Month') == '2010-12']` |
# | condition on values | `summary[summary['TotalRevenue'] > 100]` |

# %%
# SCENARIO: all rows for Germany. Country level disappears (only one value left).
print(summary.loc['Germany'].head())

# %%
# SCENARIO: France + product 85123A, every month
print(summary.loc[('France', '85123A')])

# %%
# SCENARIO: one cell (France, 85123A, 2010-12, TotalRevenue)
row = ('France', '85123A', '2010-12')
if row in summary.index:                                      # avoid KeyError if that combination had no sale
    print(summary.loc[row, 'TotalRevenue'])

# %%
# SCENARIO: every country, StockCodes 21730 to 22752, all months, ONE .loc call (needs sorted index)
#                     Country   StockCode         Month   columns
print(summary.loc[idx[:, '21730':'22752', :], :].head())

# %%
# SCENARIO: variants of IndexSlice
print(summary.loc[idx['France', :, '2010-12'], :].head())                 # one country, one month, all products
print(summary.loc[idx[['France', 'Germany'], :, :], 'TotalRevenue'].head())   # 2 countries, one column
print(summary.loc[idx[:, ['21730', '22752'], '2011-01'], :].head())       # 2 products (list), one month
print(summary.loc[idx[:, :, '2010-12':'2011-01'], :].head())              # month range

# %%
# SCENARIO: xs = cross-section, pick by level NAME (no reset needed)
print(summary.xs('2010-12', level='Month').head())                        # Month dropped (default)
print(summary.xs('2010-12', level='Month', drop_level=False).head())      # Month kept
print(summary.xs('22633', level='StockCode').head())                      # one product, every country + month
print(summary.xs(('France', '2010-12'), level=['Country', 'Month']).head())   # 2 levels at once

# %%
# SCENARIO: conditions instead of labels
is_dec = summary.index.get_level_values('Month') == '2010-12'
is_big = summary['TotalRevenue'] > 50
print(summary[is_dec & is_big].head())
print(summary.query("Country == 'France' and TotalRevenue > 30").head())  # query can use level names

# %% [markdown]
# ## 2.4 SORTING (the classic error question)
# **SCENARIO:** "shuffle, try to slice, what error, why, fix it"

# %%
shuffled = summary.sample(frac=1, random_state=1)            # deliberately unsorted
try:
    shuffled.loc[idx[:, '21730':'22752', :], :]
except Exception as e:
    print(type(e).__name__, ':', e)                          # UnsortedIndexError
# Range slicing on a MultiIndex uses binary search, which only works on a sorted (lexsorted) index.
fixed = shuffled.sort_index()
print(fixed.index.is_monotonic_increasing)                   # True = sorted
print(fixed.loc[idx[:, '21730':'22752', :], :].shape)

# %%
# SCENARIO: sort by values (not labels): biggest revenue first, or within each country
print(summary.sort_values('TotalRevenue', ascending=False).head())
print(summary.sort_values(['Country', 'TotalRevenue'], ascending=[True, False]).head())   # level name works in sort_values
print(summary.sort_index(level='Month').head())               # sort by one level

# %% [markdown]
# ## 2.5 MANAGE the index
# | Want | Code |
# |---|---|
# | all levels → columns | `reset_index()` |
# | one level → column | `reset_index(level='Month')` |
# | throw the index away | `reset_index(drop=True)` |
# | columns → index | `set_index([...])` |
# | swap 2 levels | `swaplevel('Country', 'Month')` then `sort_index()` |
# | any order | `reorder_levels(['Month', 'Country', 'StockCode'])` |
# | remove a level | `droplevel('Month')` |
# | rename values in a level | `rename(index={'EIRE': 'Ireland'}, level='Country')` |

# %%
# SCENARIO: flatten, add Region from a lookup table, decide index or column
flat = summary.reset_index()                                 # Country/StockCode/Month become columns
region_map = pd.DataFrame({
    'Country': ['United Kingdom', 'EIRE', 'France', 'Germany', 'Netherlands', 'Spain'],     # <-- EDIT
    'Region': ['UK & Ireland', 'UK & Ireland', 'Continental Europe', 'Continental Europe',
               'Continental Europe', 'Continental Europe']})
merged = flat.merge(region_map, on='Country', how='left')    # LEFT JOIN: keep every summary row
back = merged.set_index(['Country', 'StockCode', 'Month']).sort_index()
# Region stays a normal column: it depends only on Country, so it adds no new information to the index.
back.head()

# %%
print(summary.swaplevel('Country', 'Month').sort_index().head(3))
print(summary.reorder_levels(['Month', 'Country', 'StockCode']).sort_index().head(3))
print(summary.reset_index(level='Month').head(3))
print(summary.rename(index={'EIRE': 'Ireland'}, level='Country').index.get_level_values('Country').unique())

# %% [markdown]
# ## 2.6 RESHAPE (long ↔ wide)
# | Want | Code | Opposite |
# |---|---|---|
# | a level → columns | `unstack('Level', fill_value=0)` | `stack()` |
# | raw rows → grid with totals | `pivot_table(index=, columns=, values=, aggfunc=, margins=True)` | `melt` |
# | count table | `pd.crosstab(a, b)` | |
# **pivot_table decoder:** labels go on the sides (`index` = down the left, `columns` = across the top), numbers go in the middle (`values` + `aggfunc`).
# "of X" / "total X" → values=X ; "per Y" / "by Y" → index or columns.

# %%
# SCENARIO: products as columns (wide table of revenue)
wide = summary['TotalRevenue'].unstack('StockCode')          # pick ONE column first -> simple headers
wide_zero = summary['TotalRevenue'].unstack('StockCode', fill_value=0)
wide.head()

# %%
# SCENARIO: stack back and prove it's the same
long_back = wide.stack()
long_back = long_back.dropna()                               # remove the NaN fillers unstack created
long_back = long_back.reorder_levels(['Country', 'StockCode', 'Month'])   # stack puts StockCode LAST
long_back = long_back.sort_index()
print(long_back.equals(summary['TotalRevenue'].sort_index()))   # True

# %%
# SCENARIO: straight from df_clean, Country rows, Month columns, with totals
pt = df_clean.pivot_table(index='Country', columns='Month', values='Revenue', aggfunc='sum', margins=True)
# margins=True adds an 'All' row (total per month) and 'All' column (total per country); bottom-right = grand total.
print(pt.loc['All', 'All'] == df_clean['Revenue'].sum())
pt

# %%
# SCENARIO: melt the pivot back to long (one row per Country, Month, Revenue)
pt_flat = pt.reset_index()
melted = pt_flat.melt(id_vars='Country', var_name='Month', value_name='Revenue')
is_total = (melted['Country'] == 'All') | (melted['Month'] == 'All')
melted_no_totals = melted[~is_total]                          # remove the 'All' rows if asked
melted.head()

# %%
# SCENARIO: count / sum table with crosstab
print(pd.crosstab(df_clean['Country'], df_clean['Month']))                                   # number of rows
print(pd.crosstab(df_clean['Country'], df_clean['Month'], values=df_clean['Revenue'], aggfunc='sum').round(1))

# %% [markdown]
# ## 2.7 MULTIINDEX COLUMNS (two header rows)
# Headers become pairs: ('Revenue', 'sum'). `axis=1` = columns, `level=0` = top header row, `level=1` = second row.

# %%
# SCENARIO: several calculations per column
e1 = df_clean.groupby(['Country', 'Month']).agg({'Revenue': ['sum', 'mean', 'count'],
                                                 'Quantity': ['sum', 'max']})
print(e1.columns.tolist())                                   # [('Revenue','sum'), ('Revenue','mean'), ...]
e1.head()

# %%
# SCENARIO: get one column two ways
print(e1[('Revenue', 'mean')].head())                         # full pair name
print(e1.xs('mean', axis=1, level=1).head())                  # every column whose 2nd header is 'mean'
print(e1['Revenue'].head())                                   # everything under 'Revenue'

# %%
# SCENARIO: flatten headers to 'Revenue_sum' (before CSV / charts)
e3 = e1.copy()
e3.columns = [f'{a}_{b}' for a, b in e3.columns]
e3.head()

# %%
# SCENARIO: add Country on top too (3 header rows), then pick sum + Germany
e4 = e1.unstack('Country')
print(e4.columns.nlevels)                                     # 3: (column, function, country)
e4.xs(('sum', 'Germany'), axis=1, level=[1, 2])

# %% [markdown]
# ## 2.8 LEVEL-WISE ANALYSIS (groupby on levels)
# Use `groupby(level=...)` when the columns are in the INDEX; `groupby([...])` when they are normal columns.
# **agg vs transform:** `.sum()`/`.agg()` → one row per group ; `.transform('sum')` → group value on EVERY row (same length) so you can divide.

# %%
# SCENARIO: total per country (collapse product + month) / per country + month
print(summary.groupby(level='Country').sum())
print(summary.groupby(level=['Country', 'Month']).sum().head())
print(summary.groupby(level='Month')['TotalRevenue'].mean())                     # average per month

# %%
# SCENARIO: % share of the group (MOST LIKELY QUESTION)
# "what % of the country's monthly revenue came from each product"
f3 = summary.copy()
groups = f3.groupby(level=['Country', 'Month'])              # <-- EDIT the group (who is "its group"?)
f3['GroupTotal'] = groups['TotalRevenue'].transform('sum')   # group total written on every row
f3['RevenueShare'] = f3['TotalRevenue'] / f3['GroupTotal'] * 100
print(f3['RevenueShare'].groupby(level=['Country', 'Month']).sum().round(6).unique())   # check: every group = 100
f3.head()
# variants: % of the country's total (all months) -> groupby(level='Country')
#           % of the month's total (all countries) -> groupby(level='Month')
#           difference from group average -> f3['TotalRevenue'] - groups['TotalRevenue'].transform('mean')

# %%
# SCENARIO: best product per country in December (highest share)
dec = f3.xs('2010-12', level='Month', drop_level=False)      # <-- EDIT month
best = dec.groupby(level='Country')['RevenueShare'].idxmax() # idxmax = the LABEL of the max (max = the value)
print(best)
dec.loc[best.tolist(), ['TotalRevenue', 'RevenueShare']]

# %%
# SCENARIO: top 2 products per country (by revenue)
by_rev = summary.sort_values('TotalRevenue', ascending=False)
top2_each = by_rev.groupby(level='Country').head(2)          # first 2 rows of each country
top2_each.sort_index()

# %%
# SCENARIO: rank within each country + month (1 = best)
f3['Rank'] = f3.groupby(level=['Country', 'Month'])['TotalRevenue'].rank(ascending=False, method='min')
f3.head()

# %%
# SCENARIO: change from the previous month / running total, per country
cm = summary.groupby(level=['Country', 'Month'])['TotalRevenue'].sum().to_frame()
cm['Change'] = cm.groupby(level='Country')['TotalRevenue'].diff()            # this month - previous month
cm['RunningTotal'] = cm.groupby(level='Country')['TotalRevenue'].cumsum()
cm['PrevMonth'] = cm.groupby(level='Country')['TotalRevenue'].shift(1)
cm['PctChange'] = ((cm['TotalRevenue'] - cm['PrevMonth']) / cm['PrevMonth'] * 100).round(1)
cm.head(6)

# %% [markdown]
# ## 2.9 COMBINED questions (Task G style): filter → find top N → pivot / select

# %%
# SCENARIO: tidy long table (Country, Month, StockCode, TotalRevenue, RevenueShare)
tidy = f3.reset_index()
tidy = tidy[['Country', 'Month', 'StockCode', 'TotalRevenue', 'RevenueShare']]
tidy.head()

# %%
# SCENARIO: wide table, Country on top, Dec_2010/Jan_2011 underneath, top-5 products
is_two_months = df_clean['Month'].isin(['2010-12', '2011-01'])          # <-- EDIT months
two = df_clean[is_two_months]
product_totals = two.groupby('StockCode')['Revenue'].sum()
top5 = product_totals.nlargest(5).index                                 # <-- EDIT N
is_top5 = two['StockCode'].isin(top5)
top_rows = two[is_top5]
g2 = top_rows.pivot_table(index='StockCode', columns=['Country', 'Month'],
                          values='Revenue', aggfunc='sum', fill_value=0)
g2 = g2.rename(columns={'2010-12': 'Dec_2010', '2011-01': 'Jan_2011'}, level='Month')
g2

# %%
# SCENARIO: one IndexSlice call, Dec + Jan rows, only the top 2 countries
country_totals = summary.groupby(level='Country')['TotalRevenue'].sum()
top2 = country_totals.nlargest(2).index.tolist()
print(top2)
g3 = summary.loc[idx[top2, :, ['2010-12', '2011-01']], :]
g3.head()

# %% [markdown]
# ## 2.10 Quick variants table (change one thing)
# | Question changes to… | Change |
# |---|---|
# | quantity instead of revenue | `'TotalQty'` / `'Quantity'` |
# | average instead of total | `'mean'` / `.mean()` / `transform('mean')` |
# | number of orders | `('InvoiceNo', 'nunique')` |
# | top 3 instead of 5 | `nlargest(3)` / `.head(3)` |
# | one month only | `xs('2011-01', level='Month')` or `isin(['2011-01'])` |
# | 2 levels instead of 3 | shorter list in `groupby` / `from_product` / `idx[...]` |
# | lowest instead of highest | `idxmin()` / `nsmallest()` / `ascending=True` |
# | zeros instead of NaN | `fill_value=0` (unstack / pivot_table) or `.fillna(0)` |
# | save the result | `result.reset_index().to_csv('result.csv', index=False)` |

# %% [markdown]
# ## 2.11 ERROR: message → fix
# | ERROR: message | Cause | Fix |
# |---|---|---|
# | `KeyError: 'Qunatity'` | column name misspelled / spaces | `print(df.columns.tolist())`, use Tab to autocomplete |
# | `KeyError` on `.loc[('France','X')]` | that combination doesn't exist | check `('France','X') in summary.index` |
# | `UnsortedIndexError` / `PerformanceWarning` | index not sorted | `summary = summary.sort_index()` |
# | `TypeError: Input must be a list / sequence of iterables` | gave `nunique()` (numbers) to from_product | use `unique()` |
# | `AttributeError: 'DataFrame' object has no attribute 'set_names'` | set_names is on the index | `summary.index = summary.index.set_names([...])` |
# | `AttributeError: ... has no attribute 'from_products'` | typo | `from_product` |
# | `<bound method ...>` printed | forgot `()` | `.unique()`, `.sum()` |
# | `TypeError: '>' not supported between str and int` | wrote `'Quantity' > 0` | `df['Quantity'] > 0` |
# | `ValueError: truth value of a Series is ambiguous` | used `and` / `or` | use `&` / `\|` with brackets |
# | `SettingWithCopyWarning` | changed a filtered table | add `.copy()` after the filter |
# | `ValueError: All arrays must be of the same length` | lists in `pd.DataFrame({...})` differ | make every list the same length |
# | `AssertionError ... new_levels` | `.loc[pairs]` with 2-level pairs on a 3-level index | `summary.loc[summary.index.droplevel('Month').isin(pairs)]` |
# | `UnicodeDecodeError` | file encoding | `encoding='ISO-8859-1'` |

# %% [markdown]
# ## 2.12 THEORY answers (write as # comments)
# - **Why sort before slicing?** MultiIndex slicing uses binary search on a lexsorted index; unsorted → `UnsortedIndexError`. Check with `.index.is_monotonic_increasing`.
# - **What happened to Country in `.loc['Germany']`?** It was dropped because only one value remained.
# - **xs vs loc?** `loc` selects from the left (first level first); `xs` picks a value of any level by name.
# - **margins=True?** Adds an `All` row and column of totals; bottom-right = grand total.
# - **Why from_product + reindex?** groupby skips combinations with no sale; this makes them appear as explicit 0.
# - **transform vs agg?** agg returns one row per group; transform returns the group value on every original row (same length), so each row can be divided by its group total.
# - **Region in index or column?** Column: it depends only on Country, so it adds no uniqueness.
# - **unstack vs pivot_table?** unstack reshapes an existing index; pivot_table groups + aggregates raw rows in one step.
# - **stack vs melt?** stack works on index/columns levels; melt turns columns into rows of a flat table.
# - **Why reset_index before merge / CSV?** merge needs keys as columns; CSV writers and charts expect flat columns.
# - **Why .copy()?** Makes an independent DataFrame so adding columns doesn't touch the original (no SettingWithCopyWarning).

# %% [markdown]
# # PART 3: JSON (Lab 6), from a downloaded .json file
# ## 3.0 DECODER
# | The question says… | Code |
# |---|---|
# | "load / read the JSON file" | `with open('f.json', encoding='utf-8') as f: data = json.load(f)` |
# | "top-level keys", "describe the structure" | `for key, value in data.items():` |
# | "type of the value" | `type(value).__name__` |
# | "if it is a list: length / first element" | `isinstance(value, list)`, `len(value)`, `value[0]` |
# | "recursive", "all keys at any depth" | `extract_all_keys` (3 cases) |
# | "flatten", "DataFrame from nested JSON", "columns like location_city" | `pd.json_normalize(data['results'], sep='_')` |
# | "must not crash if a column is missing" | `cols = [c for c in wanted if c in df.columns]` |
# | "new column … formula … round 2" | `df['new'] = (...).round(2)` |
# | "meet ALL criteria" | conditions joined with `&` |
# | "is either A or B" | `.isin(['A', 'B'])` |
# | "summary per category" | `groupby('category').agg(...)` |
# | "one row per review / inner item" | `json_normalize(..., record_path='reviews', meta=['id', 'title'])` |
# | "save" | `to_csv('name.csv', index=False)` |
#
# **3 shapes:** `{...}` = dict (go in with `['key']` / `.items()`), `[...]` = list (go in with `[0]` / `for`), anything else = value (stop).
# **Where the data is:** randomuser → `data['results']` ; dummyjson → `data['products']`.
# **File:** upload the .json into the notebook's folder (Jupyter → Upload → blue Upload button), then use just the name.

# %% [markdown]
# ## 3.1 SCENARIO: load the file, error instead of crash, describe top-level keys

# %%
file_name = 'users.json'                               # <-- EDIT file name
try:
    with open(file_name, encoding='utf-8') as f:
        data = json.load(f)                            # JSON text -> Python dict
    print('Loaded', file_name)
except FileNotFoundError:
    print('Error: file not found:', file_name)
    data = {}
except json.JSONDecodeError:
    print('Error: not valid JSON')
    data = {}

def describe_keys(obj):
    for key, value in obj.items():
        print(key, '->', type(value).__name__)
        if isinstance(value, list):
            print('    length:', len(value))
            if len(value) > 0:
                print('    first element type:', type(value[0]).__name__)

describe_keys(data)

# %% [markdown]
# **If the question says "GET request … check status_code"** (falls back to the file with no internet):
# ```python
# import requests
# try:
#     response = requests.get('https://randomuser.me/api/?results=10', timeout=10)
#     if response.status_code == 200:
#         data = response.json()
#     else:
#         print('Request failed with status', response.status_code)
# except Exception as e:
#     print('No connection:', e, '-> using the local file')
#     with open('users.json', encoding='utf-8') as f:
#         data = json.load(f)
# ```

# %% [markdown]
# ## 3.2 SCENARIO: recursive function, every unique key at any depth
# **3 cases:** dict → add every key + go inside every value · list → go inside every item · anything else → nothing.

# %%
def extract_all_keys(obj):
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(k)
            keys.update(extract_all_keys(v))
    elif isinstance(obj, list):
        for item in obj:
            keys.update(extract_all_keys(item))
    return keys

all_keys = extract_all_keys(data)
print(len(all_keys))
print(sorted(all_keys))

# %%
# SCENARIO variants: every value of one key / depth / full paths
def find_values(obj, target):
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == target:
                found.append(v)
            found.extend(find_values(v, target))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(find_values(item, target))
    return found

def max_depth(obj):
    if isinstance(obj, dict):
        return 1 + max([max_depth(v) for v in obj.values()], default=0)
    if isinstance(obj, list):
        return 1 + max([max_depth(v) for v in obj], default=0)
    return 0

def extract_paths(obj, prefix=''):
    paths = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            path = f'{prefix}.{k}' if prefix else k
            paths.add(path)
            paths.update(extract_paths(v, path))
    elif isinstance(obj, list):
        for item in obj:
            paths.update(extract_paths(item, prefix))
    return paths

print(find_values(data, 'username'))
print(max_depth(data))
print(sorted(extract_paths(data))[:8])

# %% [markdown]
# ## 3.3 SCENARIO: flatten users, print shape/columns/head, safe contact columns

# %%
df_users = pd.json_normalize(data['results'], sep='_')      # <-- EDIT list key
print(df_users.shape)
print(df_users.columns.tolist())
df_users.head()

# %%
wanted = ['name_first', 'name_last', 'email', 'phone', 'location_city', 'location_country']   # <-- EDIT
cols = [c for c in wanted if c in df_users.columns]         # only the columns that exist
missing = [c for c in wanted if c not in df_users.columns]
print('missing (skipped):', missing)
contacts = df_users[cols]
contacts

# %%
# SCENARIO variants on users
df_users['full_name'] = df_users['name_first'] + ' ' + df_users['name_last']
older = df_users[df_users['dob_age'] > 30]
print(older[['full_name', 'dob_age']])
print(df_users.groupby('location_country')['dob_age'].mean())
print(df_users['gender'].value_counts())
contacts.to_csv('contacts.csv', index=False)

# %% [markdown]
# ## 3.4 SCENARIO: products: discounted price, filter on ALL criteria, summary, export

# %%
with open('products.json', encoding='utf-8') as f:          # <-- EDIT file name
    pdata = json.load(f)
prod = pd.json_normalize(pdata['products'], sep='_')
prod['discounted_price'] = (prod['price'] * (1 - prod['discountPercentage'] / 100)).round(2)

is_right_category = prod['category'].isin(['beauty', 'smartphones'])   # <-- EDIT
is_high_rating = prod['rating'] >= 4.5                                  # <-- EDIT
is_in_stock = prod['stock'] > 0                                         # <-- EDIT
filtered = prod[is_right_category & is_high_rating & is_in_stock]

category_summary = prod.groupby('category').agg(
    Products=('id', 'count'),
    AvgPrice=('price', 'mean'),
    AvgDiscountedPrice=('discounted_price', 'mean'),
    AvgRating=('rating', 'mean'),
    TotalStock=('stock', 'sum')).round(2).reset_index()

filtered.to_csv('filtered_products.csv', index=False)
category_summary.to_csv('category_summary.csv', index=False)
print(filtered[['title', 'category', 'price', 'discounted_price', 'rating', 'stock']])
category_summary

# %% [markdown]
# ## 3.5 SCENARIO: one row per review / one row per tag (lists inside each record)

# %%
reviews = pd.json_normalize(pdata['products'], record_path='reviews', meta=['id', 'title'])
print(reviews)
print(reviews.groupby('title')['rating'].mean())

tags = prod[['title', 'tags']].explode('tags')               # list column -> one row per item
print(tags)
