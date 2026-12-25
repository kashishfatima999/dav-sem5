# %% [markdown]
# # OFFLINE SCRAPING — given JSON / HTML file (fully explained)
# **Steps in the exam:**
# 1. Open the given file in Notepad (right-click → Open with) or the browser (F12 → Elements).
# 2. Find the **repeating block** (one per product/review) and the tag + class of each field inside it.
# 3. Edit the `# <-- EDIT` selectors, run.
#
# **CSS selector cheat-sheet** (used by `soup.select` and Playwright):
#
# | Selector | Matches |
# |---|---|
# | `div` | every `<div>` |
# | `.price` | anything with `class="price"` (class may contain more words) |
# | `#main` | element with `id="main"` |
# | `li.product` | `<li>` that has class product |
# | `div.card h2` | `<h2>` anywhere INSIDE `div.card` |
# | `div.card > h2` | `<h2>` directly inside |
# | `a[href]` | `<a>` that has an href attribute |
# | `span.price:not(.old)` | price spans without class old |

# %% [markdown]
# ## A) JSON file → DataFrame
# | Function | Takes | Gives back |
# |---|---|---|
# | `open(path, encoding='utf-8')` | file path | file handle (`with` closes it automatically) |
# | `json.load(f)` | open file | Python dict / list |
# | `isinstance(x, dict)` | object, type | True/False |
# | `pd.json_normalize(records, sep='.')` | list of dicts (nested OK) | flat DataFrame; nested keys become `parent.child` columns |
# | `df.to_csv(path, index=False)` / `df.to_json(path, orient='records', indent=2)` | file name | saved file |
#
# **Variants:**
# - Data is nested deeper: `data['data']['items']` → keep indexing keys until you reach the list.
# - Each product has a list inside (e.g. reviews) and you need one row per review → `pd.json_normalize(records, record_path='reviews', meta=['id', 'title'])`
# - JSON-lines file (one object per line) → `pd.read_json('file.json', lines=True)`
# - Simple flat JSON array → `pd.read_json('file.json')`
# - Get one nested value in a loop → `p.get('dimensions', {}).get('width')` (no crash if missing)

# %%
import json
import pandas as pd

# practice JSON (DELETE in exam - they give you the file)
json.dump({'products': [{'id': 1, 'title': 'Mascara', 'price': 9.99, 'category': 'beauty', 'dimensions': {'width': 2.1}},
                        {'id': 2, 'title': 'Palette', 'price': 19.99, 'category': 'beauty', 'dimensions': {'width': 3}}]},
          open('products.json', 'w'))

with open('products.json', encoding='utf-8') as f:   # <-- EDIT file name
    data = json.load(f)

print(type(data))                        # list or dict?
if isinstance(data, dict):
    print(data.keys())                   # find the key holding the list, e.g. 'products'
    records = data['products']           # <-- EDIT key
else:
    records = data

df = pd.json_normalize(records)          # nested {"dimensions": {"width": 1}} -> column 'dimensions.width'
print(df.shape)
df.head()

# %%
# typical follow-ups
df = df[['id', 'title', 'price', 'category']]          # <-- EDIT columns to keep
df = df.dropna()                                        # remove rows with any missing value
df = df[df['price'] > 0]                                # filter rows by a condition
df.to_csv('results.csv', index=False)
df.to_json('results.json', orient='records', indent=2)

# %% [markdown]
# ## B) HTML file → list of dicts → DataFrame (BeautifulSoup)
# | Function | Takes | Gives back |
# |---|---|---|
# | `BeautifulSoup(html_text, 'html.parser')` | the HTML as text | `soup` (searchable page) |
# | `soup.select('css')` | CSS selector | LIST of all matches (empty list if none) |
# | `el.select_one('css')` | CSS selector | FIRST match or `None` |
# | `el.get_text(strip=True)` | — | visible text without spaces/newlines around it |
# | `el.get('src')` / `el['href']` | attribute name | attribute value (`get` returns None if missing; `[ ]` crashes) |
# | `json.dumps(obj, indent=2)` | Python object | pretty JSON TEXT (for "print as formatted JSON") |
# | `.str.replace(r'[^0-9.]', '', regex=True).astype(float)` | regex: remove everything except digits and dot | number column |
#
# **Variants:**
# - Rating as stars count → `len(card.select('.star.filled'))` ; rating from class `"star-rating Three"` → `card.select_one('.star-rating')['class'][1]`
# - Only products under a section → put the parent in the selector: `'div#featured li.product'`
# - Text of a table → `pd.read_html('page.html')[0]` (needs lxml) or loop `tr` then `td`
# - Count items → `len(soup.select('li.product'))`
# - Links absolute → `'https://site.com' + link`
# - Filter results (e.g. price < 50) → after DataFrame: `df[df['price'] < 50]`

