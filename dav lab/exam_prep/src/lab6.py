# %% [markdown]
# # LAB 6 — JSON from APIs: inspect, recurse, flatten (fully explained)
# **Exam reality:** no internet → you will most likely get a **downloaded .json file**. The `load_json()` helper below handles BOTH:
# it tries the URL first; if there is no internet / no `requests`, it reads the local file instead. You just call it.
#
# **The one mental model:** JSON = Python **dict** `{}` (keys → values) and **list** `[]` nested inside each other.
# To reach data you keep indexing: `data['results'][0]['name']['first']`. `json_normalize` does that flattening for a whole list at once.

# %%
import json                 # read/write JSON text <-> Python dict/list
import pandas as pd         # tables

# %% [markdown]
# ## Practice files (DELETE in exam — they give you the files)
# Two small files shaped EXACTLY like the real APIs: randomuser.me (`{"results": [...], "info": {...}}`) and dummyjson products (`{"products": [...], "total":..}`).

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
     'dob': {'date': '1985-05-05T00:00:00Z', 'age': 40}, 'phone': '02-42-54-78-23', 'nat': 'FR'}],
    'info': {'seed': 'abc', 'results': 2, 'page': 1, 'version': '1.4'}}
json.dump(users, open('users.json', 'w', encoding='utf-8'))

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
     'tags': ['home'], 'dimensions': {'width': 200, 'height': 90}, 'reviews': []}],
    'total': 5, 'skip': 0, 'limit': 5}
json.dump(products, open('products.json', 'w', encoding='utf-8'))

# %% [markdown]
# ## Helper: load JSON from URL OR file (memorise the idea, copy the code)
# **Situation (Task 1.1–1.3):** "send a GET request, check `status_code`, don't crash if it fails, load with `response.json()`".
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `requests.get(url, timeout=10)` | URL (query params can be in it: `?results=10`), seconds to wait | `response` |
# | `response.status_code` | — | 200 = OK, 404 = not found, 500 = server error |
# | `response.json()` | — | dict/list from the body |
# | `response.raise_for_status()` | — | raises an error if status is not 2xx |
# | `json.load(open(path))` | open file | dict/list |
# | `try: ... except Exception as e:` | — | run code; if ANY error, jump to except instead of crashing |
#
# **Variants:** "exit if it fails" in a script → `import sys; sys.exit(1)` (in Jupyter just `return None` / print) ; params as dict → `requests.get(url, params={'results': 10})` ;
# file is JSON-lines → `pd.read_json(path, lines=True)` ; file is plain array → `pd.read_json(path)`.

# %%
def load_json(url=None, path=None):
    """Return the parsed JSON (dict/list) from url; if that fails, from local file `path`."""
    if url:
        try:
            import requests                                  # inside try: no crash if not installed
            response = requests.get(url, timeout=10)
            if response.status_code == 200:                  # Task 1.2: check before using
                print('fetched', url)
                return response.json()                       # Task 1.3
            print('Request failed, status code:', response.status_code)
        except Exception as e:                               # no internet / no requests / timeout
            print('Request error:', type(e).__name__)
    if path:
        with open(path, encoding='utf-8') as f:
            print('loaded local file', path)
            return json.load(f)
    print('No data loaded')
    return None

data = load_json('https://randomuser.me/api/', 'users.json')    # <-- EDIT url / file name

# %% [markdown]
# ## Task 1.4 — Describe every top-level key
# **Situation:** "for every top-level key print the key, the type of its value, and if it's a list its length and the type of its first element".
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `d.items()` | a dict | pairs (key, value) for a `for k, v in ...` loop |
# | `type(v).__name__` | any value | type name as text: 'dict', 'list', 'str', 'int', 'float', 'bool', 'NoneType' |
# | `isinstance(v, list)` | value, type | True/False |
# | `len(v)` | list/dict/str | size |
# | `f'{a} -> {b}'` | — | text with values inserted |
#
# **Variants:** also describe dicts → add `elif isinstance(value, dict): print('  keys:', list(value.keys()))` ; describe the FIRST user instead of the top level → `describe_keys(data['results'][0])`.

# %%
def describe_keys(obj):
    """Print key, value type, and list details for every top-level key of a dict."""
    for key, value in obj.items():
        line = f'{key}: {type(value).__name__}'
        if isinstance(value, list):
            first_type = type(value[0]).__name__ if len(value) > 0 else 'empty'   # "(if any)"
            line += f' | length={len(value)} | first element type={first_type}'
        print(line)

describe_keys(data)

# %% [markdown]
# ## Task 2 — Recursive `extract_all_keys`
# **Situation:** collect EVERY key at ANY depth. Recursion = the function calls itself on the inner parts.
# Three cases to remember: **dict** → take its keys + recurse into each value ; **list** → recurse into each item ; **anything else** → nothing to add.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `set()` / `s.add(x)` / `s.update(other)` | — / one item / many items | a set = unique values only |
# | `sorted(s)` | any collection | sorted list |
#
# **Variants:**
# - Full paths like `location.street.name` → see `extract_paths` below.
# - Count how often each key appears → use `collections.Counter` and `counter[key] += 1` instead of a set.
# - Max depth of nesting → `return 1 + max(depth(v) for v in obj.values())` pattern (see below).
# - Find all values of one key (e.g. every 'city') → `find_values` below.

# %%
def extract_all_keys(obj):
    """Return a set of every key in nested dicts/lists."""
    keys = set()
    if isinstance(obj, dict):
        for key, value in obj.items():
            keys.add(key)                          # this level's key
            keys.update(extract_all_keys(value))   # keys deeper inside the value
    elif isinstance(obj, list):
        for item in obj:
            keys.update(extract_all_keys(item))    # each list element may contain dicts
    return keys                                    # str/int/float -> empty set

