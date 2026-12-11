"""Drop-in evidence slide for the ATLANTEON investor brief, built on the brief's own CONTENT layout (background, logo, footer).
Numbers from Constellation_v3/deliverables/master_metrics_v3.csv."""
import copy
import pandas as pd
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
MM = pd.read_csv(ROOT / "deliverables/master_metrics_v3.csv", dtype=str).fillna("")
MM = MM[MM.program == "v3"]
USED = []


def mv(exp, metric, note=""):
    r = MM[(MM.experiment == exp) & (MM.metric == metric) & MM.note.str.contains(note, regex=False)]
    assert len(r) == 1
    USED.append((exp, metric, note, r.value.iloc[0]))
    return float(r.value.iloc[0])


hu = lambda x, nd: str(Decimal(str(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))  # noqa: E731

p = Presentation(WORK / "brief.pptx")  # slide template (the investor-brief deck, not included in the public repo)
keep = p.slides[1]
lst = p.slides._sldIdLst
for sid in list(lst):
    if p.part.related_part(sid.rId) is not keep.part:
        p.part.drop_rel(sid.rId)
        lst.remove(sid)
s = p.slides[0]
for sh in list(s.shapes):
    if sh.shape_id not in (5001, 5002, 5003, 5004, 5035):
        sh._element.getparent().remove(sh._element)
S = {sh.shape_id: sh for sh in s.shapes}


def set_text(sh, text):
    r = sh.text_frame.paragraphs[0].runs[0]
    r.text = text


set_text(S[5001], "THE PROOF: CONSTELLATION V3 RESEARCH")
S[5002].text_frame.paragraphs[0].runs[0].text = "Sensors that hold station keep their value"
set_text(S[5004], "Pre-registered tests on real ocean data: the gap under hurricanes is measured; the fix is simulated.")
set_text(S[5035], "Sources: ATLANTEON Constellation v3 (Dec 2026): IBTrACS, Argo, IOOS gliders, World Ocean Database (MEASURED); Navy GOFS 3.1, "
         "Copernicus GLORYS12 (MODELED); cited glider, aircraft and ship costs. Sensors SIMULATED; station keeping is a design target.")


def tb(x, y, w, h, runs, anchor=MSO_ANCHOR.TOP, name=None):
    t = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    first = True
    for para in runs:
        pg = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        for text, size, bold, color, font in para:
            r = pg.add_run()
            r.text = text
            r.font.size, r.font.bold, r.font.name = Pt(size), bold, font
            if isinstance(color, str):
                r.font.color.rgb = RGBColor.from_string(color)
            else:
                r.font.color.theme_color = color
    for pg in tf.paragraphs[1:]:
        pg.space_before = Pt(3)
    if name:
        t.name = name
    return t


def card(x, y, w, h, white, name):
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    c.name = name
    sp = c._element.spPr
    if white:
        c.adjustments[0] = 0.034
        c.fill.solid()
        c.fill.fore_color.theme_color = MSO_THEME_COLOR.BACKGROUND_1
        c.line.fill.background()
        from lxml import etree
        sh = etree.SubElement(sp, "{http://schemas.openxmlformats.org/drawingml/2006/main}effectLst")
        o = etree.SubElement(sh, "{http://schemas.openxmlformats.org/drawingml/2006/main}outerShdw",
                             blurRad="177800", rotWithShape="0", algn="bl", dir="5400000", dist="50800")
        clr = etree.SubElement(o, "{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr", val="04121F")
        etree.SubElement(clr, "{http://schemas.openxmlformats.org/drawingml/2006/main}alpha", val="27843")
    else:
        c.adjustments[0] = 0.085
        c.fill.solid()
        c.fill.fore_color.theme_color = MSO_THEME_COLOR.BACKGROUND_1
        from lxml import etree
        sf = sp.find("{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill")[0]
        etree.SubElement(sf, "{http://schemas.openxmlformats.org/drawingml/2006/main}alpha", val="12157")
        c.line.width = Pt(0.75)
        c.line.color.theme_color = MSO_THEME_COLOR.ACCENT_4
    c.text_frame.text = ""
    return c


DK, LT, LT2, A1, A4, A6 = (MSO_THEME_COLOR.TEXT_1, MSO_THEME_COLOR.BACKGROUND_1, MSO_THEME_COLOR.BACKGROUND_2, MSO_THEME_COLOR.ACCENT_1,
                           MSO_THEME_COLOR.ACCENT_4, MSO_THEME_COLOR.ACCENT_6)
# left: chart card
card(0.7, 2.3, 6.0, 3.95, True, "Chart card")
tb(0.95, 2.48, 5.5, 0.3, [[("UPPER-OCEAN TEMPERATURE ERROR, 17 REAL STORM PASSAGES 2019 TO 2023", 11, True, A6, "Calibri")]], name="Chart title")
cd = CategoryChartData()
cd.categories = ["Navy analysis alone", "+ 16 sensors drifting", "+ 16 sensors holding station"]
vals = [round(mv("B2", f"rmse_{k}"), 2) for k in ("GOFS", "DRIFT16", "HOLD16")]
cd.add_series("Error (C)", vals)
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.95), Inches(2.8), Inches(5.5), Inches(2.75), cd)
gf.name = "B2 chart"
ch = gf.chart
ch.has_legend = False
ch.has_title = False
pl = ch.plots[0]
pl.gap_width = 70
pl.has_data_labels = True
dl = pl.data_labels
dl.number_format, dl.number_format_is_linked = '0.00" C"', False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size, dl.font.bold, dl.font.name = Pt(14), True, "Arial"
dl.font.color.theme_color = DK
ser = pl.series[0]
for i, col in enumerate([A6, A4, A1]):
    pt = ser.points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.theme_color = col
