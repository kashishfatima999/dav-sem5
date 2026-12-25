# %% [markdown]
# # PANDAS BASICS + DATA CLEANING (fully explained)
# **How to use:** run top to bottom. Lines marked `# <-- EDIT` are the ones you normally change.
# Every task has: **Situation** → **Functions** (what each takes / gives back) → **Variants** (slightly different question).
#
# **The cleaning recipe (memorise this order):**
# 1. **Look**: `shape`, `head`, `info`, `isna().sum()`, `duplicated().sum()`, `value_counts()`
# 2. **Column names**: strip / lower / rename
# 3. **Duplicates**: `drop_duplicates`
# 4. **Types**: `to_numeric(errors='coerce')`, `to_datetime(errors='coerce')`
# 5. **Text**: `str.strip()`, `str.title()`, `replace({...})`
# 6. **Missing**: drop or fill (mean / median / mode / 'Unknown')
# 7. **Invalid values**: keep only rows that make sense (`> 0`, dates in range, outliers)
# 8. **Check again** (same as step 1) → **save**
#
# **Golden rule (pandas 2/3):** always assign back: `df['col'] = df['col'].fillna(0)`.
# `df['col'].fillna(0, inplace=True)` does **NOTHING** in new pandas (copy-on-write).

# %%
import pandas as pd      # tables
import numpy as np       # numbers, NaN, np.where

# %% [markdown]
# ## Practice data (DELETE this cell in the exam)
# Makes a messy `students.csv` with every common problem: bad column names, duplicates, numbers stored as text,
# wrong spellings / spaces / case, missing values, impossible values, text dates.

