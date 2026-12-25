# %% [markdown]
# # SPARK in local Jupyter — Labs 2 & 3 (fully explained)
# **Databricks → Jupyter translation (memorise this table):**
#
# | Databricks | Jupyter (this notebook) |
# |---|---|
# | `spark` already exists | create it (first cell) |
# | `display(df)` | `df.show()` / `df.show(truncate=False)` / `df.toPandas()` |
# | `dbutils.fs.put(path, text, True)` | `open(path, 'w').write(text)` |
# | `.format('delta').saveAsTable(x)` | `save_table(df, 'x')` helper (falls back to temp view on Windows) |
# | `DeltaTable.forName(...).merge(...)` | `upsert('table', new_df, 'key')` helper |
# | `spark.read.json('folder/')` | `spark.read.json(glob.glob('folder/*.json'))` (Windows can't read a folder) |
# | `%sql SELECT ...` | `spark.sql('''SELECT ...''').show()` |
#
# **The one mental model:** Spark DataFrame code is a *recipe*. `select / filter / withColumn / groupBy / join` only write the recipe (lazy).
# Nothing runs until an **action**: `.show()`, `.count()`, `.toPandas()`, `.write`. So if you "see nothing", add `.show()`.
#
# **Medallion:** Bronze = raw + when/where it came from → Silver = cleaned, typed, filtered, new columns → Gold = business summaries (groupBy).

# %% [markdown]
# ## Start Spark
# | Function | Takes | Gives back |
# |---|---|---|
# | `SparkSession.builder.appName(n).master('local[2]').config(k, v).getOrCreate()` | app name, run locally on 2 cores, settings | the `spark` object |
# | `spark.range(5)` | n | DataFrame with id 0..4 (just a test) |
#
# If `import pyspark` fails on the lab PC → tell the invigilator immediately.

# %%
from pyspark.sql import SparkSession
from pyspark.sql.functions import (col, lit, when, upper, round, count, avg,
                                   current_timestamp, get_json_object,
                                   sum as _sum, max as _max, min as _min)   # renamed so they don't overwrite Python's sum/max/min
from pyspark.sql.types import (StructType, StructField, StringType, IntegerType,
                               DoubleType, ArrayType, MapType)

spark = (SparkSession.builder.appName('lab').master('local[2]')       # few cores = stable on Windows
         .config('spark.sql.shuffle.partitions', '4')                      # small data -> few partitions
         .config('spark.driver.memory', '2g')
         .getOrCreate())
spark.sparkContext.setLogLevel('ERROR')        # hide the wall of WARN messages
print('Spark Version:', spark.version)
spark.range(5).show()                          # .show() = Jupyter version of display()

# %% [markdown]
# ## Helpers (copy these exactly — they replace Delta tables)
# - `save_table(df, name, mode)` — tries `df.write.mode(mode).saveAsTable(name)`. On Windows this usually fails (no winutils), so it registers a **temp view** with that name instead. After that `spark.table(name)` and `spark.sql('... FROM name')` work either way. `mode='append'` adds rows to the existing view.
# - `upsert(target_name, source_df, key)` — MERGE replacement: rows of the target whose key is NOT in source are kept (`left_anti` join), then all source rows are added. Result: matching keys updated, new keys inserted, no duplicates.
#
# | Function used inside | Meaning |
# |---|---|
# | `df.createOrReplaceTempView('name')` | gives the DataFrame a SQL name for this session |
# | `a.unionByName(b, allowMissingColumns=True)` | stack rows; matches columns by NAME; missing columns become null |
# | `a.join(b, on=key, how='left_anti')` | rows of a that have NO match in b |
# | `.cache().count()` | compute now and keep in memory |

# %%
def save_table(df, name, mode='overwrite'):
    """Try a real table; if Windows/Delta refuses, keep it as a temp view (spark.table/spark.sql still work)."""
    try:
        df.write.mode(mode).saveAsTable(name)
        print(f'saved table {name}')
    except Exception as e:
        print(f'saveAsTable failed ({type(e).__name__}) -> using temp view')
        if mode == 'append' and spark.catalog.tableExists(name):
            df = spark.table(name).unionByName(df, allowMissingColumns=True)
        df.cache().count()                         # materialise so the view doesn't re-read itself
        df.createOrReplaceTempView(name)
        print(f'saved view {name}')