va = ch.value_axis
va.visible = False
va.has_major_gridlines = False
va.maximum_scale, va.minimum_scale = 1.8, 0
ca = ch.category_axis
ca.tick_labels.font.size, ca.tick_labels.font.name = Pt(12), "Calibri"
ca.tick_labels.font.color.theme_color = DK
ca.format.line.color.theme_color = A4
tb(0.95, 5.62, 5.5, 0.5, [[("Same sensors, same ocean model; the only difference is holding station or drifting on real Argo float tracks. "
                            "SIMULATED sensors, MODELED ocean.", 11, False, A6, "Calibri")]], name="Chart note")

# right: four stat cards
b2 = mv("B2", "rel_reduction", "PRIMARY HOLD16 vs DRIFT16")
a1 = mv("A1", "blind_share_track_points_50km_48h")
a2 = mv("A2", "share_ri_under_48h", "PRIMARY")
cp, cc = mv("C1", "cost_ratio", "season_183d; pessimistic; Gliders"), mv("C1", "cost_ratio", "season_183d; central; Gliders")
x1r25 = mv("X1", "gain_retained_RING_25")
x1d10 = mv("X1", "gain_retained_DRIFT_10")
c2pp, c2red = mv("C2", "entries_per_season_mean"), mv("C2", "pooled_reduction_HOLD16")
stats = [
    (f"{hu(100 * a1, 0)}%", "Storms cross unmeasured ocean", "Atlantic tropical-cyclone track points, 2010 to 2024, with no subsurface profile nearby", "MEASURED"),
    (f"{hu(100 * a2, 1)}%", "Little time to send sensors", "of rapid intensifications began within 48 h of the first advisory", "PUBLISHED-DERIVED"),
    (f"{hu(100 * b2, 1)}%", "Lower error holding station", "than the same 16 sensors drifting; better in 15 of 17 storm passages", "SIMULATED"),
    ("25 km", "Generous station tolerance", f"a node this close to its station keeps the full gain; drifters keep {hu(100 * x1d10, 0)}% after 10 days", "SIMULATED, EXPLORATORY"),
    (f"{hu(cp, 1)} to {hu(cc, 1)}x", "Gliders cost more", "for the same simulated gain; drifting floats did not reach it at 16 or 36", "MODELED"),
    (f"{hu(c2pp, 1)}", "Storm passages per season", f"through two fixed fields, 2019 to 2023, with {hu(100 * c2red, 1)}% lower error", "SIMULATED"),
]
for k, (big, head, body, cls) in enumerate(stats):
    x, y = 6.95 + (k % 2) * 2.89, 2.3 + (k // 2) * 1.35
    card(x, y, 2.74, 1.25, False, f"Stat card {k + 1}")
    tb(x + 0.16, y + 0.08, 1.6, 0.4, [[(big, 20, True, A1, "Arial")]], anchor=MSO_ANCHOR.MIDDLE, name=f"Stat {k + 1}")
    tb(x + 1.45, y + 0.1, 1.15, 0.36, [[(cls, 8, True, A4, "Calibri")]], anchor=MSO_ANCHOR.MIDDLE, name=f"Stat class {k + 1}").text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
    tb(x + 0.16, y + 0.5, 2.45, 0.7, [[(head, 11, True, LT, "Calibri")], [(body, 10, False, "DCEAF2", "Calibri")]], name=f"Stat label {k + 1}")

s.notes_slide.notes_text_frame.text = (
    "Talking points: The upper ocean beneath Atlantic storms is rarely profiled when it matters (A1, measured, final with the full World Ocean Database). Rapid intensification "
    "usually starts within two days of the first advisory, leaving little time to send sensors in (A2). In simulation on 17 real storm passages, the same 16 sensors had "
    f"{hu(100 * b2, 1)}% lower upper-ocean error when they held station than when they drifted on real float tracks (B2, pre-registered, "
    "improvement established). In an exploratory follow-on, nodes within about 25 km of their station points kept the full gain, while drifting profilers kept about two thirds after 10 days (X1). Gliders would cost roughly 4 to 11 times more for the same gain (C1, modeled).\n"
    "Do not claim: hardware performance or proven station keeping (design target), forecast improvement, validated unit cost "
    "(planning target $25K falling to $11K), or that ATLANTEON is cheaper than every option (a per-storm ship survey costs less but "
    "gives one snapshot). Next phase tests real sensors against real measurements.")
p.save(WORK / "ev_raw.pptx")
pd.DataFrame(USED, columns=["experiment", "metric", "note_filter", "value"]).to_csv(ROOT / "deliverables/slide/slide_numbers.csv", index=False)
print(vals, stats)
