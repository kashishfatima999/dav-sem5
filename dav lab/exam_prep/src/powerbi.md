# POWER BI — exam guide (Lab 5 + likely variants)
**Golden order:** Get Data → Transform (Power Query) → Model → Measures (DAX) → Visualize → Answer questions.
**Save first:** File → Save as → `Lab_Retail_<YourID>.pbix`, then Ctrl+S after every task. Screenshots: Win+Shift+S.

## 1. Import & inspect
1. Blank report → Home → **Get data** → **Excel workbook** → pick file → tick the sheet (e.g. **Sales**) → **Load**.
2. **Table view** (2nd icon on left): row count is shown bottom-left. Click a column → **Column tools** tab shows its Data type.
3. Home → **Transform data** → Power Query opens. **View** tab → tick **Column quality**, **Column distribution**, **Column profile**.
4. Bottom bar says "based on top 1000 rows" → click it → **Column profiling based on entire data set**.

| Question type | Where to look |
|---|---|
| How many rows / columns? | Table view bottom-left / Power Query bottom-left ("N COLUMNS, M ROWS") |
| Missing values? | Column quality: **Empty %**; or filter ▼ shows `(null)` / `(blank)` |
| How many distinct values? | Column distribution: "X distinct, Y unique" under the header |
| Wrong type? | Icon left of header: ABC text, 123 whole, 1.2 decimal, $ fixed decimal, calendar date |
| Duplicates? | Select OrderID → Column profile → Count vs Distinct count differ |

## 2. Clean in Power Query (each action = one Applied Step on the right; ✕ undoes it)
| Task | Clicks |
|---|---|
| Rename column | double-click header → type → Enter |
| Change type | click type icon left of header → choose; if asked → **Replace current** |
| Remove column | right-click header → **Remove** |
| Keep only some columns | Ctrl+click headers → right-click → **Remove Other Columns** |
| Remove duplicates | select key column (e.g. OrderID) → Home → **Remove Rows → Remove Duplicates** |
| Replace null | select column → Transform → **Replace Values** → find `null` → replace `Unknown` |
| Fill missing numbers | Replace Values `null` → `0` ; or Transform → **Fill → Down** |
| Remove blank rows | Home → Remove Rows → **Remove Blank Rows**; or filter ▼ untick `(null)` |
| Fix spelling / spaces / case | Transform → **Format → Trim**, then **Capitalize Each Word** (or UPPERCASE / lowercase) |
| Fix one wrong word ("Nrth") | Replace Values `Nrth` → `North` |
| Filter invalid rows | column ▼ → **Number Filters → Greater Than…** → 0 |
| If/else column | Add Column → **Conditional Column** (If … equals/≤ … Then … ; Add clause ; Else) |
| Math column | Add Column → **Custom Column** → e.g. `[Quantity] * [UnitPrice]` |
| Split "City, Country" | Transform → **Split Column → By Delimiter** → `,` |
| Year / Month from date | select date → Add Column → **Date → Year / Month → Name of Month** |
| Wide → long (months as columns) | select ID columns → right-click → **Unpivot Other Columns** |
| Summary table in PQ | Transform → **Group By** (column, operation Sum/Count) |
| Lookup (dimension) table | Queries pane → right-click Sales → **Reference** → rename → Remove Other Columns → Remove Duplicates |
| Combine two tables by key | Home → **Merge Queries** → pick table + matching columns → expand ⇄ icon |
| Stack two tables | Home → **Append Queries** |
| Finish | Home → **Close & Apply** |

**Check your cleaning:** Report view → Card visual → drag `Sales[Sales]`. Lab 5 target: **105,932.52**.