def upsert(target_name, source_df, key):
    """MERGE replacement: update matching keys, insert new keys."""
    target = spark.table(target_name)
    kept = target.join(source_df.select(key), on=key, how='left_anti')   # rows NOT being updated
    result = kept.unionByName(source_df, allowMissingColumns=True)
    result = spark.createDataFrame(result.rdd, result.schema)            # break lineage before overwrite
    save_table(result, target_name, 'overwrite')

# %% [markdown]
# ## Practice data (in the exam use the files they give you)
# `json.dump(obj, file)` writes Python data as JSON. `open(path,'w').write(text)` writes plain text — this is what replaces `dbutils.fs.put`.

# %%
import json, os
fake_products = {'products': [
    {'id': i, 'title': f'Product {i}', 'description': 'x', 'category': c, 'price': p,
     'discountPercentage': d, 'rating': r, 'stock': s, 'tags': ['a'], 'brand': b,
     'dimensions': {'width': 1.0}, 'availabilityStatus': 'In Stock', 'minimumOrderQuantity': 1}
    for i, (c, p, d, r, s, b) in enumerate([
        ('beauty', 9.99, 7.17, 4.94, 5, 'Essence'), ('beauty', 19.99, 5, 3.28, 44, 'Glamour Beauty'),
        ('groceries', 2.5, 0, 4.1, 0, None), ('laptops', 999, 12.5, 4.5, 8, 'Apple'),
        ('laptops', 1299, 3, 6.0, 3, 'Dell'), ('groceries', -1, 0, 3, 10, None)], start=1)]}
with open('products.json', 'w') as f:
    json.dump(fake_products, f)

os.makedirs('raw_clicks', exist_ok=True)          # make folder (no error if it exists)
day3 = ['{"event_id": "E1", "user_id": "U-101", "action": "view", "metadata": {"os": "android", "type": "mobile"}, "timestamp": "2026-09-03T10:00:00Z"}',
        '{"event_id": "E2", "user_id": "U-102", "action": "checkout", "metadata": {"os": "ios", "type": "mobile"}, "timestamp": "2026-09-03T10:05:00Z"}',
        '{"event_id": "E3", "user_id": "bot_crawler", "action": "view", "metadata": {"os": "unknown", "type": "server"}, "timestamp": "2026-09-03T10:06:00Z"}']
day4 = ['{"event_id": "E4", "user_id": "U-101", "action": "checkout", "metadata": "connection_error", "timestamp": "2026-09-04T10:15:00Z"}',
        '{"event_id": "E5", "user_id": "U-103", "action": "add_cart", "metadata": {"os": "windows", "type": "desktop"}, "timestamp": "2026-09-04T11:00:00Z"}']
open('raw_clicks/day3.json', 'w').write('\n'.join(day3))      # one JSON object per line ("JSON lines")
open('raw_clicks/day4.json', 'w').write('\n'.join(day4))
open('directory.csv', 'w').write('user_id,signup_city\nU-101,Lahore\nU-102,Karachi\nU-103,Islamabad')

# %% [markdown]
# # LAB 2 — Medallion pipeline
# ## Bronze: load JSON with an explicit schema + add audit columns
# **Situation:** a JSON file with a list of records; some numbers are int in one record and float in another → Spark crashes unless you give a schema.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `json.load(f)` | open file | Python dict/list |
# | `StructType([StructField(name, Type(), nullable), ...])` | list of fields | a schema |
# | Types | `StringType() IntegerType() DoubleType() ArrayType(StringType()) MapType(StringType(), DoubleType())` | |
# | `spark.createDataFrame(rows, schema=schema)` | list of dicts/tuples + schema | Spark DataFrame |
# | `.printSchema()` | — | prints column types |
# | `.withColumn('name', expr)` | new (or existing) column name + expression | DataFrame with that column added/replaced |
# | `lit('text')` | a constant | same value on every row |
# | `current_timestamp()` | — | time now on every row |
#
# **Variants:** file is JSON-lines (one object per line) → `spark.read.json('file.json')` ; one big array/pretty file → `spark.read.option('multiLine', True).json('file.json')` ; CSV → `spark.read.option('header', True).option('inferSchema', True).csv('f.csv')` ; count with SQL → `spark.sql('SELECT COUNT(*) FROM bronze_products').show()`.

# %%
with open('products.json') as f:                 # <-- EDIT file name
    products = json.load(f)['products']           # <-- EDIT key holding the list
print('Total products:', len(products))