all_keys = extract_all_keys(data)
print(len(all_keys), 'unique keys')
print(sorted(all_keys))

# %%
# VARIANT helpers (only if asked)
def extract_paths(obj, prefix=''):
    """Set of full dotted paths, e.g. 'results.location.city'."""
    paths = set()
    if isinstance(obj, dict):
        for key, value in obj.items():
            path = f'{prefix}.{key}' if prefix else key
            paths.add(path)
            paths.update(extract_paths(value, path))
    elif isinstance(obj, list):
        for item in obj:
            paths.update(extract_paths(item, prefix))   # list index not added to path
    return paths

def find_values(obj, target):
    """List of all values stored under key `target`, at any depth."""
    found = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == target:
                found.append(value)
            found.extend(find_values(value, target))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(find_values(item, target))
    return found

def max_depth(obj):
    """How many levels of dict/list nesting."""
    if isinstance(obj, dict) and obj:
        return 1 + max(max_depth(v) for v in obj.values())
    if isinstance(obj, list) and obj:
        return 1 + max(max_depth(v) for v in obj)
    return 0

print(sorted(extract_paths(data))[:8])
print(find_values(data, 'city'))
print('depth:', max_depth(data))

# %% [markdown]
# ## Task 3 — Flatten with `json_normalize` + safe column selection
# | Function | Takes | Gives back |
# |---|---|---|
# | `pd.json_normalize(list_of_dicts, sep='_')` | records; `sep` joins nested names (`location` + `city` → `location_city`) | flat DataFrame |
# | `json_normalize(..., max_level=1)` | how deep to flatten | stops flattening after that level |
# | `json_normalize(..., record_path='reviews', meta=['id','title'])` | the inner list to explode; parent fields to copy onto each row | one row per inner item |
# | `df.shape` / `df.columns.tolist()` / `df.head()` | — | (rows, cols) / list of names / first 5 rows |
# | `[c for c in wanted if c in df.columns]` | — | only the columns that exist (no KeyError) |
# | `df.reindex(columns=wanted)` | list | missing columns are created as NaN (also no crash) |
#
# **Variants:** dot names instead → `sep='.'` ; rename columns → `df.rename(columns={'name_first': 'First'})` ; age filter → `df[df['dob_age'] > 30]` ; count by country → `df['location_country'].value_counts()`.

# %%
data10 = load_json('https://randomuser.me/api/?results=10', 'users.json')   # <-- EDIT
df = pd.json_normalize(data10['results'], sep='_')      # nested -> location_city, login_username, dob_age ...
print(df.shape)
print(df.columns.tolist())
df.head()

# %%
# Task 3.5 + 3.6 - pick useful columns WITHOUT crashing if one is missing
wanted = ['name_first', 'name_last', 'email', 'phone', 'location_city', 'location_country']   # <-- EDIT
try:
    contacts = df[wanted]                                   # fails with KeyError if any column is missing
except KeyError as e:
    missing = [c for c in wanted if c not in df.columns]
    print('Missing columns, skipped:', missing)
    contacts = df[[c for c in wanted if c in df.columns]]  # keep the ones that exist
contacts

# %% [markdown]
# ## Task 4 — Products: normalize, new column, multi-condition filter, summary, export
# | Function | Takes | Gives back |
# |---|---|---|
# | `(expr).round(2)` | decimals | rounded column |
# | `df['category'].isin(['a','b'])` | list of allowed values | True/False per row |
# | `(cond1) & (cond2) & (cond3)` | boolean conditions, EACH in brackets | AND of all (`|` = OR, `~` = NOT) |
# | `df.groupby('category').agg(Name=('col','func'))` | group column, named aggregations | summary table |
# | `df.to_csv('file.csv', index=False)` | file name | saved file (no index column) |
#
# **Variants:** price range → `df['price'].between(10, 100)` ; title contains → `df['title'].str.contains('Phone', case=False)` ;
# sort → `.sort_values('rating', ascending=False)` ; top 5 → `.nlargest(5, 'rating')` ; one row per review → `pd.json_normalize(products, record_path='reviews', meta=['id','title'])` ;
# tags list as text → `df['tags'] = df['tags'].str.join(', ')`.

# %%
pdata = load_json('https://dummyjson.com/products?limit=30', 'products.json')   # <-- EDIT
prod = pd.json_normalize(pdata['products'])            # dimensions -> dimensions.width, dimensions.height
prod['discounted_price'] = (prod['price'] * (1 - prod['discountPercentage'] / 100)).round(2)

filtered = prod[
    prod['category'].isin(['beauty', 'smartphones'])   # <-- EDIT categories
    & (prod['rating'] >= 4.5)                          # <-- EDIT rating rule
    & (prod['stock'] > 0)                              # strictly greater
]
filtered[['id', 'title', 'category', 'price', 'discounted_price', 'rating', 'stock']]

# %%
# "aggregated summary" = one row per category
category_summary = (filtered.groupby('category')
                    .agg(product_count=('id', 'count'),
                         avg_price=('price', 'mean'),
                         avg_discounted_price=('discounted_price', 'mean'),
                         avg_rating=('rating', 'mean'),
                         total_stock=('stock', 'sum'))
                    .round(2)
                    .reset_index())                    # category back to a normal column
print(category_summary)

filtered.to_csv('filtered_products.csv', index=False)
category_summary.to_csv('category_summary.csv', index=False)
print('saved filtered_products.csv and category_summary.csv')

# %%
# VARIANT: one row per review (nested list inside each product)
reviews = pd.json_normalize(pdata['products'], record_path='reviews', meta=['id', 'title'])
reviews
