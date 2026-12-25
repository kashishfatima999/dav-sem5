# %% [markdown]
# # MOCK PAPER — SOLUTIONS (open only AFTER your 2 hours)
# Run from the `mock_paper` folder (files are in `data/`). Mark yourself with the marking scheme in `paper.html`.
# Each answer has a **✔ check** line: compare your number with it.

# %%
import pandas as pd, numpy as np, json, io, os, pathlib
idx = pd.IndexSlice
D = 'data/'                                   # folder with the paper's files

# %% [markdown]
# ## Section A — JSON (20)
# ### A1 (3) load + describe top level

# %%
with open(D + 'orders.json', encoding='utf-8') as f:
    data = json.load(f)
for k, v in data.items():
    print(k, '->', type(v).__name__, len(v) if isinstance(v, (list, dict)) else '')
print('orders:', len(data['orders']))         # ✔ 42

# %% [markdown]
# ### A2 (5) recursion: all unique keys + maximum nesting depth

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

def max_depth(obj):
    if isinstance(obj, dict):
        return 1 + max((max_depth(v) for v in obj.values()), default=0)
    if isinstance(obj, list):
        return 1 + max((max_depth(v) for v in obj), default=0)
    return 0

all_keys = sorted(extract_all_keys(data))
print(len(all_keys), all_keys)               # ✔ 30 unique keys
print('depth:', max_depth(data))             # ✔ 5  (data -> orders list -> order -> customer -> contact)

# %% [markdown]
# ### A3 (6) one row per ITEM with order + customer info (record_path + meta)

# %%
items = pd.json_normalize(data['orders'], record_path='items',
                          meta=['order_id', 'date', 'branch', 'status', ['customer', 'id'], ['customer', 'name']],
                          sep='_')
items['unit_price'] = pd.to_numeric(items['unit_price'].str.replace(',', ''), errors='coerce')   # '1,299' -> 1299
items['line_total'] = items['qty'] * items['unit_price']
items['status'] = items['status'].str.strip().str.lower()     # 'Cancelled ' / 'Delivered' -> one spelling
print(items.shape)                                            # ✔ (85, 10)
print(items['status'].value_counts())
print('delivered revenue:', items.loc[items['status'] == 'delivered', 'line_total'].sum())   # ✔ 464,184

# %% [markdown]
# ### A4 (6) one row per ORDER, safe columns, missing payment, save

# %%
orders = pd.json_normalize(data['orders'], sep='_')
wanted = ['order_id', 'customer_name', 'customer_contact_email', 'payment_method', 'payment_paid', 'coupon_code']
cols = [c for c in wanted if c in orders.columns]             # coupon_code does not exist -> skipped, no KeyError
print('missing columns:', [c for c in wanted if c not in orders.columns])
out = orders[cols]
print('orders without payment info:', out['payment_method'].isna().sum())     # ✔ 8
print('orders without email:', out['customer_contact_email'].isna().sum())    # ✔ 8
out.to_csv('orders_flat.csv', index=False)
out.head()

# %% [markdown]
# ## Section B — Scraping the downloaded `shop.html` (20)
# Main answer with BeautifulSoup (always works offline). Playwright version at the end of the section.
# **Trap:** the featured box (`aside`) also has a `.product-card` → select only inside `main` (`#catalog`).

# %%
from bs4 import BeautifulSoup
soup = BeautifulSoup(open(D + 'shop.html', encoding='utf-8').read(), 'html.parser')
print('all cards:', len(soup.select('.product-card')))          # 13 (includes featured!)
cards = soup.select('main#catalog .product-card')
print('catalog cards:', len(cards))                              # ✔ B1: 12

# %% [markdown]
# ### B2 (8) extract every field, missing price must not crash

# %%
BASE = 'https://davmart.pk'
def text_of(parent, css):
    el = parent.select_one(css)
    return el.get_text(strip=True) if el else None

def to_number(txt):
    return float(txt.replace('Rs', '').replace(',', '').strip()) if txt else np.nan

rows = []
for c in cards:
    rows.append({
        'sku': c.get('data-sku'),                                       # attribute of the card itself
        'title': text_of(c, 'h3.title'),
        'category': text_of(c, 'p.cat'),
        'price': to_number(text_of(c, '.price')),
        'old_price': to_number(text_of(c, '.old-price')),
        'rating': float(c.select_one('.rating')['data-stars']),          # attribute, not text
        'in_stock': 'out-of-stock' not in c.get('class', []),
        'url': BASE + c.select_one('a')['href'],
        'image': BASE + c.select_one('img')['src'],
        'n_reviews': len(c.select('li.review')),
    })
products = pd.DataFrame(rows)
print('missing price:', products['price'].isna().sum())               # ✔ 1 (Running Shoes)
print('out of stock:', (~products['in_stock']).sum())                  # ✔ 3
print('average rating:', round(products['rating'].mean(), 2))          # ✔ 4.24
products

# %% [markdown]
# ### B3 (4) branches table