schema = StructType([                             # <-- EDIT: only the fields you need
    StructField('id', IntegerType(), True),
    StructField('title', StringType(), True),
    StructField('category', StringType(), True),
    StructField('brand', StringType(), True),
    StructField('price', DoubleType(), True),
    StructField('discountPercentage', DoubleType(), True),
    StructField('rating', DoubleType(), True),
    StructField('stock', IntegerType(), True),
    StructField('tags', ArrayType(StringType()), True),
    StructField('dimensions', MapType(StringType(), DoubleType()), True),
    StructField('availabilityStatus', StringType(), True),
    StructField('minimumOrderQuantity', IntegerType(), True),
])
# Spark is strict: 5 (int) in a DoubleType field crashes -> convert numbers first
for p in products:
    for k in ['price', 'discountPercentage', 'rating']:
        if p.get(k) is not None:
            p[k] = float(p[k])
bronze_raw_df = spark.createDataFrame([{f.name: p.get(f.name) for f in schema} for p in products], schema=schema)  # keep only schema fields
bronze_raw_df.printSchema()

bronze_df = (bronze_raw_df
             .withColumn('ingestion_time', current_timestamp())     # WHEN loaded
             .withColumn('source', lit('DummyJSON Products API')))  # WHERE from
save_table(bronze_df, 'bronze_products')
spark.sql('SELECT COUNT(*) AS total_records FROM bronze_products').show()

# %% [markdown]
# ## Silver: select / rename / cast / filter / derive
# | Function | Takes | Gives back |
# |---|---|---|
# | `spark.table('name')` | table/view name | DataFrame |
# | `.select(col('a'), col('b').alias('new'))` | columns / expressions | only those columns |
# | `col('x').cast('double')` | 'integer','double','string','date','timestamp' | converted column |
# | `.filter(condition)` | boolean expression; combine with `&` (and), `|` (or), `~` (not), each part in ( ) | matching rows |
# | `round(expr, 2)` | expression, decimals | rounded |
# | `when(cond, value).when(...).otherwise(value)` | conditions in order (first true wins) | if / elif / else column |
# | `.count()` | — | number of rows (action) |
#
# **Variants:** rename only → `.withColumnRenamed('old','new')` ; drop column → `.drop('col')` ; remove nulls → `.dropna(subset=['brand'])` / fill → `.fillna({'brand': 'Unknown'})` ; remove duplicates → `.dropDuplicates(['product_id'])` ; text contains → `col('title').contains('Phone')` ; in a list → `col('category').isin('beauty','laptops')` ; between → `col('rating').between(0, 5)` ; new math column → `.withColumn('value', col('price') * col('stock'))` ; sort → `.orderBy(col('price').desc())`.

# %%
silver_df = (spark.table('bronze_products')
    .select(col('id').cast('integer').alias('product_id'),           # rename id -> product_id
            col('title'), col('category'), col('brand'),
            col('price').cast('double'),
            col('discountPercentage').cast('double').alias('discount_percentage'),
            col('rating').cast('double'),
            col('stock').cast('integer'),
            col('ingestion_time'), col('source'))
    .filter(col('price') > 0)                                      # business rule 1
    .filter((col('rating') >= 0) & (col('rating') <= 5))           # business rule 2 (brackets!)
    .filter(col('stock') >= 0)                                     # business rule 3
    .withColumn('discounted_price',
                round(col('price') * (1 - col('discount_percentage') / 100), 2))
    .withColumn('stock_status',
                when(col('stock') == 0, 'Out of Stock')
                .when(col('stock') < 10, 'Low Stock')                 # <-- EDIT threshold
                .otherwise('In Stock')))
print('Valid products:', silver_df.count())
silver_df.select('product_id', 'title', 'stock', 'stock_status').show()
save_table(silver_df, 'silver_products')

# %% [markdown]
# ## Gold: groupBy summaries
# | Function | Takes | Gives back |
# |---|---|---|
# | `.groupBy('col')` (or several) | grouping columns | grouped data |
# | `.agg(count('x').alias('n'), avg('y'), _sum('z'), _max(..), _min(..))` | aggregate expressions | one row per group |
# | `.orderBy('col', ascending=False)` | column, direction | sorted |
#
# **Variants:** distinct count → `from pyspark.sql.functions import countDistinct` then `countDistinct('brand')` ; filter after grouping (SQL HAVING) → `.filter(col('total_products') > 2)` after agg ; top 5 → `.limit(5)` ; in SQL → `spark.sql('SELECT category, COUNT(*) AS n FROM silver_products GROUP BY category ORDER BY n DESC').show()`.

# %%
gold_category_df = (spark.table('silver_products')
    .groupBy('category')
    .agg(count('product_id').alias('total_products'))
    .orderBy('total_products', ascending=False))
