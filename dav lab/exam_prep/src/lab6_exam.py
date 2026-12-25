# %% [markdown]
# # LAB 6 EXAM VERSION: a downloaded .json file, no internet
# Each task has 4 parts:
# **Exam question** (how it will probably be worded) → **Decode** (what the words mean, which tool) → **Solution** (easy style, one job per line) → **Memorize** (the 1–2 lines to know by heart).
#
# ## How to read ANY JSON question
# | The question says… | It means | Code |
# |---|---|---|
# | "load / read the JSON file" | open the file, turn it into Python | `data = json.load(f)` |
# | "top-level keys", "describe the structure" | loop over the outer dict | `for key, value in data.items():` |
# | "type of the value" | dict? list? str? | `type(value).__name__` |
# | "if it is a list, its length / first element" | check before using | `isinstance(value, list)`, `len(value)`, `value[0]` |
# | "**recursive**", "all keys at any depth", "however deeply nested" | function that calls itself | `extract_all_keys` |
# | "flatten", "tabular", "DataFrame from nested JSON" | nested dicts become columns | `pd.json_normalize(list, sep='_')` |
# | "columns like location_city" | join nested names with `_` | `sep='_'` |
# | "subset of columns", "**must not crash if a column is missing**" | keep only columns that exist | `[c for c in wanted if c in df.columns]` |
# | "new column … formula … round to 2" | maths on columns | `df['new'] = (...).round(2)` |
# | "keep only products that meet ALL criteria" | several conditions joined with AND | `df[cond1 & cond2 & cond3]` |
# | "is either 'a' or 'b'" | one of a list | `.isin(['a', 'b'])` |
# | "summary / aggregated per category" | group and calculate | `groupby('category').agg(...)` |
# | "save / export to CSV" | file without the row numbers | `to_csv('name.csv', index=False)` |
# | "one row per review / per inner item" | unpack a list inside each record | `json_normalize(..., record_path='reviews', meta=[...])` |
#
# ## The 3 shapes of JSON (know these and nothing confuses you)
# | You see | Python type | How to go inside |
# |---|---|---|
# | `{ "name": ..., "age": ... }` | dict | `data['name']`, loop with `.items()` |
# | `[ {...}, {...} ]` | list | `data[0]`, loop with `for item in data` |
# | `"text"`, `35`, `true` | str / int / bool | nothing inside: stop |
#
# **randomuser file:** `{"results": [ {user}, {user}, ... ], "info": {...}}` → the users are in `data['results']`
# **dummyjson file:** `{"products": [ {product}, ... ], "total": 30, ...}` → the products are in `data['products']`

# %%
import pandas as pd
import json

# %% [markdown]
# ## Practice files (DELETE this cell in the exam: they give you the files)
# Shaped exactly like the real files: `users.json` (randomuser.me) and `products.json` (dummyjson.com).