# %%
branches = pd.read_html(io.StringIO(str(soup.select_one('table#branches'))))[0]
branches.columns = ['branch', 'city', 'manager', 'opened']
branches                                                              # ✔ 3 rows

# %% [markdown]
# ### B4 (5) discount %, top 3, save JSON + CSV

# %%
products['discount_pct'] = ((products['old_price'] - products['price']) / products['old_price'] * 100).round(1)
top3 = products.dropna(subset=['discount_pct']).nlargest(3, 'discount_pct')[['title', 'price', 'old_price', 'discount_pct']]
print(top3)                                     # ✔ Cotton T-Shirt 25.0, Gel Pens 25.0, Desk Organizer 24.0
products.to_csv('products.csv', index=False)
products.to_json('products.json', orient='records', indent=2)
print(json.dumps(rows[:2], indent=2))

# %% [markdown]
# ### B (Playwright version — what Lab 1 used). Needs `playwright` + `playwright install chromium`.
# ```python
# from playwright.async_api import async_playwright
# async with async_playwright() as p:
#     browser = await p.chromium.launch()
#     page = await browser.new_page()
#     await page.goto(pathlib.Path(D + 'shop.html').resolve().as_uri())
#     try:                                                     # popup handling: must not crash if absent
#         await page.click('#cookie-banner .accept', timeout=2000)
#     except Exception:
#         pass
#     await page.screenshot(path='shop.png', full_page=True)
#     rows_pw = []
#     for c in await page.query_selector_all('main#catalog .product-card'):
#         t = await c.query_selector('h3.title'); pr = await c.query_selector('.price')
#         rows_pw.append({'sku': await c.get_attribute('data-sku'),
#                         'title': await t.inner_text() if t else None,
#                         'price': await pr.inner_text() if pr else None})
#     await browser.close()
# print(len(rows_pw))   # 12
# ```

# %% [markdown]
# ## Section C — Pandas cleaning (20)
# ### C1 (4) inspect

# %%
cust = pd.read_csv(D + 'customers_messy.csv')
print(cust.shape)                                               # ✔ (16, 7)
print(cust.isna().sum())
cust.columns = cust.columns.str.strip().str.lower().str.replace(' ', '_')
print('duplicate full rows:', cust.duplicated().sum())          # ✔ 1  (C08 exact copy)
print('duplicate IDs:', cust.duplicated(subset=['customer_id']).sum())   # ✔ 2  (C03, C08)
print(cust['city'].value_counts(dropna=False))

# %% [markdown]
# ### C2 (10) clean

# %%
cust = cust.drop_duplicates(subset=['customer_id'], keep='last').reset_index(drop=True)  # last C03 row is the corrected one
cust['name'] = cust['name'].str.strip().str.title().fillna('Unknown')
cust['city'] = cust['city'].str.strip().str.title().replace({'Khi': 'Karachi', 'Isb': 'Islamabad', 'Lhr': 'Lahore'})
cust['age'] = pd.to_numeric(cust['age'], errors='coerce')                  # 'unknown', '' -> NaN
cust.loc[~cust['age'].between(10, 90), 'age'] = np.nan                     # 230 is impossible
cust['age'] = cust['age'].fillna(cust['age'].median())
cust['joined'] = pd.to_datetime(cust['joined'], format='%d/%m/%Y', errors='coerce')   # 31/02 -> NaT
cust['loyalty_points'] = cust['loyalty_points'].clip(lower=0)              # negative points -> 0
cust['email'] = cust['email'].str.lower().fillna('not provided')
print(cust.shape)                                               # ✔ (14, 7)
print(sorted(cust['city'].unique()))                            # ✔ Islamabad, Karachi, Lahore, Peshawar, Rawalpindi
print('median age used:', cust['age'].median())                # ✔ 31.0
print('invalid dates:', cust['joined'].isna().sum())            # ✔ 1
cust

# %% [markdown]
# ### C3 (6) merge with delivered order items: spend per customer, tiers, who never ordered

# %%
deliv = items[items['status'] == 'delivered']
spend = deliv.groupby('customer_id').agg(TotalSpend=('line_total', 'sum'),
                                          Orders=('order_id', 'nunique')).reset_index()
m = pd.merge(cust, spend, on='customer_id', how='left', indicator=True)
print('no delivered orders:', m.loc[m['_merge'] == 'left_only', 'name'].tolist())   # ✔ Hina Baig, Bilal Raza, Kamran Shah
m[['TotalSpend', 'Orders']] = m[['TotalSpend', 'Orders']].fillna(0)
m['tier'] = pd.cut(m['TotalSpend'], bins=[-1, 0, 30000, 60000, np.inf], labels=['None', 'Bronze', 'Silver', 'Gold'])
print(m['tier'].value_counts().sort_index())                     # ✔ None 3, Bronze 4, Silver 3, Gold 4
print('top customer:', m.loc[m['TotalSpend'].idxmax(), 'name'])  # ✔ Zara Noor (65,084)
m.drop(columns='_merge').to_csv('customers_clean.csv', index=False)
# Report: removed 2 duplicate IDs (kept latest), unified 5 city spellings, age text/230 -> NaN -> median,
# 1 impossible date -> NaT, negative points -> 0, emails lowercased, missing email -> 'not provided'.