gold_category_df.show()
save_table(gold_category_df, 'gold_category_summary')

gold_brand_df = (spark.table('silver_products')
    .groupBy('brand')
    .agg(count('product_id').alias('total_products'),
         round(avg('rating'), 2).alias('average_rating'),
         round(avg('price'), 2).alias('average_price'),
         _sum('stock').alias('total_stock'))
    .orderBy('total_products', ascending=False))
gold_brand_df.show()
save_table(gold_brand_df, 'gold_brand_summary')

# %% [markdown]
# ## Incremental load: append to Bronze, upsert into Silver
# **Situation:** "day 2" brings new products AND changed versions of old ones.
# - **Bronze → append**: keep history (both versions of product 1 exist, labelled by `ingestion_batch`).
# - **Silver → upsert/MERGE**: one current row per product (update old, insert new).
# - **overwrite** would delete everything else; **append** in Silver would create duplicates.
#
# **Variants:** different key → change `'product_id'` ; show history of some ids → `WHERE id IN (...)` ; check duplicates → the GROUP BY ... HAVING COUNT(*) > 1 query (empty result = good).

# %%
day2_data = [   # <-- EDIT: copy the records from the question
    {'id': 195, 'title': 'Smart Fitness Watch', 'category': 'mobile-accessories', 'brand': 'TechFit',
     'price': 79.99, 'discountPercentage': 10.0, 'rating': 4.3, 'stock': 120},
    {'id': 1, 'title': 'Product 1 - Updated', 'category': 'beauty', 'brand': 'Essence',
     'price': 12.99, 'discountPercentage': 15.0, 'rating': 4.2, 'stock': 75},
]
day2_df = (spark.createDataFrame(day2_data)            # schema inferred from the dicts
           .withColumn('ingestion_batch', lit('day2'))
           .withColumn('ingestion_time', current_timestamp()))
day2_df.show()

# bronze: day1 copy (overwrite) then day2 (append) -> history keeps both versions
save_table(spark.table('bronze_products').withColumn('ingestion_batch', lit('day1')),
           'bronze_incremental_products', 'overwrite')
save_table(day2_df, 'bronze_incremental_products', 'append')
spark.sql('SELECT COUNT(*) AS total_records FROM bronze_incremental_products').show()
spark.sql('''SELECT id, title, price, stock, ingestion_batch
             FROM bronze_incremental_products WHERE id IN (1, 195)
             ORDER BY id, ingestion_batch''').show()

# %%
# silver: clean day2 the SAME way as silver, then upsert (MERGE)
day2_cleaned_df = (day2_df
    .filter(col('price') > 0)
    .filter((col('rating') >= 0) & (col('rating') <= 5))
    .filter(col('stock') >= 0)
    .withColumn('product_id', col('id').cast('integer'))
    .withColumn('discount_percentage', col('discountPercentage').cast('double'))
    .withColumn('discounted_price', round(col('price') * (1 - col('discountPercentage') / 100), 2))
    .select('product_id', 'title', 'category', 'brand', 'price', 'discount_percentage',
            'discounted_price', 'rating', 'stock', 'ingestion_batch', 'ingestion_time'))

save_table(spark.table('silver_products'), 'silver_incremental_products')   # starting copy
upsert('silver_incremental_products', day2_cleaned_df, 'product_id')
spark.sql('''SELECT product_id, title, price, stock FROM silver_incremental_products
             WHERE product_id IN (1, 195) ORDER BY product_id''').show()

# no duplicates check (should print an empty table)
spark.sql('''SELECT product_id, COUNT(*) AS occurrences FROM silver_incremental_products
             GROUP BY product_id HAVING COUNT(*) > 1''').show()
spark.sql('SELECT COUNT(*) FROM silver_incremental_products').show()

# %% [markdown]
# # LAB 3 — Schema drift, CSV, JSON strings, join, chart
# ## Bronze clicks: force the drifting field to STRING
# **Situation:** `metadata` is an object `{"os":..}` on day 3 but plain text `"connection_error"` on day 4. Automatic schema inference fails. Fix: give a schema where `metadata` is `StringType` — everything fits in a string.
#
# | Function | Takes | Gives back |
# |---|---|---|
# | `glob.glob('folder/*.json')` | pattern | list of matching file paths |
# | `spark.read.schema(s).json(path_or_list)` | schema + file / list of files | DataFrame |
# | `.show(truncate=False)` | — | prints full cell text |
#
# **Variants:** a different drifting field (e.g. `price` sometimes text) → make THAT field StringType, then `.cast('double')` in Silver (bad values become null) ; one file only → `.json('raw_clicks/day3.json')`.