# %%
users = {'results': [
    {'gender': 'female', 'name': {'title': 'Ms', 'first': 'Eliane', 'last': 'Lopez'},
     'location': {'street': {'number': 12, 'name': 'Rue X'}, 'city': 'Hagneck', 'country': 'Switzerland',
                  'coordinates': {'latitude': '1.0', 'longitude': '2.0'}},
     'email': 'eliane.lopez@example.com', 'login': {'uuid': 'a1', 'username': 'eli99'},
     'dob': {'date': '1990-01-01T00:00:00Z', 'age': 35}, 'phone': '077 746 05 01', 'nat': 'CH'},
    {'gender': 'male', 'name': {'title': 'Mr', 'first': 'Leandro', 'last': 'Roy'},
     'location': {'street': {'number': 5, 'name': 'Main'}, 'city': 'Grenoble', 'country': 'France',
                  'coordinates': {'latitude': '3.0', 'longitude': '4.0'}},
     'email': 'leandro.roy@example.com', 'login': {'uuid': 'b2', 'username': 'leo'},
     'dob': {'date': '1985-05-05T00:00:00Z', 'age': 40}, 'phone': '02-42-54-78-23', 'nat': 'FR'},
    {'gender': 'female', 'name': {'title': 'Mrs', 'first': 'Ayesha', 'last': 'Khan'},
     'location': {'street': {'number': 9, 'name': 'Mall Rd'}, 'city': 'Lahore', 'country': 'Pakistan',
                  'coordinates': {'latitude': '5.0', 'longitude': '6.0'}},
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

# %% [markdown]
# ## Task 1: Load the file and describe the top-level keys
# **Exam question:** *"Load `users.json`. If the file can't be loaded, print an error instead of crashing. Write a function that prints, for every top-level key, its name, the type of its value, and if the value is a list, its length and the type of its first element."*
#
# **Decode:**
# | Words | Meaning | Code |
# |---|---|---|
# | "load users.json" | file → Python dict | `json.load(f)` |
# | "print an error instead of crashing" | try / except | `try: ... except FileNotFoundError:` |
# | "every top-level key" | loop over the outer dict | `for key, value in data.items()` |
# | "type of its value" | the type's name | `type(value).__name__` |
# | "if the value is a list" | check first | `isinstance(value, list)` |
# | "type of its first element (if any)" | only if the list isn't empty | `if len(value) > 0:` then `value[0]` |
#
# **Memorize:**
# ```python
# with open('users.json', encoding='utf-8') as f:
#     data = json.load(f)
# ```

# %%
file_name = 'users.json'                               # <-- EDIT file name

try:
    with open(file_name, encoding='utf-8') as f:       # open the file for reading
        data = json.load(f)                            # JSON text -> Python dict/list
    print('Loaded', file_name)
except FileNotFoundError:
    print('Error: file not found:', file_name)
    data = {}
except json.JSONDecodeError:
    print('Error: the file is not valid JSON')
    data = {}

# %%
def describe_keys(obj):
    for key, value in obj.items():                     # every top-level key and its value
        type_name = type(value).__name__               # 'dict', 'list', 'str', 'int' ...
        print(key, '->', type_name)
        if isinstance(value, list):                    # only lists have a length + first element
            print('    length:', len(value))
            if len(value) > 0:
                print('    first element type:', type(value[0]).__name__)

describe_keys(data)

# %% [markdown]
# **If the question still says "send a GET request … check `status_code`":** write this. It is the same as the lab,
# and it falls back to the file when there is no internet (so it never crashes).
# ```python
# import requests
# try:
#     response = requests.get('https://randomuser.me/api/', timeout=10)
#     if response.status_code == 200:          # 200 = OK
#         data = response.json()               # body -> Python dict
#     else:
#         print('Request failed with status', response.status_code)
# except Exception as e:
#     print('No connection:', e, '-> loading the local file instead')
#     with open('users.json', encoding='utf-8') as f:
#         data = json.load(f)
# ```

# %% [markdown]
# ## Task 2: Recursive function: every unique key
# **Exam question:** *"Write a recursive function `extract_all_keys` that returns a set of every unique key in the JSON, however deeply nested inside dictionaries or lists. Print the sorted list of keys."*
#
# **Decode:**
# | Words | Meaning | Code |
# |---|---|---|
# | "recursive" | the function calls itself on what's inside | `extract_all_keys(v)` inside `extract_all_keys` |
# | "set of unique keys" | no repeats | `keys = set()`, `keys.add(k)`, `keys.update(...)` |
# | "inside dictionaries" | a dict has keys → add them, then look inside each value | `if isinstance(obj, dict)` |
# | "or lists" | a list has no keys → look inside each item | `elif isinstance(obj, list)` |
# | "sorted list" | alphabetical | `sorted(keys)` |
#
# **Memorize the 3 cases:**
# 1. **dict** → add every key, then go inside every value
# 2. **list** → go inside every item
# 3. **anything else** (text, number) → nothing to add, return the empty set

# %%
def extract_all_keys(obj):
    keys = set()                                       # empty set to collect keys
    if isinstance(obj, dict):                          # case 1: dict
        for k, v in obj.items():
            keys.add(k)                                # add this key
            keys.update(extract_all_keys(v))           # + every key inside its value
    elif isinstance(obj, list):                        # case 2: list
        for item in obj:
            keys.update(extract_all_keys(item))        # every key inside each item
    return keys                                        # case 3: nothing else to do

all_keys = extract_all_keys(data)
print('Number of unique keys:', len(all_keys))
print(sorted(all_keys))

# %% [markdown]
# **Variants (same 3 cases, small change):**
# | Question | Change |
# |---|---|
# | "how many unique keys?" | `len(extract_all_keys(data))` |
# | "find every value of key X (e.g. every `username`)" | collect `v` when `k == target` instead of collecting `k` |
# | "how deep is the JSON?" | return `1 + max(...)` for dict/list, `0` otherwise |

# %%
def find_values(obj, target):                          # every value of one key, at any depth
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

def max_depth(obj):                                    # how many levels of nesting
    if isinstance(obj, dict):
        return 1 + max([max_depth(v) for v in obj.values()], default=0)
    if isinstance(obj, list):
        return 1 + max([max_depth(v) for v in obj], default=0)
    return 0

print(find_values(data, 'username'))                   # ['eli99', 'leo', 'ayk']
print(max_depth(data))

# %% [markdown]
# ## Task 3: Flatten users into a DataFrame + safe column selection
# **Exam question:** *"Using `users.json`, take the `results` list and flatten it with `pd.json_normalize` so nested fields become columns like `location_city` and `dob_age`. Print the shape, the column names and the first rows. Then show only `name_first, name_last, email, phone, location_city, location_country`. Your code must not crash if one of these columns is missing."*
#
# **Decode:**
# | Words | Meaning | Code |
# |---|---|---|
# | "the results list" | the users are inside `results` | `data['results']` |
# | "flatten … json_normalize" | nested dicts become columns | `pd.json_normalize(data['results'], sep='_')` |
# | "columns like location_city" | join the nested names with `_` | `sep='_'` (default would be `location.city`) |
# | "shape, column names, first rows" | 3 prints | `df.shape`, `df.columns.tolist()`, `df.head()` |
# | "must not crash if missing" | keep only the columns that exist | list comprehension with `if c in df.columns` |
#
# **Memorize:**
# ```python
# df = pd.json_normalize(data['results'], sep='_')
# cols = [c for c in wanted if c in df.columns]
# ```

# %%
df = pd.json_normalize(data['results'], sep='_')       # <-- EDIT list name ('results' / 'products' / 'users')
print(df.shape)                                        # (rows, columns)
print(df.columns.tolist())                             # all column names, e.g. 'location_city', 'dob_age'
df.head()

# %%
wanted = ['name_first', 'name_last', 'email', 'phone', 'location_city', 'location_country']   # <-- EDIT

cols = []
missing = []
for c in wanted:                                       # long version of the list comprehension
    if c in df.columns:
        cols.append(c)
    else:
        missing.append(c)

print('Missing columns (skipped):', missing)
contacts = df[cols]
contacts

# %% [markdown]
# **Variants:**
# | Question | Code |
# |---|---|
# | "rename to First, Last…" | `contacts = contacts.rename(columns={'name_first': 'First', 'name_last': 'Last'})` |
# | "full name column" | `df['full_name'] = df['name_first'] + ' ' + df['name_last']` |
# | "users older than 30" | `df[df['dob_age'] > 30]` |
# | "average age per country" | `df.groupby('location_country')['dob_age'].mean()` |
# | "count per gender" | `df['gender'].value_counts()` |
# | "save the contact list" | `contacts.to_csv('contacts.csv', index=False)` |

# %%
df['full_name'] = df['name_first'] + ' ' + df['name_last']
older = df[df['dob_age'] > 30]
print(older[['full_name', 'dob_age']])
print(df.groupby('location_country')['dob_age'].mean())

# %% [markdown]
# ## Task 4: Products: new column, filter, summary, export
# **Exam question:** *"Load `products.json` and flatten the `products` list. Add `discounted_price = price × (1 − discountPercentage / 100)`, rounded to 2 decimals. Keep only products where category is 'beauty' or 'smartphones', rating ≥ 4.5 and stock > 0. Make a summary per category. Save the filtered products to `filtered_products.csv` and the summary to `category_summary.csv`."*
#
# **Decode:**
# | Words | Meaning | Code |
# |---|---|---|
# | "the products list" | data is inside `products` | `pdata['products']` |
# | "price × (1 − discountPercentage / 100)" | type the formula with column names | `prod['price'] * (1 - prod['discountPercentage'] / 100)` |
# | "rounded to 2 decimals" | | `.round(2)` |
# | "category is 'beauty' or 'smartphones'" | one of a list | `prod['category'].isin(['beauty', 'smartphones'])` |
# | "rating ≥ 4.5", "stock > 0" | comparisons | `prod['rating'] >= 4.5`, `prod['stock'] > 0` |
# | "**all** criteria" | AND | `&` |
# | "summary per category" | groupby | `groupby('category').agg(...)` |
# | "save … csv" | | `to_csv('name.csv', index=False)` |
#
# **Memorize:** one condition per line, give each a name, then join them with `&`.

# %%
with open('products.json', encoding='utf-8') as f:     # <-- EDIT file name
    pdata = json.load(f)

prod = pd.json_normalize(pdata['products'], sep='_')   # dimensions -> dimensions_width, dimensions_height
print(prod.shape)
prod[['id', 'title', 'category', 'price', 'discountPercentage', 'rating', 'stock']]

# %%
# new column: the formula from the question, then round
prod['discounted_price'] = (prod['price'] * (1 - prod['discountPercentage'] / 100)).round(2)

# filter: one condition per line
is_right_category = prod['category'].isin(['beauty', 'smartphones'])   # <-- EDIT categories
is_high_rating = prod['rating'] >= 4.5                                  # <-- EDIT
is_in_stock = prod['stock'] > 0                                         # <-- EDIT

filtered = prod[is_right_category & is_high_rating & is_in_stock]
filtered[['title', 'category', 'price', 'discounted_price', 'rating', 'stock']]

# %%
# summary per category (the lab doesn't say which numbers, so give the useful ones)
category_summary = prod.groupby('category').agg(
    Products=('id', 'count'),
    AvgPrice=('price', 'mean'),
    AvgDiscountedPrice=('discounted_price', 'mean'),
    AvgRating=('rating', 'mean'),
    TotalStock=('stock', 'sum')).round(2).reset_index()

filtered.to_csv('filtered_products.csv', index=False)
category_summary.to_csv('category_summary.csv', index=False)
category_summary

# %% [markdown]
# **Variants:**
# | Question | Code |
# |---|---|
# | "rating between 4 and 5" | `prod['rating'].between(4, 5)` |
# | "either condition (OR)" | use `\|` instead of `&` |
# | "NOT in category X" | `~prod['category'].isin(['X'])` |
# | "sort by price, highest first" | `filtered.sort_values('price', ascending=False)` |
# | "top 3 most expensive" | `prod.nlargest(3, 'price')` |
# | "summary on the FILTERED data" | `filtered.groupby('category').agg(...)` |
# | "how much money saved per product" | `prod['saving'] = (prod['price'] - prod['discounted_price']).round(2)` |
# | "summary only of products with stock" | filter first, then groupby |

# %% [markdown]
# ## Bonus: one row per review (a list inside each product)
# **Exam question:** *"Make a table with one row per review, including the product's id and title. Show the average review rating per product."*
#
# **Decode:** "one row per review" = the list `reviews` inside each product becomes rows → `record_path='reviews'`.
# "including the product's id and title" = copy these from the parent onto every review row → `meta=['id', 'title']`.

# %%
reviews = pd.json_normalize(pdata['products'], record_path='reviews', meta=['id', 'title'])
print(reviews)
print(reviews.groupby('title')['rating'].mean())

# %% [markdown]
# ## Write this from memory before the exam (the whole lab in 20 lines)
# ```python
# import pandas as pd, json
# with open('users.json', encoding='utf-8') as f:
#     data = json.load(f)
#
# for key, value in data.items():
#     print(key, type(value).__name__)
#     if isinstance(value, list):
#         print(len(value), type(value[0]).__name__ if value else None)
#
# def extract_all_keys(obj):
#     keys = set()
#     if isinstance(obj, dict):
#         for k, v in obj.items():
#             keys.add(k)
#             keys.update(extract_all_keys(v))
#     elif isinstance(obj, list):
#         for item in obj:
#             keys.update(extract_all_keys(item))
#     return keys
#
# df = pd.json_normalize(data['results'], sep='_')
# cols = [c for c in wanted if c in df.columns]
#
# prod['discounted_price'] = (prod['price'] * (1 - prod['discountPercentage'] / 100)).round(2)
# filtered = prod[prod['category'].isin(['beauty', 'smartphones']) & (prod['rating'] >= 4.5) & (prod['stock'] > 0)]
# filtered.to_csv('filtered_products.csv', index=False)
# ```