# %%
messy = pd.DataFrame({
    ' Student ID ': ['S01', 'S02', 'S03', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09', 'S10', 'S11'],
    'Name':  [' ali khan', 'Sara', 'Usman ', 'Usman ', 'hina', None, 'Bilal', 'ZARA', 'Omar', 'Ayesha', 'Hamza', 'Noor'],
    'City':  ['Lahore', 'lahore ', 'Karachi', 'Karachi', 'KHI', 'Islamabad', 'isb', 'Lahore', None, 'Karachi', 'Lahore', 'Islamabad'],
    'Marks': ['85', '92', 'absent', 'absent', '78', '64', '101', '55', '88', '', '73', '90'],
    'Age':   [20, 21, 22, 22, np.nan, 19, 20, 250, 21, 22, 20, np.nan],
    'Fee':   [50000, 52000, 48000, 48000, 51000, np.nan, 50000, 49000, 53000, 50000, -1, 52000],
    'Join Date': ['2025-01-15', '2025-02-01', '2025-01-20', '2025-01-20', 'not known', '2025-03-05',
                  '2025-02-11', '2025-01-30', '2025-03-15', '2025-02-20', '2025-01-05', '2025-03-01'],
})
messy.to_csv('students.csv', index=False)

# %% [markdown]
# ## Task 1: Load & look (inspect)
# **Situation:** "Load the dataset and describe it": rows, columns, types, missing values, duplicates.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `pd.read_csv(path)` | file path; `sep=';'` if not comma; `encoding='ISO-8859-1'` if UnicodeDecodeError | DataFrame |
# | `pd.read_excel(path, sheet_name=)` | file path, sheet name or number | DataFrame (needs openpyxl) |
# | `df.shape` | — | (rows, columns) |
# | `df.head(n)` / `df.tail(n)` / `df.sample(n)` | how many rows | first / last / random rows |
# | `df.info()` | — | prints columns, non-null counts, types |
# | `df.dtypes` | — | type of each column (`object`/`str` = text, `int64`, `float64`, `datetime64`) |
# | `df.describe()` | `include='all'` to add text columns | count, mean, std, min, quartiles, max |
# | `df.isna().sum()` | — | missing values per column |
# | `df.duplicated().sum()` | `subset=['col']` to check one column | number of repeated rows |
# | `df['col'].value_counts()` | `dropna=False` to count NaN too, `normalize=True` for % | count of each value |
# | `df['col'].unique()` / `.nunique()` | — | the distinct values / how many |
#
# **Variants:** % missing → `df.isna().mean() * 100` ; column names → `df.columns.tolist()` ; memory → `df.info(memory_usage='deep')`.

# %%
df = pd.read_csv('students.csv')                       # <-- EDIT file name
print(df.shape)                                        # (12, 7)
df.info()                                              # Marks is text (object/str) because of 'absent'
print(df.isna().sum())                                 # missing per column
print('duplicate rows:', df.duplicated().sum())        # 1 (S03 twice)
print(df['City'].value_counts(dropna=False))           # shows the spelling mess: Lahore / lahore  / KHI / isb
df.head()

# %% [markdown]
# ## Task 2: Selecting and filtering (the basics everything else uses)
# **Situation:** "show only columns X, Y" / "rows where ..." / "the value in row r column c".
#
# | Syntax | Means |
# |---|---|
# | `df['col']` | one column (a Series) |
# | `df[['a', 'b']]` | several columns (double brackets = list) |
# | `df.loc[rows, cols]` | by **label**: `df.loc[df['Age'] > 20, ['Name', 'Age']]` |
# | `df.iloc[0:5, 0:2]` | by **position** (numbers, end excluded) |
# | `df[df['Age'] > 20]` | rows where condition is True |
# | `(cond1) & (cond2)` / `\|` / `~` | AND / OR / NOT. **Brackets around each condition**, never `and`/`or` |
# | `df['City'].isin(['A', 'B'])` | value is one of a list |
# | `df['Age'].between(18, 25)` | inclusive range |
# | `df['Name'].str.contains('ali', case=False, na=False)` | text contains (na=False avoids error on NaN) |
# | `df.query("Age > 20 and City == 'Lahore'")` | same filter written as text |
#
# **Variants:** first row → `df.iloc[0]` ; one cell → `df.loc[3, 'Name']` or `df.at[3, 'Name']` ; starts with → `.str.startswith('S')`.

# %%
print(df[['Name', 'City']].head(3))                                    # 2 columns
print(df.loc[df['Age'] > 21, ['Name', 'Age']])                         # filter + pick columns
print(df[(df['City'] == 'Karachi') & (df['Age'] >= 22)])              # AND, brackets around each
print(df[df['Name'].str.contains('a', case=False, na=False)].shape)   # name has an 'a'

# %% [markdown]
# ## Task 3: Fix column names
# **Situation:** names have spaces / capitals (`' Student ID '`), so `df['Student ID']` gives **KeyError**.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `df.columns.str.strip()` | — | names without outer spaces |
# | `.str.lower()` / `.str.replace(' ', '_')` | — / (old, new) | lowercase / underscores |
# | `df.rename(columns={'old': 'new'})` | dict old→new | renamed DataFrame (assign back!) |
# | `df.drop(columns=['a', 'b'])` | list of columns | DataFrame without them |
#
# **Variants:** keep original case → skip `.str.lower()` ; rename only one → just `rename` ; reorder → `df = df[['id', 'name', ...]]`.

# %%
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')   # ' Student ID ' -> 'student_id'
df = df.rename(columns={'join_date': 'joined'})                         # <-- EDIT any rename the question asks
print(df.columns.tolist())

# %% [markdown]
# ## Task 4: Duplicates
# **Situation:** same row appears twice → totals/averages counted twice.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `df.duplicated(subset=, keep=)` | columns to compare (default all); `keep='first'`/`'last'`/`False` | True/False per row |
# | `df.drop_duplicates(subset=, keep=)` | same | DataFrame without the repeats |
# | `.reset_index(drop=True)` | — | row numbers 0,1,2… again (after deleting rows) |
#
# **Variants:** duplicates by ID only → `subset=['student_id']` ; keep the latest → `keep='last'` ; SEE all copies → `df[df.duplicated(keep=False)]`.

# %%
print(df[df.duplicated(keep=False)])                    # show both copies before deleting
before = len(df)
df = df.drop_duplicates(subset=['student_id'], keep='first').reset_index(drop=True)   # <-- EDIT key column
print('removed', before - len(df), 'duplicates')

# %% [markdown]
# ## Task 5: Fix data types
# **Situation:** numbers stored as text (`'85'`, `'absent'`, `''`), dates stored as text.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `pd.to_numeric(s, errors='coerce')` | column; `'coerce'` = turn bad values into NaN instead of crashing | numbers |
# | `pd.to_datetime(s, errors='coerce', format=)` | column; `format='%d/%m/%Y'` if day first; `dayfirst=True` | dates (bad → NaT) |
# | `s.astype(int / float / str / 'category')` | target type | converted column (crashes if a value can't convert) |
# | `.str.replace(',', '')` / `.str.replace(r'[^0-9.]', '', regex=True)` | text to remove | "Rs 1,200" → "1200" before to_numeric |
#
# **Variants:** int column with NaN → `astype('Int64')` (capital I allows missing) ; "$1,234.50" → strip symbols with the regex then `to_numeric` ;
# Excel date numbers → `pd.to_datetime(s, unit='D', origin='1899-12-30')`.

# %%
df['marks'] = pd.to_numeric(df['marks'], errors='coerce')       # 'absent' and '' -> NaN
df['joined'] = pd.to_datetime(df['joined'], errors='coerce')     # 'not known' -> NaT (missing date)
print(df.dtypes)

# %% [markdown]
# ## Task 6: Clean text (spaces, case, spellings)
# **Situation:** `'lahore '`, `'Lahore'`, `'KHI'` should all be ONE value; names have extra spaces / wrong case.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `.str.strip()` | — | removes spaces at start/end |
# | `.str.title()` / `.str.upper()` / `.str.lower()` | — | 'Ali Khan' / 'ALI KHAN' / 'ali khan' |
# | `.replace({'old': 'new', ...})` | dict | fixes listed values, leaves others |
# | `.str.replace('a', 'b')` | text inside the value | replaces part of the text |
#
# **Variants:** see the remaining spellings → `df['city'].value_counts()` again ; categories should be fixed list → `df[~df['city'].isin(valid)]` shows the bad ones.

# %%
df['name'] = df['name'].str.strip().str.title()                  # ' ali khan' -> 'Ali Khan'
df['city'] = df['city'].str.strip().str.title()                  # 'lahore ' -> 'Lahore', 'KHI' -> 'Khi'
df['city'] = df['city'].replace({'Khi': 'Karachi', 'Isb': 'Islamabad'})   # <-- EDIT spelling map
print(df['city'].value_counts(dropna=False))                     # now 3 cities + NaN

# %% [markdown]
# ## Task 7: Missing values
# **Situation:** NaN in numbers, text and dates. Decide per column: **drop** the row or **fill** it.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `df.dropna(subset=['a'])` | columns that must not be empty (no subset = any column) | rows removed |
# | `s.fillna(value)` | value, or `s.mean()` / `s.median()` / `s.mode()[0]` | filled column |
# | `s.ffill()` / `s.bfill()` | — | copy previous / next value (time series) |
# | `s.interpolate()` | — | straight line between neighbours (numbers) |
# | `df.fillna({'a': 0, 'b': 'Unknown'})` | dict column → value | many columns at once |
#
# **Which fill?** numbers with outliers → **median** ; normal numbers → **mean** ; text/category → **mode** or `'Unknown'` ;
# ID / target column → **drop** the row. Write the reason as a `# comment`; it gets marks.

# %%
df['name'] = df['name'].fillna('Unknown')                        # text -> placeholder
df['city'] = df['city'].fillna(df['city'].mode()[0])             # category -> most common value
df['fee'] = df['fee'].fillna(df['fee'].median())                 # number -> median (not affected by outliers)
df = df.dropna(subset=['marks'])                                 # no marks = can't be graded -> drop row
print(df.isna().sum())                                           # age still has NaN (fixed in Task 8); joined NaT is left as missing

# %% [markdown]
# ## Task 8: Invalid values & outliers
# **Situation:** values that are impossible (Age 250, Fee -1, Marks 101) or extreme.
#
# | Tool | Use |
# |---|---|
# | `df[df['fee'] > 0]` | keep only valid rows |
# | `s.between(lo, hi)` | valid range |
# | `s.clip(lower=0, upper=100)` | cap values instead of deleting |
# | `df.loc[cond, 'col'] = np.nan` | mark a bad value as missing, then fill it |
# | IQR: `q1, q3 = s.quantile([.25, .75])` ; `iqr = q3 - q1` | outlier if `< q1 - 1.5*iqr` or `> q3 + 1.5*iqr` |
#
# **Variants:** z-score outliers → `(s - s.mean()).abs() / s.std() > 3` ; "count the outliers" → `.sum()` of the mask.

# %%
df.loc[~df['age'].between(15, 60), 'age'] = np.nan              # Age 250 is impossible -> treat as missing
df['age'] = df['age'].fillna(df['age'].median())                 # ...then fill (NaN ages too)
df['marks'] = df['marks'].clip(upper=100)                        # 101 -> 100 (cap)
df = df[df['fee'] > 0].copy()                                    # remove fee -1 row (.copy() avoids SettingWithCopyWarning on old pandas)

q1, q3 = df['fee'].quantile([0.25, 0.75])                        # IQR outlier check
iqr = q3 - q1
outliers = df[(df['fee'] < q1 - 1.5 * iqr) | (df['fee'] > q3 + 1.5 * iqr)]
print('fee outliers:', len(outliers))
df = df.reset_index(drop=True)
df

# %% [markdown]
# ## Task 9: New columns
# **Situation:** "add a column for grade / pass-fail / year / percentage".
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `df['c'] = df['a'] * df['b']` | arithmetic on columns | new column row by row |
# | `np.where(cond, if_true, if_false)` | condition, 2 values | 2-way choice (if/else) |
# | `pd.cut(s, bins=[...], labels=[...])` | edges + names (len(labels) = len(bins) − 1) | groups like A/B/C |
# | `s.map({'a': 1})` / `s.apply(func)` | dict / your function | value per row |
# | `.dt.year` / `.dt.month` / `.dt.month_name()` / `.dt.day_name()` | date column | parts of the date |
# | `s.round(2)` | decimals | rounded column |
#
# **Variants:** 3+ conditions → `np.select([c1, c2], ['A', 'B'], default='C')` ; row-wise using many columns → `df.apply(func, axis=1)`.

# %%
df['result'] = np.where(df['marks'] >= 60, 'Pass', 'Fail')
df['grade'] = pd.cut(df['marks'], bins=[0, 59, 69, 79, 100], labels=['F', 'C', 'B', 'A'])   # 0-59 F, 60-69 C ...
df['fee_k'] = (df['fee'] / 1000).round(1)
df['join_month'] = df['joined'].dt.month_name()                  # NaT -> NaN, no crash
df[['name', 'marks', 'result', 'grade', 'join_month']]

# %% [markdown]
# ## Task 10: Sort, group, summarise
# **Situation:** "average marks per city", "top 3 students", "count per grade".
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `df.sort_values('col', ascending=False)` | column or list | sorted rows |
# | `df.nlargest(3, 'col')` / `nsmallest` | n, column | top / bottom n |
# | `df.groupby('a')['b'].mean()` | group column, value column, function | one value per group |
# | `df.groupby('a').agg(Avg=('b', 'mean'), N=('b', 'count'))` | named outputs | table, one row per group |
# | `pd.crosstab(df['a'], df['b'])` | 2 columns | count table |
# | `df.pivot_table(index=, columns=, values=, aggfunc=)` | layout | summary table |
#
# **Variants:** group by 2 columns → list `['city', 'result']` (→ MultiIndex, see Lab 4) ; flat result → `.reset_index()` ; % per group → `value_counts(normalize=True)`.

# %%
print(df.sort_values('marks', ascending=False).head(3)[['name', 'marks']])
city_summary = df.groupby('city').agg(AvgMarks=('marks', 'mean'),
                                      Students=('student_id', 'count'),
                                      MaxFee=('fee', 'max')).round(1).reset_index()
print(city_summary)
print(pd.crosstab(df['city'], df['result']))

# %% [markdown]
# ## Task 11: Combine tables + save
# **Situation:** a second file with extra info (e.g. city → province), then save the cleaned result.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `pd.merge(left, right, on='key', how='left')` | 2 tables, key column, `'inner'`/`'left'`/`'right'`/`'outer'` | joined table (like SQL JOIN / Excel VLOOKUP) |
# | `pd.concat([df1, df2])` | list of tables with same columns | stacked rows (`axis=1` = side by side) |
# | `df.to_csv(path, index=False)` | file name | CSV file without the row-number column |
# | `df.to_excel(path, index=False)` / `df.to_json(path, orient='records', indent=2)` | file name | Excel / JSON file |
#
# **Variants:** key names differ → `left_on='city', right_on='City'` ; check unmatched → `how='left', indicator=True`.

# %%
provinces = pd.DataFrame({'city': ['Lahore', 'Karachi', 'Islamabad'],
                          'province': ['Punjab', 'Sindh', 'Capital']})
df = pd.merge(df, provinces, on='city', how='left')
df.to_csv('students_clean.csv', index=False)                     # <-- EDIT output name
print(df.shape)
df.head()

# %% [markdown]
# ## Task 12: Cleaning report (write this at the end; it gets marks)
# **Situation:** "summarise what you cleaned". Print before/after numbers and write 1 line per step.

# %%
raw = pd.read_csv('students.csv')
print('rows before:', len(raw), ' after:', len(df))
print('missing before:', int(raw.isna().sum().sum()), ' after:', int(df[['name', 'city', 'marks', 'age', 'fee']].isna().sum().sum()))
# Steps done:
# 1. Column names stripped/lowercased so they can be used without KeyError.
# 2. Removed 1 duplicate student (S03), same ID twice -> would double count.
# 3. Marks/joined converted to numbers/dates; unreadable values became NaN/NaT.
# 4. City spellings unified (KHI->Karachi, isb->Islamabad, spaces/case fixed).
# 5. Missing: name -> 'Unknown', city -> mode, fee -> median, rows without marks dropped.
# 6. Invalid: age 250 -> median, marks capped at 100, fee -1 row removed.