# %%
from bs4 import BeautifulSoup

# practice HTML (DELETE in exam - they give you the file)
open('page.html', 'w', encoding='utf-8').write('''<ul>
<li class="product"><a href="/p/1"><img src="a.jpg"><h2 class="product-name">Abominable Hoodie</h2><span class="price">$69.00</span></a></li>
<li class="product"><a href="/p/2"><h2 class="product-name">Tee</h2><span class="price">$1,234.50</span></a></li></ul>''')

with open('page.html', encoding='utf-8') as f:          # <-- EDIT file name
    soup = BeautifulSoup(f.read(), 'html.parser')

def text_of(parent, selector):
    """safe: returns None instead of crashing if the tag is missing"""
    el = parent.select_one(selector)
    return el.get_text(strip=True) if el else None

rows = []
for card in soup.select('li.product'):                  # <-- EDIT: the repeating card
    img = card.select_one('img')
    link = card.select_one('a')
    rows.append({
        'name':  text_of(card, '.product-name'),          # <-- EDIT selector
        'price': text_of(card, '.price'),                 # <-- EDIT selector
        'image': img.get('src') if img else None,         # attribute, safe if no <img>
        'link':  link.get('href') if link else None,
    })

print(json.dumps(rows, indent=2))                        # "print as formatted JSON"
df = pd.DataFrame(rows)                                  # list of dicts -> table

# clean price "$1,234.50" -> 1234.5
df['price'] = df['price'].str.replace(r'[^0-9.]', '', regex=True).astype(float)
df.to_csv('results.csv', index=False)
df.to_json('results.json', orient='records', indent=2)
df

# %% [markdown]
# ## D) HTML `<table>` → DataFrame
# **Situation:** the downloaded page has a real table (`<table><tr><th>..</th></tr><tr><td>..</td></tr>`).
#
# | Way | Code | Note |
# |---|---|---|
# | Shortcut | `pd.read_html(io.StringIO(html_text))` | returns a LIST of every table; take `[0]`. Needs lxml (or bs4+html5lib) |
# | Manual (always works with bs4) | loop `table.select('tr')` → `td` | full control, use when shortcut fails |
#
# **Variants:** pick a specific table → `soup.select_one('table#stats')` or `pd.read_html(..., match='Population')` ; skip header row → `rows[1:]` ; numbers with commas → `.str.replace(',', '').astype(float)`.

# %%
import io
open('table.html', 'w', encoding='utf-8').write('''<table id="stats">
<tr><th>Country</th><th>Population</th><th>Area</th></tr>
<tr><td>Pakistan</td><td>241,499,431</td><td>881,913</td></tr>
<tr><td>France</td><td>68,170,228</td><td>643,801</td></tr></table>''')     # practice file (DELETE in exam)

html_text = open('table.html', encoding='utf-8').read()                   # <-- EDIT file name

# manual way (works whenever bs4 works)
tsoup = BeautifulSoup(html_text, 'html.parser')
table = tsoup.select_one('table')                                        # <-- EDIT e.g. 'table#stats'
headers = [th.get_text(strip=True) for th in table.select('tr th')]      # header texts
data_rows = [[td.get_text(strip=True) for td in tr.select('td')]         # one list per row
             for tr in table.select('tr') if tr.select('td')]           # skip the header row (it has no td)
tdf = pd.DataFrame(data_rows, columns=headers)
tdf['Population'] = tdf['Population'].str.replace(',', '').astype(int)   # '241,499,431' -> 241499431
print(tdf)

# shortcut way (may fail if lxml missing -> then use the manual way above)
try:
    print(pd.read_html(io.StringIO(html_text))[0])
except Exception as e:
    print('read_html not available:', type(e).__name__)

# %% [markdown]
# ## E) Nested items (e.g. each product has several reviews) + attributes
# **Situation:** one card contains a LIST of sub-items. Make one row per sub-item and copy the parent's name onto it.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `card.select('.review')` | selector inside the card | list of sub-items |
# | `el.get('data-rating')` | any attribute name (`href`, `src`, `data-id`, `class`) | value or None |
# | `el['class']` | — | LIST of class words, e.g. `['star-rating', 'Three']` |
# | `soup.find('h2', string='Reviews')` | tag + exact text | element with that text |
# | `el.find_next('p')` / `el.parent` | — | next element / the container |
#
# **Variants:** star rating written as a word in class → `{'One':1,'Two':2,'Three':3,'Four':4,'Five':5}[el['class'][1]]` ; count stars → `len(card.select('svg.star'))` ;
# date text to real date → `pd.to_datetime(df['date'])` ; average rating per product → `df.groupby('product')['rating'].mean()`.

