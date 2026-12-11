from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak

OUT = "report/brand_report.pdf"
F = "report/figures/"
NAVY, GREY, LIGHT = colors.HexColor("#1a365d"), colors.HexColor("#4a5568"), colors.HexColor("#edf2f7")

title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=NAVY, spaceAfter=2)
sub = ParagraphStyle("s", fontName="Helvetica", fontSize=7.6, leading=9.6, textColor=GREY, spaceAfter=3)
h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=10, leading=12, textColor=NAVY, spaceBefore=5, spaceAfter=2)
body = ParagraphStyle("b", fontName="Helvetica", fontSize=8.1, leading=10, spaceAfter=2)
bul = ParagraphStyle("bl", parent=body, leftIndent=9, bulletIndent=0, spaceAfter=1.2)
cell = ParagraphStyle("c", fontName="Helvetica", fontSize=6.9, leading=8.3)
cellb = ParagraphStyle("cb", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)
note = ParagraphStyle("n", fontName="Helvetica-Oblique", fontSize=7, leading=8.8, textColor=GREY)

def P(t, s=body): return Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText="\u2022")
def C(t): return Paragraph(t, cell)
def img(name, w):
    from PIL import Image as PI
    iw, ih = PI.open(F + name).size
    return Image(F + name, width=w, height=w * ih / iw)
def pair(a, wa, b, wb, ca=None, cb_=None):
    t = Table([[img(a, wa), img(b, wb)]], colWidths=[ca or wa + 0.1 * cm, cb_ or wb + 0.1 * cm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0)]))
    return t
def grid(rows, widths, head=True):
    t = Table(rows, colWidths=widths)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e0")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if head: st.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    t.setStyle(TableStyle(st)); return t

story = [P("Which messages should a food brand test first in France, Germany and Spain?", title),
         P("Fictional case: Maison Verdier (chilled ready meals). Public data: EFSA Eurobarometer on Food Safety, spring 2025 (3,514 adults: France 1,001; Germany 1,506; Spain 1,007) "
           "and 2022. Weighted shares, 95% intervals. Stated attitudes, not purchases; budgets are the brand's decision.", sub)]

box = Table([[P("<b>1. Decision.</b> For each market, which messages enter A/B testing first? Stay price-only or add a quality angle (origin or nutrition)? Brand voice or a third-party messenger? "
                "One media plan or one split by age? A variant is worth scaling only if it beats the price-and-value control by at least <b>5 points of purchase intent</b>.")]], colWidths=[17.4 * cm])
box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("BOX", (0, 0), (-1, -1), 0.6, NAVY),
                         ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
story += [box, P("2. Northstar metrics (2025; 2022 in brackets, descriptive: only the rise of cost in France and Germany was tested)", h)]
hdr = [Paragraph(x, cellb) for x in ["Metric", "France", "Germany", "Spain"]]
story += [grid([hdr,
    [C("<b>Price pressure</b>: % of adults citing cost in their top 3 criteria"), C("<b>66%</b> (56%)"), C("<b>62%</b> (48%)"), C("<b>66%</b> (63%)")],
    [C("<b>Quality pull</b>: % in the two quality-oriented segments"), C("<b>56%</b> (63%)"), C("<b>59%</b> (65%)"), C("<b>60%</b> (61%)")],
    [C("<b>Credibility gap</b>: trust in doctors minus trust in the food industry (points)"), C("<b>61</b> (67)"), C("<b>57</b> (59)"), C("<b>32</b> (35)")]],
    [8.4 * cm, 3.0 * cm, 3.0 * cm, 3.0 * cm])]

story += [P("3. Recommendations (in priority order; impact is a hypothesis for the tests to confirm)", h)]
rh = [Paragraph(x, cellb) for x in ["#", "Action", "Evidence", "Team", "Target metric"]]
rec = [rh,
 [C("1"), C("<b>Test quality angles against a price-and-value control</b>: origin in France, nutrition in Spain, both in Germany"), C("Cost 62% to 66% everywhere; origin 55 / 43 / 33%; nutrition 27 / 38 / 48%"), C("Marketing Manager"), C("Intent uplift of at least 5 points")],
 [C("2"), C("<b>Test a third-party messenger</b> (dietitian, consumer organisation) in France and Germany; brand voice first in Spain"), C("Industry trusted by 33% (FR), 35% (DE), 64% (ES) vs 92% to 97% for doctors"), C("Quality Manager"), C("Credibility score and intent by messenger")],
 [C("3"), C("<b>Split media by age</b>: A/B test creatives on social media for 15-34; television (and newspapers in Germany) for 55+"), C("Social media 41% to 51% of 15-34 vs 11% to 12% of 55+; television 57% to 69% of 55+"), C("Media Planner"), C("Click-through and conversion by age and creative")],
 [C("4"), C("<b>Test \"quality without a premium\" and local claims for \"Price and taste\"</b> (\"no additives\" in France, \"controlled meat origin\" in Germany, after a regulatory check)"), C("Largest segment (40% to 44%): more strain, less interest in safety; additives 45% in France, antibiotic or hormone residues 43% in Germany"), C("Pricing / Category with Regulatory"), C("Intent in the segment; claim credibility")]]
