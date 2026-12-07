from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak

OUT = "report/brand_report.pdf"
F = "report/figures/"
NAVY, GREY, LIGHT = colors.HexColor("#1a365d"), colors.HexColor("#4a5568"), colors.HexColor("#edf2f7")

title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=NAVY, spaceAfter=2)
sub = ParagraphStyle("s", fontName="Helvetica", fontSize=7.8, leading=10, textColor=GREY, spaceAfter=4)
h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=10, leading=12, textColor=NAVY, spaceBefore=5, spaceAfter=2)
body = ParagraphStyle("b", fontName="Helvetica", fontSize=8.2, leading=10.2, spaceAfter=2)
bul = ParagraphStyle("bl", parent=body, leftIndent=9, bulletIndent=0, spaceAfter=1.2)
cell = ParagraphStyle("c", fontName="Helvetica", fontSize=7.1, leading=8.6)
cellb = ParagraphStyle("cb", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)
note = ParagraphStyle("n", fontName="Helvetica-Oblique", fontSize=7, leading=8.8, textColor=GREY)

def P(t, s=body): return Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText="\u2022")
def img(name, w):
    from PIL import Image as PI
    iw, ih = PI.open(F + name).size
    return Image(F + name, width=w, height=w * ih / iw)
def pair(a, wa, b, wb, ca=None, cb_=None):
    t = Table([[img(a, wa), img(b, wb)]], colWidths=[ca or wa + 0.1 * cm, cb_ or wb + 0.1 * cm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0)]))
    return t

story = [P("Food consumers in France, Germany and Spain: insights and what to test", title),
         P("Fictional case: Maison Verdier (chilled ready meals). Public data: EFSA Eurobarometer on Food Safety 2025, 3,514 adults "
           "(France 1,001; Germany 1,506; Spain 1,007). Weighted shares with 95% intervals. Stated attitudes, not purchases. "
           "Recommendations are hypotheses to test; budgets are the brand's decision.", sub)]
box = Table([[P("<b>In short.</b> Price and value should stay the <b>control</b> in every test: about two thirds of adults cite cost, and 74% to 78% of those who struggle to pay bills. "
                "Quality angles differ by country: test <b>origin first in France</b>, <b>nutrition first in Spain</b>, both in Germany. "
                "The food industry is trusted by about 34% in France and Germany (64% in Spain) against 92% to 97% for doctors, so test a <b>third-party messenger</b> there. "
                "Plan media by age: social media for 15-34, television for 55+.")]], colWidths=[17.4 * cm])
box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("BOX", (0, 0), (-1, -1), 0.6, NAVY),
                         ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                         ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
story += [box]

story += [P("1. Price leads everywhere; the quality angle differs by country", h),
          pair("q1_criteria.png", 8.5 * cm, "q1_cost_by_bills.png", 8.7 * cm),
          B("<b>Insight:</b> cost is cited by 66% (France), 62% (Germany) and 66% (Spain), and 13 to 21 points more by people who struggle to pay bills. "
            "Origin: 55%, 43%, 33%. Nutrition: 27%, 38%, 48%. All pairwise gaps on origin and nutrition are significant after correction. "
            "<b>Do:</b> keep a value message as the control arm; add a value element to every quality variant."),
          P("2. Three segments; the largest is the least receptive to technical messages", h)]
seg_txt = [P("<b>Price and taste</b> (40% to 44% of adults): more financial strain (35% vs 26% to 29%), less interest in food safety (68% vs 81% to 82%).", body),
           P("<b>Health-first</b> (23% France, 31% Germany, 38% Spain) and <b>Origin and value</b> (32%, 28%, 22%) together make 56% to 60%.", body),
           P("<b>Do:</b> test \"quality without a premium\" on the price segment; origin or nutrition on the quality segments.", body),
           P("Stability is moderate (ARI 0.48). In Spain the two largest segments are not distinguishable. Profiles differ by country: origin is cited by 41% of \"Price and taste\" in France vs 14% in Spain.", note)]
seg = Table([[img("q4_segments_by_country.png", 8.0 * cm), seg_txt]], colWidths=[8.3 * cm, 9.1 * cm])
seg.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
story += [seg]