# %%
click_schema = StructType([
    StructField('event_id', StringType(), True),
    StructField('user_id', StringType(), True),
    StructField('action', StringType(), True),
    StructField('metadata', StringType(), True),     # the fix: always text
    StructField('timestamp', StringType(), True),
])
import glob
files = glob.glob('raw_clicks/*.json')        # <-- EDIT folder. Windows can't read a folder, so pass a LIST of files
print(files)
bronze_clicks = spark.read.schema(click_schema).json(files)
bronze_clicks.show(truncate=False)
save_table(bronze_clicks, 'bronze_clicks')

# %% [markdown]
# ## Silver users (CSV) + Silver clicks
# | Function | Takes | Gives back |
# |---|---|---|
# | `spark.read.option('header', True).csv(path)` | first line = column names | DataFrame (all columns text unless `inferSchema`) |
# | `upper(col)` / `lower(col)` / `trim(col)` / `initcap(col)` | text column | changed text |
# | `col('x').contains('bot')` | substring | True/False |
# | `col('action') == 'checkout'` | comparison | boolean column |
# | `get_json_object(col('metadata'), '$.os')` | JSON-text column, path (`$.key`, nested `$.a.b`, array `$.items[0]`) | extracted text, or **null** if not valid JSON |
#
# **Variants:** extract `type` → `'$.type'` ; real timestamp → `from pyspark.sql.functions import to_timestamp` then `to_timestamp(col('timestamp'))` ; case-insensitive bot filter → `~lower(col('user_id')).contains('bot')` (import `lower`) ; flag as 1/0 → `when(col('action')=='checkout', 1).otherwise(0)`.

# %%
silver_users = (spark.read.option('header', True).csv('directory.csv')    # <-- EDIT file
                .withColumn('signup_city', upper(col('signup_city')))      # LAHORE, KARACHI...
                .withColumn('ingestion_timestamp', current_timestamp()))
silver_users.show(truncate=False)
save_table(silver_users, 'silver_users')

silver_clicks = (spark.table('bronze_clicks')
                 .filter(~col('user_id').contains('bot'))                   # drop bot rows
                 .withColumn('is_checkout', col('action') == 'checkout')    # True/False
                 .withColumn('os', get_json_object(col('metadata'), '$.os')))   # bad JSON -> null
silver_clicks.show(truncate=False)
save_table(silver_clicks, 'silver_clicks')

# %% [markdown]
# ## Gold: join + filter + groupBy
# | Function | Takes | Gives back |
# |---|---|---|
# | `a.join(b, on='key', how='inner')` | other DF, key column(s), `inner` (only matches) / `left` (keep all of a) / `left_anti` (a without match) | joined DF |
#
# **Variants:** checkouts by OS → `groupBy('os')` ; all actions by city → drop the filter and `groupBy('signup_city','action')` ; keep users with no clicks → `silver_users.join(silver_clicks, 'user_id', 'left')`.

# %%
gold = (spark.table('silver_clicks')
        .join(spark.table('silver_users'), on='user_id', how='inner')
        .filter(col('is_checkout') == True)
        .groupBy('signup_city')
        .agg(count('*').alias('total_checkouts'))
        .orderBy('total_checkouts', ascending=False))
gold.show()
save_table(gold, 'gold_checkout_locations')

# %% [markdown]
# ## Chart: Spark → pandas → matplotlib
# | Function | Takes | Gives back |
# |---|---|---|
# | `.toPandas()` | — | pandas DataFrame (only for SMALL results) |
# | `plt.bar(x, heights)` | categories, values | bar chart (`plt.barh` horizontal, `plt.plot` line, `plt.pie(values, labels=)`) |
# | `plt.xlabel / ylabel / title` | text | labels (the lab asks for these!) |
# | `plt.xticks(rotation=45)` | angle | readable long labels |

# %%
import matplotlib.pyplot as plt
gold_pd = spark.table('gold_checkout_locations').toPandas()
plt.bar(gold_pd['signup_city'], gold_pd['total_checkouts'])
plt.xlabel('Signup City')
plt.ylabel('Total Checkouts')
plt.title('Checkout Events by City')
plt.show()

# %%
# Verification: count every layer
for t in ['bronze_clicks', 'silver_users', 'silver_clicks', 'gold_checkout_locations']:
    print(t, spark.table(t).count())
# expected: bronze 5 (all events), users 3, silver_clicks 4 (bot removed), gold 2 (Karachi, Lahore)