story += [grid(rec, [0.6 * cm, 6.0 * cm, 5.4 * cm, 2.4 * cm, 3.0 * cm])]

story += [P("4. Evidence and analysis", h),
          pair("5_cost_under_financial_strain.png", 8.0 * cm, "7_change_2022_2025.png", 9.3 * cm, ca=8.1 * cm, cb_=9.3 * cm),
          B("<b>Price pressure is widespread, rises under financial strain and grew since 2022.</b> Cost is cited by 74% to 78% of those who struggle to pay bills vs 56% to 62% of the others; since 2022 it rose in France (56% to 66%) and Germany (48% to 62%); origin fell in Germany (53% to 43%) and Spain (41% to 33%), nutrition stayed stable. "
            "<i>Probable cause (untested):</i> household budget pressure after the 2022 inflation peak.")]

story += [pair("1_criteria_top5.png", 8.6 * cm, "4_segments_by_country.png", 8.3 * cm, ca=8.7 * cm, cb_=8.7 * cm),
          B("<b>The quality criterion differs by country</b> (origin 55 / 43 / 33%, nutrition 27 / 38 / 48%; all gaps significant), so one pan-European quality message will not fit."),
          B("<b>Three segments, one largest but never a majority.</b> \"Price and taste\" (40% to 44%): more financial strain (35% vs 26% to 29%), less interest in food safety (68% vs 81% to 82%). \"Health-first\" (23 / 31 / 38%) and \"Origin and value\" (33 / 28 / 22%) together make 56% to 60%. "
            "Stability is moderate (ARI 0.48); in Spain the two largest segments are not distinguishable; origin is cited by 41% of \"Price and taste\" in France vs 14% in Spain."),
          pair("2_trust_top5.png", 7.6 * cm, "6_channels_by_age.png", 9.6 * cm, ca=7.8 * cm, cb_=9.6 * cm),
          B("<b>Trust decides the messenger</b> (gaps with doctors of 61, 57 and 32 points) and <b>age decides the channel</b> (social media vs television move in opposite directions by 22 to 39 points)."),
          B("<b>Concerns are shared</b> (pesticide residues 52 / 44 / 43%) with local accents; respondents could only choose topics they had heard of."),
          B("<b>How it connects:</b> the largest segment is the most strained and the least interested in safety, so technical claims by the brand reach it poorly. Hence a value-based message, a third-party messenger where the industry is little trusted, and age-specific channels. "
            "In France even the price segment cites origin, which is why origin is tested first there."),
          P("5. Confidence, hypotheses and next steps", h),
          B("<b>High confidence</b> in country gaps on criteria and trust (effective samples 868 to 1,322); <b>moderate</b> for segments and for the 2022 comparison (two waves, rules not fixed in advance). Removing flagged respondents (6% to 12%) moves shares by 3 points at most; "
            "borderline calls: Spain's two largest segments tie, France's cost lead over origin falls to about 10 points."),
          B("<b>Hypotheses tested</b>: cost rises under strain, origin differs by country, industry trust is below doctors', young adults use social media more (all confirmed); interested adults use institutional sites more (partly)."),
          B("<b>Open questions for the teams</b>: current purchase intent (the sample sizes assume 30%), real own-label price gap, allowed claims by country, age split of creatives, customer data to validate segments, weighting documentation."),
          B("<b>Next analyses</b>: willingness to pay on real respondents, interviews with priority segments, sales and price data if available, re-run on the next survey wave."),
          P("Method, code, quality logs, test sample sizes and the (simulated) price module are in the repository. Data: EFSA Eurobarometer on Food Safety, CC BY 4.0 (2025).", note)]

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.3 * cm, bottomMargin=1.2 * cm,
                        title="Which messages should a food brand test first in France, Germany and Spain?", author="Lucas Le Pabic")
doc.build(story)
