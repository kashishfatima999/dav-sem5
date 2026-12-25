# DAV Final Exam Coverage Checklist

Deliverable Companion to `DAV_Lab_Final_Exam_Master_Guide.html` (original `DAV_Lab_Final_Exam_Walkthrough.html` preserved untouched as backup).

## 1. Syllabus Topics Covered in `DAV_Lab_Final_Exam_Master_Guide.html`

| Lesson / Topic | Covered in HTML? | Teacher-Provided Sources Used |
|---|---|---|
| Lesson 01: Pandas Cleaning & Incremental Gold Load | Yes (7-part + Memory Sheet + Practice) | `DAV_Lab_BDS5B_mid_F26.pdf` (Q1A & Q1D), `DAV_Lab03_F26 (1).pdf`, `DAV_Lab04_F26.pdf` |
| Lesson 02: Pandas MultiIndex & Reshaping | Yes (7-part + Memory Sheet + Practice) | `DAV_Lab04_F26.pdf`, `DAV_Lab_BDS5B_mid_F26.pdf` (Q1C) |
| Lesson 03: Local JSON Parsing & `pd.json_normalize()` | Yes (7-part + Memory Sheet + L4 Practice) | `DAV_Lab06_F26.pdf`, `24l-2605-Lab06.ipynb`, `DAV_Lab_BDS5B_mid_F26.pdf` (Q1B) |
| Lesson 04: Matplotlib (`subplots`, `twinx`, `axvspan`) | Yes (7-part w/ Parameter Table + L1–L4) | `DAV_Lab03_F26 (1).pdf`, `DAV_Lab_08.pdf`, `DAV_Lab_09.pdf`, `DAV_Lab 11.pdf`, `QUIZES.txt` (Time Series Quiz) |
| Lesson 05: Plotly Express & Graph Objects (`make_subplots`) | Yes (7-part w/ Parameter Table + L1–L3) | `DAV_Lab_10.pdf`, `QUIZES.txt` (Quiz Q1 Gapminder & Quiz Q2 Tips) |
| Lesson 06: Time Series, Rolling MA, LOWESS & Decomposition | Yes (7-part w/ Parameter Table + L1–L2) | `DAV_Lab_08.pdf`, `QUIZES.txt` (Ice-Cream Quiz) |
| Lesson 07: Geospatial (`GeoPandas`, `Shapely`, `Folium`) | Yes (7-part w/ Parameter Table + L1, L3) | `DAV_Lab_09.pdf` |
| Lesson 08: Network Analysis (`NetworkX`, Centrality, Louvain) | Yes (7-part w/ Parameter Table + L3) | `DAV_Lab 11.pdf` |
| Lesson 09: Offline HTML (`BeautifulSoup`), Playwright & Power BI/DAX | Yes (7-part + Separate DAX/Python warning) | `DAV_Lab01_F26.pdf`, `DAV_Lab05_F26.pdf`, `DAV_Lab07_F26.pdf`, `DAV_Lab_BDS5B_mid_F26.pdf` (Q2) |
| Lesson 10: Distributed Processing, Spark, PySpark & Delta Lake | Yes (Conceptual + Syntax + L1, L4 Debug) | `DAV_Lab02_F26.pdf`, `DAV_Lab03_F26 (1).pdf`, `Learning Spark- 2nd Edition.pdf` (Ch. 1–3), Theory Sessional I (Q4 & Q5) |
| Concept Topic 1: *Storytelling with Data* Ch. 1–3 | Yes (Context, Visuals, Clutter, Gestalts) | `Storytelling with Data... Knaflic.pdf` (Ch. 1–3) |
| Concept Topic 2: *Calling Bullshit in the Age of Big Data* | Yes (Info Ecology, Traps, RRR/ARR, Defusion) | `17 Calling Bullshit in the Age of Big Data - notes.pdf`, `Calling Bullshit - slides.pptx` |
| Concept Topic 3: Student Presentations (Weeks 14–16) | 6/7 Full + 1 Missing Flagged | `Raincloud`, `Sankey`, `Small Multiples`, `Sonification`, `Simpson's Paradox`, `The Third Dot` PDFs |

## 2. Missing, Ambiguous, or Environment-Specific Material Requiring Attention
- **Missing Presentation — `Challenger`:** No Challenger presentation PDF or slide deck exists anywhere inside `D:\github-drive\fast-data-science\dav lab\` or `D:\github-drive\fast-data-science\dav\`. Obtain it from your class shared folder before the exam.
- **Library Discrepancy (`Seaborn` vs Teacher Manuals):** Official DAV Lab manuals teach `matplotlib.pyplot`, `plotly.express`, `plotly.graph_objects`, `geopandas`, `folium`, and `networkx`. `seaborn` and `ptitprince` only appear in the student *Raincloud Plots* presentation.
- **External Google Docs Links:** `DAV_Lab01_F26.pdf`, `DAV_Lab04_F26.pdf`, and `DAV_Lab_10.pdf` include external `docs.google.com` reading links that cannot be accessed offline; however, full task specs are already present inside the manuals.
- **Offline Execution Note:** Standard `pandas`, `numpy`, `matplotlib`, `json`, and `bs4` run locally without internet. Live `playwright` scraping, `folium` OpenStreetMap map tiles, and `Databricks`/`PySpark` clusters require their respective libraries/environments.
