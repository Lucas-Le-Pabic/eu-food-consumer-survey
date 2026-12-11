"""Build the Excel explorer: Data (stacked waves), Summary (SUMIFS formulas), Check (vs Python), README."""
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo

OUT = "report/survey_explorer.xlsx"
FONT = "Arial"
d22 = pd.read_csv("data/processed/survey_clean_2022.csv").assign(wave=2022)
d25 = pd.read_csv("data/processed/survey_clean.csv").assign(wave=2025)
seg = pd.read_csv("data/processed/survey_segments.csv")
f = (pd.read_csv("powerbi/fact_answer.csv").merge(pd.read_csv("powerbi/dim_respondent.csv"), on="respondent_key")
     .rename(columns={"is_selected": "value", "weight": "w"}))
dseg = pd.read_csv("powerbi/dim_segment.csv").set_index("segment_key")["segment"]

# Segment per respondent (same assignment as the Power BI export): take it from the fact table keys
seg_by_resp = f.drop_duplicates("response_id").set_index("response_id")["segment_key"].map(dseg)
df = pd.concat([d22, d25], ignore_index=True)
df["response_id"] = df["wave"].astype(str) + "_" + df["Unique_ID"].astype(str)
df["segment"] = df["response_id"].map(seg_by_resp)
df["age_group"] = df["age_group"].replace(7, 6)
age_lab = {1: "15-24", 2: "25-34", 3: "35-44", 4: "45-54", 5: "55-64", 6: "65+"}
band = {1: "15-34", 2: "15-34", 3: "35-54", 4: "35-54", 5: "55+", 6: "55+"}
df["age_label"] = df["age_group"].map(age_lab).fillna("No answer")
df["age_band"] = df["age_group"].map(band).fillna("No answer")
df["gender"] = df["gender"].fillna("Other / no answer")
df["bills"] = df["bills_difficulty"].map({1: "Most of the time", 2: "From time to time", 3: "Almost never"}).fillna("No answer")
df = df.sort_values(["wave", "country", "Unique_ID"]).reset_index(drop=True)

IND = [("cost", "crit_cost", "Cost cited among purchase criteria"), ("origin", "crit_origin", "Origin cited among purchase criteria"),
       ("safety", "crit_safety", "Safety cited among purchase criteria"), ("nutrition", "crit_nutrition", "Nutrition cited among purchase criteria"),
       ("trust_industry", "trusts_food_industry", "Trusts the food industry"), ("trust_doctors", "trusts_doctors", "Trusts doctors"),
       ("social_media", "src_social_media", "Social media among information sources"), ("interest", "interest", "Interested in food safety")]
base_cols = ["response_id", "wave", "country", "segment", "age_label", "age_band", "gender", "bills", "w"]
base_hdr = ["response_id", "wave", "country", "segment", "age_group", "age_band", "gender", "bills_difficulty", "w"]
hdr = list(base_hdr)
for short, _, _ in IND:
    hdr += [f"v_{short}", f"wx_{short}", f"wv_{short}", f"wv2_{short}"]
col_of = {h: i + 1 for i, h in enumerate(hdr)}
N = len(df)
LAST = N + 1

wb = Workbook()
ws_r = wb.active; ws_r.title = "README"
ws_s = wb.create_sheet("Summary"); ws_c = wb.create_sheet("Check"); ws_d = wb.create_sheet("Data")
hfont = Font(name=FONT, bold=True, color="FFFFFF"); hfill = PatternFill("solid", fgColor="1A365D")
base = Font(name=FONT, size=10); bold = Font(name=FONT, size=10, bold=True); blue = Font(name=FONT, size=10, color="0000FF")

# ---- Data
for j, h in enumerate(hdr, 1):
    c = ws_d.cell(row=1, column=j, value=h); c.font = hfont; c.fill = hfill