# %% [markdown]
# ## Section D — MultiIndex (20)  (uses `items` from A3, or `data/fallback_order_items.csv`)
# ### D1 (4) build the summary

# %%
cat_map = products.set_index('sku')['category']                 # from B2 (or fallback_products.csv)
d = items[items['status'] == 'delivered'].copy()
d['category'] = d['sku'].map(cat_map)
d['month'] = pd.to_datetime(d['date']).dt.strftime('%Y-%m')
s = (d.groupby(['branch', 'category', 'month'])
       .agg(Qty=('qty', 'sum'), Revenue=('line_total', 'sum'), Orders=('order_id', 'nunique'))
       .sort_index())
print(s.index.nlevels, s.shape)                                 # ✔ 3 levels, (29, 3)
print('total revenue:', s['Revenue'].sum())                     # ✔ same as A3 delivered revenue
s.head(8)

# %% [markdown]
# ### D2 (5) selections

# %%
print(s.loc['B2'].shape)                                        # (a) one branch
print(s.loc[('B1', 'Electronics')])                             # (b) two levels
print(s.loc[idx['B1':'B2', :, '2026-02':'2026-03'], 'Revenue'].sum())   # (c) ✔ 275,647
print(s.xs('2026-03', level='month')['Revenue'].sum())          # (d) ✔ 158,185

# %% [markdown]
# ### D3 (5) reshape

# %%
wide = s['Revenue'].unstack('month', fill_value=0)
print(wide)
pt = d.pivot_table(index='branch', columns='category', values='line_total', aggfunc='sum', fill_value=0, margins=True)
print(pt)
print('grand total ok:', pt.loc['All', 'All'] == s['Revenue'].sum())   # ✔ True

# %% [markdown]
# ### D4 (6) shares, best category, missing combinations

# %%
s['ShareOfBranchMonth'] = (s['Revenue'] / s.groupby(level=['branch', 'month'])['Revenue'].transform('sum') * 100).round(1)
best = s.groupby(level=['branch', 'category'])['Revenue'].sum().groupby(level='branch').idxmax()
print(best)                                                     # ✔ B1 Electronics, B2 Clothing, B3 Home
full = pd.MultiIndex.from_product([sorted(d['branch'].unique()), sorted(d['category'].unique()), sorted(d['month'].unique())],
                                  names=['branch', 'category', 'month'])
s_full = s[['Qty', 'Revenue']].reindex(full).fillna(0)
print('missing combinations filled with 0:', len(s_full) - len(s))   # ✔ 7
s.head()

# %% [markdown]
# ## Section E — Power BI check values (computed with pandas, same steps as Power Query)

# %%
pb = pd.read_excel(D + 'mock_sales.xlsx', sheet_name='Sales')
tg = pd.read_excel(D + 'mock_sales.xlsx', sheet_name='Targets')
print('raw rows:', len(pb), ' distinct Region spellings:', pb['Region'].nunique())   # ✔ 243 rows, 13 spellings
pb = pb.drop(columns='Notes').drop_duplicates(subset='OrderID')
pb['Quantity'] = pd.to_numeric(pb['Quantity'])
pb['Region'] = pb['Region'].str.strip().str.title().replace({'Sout': 'South', 'Wst': 'West'})
pb['CustomerName'] = pb['CustomerName'].fillna('Unknown')
pb = pb[pb['Quantity'] > 0]
print('clean rows:', len(pb), ' regions:', sorted(pb['Region'].unique()))            # ✔ 236 rows, 4 regions
print('Total Sales:', round(pb['Sales'].sum(), 2))                                   # ✔ 2,271,040.00
print('Total Profit:', round(pb['Profit'].sum(), 2), ' Margin %:', round(pb['Profit'].sum() / pb['Sales'].sum() * 100, 2))   # ✔ 281,671.53 and 12.4
r = pb.groupby('Region')['Sales'].sum().round(2).to_frame().join(tg.set_index('Region'))
r['Achievement %'] = (r['Sales'] / r['AnnualTarget'] * 100).round(1)
print(r)                                                     # ✔ North 105.7% and West 104.5% beat target; East 93.9%, South 95.8% miss
print(pb.groupby('Category')[['Sales', 'Profit']].sum().round(2).sort_values('Sales', ascending=False))   # ✔ Clothing: highest sales AND highest margin (13.9%); Electronics: lowest sales and lowest margin (7.6%)
m2 = pb.groupby(pb['OrderDate'].dt.month)['Sales'].sum().round(2)
print('best month:', m2.idxmax(), m2.max(), ' worst month:', m2.idxmin(), m2.min())   # ✔ best Oct (283,662.5), worst Jan (116,277.5)