story += [P("3. Trust decides the messenger; age decides the channel", h),
          pair("q3_trust.png", 7.6 * cm, "q3_channels_by_age.png", 9.6 * cm, ca=7.8 * cm, cb_=9.6 * cm),
          B("<b>Trust:</b> doctors are trusted by 92% to 97%; the food industry by 33% (France), 35% (Germany), 64% (Spain): gaps of 61, 57 and 32 points. "
            "<b>Do:</b> in France and Germany test brand voice vs dietitian-validated vs consumer-organisation endorsement; in Spain test the brand voice first."),
          B("<b>Channels:</b> social media is used by 51% / 41% / 44% of 15-34 year olds (France / Germany / Spain) vs 11% to 12% of the 55+; television by 69% / 62% / 57% of the 55+ vs 45% / 31% / 35%. "
            "<b>Do:</b> A/B test creatives on social media for 15-34; keep television (and newspapers in Germany) for the 55+."),
          P("4. Concerns and change since 2022", h),
          pair("q2_concerns.png", 8.2 * cm, "q5_criteria_change.png", 9.2 * cm, ca=8.3 * cm, cb_=9.2 * cm),
          B("<b>Concerns</b> are shared: pesticide residues lead everywhere (52%, 44%, 43%); additives matter more in France (45%), antibiotic or hormone residues in meat in Germany (43%), animal diseases in Spain (40%). "
            "<b>Do:</b> pair the quality angle with a claim test (\"no additives\" in France, \"meat origin controlled\" in Germany)."),
          B("<b>Since 2022 (exploratory):</b> cost rose in France (56% to 66%) and Germany (48% to 62%); origin fell in Germany (53% to 43%) and Spain (41% to 33%); nutrition is stable. "
            "<b>Do:</b> include nutrition in the German test. Two waves show a difference, not a trend, and the rules were not fixed in advance."),
          P("5. Recommended tests (purchase intent; adopt a variant only if it beats the control by at least 5 points, Holm p below 0.05)", h)]
hdr = [P(x, cellb) for x in ["Market", "Hypothesis", "Arms", "Sample (80% power, assumed 30% baseline)"]]
rows = [hdr,
        [P("France", cell), P("Origin-led beats price-only", cell), P("Control; origin plus value", cell), P("1,377 per arm", cell)],
        [P("Germany", cell), P("Origin or nutrition beats price-only", cell), P("Control; origin; nutrition", cell), P("1,667 per arm", cell)],
        [P("Spain", cell), P("Nutrition-led beats price-only", cell), P("Control; nutrition", cell), P("1,377 per arm", cell)],
        [P("France, Germany", cell), P("A third-party messenger raises credibility and intent", cell), P("Brand voice; dietitian; consumer organisation", cell), P("1,667 per arm", cell)],
        [P("All, 15-34", cell), P("Quality-led creative beats price-led on social media", cell), P("Two creatives (platform A/B)", cell), P("Depends on click rate", cell)]]
t = Table(rows, colWidths=[2.4 * cm, 6.0 * cm, 5.0 * cm, 4.0 * cm])
t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e0")),
                       ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                       ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
story += [t, Spacer(1, 3),
          P("6. Confidence, limits and next analyses", h),
          B("<b>High confidence</b> in country gaps on criteria and trust (effective samples 868 to 1,322). <b>Moderate</b> for segments. Removing flagged respondents (6% to 12%) moves shares by 3 points at most; "
            "borderline calls: Spain's two largest segments tie, and France's cost lead over origin falls to about 10 points."),
          B("The survey measures declared attitudes on food safety: it cannot show sales impact or willingness to pay. <b>Next:</b> willingness-to-pay module on real respondents, interviews with priority segments, "
            "validation of segments on the brand's own data, sales and price data if available, re-run on the next survey wave."),
          P("Method, code, quality logs and the (simulated) price module are in the repository. Data: EFSA Eurobarometer on Food Safety 2025, CC BY 4.0.", note)]

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.3 * cm, bottomMargin=1.2 * cm,
                        title="Food consumers in France, Germany and Spain: insights and what to test", author="Lucas Le Pabic")
doc.build(story)