vals = df[base_cols].values.tolist()
for i, (row, (_, r)) in enumerate(zip(vals, df.iterrows()), start=2):
    for j, v in enumerate(row, 1):
        ws_d.cell(row=i, column=j, value=v)
    for k, (short, col, _) in enumerate(IND):
        cv = 10 + 4 * k   # value column index
        v = r[col]
        ws_d.cell(row=i, column=cv, value=None if pd.isna(v) else int(v))
        a, w = f"{L(cv)}{i}", f"$I{i}"
        ws_d.cell(row=i, column=cv + 1, value=f'=IF({a}="","",{w}*{a})')
        ws_d.cell(row=i, column=cv + 2, value=f'=IF({a}="",0,{w})')
        ws_d.cell(row=i, column=cv + 3, value=f'={L(cv + 2)}{i}^2')
ws_d.freeze_panes = "A2"
tab = Table(displayName="tblData", ref=f"A1:{L(len(hdr))}{LAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
ws_d.add_table(tab)
for j in range(1, len(hdr) + 1): ws_d.column_dimensions[L(j)].width = 14

# ---- Summary
ws_s["A1"] = "Weighted shares by country and wave (formulas on the Data sheet)"; ws_s["A1"].font = Font(name=FONT, size=12, bold=True)
ws_s["A2"] = "Share = SUM(w x value) / SUM(w of respondents who answered). CI of the change uses Kish effective sample sizes. 'Significant' is NOT Holm-corrected: see the Python tables for the corrected tests."
ws_s["A2"].font = Font(name=FONT, size=9, italic=True)
sh = ["Indicator", "Country", "Share 2022", "Share 2025", "Change (pts)", "Eff. n 2022", "Eff. n 2025", "SE of change", "CI low (pts)", "CI high (pts)", "Excludes 0 (unadjusted)"]
for j, h in enumerate(sh, 1):
    c = ws_s.cell(row=4, column=j, value=h); c.font = hfont; c.fill = hfill; c.alignment = Alignment(wrap_text=True, vertical="center")
rng = lambda col: f"Data!${L(col_of[col])}$2:${L(col_of[col])}${LAST}"
W = rng("wave"); C = rng("country")
r0 = 5; summ_row = {}
r = r0
for short, _, label in IND:
    for ctry in ["France", "Germany", "Spain"]:
        ws_s.cell(row=r, column=1, value=label); ws_s.cell(row=r, column=2, value=ctry)
        for col, yr in [(3, 2022), (4, 2025)]:
            ws_s.cell(row=r, column=col, value=f'=IFERROR(SUMIFS({rng("wx_" + short)},{C},$B{r},{W},{yr})/SUMIFS({rng("wv_" + short)},{C},$B{r},{W},{yr}),"")').number_format = "0.0%"
        ws_s.cell(row=r, column=5, value=f"=(D{r}-C{r})*100").number_format = "0.0"
        for col, yr in [(6, 2022), (7, 2025)]:
            ws_s.cell(row=r, column=col, value=f'=SUMIFS({rng("wv_" + short)},{C},$B{r},{W},{yr})^2/SUMIFS({rng("wv2_" + short)},{C},$B{r},{W},{yr})').number_format = "#,##0"
        ws_s.cell(row=r, column=8, value=f"=SQRT(C{r}*(1-C{r})/F{r}+D{r}*(1-D{r})/G{r})*100").number_format = "0.00"
        ws_s.cell(row=r, column=9, value=f"=E{r}-1.96*H{r}").number_format = "0.0"
        ws_s.cell(row=r, column=10, value=f"=E{r}+1.96*H{r}").number_format = "0.0"
        ws_s.cell(row=r, column=11, value=f'=IF(OR(I{r}>0,J{r}<0),"Yes","No")')
        summ_row[(short, ctry)] = r
        r += 1
for row in ws_s.iter_rows(min_row=5, max_row=r - 1):
    for c in row: c.font = base
ws_s.freeze_panes = "C5"
for j, wd in enumerate([42, 10, 11, 11, 12, 11, 11, 12, 12, 12, 16], 1): ws_s.column_dimensions[L(j)].width = wd
ws_s.row_dimensions[4].height = 32

# ---- Check (Python results are inputs, in blue)
tabs = {"crit_cost": "criteria", "crit_origin": "criteria", "crit_safety": "criteria", "crit_nutrition": "criteria",
        "trusts_food_industry": "trust", "trusts_doctors": "trust", "src_social_media": "sources_interest", "interest": "sources_interest"}
py = {}
for col, t in tabs.items():
    d = pd.read_csv(f"report/tables/q5_change_{t}.csv"); d = d[d["variable"] == col]
    for _, rr in d.iterrows(): py[(col, rr["country"])] = (rr["pct_2022"], rr["pct_2025"])
ws_c["A1"] = "Check: Excel (Summary) vs Python results"; ws_c["A1"].font = Font(name=FONT, size=12, bold=True)
ws_c["A2"] = "Blue cells are Python results typed from report/tables/q5_change_*.csv (3 decimals). Tolerance (points):"; ws_c["A2"].font = Font(name=FONT, size=9, italic=True)
ws_c["G2"] = 0.01; ws_c["G2"].font = blue
ch = ["Indicator", "Country", "Python 2022 (%)", "Excel 2022 (%)", "Diff 2022", "Python 2025 (%)", "Excel 2025 (%)", "Diff 2025", "Status"]
for j, h in enumerate(ch, 1):
    c = ws_c.cell(row=4, column=j, value=h); c.font = hfont; c.fill = hfill; c.alignment = Alignment(wrap_text=True)
r = 5
for short, col, label in IND:
    for ctry in ["France", "Germany", "Spain"]:
        sr = summ_row[(short, ctry)]
        ws_c.cell(row=r, column=1, value=label); ws_c.cell(row=r, column=2, value=ctry)
        ws_c.cell(row=r, column=3, value=float(py[(col, ctry)][0])).font = blue
        ws_c.cell(row=r, column=4, value=f"=Summary!C{sr}*100").number_format = "0.000"
        ws_c.cell(row=r, column=5, value=f"=D{r}-C{r}").number_format = "0.000"
        ws_c.cell(row=r, column=6, value=float(py[(col, ctry)][1])).font = blue
        ws_c.cell(row=r, column=7, value=f"=Summary!D{sr}*100").number_format = "0.000"
        ws_c.cell(row=r, column=8, value=f"=G{r}-F{r}").number_format = "0.000"
        ws_c.cell(row=r, column=9, value=f'=IF(AND(ABS(E{r})<=$G$2,ABS(H{r})<=$G$2),"OK","CHECK")')
        r += 1
last_chk = r - 1
ws_c.cell(row=r + 1, column=1, value="Rows checked"); ws_c.cell(row=r + 1, column=3, value=f"=COUNTA(I5:I{last_chk})")
ws_c.cell(row=r + 2, column=1, value="Rows OK"); ws_c.cell(row=r + 2, column=3, value=f'=COUNTIF(I5:I{last_chk},"OK")')
# respondent counts
ws_c.cell(row=r + 4, column=1, value="Respondents per country and wave").font = bold
ws_c.cell(row=r + 5, column=1, value="Country"); ws_c.cell(row=r + 5, column=2, value="Wave"); ws_c.cell(row=r + 5, column=3, value="Expected (Python)")
ws_c.cell(row=r + 5, column=4, value="Excel"); ws_c.cell(row=r + 5, column=5, value="Status")
exp = {("France", 2022): 1034, ("Germany", 2022): 1519, ("Spain", 2022): 1003, ("France", 2025): 1001, ("Germany", 2025): 1506, ("Spain", 2025): 1007}
rr = r + 6
for (ctry, yr), n in exp.items():
    ws_c.cell(row=rr, column=1, value=ctry); ws_c.cell(row=rr, column=2, value=yr)
    ws_c.cell(row=rr, column=3, value=n).font = blue
    ws_c.cell(row=rr, column=4, value=f'=COUNTIFS({C},A{rr},{W},B{rr})')
    ws_c.cell(row=rr, column=5, value=f'=IF(D{rr}=C{rr},"OK","CHECK")')
    rr += 1
for row in ws_c.iter_rows(min_row=1, max_row=rr):
    for c in row:
        if c.font == Font(): c.font = base
        elif c.font.name != FONT: c.font = Font(name=FONT, size=c.font.size or 10, bold=c.font.bold, italic=c.font.italic, color=c.font.color)
for j, wd in enumerate([42, 10, 14, 14, 11, 14, 14, 11, 10], 1): ws_c.column_dimensions[L(j)].width = wd

# ---- README
lines = [
 ("Survey explorer: EFSA Eurobarometer on Food Safety 2022 and 2025 (France, Germany, Spain)", "title"),
 ("Fictional case on public data (CC BY). Stated attitudes, not purchases. Built from the cleaned files of the Python project; Python remains the source of truth.", ""),
 ("", ""),
 ("Sheets", "h"),
 ("Data: one row per respondent (7,070). Columns v_ = indicator (1 yes, 0 no, blank = no answer); wx_ = weight x value; wv_ = weight if answered; wv2_ = squared weight.", ""),
 ("Summary: weighted shares by country and wave with the change and an unadjusted confidence interval (formulas).", ""),
 ("Check: compares Summary with the Python results (blue = typed from report/tables) and counts respondents.", ""),
 ("Data_long: one row per respondent and indicator (all 43 indicators), table tblLong, for PivotTables on any indicator.", ""),
 ("TCD_plan: the 9 PivotTables worth building, with a reference value computed by formula so that you can check each one.", ""),
 ("", ""),
 ("Build the PivotTables (about 10 minutes)", "h"),
 ("1. Data_long sheet (table tblLong) for any indicator, or Data (table tblData) for the 8 core indicators > Insert > PivotTable > new sheet.", ""),
 ("2. With tblLong: calculated field Share = wx / w; Rows: indicator; Columns: country; filter on block and wave. With tblData: Sum of wx_cost and wv_cost, then a calculated field wx_cost / wv_cost.", ""),
 ("3. Follow the setup of each row of TCD_plan and type the PivotTable value in the Status check.", ""),
 ("4. Insert slicers for segment, age_band, gender and bills_difficulty. Repeat step 3 for the other indicators (replace cost).", ""),
 ("5. Compare the PivotTable cells with the Summary sheet: they must match.", ""),
 ("Why a calculated field works: it divides the sums (SUM wx / SUM wv), which is the weighted share. Averaging the 0/1 column would ignore the weights.", ""),
 ("", ""),
 ("Assumptions and limits", "h"),
 ("Weights: `weight` for all of 2022 and for France and Spain in 2025; `weight_germany` for Germany in 2025 (it rebalances East and West). The 2025 definition is inferred from the 2022 datamap.", ""),
 ("Segments: built on 2025 purchase criteria; 2022 respondents are assigned to the nearest 2025 segment.", ""),
 ("'Excludes 0 (unadjusted)' is not corrected for multiple tests. Use the Holm-corrected Python tables to state significance.", ""),
 ("Shares exclude 'don't know' answers. A PivotTable cannot compute confidence intervals: use Summary or Python.", ""),
 ("Legend: blue = typed input (Python result or expected count); black = formula.", ""),
]
for i, (t, k) in enumerate(lines, 1):
    c = ws_r.cell(row=i, column=1, value=t)
    c.font = Font(name=FONT, size=14 if k == "title" else 11 if k == "h" else 10, bold=k in ("title", "h"))
    c.alignment = Alignment(wrap_text=True, vertical="top")
ws_r.column_dimensions["A"].width = 120

# ---- Data_long: one row per respondent x indicator (all 43 indicators), for PivotTables
ws_l = wb.create_sheet("Data_long")
dim_ind = pd.read_csv("powerbi/dim_indicator.csv").set_index("indicator_key")
dim_country = pd.read_csv("powerbi/dim_country.csv").set_index("country_key")["country"]
dim_age = pd.read_csv("powerbi/dim_age.csv").set_index("age_key")["age_band"]
dim_gender = pd.read_csv("powerbi/dim_gender.csv").set_index("gender_key")["gender"]
dim_bills = pd.read_csv("powerbi/dim_bills.csv").set_index("bills_key")["bills_difficulty"]
fl = pd.DataFrame({"response_id": f["response_id"], "wave": f["wave_key"], "country": f["country_key"].map(dim_country),
                   "segment": f["segment_key"].map(dseg), "age_band": f["age_key"].map(dim_age), "gender": f["gender_key"].map(dim_gender),
                   "bills_difficulty": f["bills_key"].map(dim_bills), "block": f["indicator_key"].map(dim_ind["block"]),
                   "indicator": f["indicator_key"].map(dim_ind["indicator"]), "value": f["value"], "w": f["w"]})
lh = list(fl.columns) + ["wx"]
ws_l.append(lh)
for c in ws_l[1]: c.font = hfont; c.fill = hfill
for i, row in enumerate(fl.itertuples(index=False), start=2):
    ws_l.append(list(row) + [f"=K{i}*J{i}"])
LL = len(fl) + 1
ws_l.freeze_panes = "A2"
tl = Table(displayName="tblLong", ref=f"A1:L{LL}")
tl.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
ws_l.add_table(tl)
for j, wd in enumerate([16, 8, 10, 18, 10, 14, 18, 18, 36, 8, 10, 10], 1): ws_l.column_dimensions[L(j)].width = wd

# ---- TCD_plan: the PivotTables worth building, with a reference value computed by formula
ws_t = wb.create_sheet("TCD_plan")
R = lambda col: f"Data_long!${col}$2:${col}${LL}"
COLS = {"wave": "B", "country": "C", "segment": "D", "age_band": "E", "gender": "F", "bills_difficulty": "G", "block": "H"}
def share(ind, **crit):
    cs = "".join(f',{R(COLS[c])},' + (str(v) if isinstance(v, int) else f'"{v}"') for c, v in crit.items())
    return (f'SUMIFS({R("L")},{R("I")},"{ind}"{cs})/SUMIFS({R("K")},{R("I")},"{ind}"{cs})')
def segshare(country, wave, seg):
    return (f'SUMIFS({R("K")},{R("I")},"Cost",{R("C")},"{country}",{R("B")},{wave},{R("D")},"{seg}")/'
            f'SUMIFS({R("K")},{R("I")},"Cost",{R("C")},"{country}",{R("B")},{wave})')
plan = [
 ("T1", "Q1", "Purchase criteria by country and wave", "Filter: block = Purchase criteria. Rows: indicator. Columns: country. Filter: wave. Values: Share",
  "Which criteria weigh most, and how do countries differ?", "Cost, France, 2025", "=" + share("Cost", wave=2025, country="France"), "pct"),
 ("T2", "Q1", "Cost by difficulty paying bills", "Filter: indicator = Cost; wave = 2025. Rows: bills_difficulty. Columns: country. Values: Share",
  "Is price a stronger driver for people under financial strain? (H1)", "Cost, Germany, 'Most of the time'", "=" + share("Cost", wave=2025, country="Germany", bills_difficulty="Most of the time"), "pct"),
 ("T3", "Q4", "Purchase criteria by segment", "Filter: block = Purchase criteria; wave = 2025. Rows: indicator. Columns: segment. Values: Share (pooled over countries)",
  "What defines each segment?", "Nutrition, 'Health-first', 2025", "=" + share("Nutrition", wave=2025, segment="Health-first"), "pct"),
 ("T4", "Q3", "Trust in sources by country", "Filter: block = Trust in sources; wave = 2025. Rows: indicator. Columns: country. Values: Share",
  "Who is trusted, and where is the industry credible?", "Food industry, Spain, 2025", "=" + share("Food industry", wave=2025, country="Spain"), "pct"),
 ("T5", "Q3", "Social media use by age band", "Filter: indicator = Social media and blogs; wave = 2025. Rows: age_band. Columns: country. Values: Share",
  "Do channels split by age?", "France, 15-34 minus 55+ (points). Python: 39.5", "=(" + share("Social media and blogs", wave=2025, country="France", age_band="15-34") + "-" + share("Social media and blogs", wave=2025, country="France", age_band="55+") + ")*100", "pts"),
 ("T6", "Q4", "Segment size by country", "Filter: indicator = Cost; wave = 2025. Rows: segment. Columns: country. Values: Sum of w, Show Values As: % of Column Total",
  "How large is each segment per country?", "'Price and taste', France, 2025", "=" + segshare("France", 2025, "Price and taste"), "pct"),
 ("T7", "Rule 6", "Unweighted respondents per segment and country", "Filter: indicator = Cost; wave = 2025. Rows: segment. Columns: country. Values: Count of response_id",
  "Is every cell at least 100 respondents (decision rule 6)?", "'Health-first', France, 2025 (count)", f'=COUNTIFS({R("I")},"Cost",{R("C")},"France",{R("B")},2025,{R("D")},"Health-first")', "int"),
 ("T8", "Q5", "Change 2022 to 2025", "Filter: block = Purchase criteria; country. Rows: indicator. Columns: wave. Values: Share; second copy: Show Values As > Difference From, base field wave, base item 2022",
  "What moved between waves? (exploratory)", "Cost, France, change in points. Python: 10.6", "=(" + share("Cost", wave=2025, country="France") + "-" + share("Cost", wave=2022, country="France") + ")*100", "pts"),
 ("T9", "Q2", "Top concerns by country", "Filter: block = Concerns; wave = 2025. Rows: indicator (Value Filter: Top 10 by Share). Columns: country. Values: Share",
  "Which concerns dominate?", "Pesticide residues, France, 2025", "=" + share("Pesticide residues", wave=2025, country="France"), "pct"),
]
ws_t["A1"] = "PivotTables worth building (source: table tblLong on Data_long)"; ws_t["A1"].font = Font(name=FONT, size=12, bold=True)
ws_t["A2"] = ("Create one calculated field first: Share = wx / w (PivotTable Analyze > Fields, Items & Sets > Calculated Field). Never use Average of value: it ignores the weights. "
              "Hide grand totals across countries (pooling countries mixes populations). Type the PivotTable value in column H to check it.")
ws_t["A2"].font = Font(name=FONT, size=9, italic=True); ws_t["A2"].alignment = Alignment(wrap_text=True)
ws_t.merge_cells("A2:I2"); ws_t.row_dimensions[2].height = 40
th = ["#", "Question", "PivotTable", "Setup", "What it answers", "Check cell", "Reference (formula)", "Your PivotTable value", "Status"]
for j, h_ in enumerate(th, 1):
    c = ws_t.cell(row=4, column=j, value=h_); c.font = hfont; c.fill = hfill; c.alignment = Alignment(wrap_text=True)
for i, (n, q, name, setup, ans, chk, fm, kind) in enumerate(plan, start=5):
    for j, v in enumerate([n, q, name, setup, ans, chk], 1):
        ws_t.cell(row=i, column=j, value=v).alignment = Alignment(wrap_text=True, vertical="top")
    c = ws_t.cell(row=i, column=7, value=fm)
    c.number_format = {"pct": "0.0%", "pts": "0.0", "int": "#,##0"}[kind]
    ws_t.cell(row=i, column=8).font = blue
    ws_t.cell(row=i, column=8).number_format = c.number_format
    tol = {"pct": 0.0006, "pts": 0.06, "int": 0}[kind]
    ws_t.cell(row=i, column=9, value=f'=IF(H{i}="","",IF(ABS(H{i}-G{i})<={tol},"OK","CHECK"))')
    for j in range(1, 10): ws_t.cell(row=i, column=j).font = blue if j == 8 else base
    ws_t.row_dimensions[i].height = 62
r2 = 5 + len(plan) + 1
notes = ["Not worth a PivotTable: confidence intervals, significance tests (Holm), segmentation, the k choice, the price module. Use Python for those.",
         "T2 note: the reference uses the 'Most of the time' level of bills_difficulty (three levels plus 'No answer' in the data).",
         "T6 and T7 filter on indicator = Cost because every respondent answered it: otherwise the weights are counted once per indicator."]
for k, t in enumerate(notes):
    ws_t.cell(row=r2 + k, column=1, value=t).font = Font(name=FONT, size=9, italic=True)
for j, wd in enumerate([6, 9, 30, 52, 36, 36, 16, 18, 10], 1): ws_t.column_dimensions[L(j)].width = wd
ws_t.freeze_panes = "A5"

wb.save(OUT)
print("saved", OUT, "rows", N)