# %%
open('reviews.html', 'w', encoding='utf-8').write('''<div class="product" data-id="7"><h3>Hoodie</h3>
  <div class="review" data-rating="5"><p class="text">Love it</p><span class="date">2026-01-02</span></div>
  <div class="review" data-rating="3"><p class="text">Okay</p><span class="date">2026-02-10</span></div></div>
<div class="product" data-id="8"><h3>Tee</h3>
  <div class="review" data-rating="4"><p class="text">Nice</p><span class="date">2026-03-05</span></div></div>''')   # practice (DELETE)

rsoup = BeautifulSoup(open('reviews.html', encoding='utf-8').read(), 'html.parser')   # <-- EDIT
review_rows = []
for card in rsoup.select('div.product'):                     # <-- EDIT parent card
    product = text_of(card, 'h3')                            # parent info
    for rv in card.select('.review'):                        # <-- EDIT sub-item
        review_rows.append({'product_id': card.get('data-id'),
                            'product': product,
                            'rating': int(rv.get('data-rating')),     # attribute -> number
                            'text': text_of(rv, '.text'),
                            'date': text_of(rv, '.date')})
rdf = pd.DataFrame(review_rows)
rdf['date'] = pd.to_datetime(rdf['date'])
print(rdf)
print(rdf.groupby('product')['rating'].mean())               # typical follow-up question

# %% [markdown]
# ## F) Several downloaded pages (page1.html, page2.html, ...)
# **Situation:** "the site had pagination; we saved every page". Loop over the files, reuse the same card code, stack the results.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `glob.glob('page*.html')` | pattern (`*` = anything) | list of file names |
# | `sorted(list)` | — | page1, page2... in order |
# | `rows.extend(list)` | another list | adds all items |
# | `df.drop_duplicates()` | (optional `subset=['name']`) | removes repeated rows |

# %%
import glob
for i, names in enumerate([['A', 'B'], ['C']], start=1):                  # practice pages (DELETE)
    items = ''.join(f'<li class="product"><h2 class="product-name">{n}</h2><span class="price">${i}0.00</span></li>' for n in names)
    open(f'page{i}.html', 'w', encoding='utf-8').write(f'<ul>{items}</ul>')

def scrape_file(path):
    """Same card logic as part B, for one file."""
    s = BeautifulSoup(open(path, encoding='utf-8').read(), 'html.parser')
    return [{'name': text_of(c, '.product-name'), 'price': text_of(c, '.price'), 'page': path}
            for c in s.select('li.product')]                               # <-- EDIT selectors

all_rows = []
for path in sorted(glob.glob('page*.html')):                               # <-- EDIT pattern
    all_rows.extend(scrape_file(path))
pages_df = pd.DataFrame(all_rows).drop_duplicates(subset=['name'])
pages_df['price'] = pages_df['price'].str.replace(r'[^0-9.]', '', regex=True).astype(float)
pages_df

# %% [markdown]
# ## C) Same with Playwright (only if they demand Playwright)
# **Jupyter already runs an event loop → `sync_playwright` crashes. Use the async version + `await`.**
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `p.chromium.launch(headless=True)` | headless = no window | browser |
# | `page.goto(url)` | url; local file → `pathlib.Path('page.html').resolve().as_uri()` | loads page |
# | `page.set_content(html_text)` | HTML string | loads it without a file |
# | `page.screenshot(path=, full_page=True)` | file name | png |
# | `page.query_selector_all(css)` / `el.query_selector(css)` | selector | list / first element or None |
# | `el.inner_text()` / `el.get_attribute('href')` | — | text / attribute |
# | `page.wait_for_selector(css)` | selector | waits until it appears |
#
# This cell needs `playwright` installed + browsers (`playwright install`). If not installed, use part B.

# %%
from playwright.async_api import async_playwright
import pathlib

async def scrape():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(pathlib.Path('page.html').resolve().as_uri())   # <-- EDIT file; works offline
        await page.screenshot(path='home.png', full_page=True)
        out = []
        for card in await page.query_selector_all('li.product'):          # <-- EDIT
            name = await card.query_selector('.product-name')            # <-- EDIT
            price = await card.query_selector('.price')                  # <-- EDIT
            out.append({'name': await name.inner_text() if name else None,
                        'price': await price.inner_text() if price else None})
        await browser.close()
        return out

rows = await scrape()          # top-level await works in Jupyter (NOT asyncio.run)
pd.DataFrame(rows)