## 3. Model (star schema)
1. Modeling → **New table** → paste:
```
Dim_Date =
ADDCOLUMNS(
    CALENDAR(DATE(2025, 1, 1), DATE(2025, 12, 31)),
    "Year", YEAR([Date]),
    "Month Number", MONTH([Date]),
    "Month", FORMAT([Date], "mmm"),
    "Quarter", "Q" & ROUNDUP(MONTH([Date]) / 3, 0)
)
```
2. Table view → Dim_Date → click **Month** → Column tools → **Sort by column → Month Number** (else Apr, Aug, Dec…).
3. Right-click Dim_Date → **Mark as date table** → Date.
4. **Model view** (3rd icon): delete wrong auto lines (right-click → Delete). Drag **Dim_Product[Product] → Sales[Product]**, **Dim_Region[Region] → Sales[Region]**, **Dim_Date[Date] → Sales[OrderDate]**. Check: **One to many (1:*)**, **Single** direction, **Active**.
5. Right-click Sales[Product], [Region], [Category], [OrderDate] → **Hide in report view**. Use the Dim_ columns in visuals.

## 4. DAX measures (Home/Modeling → **New measure**)
```
Total Sales      = SUM(Sales[Sales])
Total Profit     = SUM(Sales[Profit])
Total Quantity   = SUM(Sales[Quantity])
Order Count      = DISTINCTCOUNT(Sales[OrderID])
Avg Order Value  = DIVIDE([Total Sales], [Order Count])
Profit Margin    = DIVIDE([Total Profit], [Total Sales])
Avg Discount     = AVERAGE(Sales[Discount])
North Sales      = CALCULATE([Total Sales], Dim_Region[Region] = "North")
Sales Last Month = CALCULATE([Total Sales], PREVIOUSMONTH(Dim_Date[Date]))
YTD Sales        = TOTALYTD([Total Sales], Dim_Date[Date])
% of Total Sales = DIVIDE([Total Sales], CALCULATE([Total Sales], ALL(Sales)))
```
Calculated **column** (one value per row, Table tools → New column): `Line Total = Sales[Quantity] * Sales[UnitPrice]` ; `Profit Flag = IF(Sales[Profit] > 0, "Profit", "Loss")`.
Format a measure as % / currency: select it → Measure tools → Format.
**Measure vs column:** measure = calculated on the fly for whatever is filtered (use for totals/ratios); column = stored per row (use for grouping/slicing).

## 5. Visuals (click EMPTY canvas first, or you change the selected visual)
| Ask | Visual | Wells |
|---|---|---|
| Compare categories | Clustered **column** chart | X: Dim_Product[Category], Y: Sales[Sales] |
| Rank / long names | Clustered **bar** chart | Y: Dim_Region[Region], X: Sales[Sales] |
| Trend over time | **Line** chart | X: Dim_Date[Month], Y: Sales[Sales] |
| Share of total | **Pie / Donut** | Legend: Category, Values: Sales |
| One number (KPI) | **Card** | Fields: Total Sales |
| Table with totals | **Matrix** | Rows: Region, Columns: Category, Values: Sales |
| Let user filter | **Slicer** | Field: Region / Customer Segment / Dim_Date[Month] |
| Two measures + one axis | **Line and clustered column** | Column Y: Sales, Line Y: Profit |

- Sort: visual **…** (More options) → **Sort axis** → field → Sort descending/ascending. Months: sort axis by **Month Number** ascending.
- Format (paintbrush): **Data labels On**, General → **Title** text, colours under Columns/Bars.
- Top 5 only: Filters pane → field → Filter type **Top N** → 5 → By value: Sales.
- Rename page: right-click tab → Rename.

## 6. Answer templates for written questions
| Question | How to answer |
|---|---|
| Highest/lowest category/region | read sorted bar chart: "X has the highest sales (value), Y the lowest (value)" |
| Describe the trend | "Sales rise/fall from Jan to Dec, peak in M (value), lowest in M (value); second half higher/lower than first" |
| Highest sales = highest profit? | compare Sales by Category vs Profit by Category; if different: "high sales doesn't mean high margin — discounts/costs reduce profit" |
| Why remove duplicates? | "OrderID must be unique; duplicates would be counted twice and inflate totals" |
| Why keep >0 filters if nothing was removed? | "safety net: future refreshes may bring invalid rows; steps re-run on every refresh" |
| Why dimension tables? | "avoid repeated text, one place to filter/group, star schema = faster and clearer model" |
| Why a Date table? | "continuous calendar for time intelligence, sort months correctly, Year/Quarter/Month grouping" |
