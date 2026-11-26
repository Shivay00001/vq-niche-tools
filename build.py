#!/usr/bin/env python3
"""Generate the vq-niche-tools pages (CGPA Student Tools hub, image-to-KB
compressor, IELTS/PTE calculators). All pages 100% client-side, $0 cost.
Output: ~/workspace/vq-niche-tools/ (mirrors the vq-apps deploy paths).
Formulas verified 26 Nov 2026 against ganakly.com/tools/cgpa-to-percentage/
(cross-checked with globalcgpa.in, unitcalconv.com, resumecopy.com, opencgpa.com).
IELTS rounding + raw tables verified against ieltsstudio.com /
properenglishgrammar.com / ielts.codestria.com and the archived IELTS
'Scoring in detail' PDF.
"""
import json
import os

OUT = os.path.expanduser("~/workspace/vq-niche-tools")
ADSENSE = "ca-pub-2902639928261996"

# ---------------------------------------------------------------- data
# formula: (a, b) => pct = (cgpa + a) * b ; a is offset added before multiply.
# For Mumbai: pct = cgpa*7.1 + 11  (a=None handled specially via 'expr').
UNIVERSITIES = [
    dict(slug="vtu", name="VTU", full="Visvesvaraya Technological University, Belagavi",
         keyword="VTU CGPA to Percentage",
         schemes=[("2015, 2018 & 2021 schemes", -0.75, 10.0, True),
                  ("2022 scheme (PG)", 0.0, 10.0, False)],
         note="VTU's official formula differs by scheme: (CGPA \u2212 0.75) \u00d7 10 for the 2015, 2018 and 2021 schemes, and CGPA \u00d7 10 for the 2022 scheme. Pick the scheme on your marksheet.",
         intro="VTU students convert CGPA to percentage for job applications, GATE, PSU forms and higher studies. The formula depends on the scheme printed on your marksheet \u2014 get the scheme wrong and the percentage is off by 7.5 points."),
    dict(slug="mumbai-university", name="Mumbai University", full="University of Mumbai",
         keyword="Mumbai University CGPA to Percentage",
         schemes=[("Engineering (pre-2026 transcripts)", None, None, True)],
         expr="cgpa * 7.1 + 11",
         label="7.1 \u00d7 CGPI + 11",
         note="Mumbai University publishes a grade-point to percentage table; the widely used conversion is Percentage = 7.1 \u00d7 CGPI + 11. From 2026 the university moved to raw-marks conversion, so transcripts dated after 31 Dec 2025 may not use this formula \u2014 check your transcript.",
         intro="Mumbai University engineering students use the 7.1 \u00d7 CGPI + 11 conversion on almost every job and government form. It is the commonly used rule, not a formula printed on the transcript \u2014 if your transcript shows a percentage, use that."),
    dict(slug="gtu", name="GTU", full="Gujarat Technological University, Ahmedabad",
         keyword="GTU CGPA to Percentage",
         schemes=[("All schemes", -0.5, 10.0, True)],
         note="GTU's conversion is Percentage = (CGPA \u2212 0.5) \u00d7 10, per GTU Notification 1/2012. GTU also issues an official CGPA/CPI-to-percentage certificate on application through its student portal.",
         intro="GTU students need the percentage for placements, GATE and government jobs. The formula is the same for CPI and CGPA: subtract 0.5, then multiply by 10."),
    dict(slug="sppu", name="SPPU", full="Savitribai Phule Pune University, Pune",
         keyword="SPPU CGPA to Percentage",
         schemes=[("CBCS 2019 pattern onwards", None, None, True),
                  ("Older pattern", 0.0, 8.8, False)],
         expr="cgpa * 10 - 7.5",
         label="10 \u00d7 CGPA \u2212 7.5",
         note="SPPU's CBCS 2019 pattern uses a grade-wise equation (for example, grade A: 10 \u00d7 CGPA \u2212 7.5). The older pattern used the widely cited CGPA \u00d7 8.8. Pick your pattern \u2014 the two differ by about 2 points at 8.0 CGPA.",
         intro="SPPU changed its conversion with the 2019 CBCS pattern. Students on the new pattern use the grade-wise equation; older batches use the \u00d7 8.8 rule that most seniors quote."),
    dict(slug="aktu", name="AKTU", full="Dr. A.P.J. Abdul Kalam Technical University, Lucknow",
         keyword="AKTU CGPA to Percentage",
         schemes=[("Revised B.Tech ordinance", 0.0, 10.0, True),
                  ("Original 2018\u201319 ordinance", -0.75, 10.0, False)],
         note="AKTU's revised B.Tech ordinance converts with CGPA \u00d7 10. The original 2018\u201319 ordinance used (CGPA \u2212 0.75) \u00d7 10. Check which ordinance your batch falls under.",
         intro="AKTU (formerly UPTU) students convert CGPA to percentage for placements and government exams. The revised ordinance uses a straight \u00d7 10 \u2014 older batches use the \u2212 0.75 rule."),
    dict(slug="anna-university", name="Anna University", full="Anna University, Chennai",
         keyword="Anna University CGPA to Percentage",
         schemes=[("Regulations 2021 (R-2021)", 0.0, 10.0, True),
                  ("Regulations 2018 and earlier", -0.75, 10.0, False)],
         note="Anna University's current rule is Percentage = CGPA \u00d7 10 (Regulations 2021; the 2021 Controller of Examinations notice and the 2023 B.E./B.Tech regulations agree). Earlier regulations used (CGPA \u2212 0.75) \u00d7 10.",
         intro="Anna University prints the percentage on the consolidated grade sheet using CGPA \u00d7 10. If your grade sheet is from before 2018, use the older \u2212 0.75 rule instead."),
    dict(slug="ktu", name="KTU", full="APJ Abdul Kalam Technological University, Kerala",
         keyword="KTU CGPA to Percentage",
         schemes=[("2019 & 2024 schemes", 0.0, 10.0, True),
                  ("2015 scheme", -0.5, 10.0, False)],
         note="KTU's 2019 and 2024 schemes convert with CGPA \u00d7 10 (U.O. No. 1584/2023). The 2015 scheme used (CGPA \u2212 0.5) \u00d7 10.",
         intro="KTU Kerala students use CGPA \u00d7 10 under the current schemes. One line, no subtraction \u2014 but check your scheme year, because the 2015 scheme differs."),
    dict(slug="makaut", name="MAKAUT", full="Maulana Abul Kalam Azad University of Technology, West Bengal",
         keyword="MAKAUT CGPA to Percentage",
         schemes=[("DGPA (all programmes)", -0.75, 10.0, True)],
         note="MAKAUT prints a DGPA-to-percentage table (Controller of Examinations notice COE/MAKAUT,WB/2021-22/0357). The table is exactly matched by (DGPA \u2212 0.75) \u00d7 10 \u2014 for example DGPA 8.25 \u2192 75%. Enter your DGPA, not SGPA.",
         intro="MAKAUT (formerly WBUT) students enter their DGPA \u2014 the university's own table converts it with (DGPA \u2212 0.75) \u00d7 10. The fit is exact at every printed point of the university table."),
    dict(slug="jntuh", name="JNTUH", full="Jawaharlal Nehru Technological University Hyderabad",
         keyword="JNTUH CGPA to Percentage",
         schemes=[("R18 & R22 regulations", -0.5, 10.0, True)],
         note="JNTUH R18 and R22 use Percentage = (CGPA \u2212 0.5) \u00d7 10. JNTU Kakinada R23 uses the same rule; R20 used (CGPA \u2212 0.75) \u00d7 10.",
         intro="JNTU Hyderabad students convert with (CGPA \u2212 0.5) \u00d7 10 under the R18 and R22 regulations \u2014 the same rule most Telangana and Andhra recruiters expect."),
    dict(slug="delhi-university", name="Delhi University", full="University of Delhi",
         keyword="Delhi University CGPA to Percentage",
         schemes=[("UGCF 2022 (NEP 2020)", 0.0, 10.0, True),
                  ("CBCS, before 2022", 0.0, 9.5, False)],
         note="Delhi University's UGCF 2022 (NEP 2020) scheme uses Grand CGPA \u00d7 10. The older CBCS scheme used Grand CGPA \u00d7 9.5. The percentage is not printed on the grade certificate \u2014 use the scheme you graduated under.",
         intro="Delhi University changed its conversion with UGCF 2022. Students graduating from 2022\u201323 onwards use \u00d7 10; earlier CBCS batches use \u00d7 9.5."),
    dict(slug="rgpv", name="RGPV", full="Rajiv Gandhi Proudyogiki Vishwavidyalaya, Bhopal",
         keyword="RGPV CGPA to Percentage",
         schemes=[("B.E. (all schemes)", 0.0, 10.0, True)],
         note="RGPV Bhopal converts with CGPA \u00d7 10 for B.E. programmes.",
         intro="RGPV Bhopal students use the simplest conversion there is: multiply the CGPA by 10. An 8.0 CGPA is 80%."),
    dict(slug="bput", name="BPUT", full="Biju Patnaik University of Technology, Odisha",
         keyword="BPUT CGPA to Percentage",
         schemes=[("All programmes", -0.5, 10.0, True)],
         note="BPUT's published guidance is Percentage = (CGPA \u2212 0.5) \u00d7 10. BPUT awards no marks or division itself; organisations may use this formula at their discretion.",
         intro="BPUT Odisha students convert with (CGPA \u2212 0.5) \u00d7 10. BPUT itself awards no division \u2014 the percentage is for the organisation asking for it."),
    dict(slug="calcutta-university", name="Calcutta University", full="University of Calcutta",
         keyword="Calcutta University CGPA to Percentage",
         schemes=[("UG under CCF", 0.0, 10.0, True)],
         note="Calcutta University converts with CGPA \u00d7 10 for UG under CCF (Notification CSR/143/2024, 24 Dec 2024). No class or division is awarded on the conversion.",
         intro="Calcutta University students under the CCF use CGPA \u00d7 10. The university's own notification says so \u2014 no subtraction, no table."),
    dict(slug="vit", name="VIT", full="Vellore Institute of Technology",
         keyword="VIT CGPA to Percentage",
         schemes=[("All programmes", 0.0, 10.0, True)],
         note="VIT converts with CGPA \u00d7 10.",
         intro="VIT students use CGPA \u00d7 10. An 8.5 CGPA is 85% \u2014 the conversion most VIT placement forms expect."),
    dict(slug="cbse", name="CBSE", full="Central Board of Secondary Education (Class 10 / 12)",
         keyword="CBSE CGPA to Percentage",
         schemes=[("Class 10 / 12", 0.0, 9.5, True)],
         note="CBSE's official rule is Percentage = CGPA \u00d7 9.5 (Circular 24/2010). CBSE found the average percentage of students in the 91\u2013100 band was about 95, so 9.5 is the factor that maps a CGPA back to an approximate percentage.",
         intro="CBSE Class 10 and 12 students convert CGPA to percentage with the board's own \u00d7 9.5 rule. It is an indicative percentage \u2014 the board prints grades, not marks."),
]

AD = f"""<ins class="adsbygoogle" style="display:block" data-ad-client="{ADSENSE}" data-ad-format="auto" data-full-width-responsive="true"></ins>
<script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>"""

AD_HEAD = f"""<meta name="google-adsense-account" content="{ADSENSE}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>"""

BASE_CSS = """
*{box-sizing:border-box}body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;margin:0;color:#0A1428;background:#fff;line-height:1.6}
.wrap{max-width:860px;margin:0 auto;padding:24px 16px 64px}
a{color:#2B5CE6}.top{font-size:14px;color:#5b6b82}.top a{text-decoration:none}
h1{font-size:30px;line-height:1.25;margin:12px 0 8px}h2{font-size:22px;margin:32px 0 8px}h3{font-size:18px;margin:24px 0 6px}
.lede{font-size:17px;color:#33415c}.muted{color:#5b6b82;font-size:14px}
.card{border:1px solid #dbe2ee;border-radius:12px;padding:20px;margin:20px 0;background:#f8fafd}
label{display:block;font-weight:600;margin:14px 0 4px}
input[type=number],input[type=text],select{width:100%;padding:11px 12px;border:1px solid #b9c4d6;border-radius:8px;font-size:16px;background:#fff}
button{background:#2B5CE6;color:#fff;border:0;border-radius:8px;padding:12px 20px;font-size:16px;cursor:pointer;margin-top:16px}
button.sec{background:#fff;color:#2B5CE6;border:1px solid #2B5CE6}
.result{font-size:22px;font-weight:700;margin:16px 0 4px}.result small{font-size:15px;font-weight:400;color:#33415c}
.formula{background:#eef3fe;border-left:4px solid #2B5CE6;padding:12px 16px;border-radius:0 8px 8px 0;margin:16px 0}
table{border-collapse:collapse;width:100%;margin:12px 0}th,td{border:1px solid #dbe2ee;padding:8px 10px;text-align:left;font-size:15px}th{background:#eef3fe}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin:16px 0}
.tile{border:1px solid #dbe2ee;border-radius:10px;padding:14px;text-decoration:none;color:#0A1428;display:block}
.tile:hover{border-color:#2B5CE6}.tile b{display:block;color:#2B5CE6}
.faq p{margin:6px 0}.note{background:#fff8e6;border:1px solid #f2d38a;border-radius:8px;padding:12px 14px;font-size:14px;margin:16px 0}
footer{margin-top:48px;border-top:1px solid #dbe2ee;padding-top:16px;font-size:13px;color:#5b6b82}
.row{display:flex;gap:12px}.row>div{flex:1}
@media(max-width:640px){h1{font-size:24px}.row{flex-direction:column}}
"""

def page(title, desc, h1, body, canonical, extra_head=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://apps.visionquantech.com{canonical}">
{AD_HEAD}
{extra_head}
<style>{BASE_CSS}</style>
</head>
<body>
<div class="wrap">
<p class="top"><a href="https://apps.visionquantech.com/">Free Tools</a> &rsaquo; <a href="/student-tools/">Student Tools</a></p>
<h1>{h1}</h1>
{body}
<footer>Free tool by VisionQuantech. Runs entirely in your browser &mdash; nothing you enter is uploaded or stored. Formulas are the universities' published conversions; always verify against your marksheet or conversion certificate before a formal submission.</footer>
</div>
</body>
</html>
"""

def fmt(n):
    return ('%g' % n)

def formula_js(u):
    """Return (js_expr, label) for the default scheme of a university."""
    if u.get("label"):
        return u["expr"], u["label"]
    s = u["schemes"][0]
    a, b = s[1], s[2]
    if a == 0.0:
        return "cgpa * %s" % fmt(b), "CGPA \u00d7 %s" % fmt(b)
    return "(cgpa - %s) * %s" % (fmt(abs(a)), fmt(b)), "(CGPA \u2212 %s) \u00d7 %s" % (fmt(abs(a)), fmt(b))

def scheme_options(u):
    opts = []
    for i, s in enumerate(u["schemes"]):
        if "expr" in u and i == 0:
            opts.append((i, s[0], u["expr"]))
        elif "expr" in u:
            opts.append((i, s[0], f"cgpa * {s[2]}"))
        else:
            a, b = s[1], s[2]
            expr = "cgpa * %s" % fmt(b) if a == 0.0 else "(cgpa - %s) * %s" % (fmt(abs(a)), fmt(b))
            opts.append((i, s[0], expr))
    return opts

def cgpa_table_rows(u):
    rows = []
    cg = 5.0
    while cg <= 10.001:
        vals = []
        for s in u["schemes"]:
            if "expr" in u and u["schemes"].index(s) == 0:
                v = eval(u["expr"], {}, {"cgpa": cg})
            else:
                a, b = s[1], s[2]
                v = (cg + a) * b if a is not None else cg * b
            vals.append(f"{v:.1f}%")
        rows.append((f"{cg:.1f}", vals))
        cg = round(cg + 0.5, 1)
    return rows


# ---------------------------------------------------------------- CGPA pages
# NOTE: page bodies are plain strings with __TOKEN__ replacement (never
# f-strings) because the inline JS contains braces.

def uni_page(u):
    slug = u["slug"]
    opts = scheme_options(u)
    js_expr, js_label = formula_js(u)
    scheme_select = ""
    if len(opts) > 1:
        o = "".join('<option value="%s"%s>%s</option>' % (e, " selected" if i == 0 else "", n)
                    for i, n, e in opts)
        scheme_select = '<label for="scheme">Scheme / regulation</label><select id="scheme" onchange="calc()">' + o + '</select>'
    rows = cgpa_table_rows(u)
    if len(opts) > 1:
        thead = "<tr><th>CGPA</th>" + "".join("<th>%s</th>" % s[0] for s in u["schemes"]) + "</tr>"
        trs = "".join("<tr><td>" + c + "</td>" + "".join("<td>%s</td>" % v for v in vals) + "</tr>"
                     for c, vals in rows)
    else:
        thead = "<tr><th>CGPA</th><th>Percentage</th></tr>"
        trs = "".join("<tr><td>%s</td><td>%s</td></tr>" % (c, vals[0]) for c, vals in rows)
    ex = []
    for i, n, e in opts:
        v = eval(e, {}, {"cgpa": 8.2})
        ex.append("%s: 8.2 CGPA \u2192 %.1f%%" % (n, v))
    others = "".join('<a class="tile" href="/student-tools/%s-cgpa-to-percentage/"><b>%s</b>%s</a>' % (x["slug"], x["name"], x["keyword"])
                     for x in UNIVERSITIES if x["slug"] != slug)
    tpl = """<p class="lede">__INTRO__</p>
<div class="card">
<label for="cgpa">Your CGPA (out of 10)</label>
<input type="number" id="cgpa" min="0" max="10" step="0.01" value="8.2" oninput="calc()">
__SCHEME_SELECT__
<button onclick="calc()">Calculate percentage</button>
<div class="result" id="out"></div>
<div class="muted" id="formula"></div>
</div>
<div class="formula"><b>Formula:</b> Percentage = __JS_LABEL__ <span class="muted">(__SCHEME0__)</span></div>
<div class="note">__NOTE__</div>
<h2>Worked example</h2>
<p>__EXAMPLES__</p>
<h2>Conversion table</h2>
<table>__THEAD____TRS__</table>
<h2>What class is my percentage?</h2>
<p>Most Indian universities use roughly: 75% and above \u2014 First Class with Distinction; 60\u201375% \u2014 First Class; 50\u201360% \u2014 Second Class; below 50% \u2014 Pass. These bands are indicative \u2014 your university's own rules decide the class on your degree.</p>
<div class="faq"><h2>Frequently asked questions</h2>
<p><b>Why does the same CGPA give a different percentage at another university?</b><br>Each university publishes its own conversion. __NAME__ uses __JS_LABEL__; another university may use a different offset or none at all.</p>
<p><b>Is this the official percentage for my degree?</b><br>The formula above is the published conversion for __NAME__. For anything legally binding \u2014 a job verification, visa or PSU application \u2014 use the percentage on your transcript or a conversion certificate from the university.</p>
<p><b>What CGPA do I need for 60%?</b><br>Use the target box below \u2014 the calculator works backwards too.</p></div>
<div class="card"><label for="target">Target percentage \u2014 what CGPA do I need?</label>
<input type="number" id="target" min="0" max="100" step="0.1" value="60" oninput="rev()">
<div class="result" id="revout" style="font-size:18px"></div></div>
__AD__
<h2>Other universities</h2>
<div class="grid">__OTHERS__</div>
<script src="../cgpa.js"></script>
<script>
var EXPRS = __EXPRS_JSON__;
function expr(){ var s=document.getElementById('scheme'); return s ? EXPRS[+s.selectedIndex] : EXPRS[0]; }
function calc(){ var v=parseFloat(document.getElementById('cgpa').value);
  if(isNaN(v)||v<0||v>10){ document.getElementById('out').textContent='Enter a CGPA between 0 and 10.'; return; }
  var p=VQCGPA.convert(v, expr());
  document.getElementById('out').innerHTML=p.toFixed(1)+'% <small>for CGPA '+v.toFixed(2)+'</small>';
  document.getElementById('formula').textContent='Formula: Percentage = '+expr().replace(/cgpa/g,'CGPA');
}
function rev(){ var t=parseFloat(document.getElementById('target').value);
  if(isNaN(t)){ document.getElementById('revout').textContent=''; return; }
  var c=VQCGPA.reverse(t, expr());
  document.getElementById('revout').textContent = c===null ? 'Not reachable with this formula.' : 'You need CGPA '+c.toFixed(2)+' for '+t+'%.';
}
calc(); rev();
</script>
"""
    body = (tpl.replace("__INTRO__", u["intro"])
               .replace("__SCHEME_SELECT__", scheme_select)
               .replace("__JS_LABEL__", js_label)
               .replace("__SCHEME0__", opts[0][1])
               .replace("__NOTE__", u["note"])
               .replace("__EXAMPLES__", " &nbsp;|&nbsp; ".join(ex))
               .replace("__THEAD__", thead).replace("__TRS__", trs)
               .replace("__NAME__", u["name"])
               .replace("__AD__", AD)
               .replace("__OTHERS__", others)
               .replace("__EXPRS_JSON__", json.dumps([e for _, _, e in opts])))
    return page(
        "%s CGPA to Percentage Calculator \u2014 %s" % (u["name"], js_label),
        "Convert %s CGPA to percentage with the official formula (%s). Free, instant, works in your browser. Includes conversion table and worked examples." % (u["name"], js_label),
        "%s CGPA to Percentage Calculator" % u["name"],
        body, "/student-tools/%s-cgpa-to-percentage/" % slug)

def hub_page():
    tiles = "".join(
        '<a class="tile" href="/student-tools/%s-cgpa-to-percentage/"><b>%s CGPA to %%</b>%s</a>' % (u["slug"], u["name"], u["full"])
        for u in UNIVERSITIES)
    opts = "".join('<option value="%d">%s \u2014 %s</option>' % (i, u["name"], u["full"])
                   for i, u in enumerate(UNIVERSITIES))
    tpl = """<p class="lede">CGPA to percentage, SGPA and attendance \u2014 every calculator a student needs, in one place. Pick your university: each one uses its own published formula, so the same CGPA means a different percentage at different universities.</p>
<div class="card">
<label for="uni">Your university / board</label>
<select id="uni" onchange="syncScheme()">__OPTS__</select>
<label for="scheme">Scheme / regulation</label>
<select id="scheme" onchange="calc()"></select>
<label for="cgpa">Your CGPA (out of 10)</label>
<input type="number" id="cgpa" min="0" max="10" step="0.01" value="8.2" oninput="calc()">
<button onclick="calc()">Calculate percentage</button>
<div class="result" id="out"></div>
<div class="muted" id="formula"></div>
</div>
__AD__
<h2>More student tools</h2>
<div class="grid">
<a class="tile" href="/student-tools/sgpa-calculator/"><b>SGPA Calculator</b>Work out a semester SGPA from subject grades &amp; credits</a>
<a class="tile" href="/student-tools/attendance-calculator/"><b>Attendance Calculator</b>How many classes can you bunk and still hit 75%?</a>
<a class="tile" href="/ielts-band-score-calculator/"><b>IELTS Band Calculator</b>Overall band, raw-score converter &amp; target planner</a>
</div>
<h2>CGPA to percentage by university</h2>
<div class="grid">__TILES__</div>
<h2>Why the formula matters</h2>
<p>There is no single CGPA-to-percentage formula. CBSE uses \u00d7 9.5; many universities use \u00d7 10; others subtract 0.5 or 0.75 first. At 8.0 CGPA that is the difference between 72.5% and 80% \u2014 enough to cross a placement or eligibility cut-off. Always use the formula your own university publishes, and check it against your marksheet.</p>
<script src="./cgpa.js"></script>
<script>
var DATA = __DATA_JSON__;
function exprOf(ui, si){ var u=DATA[ui]; if(u.expr && si===0) return u.expr;
  var s=u.schemes[si]; return s[1]===0 ? 'cgpa * '+s[2] : '(cgpa - '+Math.abs(s[1])+') * '+s[2]; }
function syncScheme(){ var ui=+document.getElementById('uni').value;
  var sel=document.getElementById('scheme');
  sel.innerHTML=DATA[ui].schemes.map(function(s,i){ return '<option value="'+i+'">'+s[0]+'</option>'; }).join('');
  calc(); }
function calc(){ var ui=+document.getElementById('uni').value;
  var si=+document.getElementById('scheme').value||0;
  var v=parseFloat(document.getElementById('cgpa').value);
  if(isNaN(v)||v<0||v>10){ document.getElementById('out').textContent='Enter a CGPA between 0 and 10.'; return; }
  var e=exprOf(ui,si); var p=VQCGPA.convert(v,e);
  document.getElementById('out').innerHTML=p.toFixed(1)+'% <small>for CGPA '+v.toFixed(2)+'</small>';
  document.getElementById('formula').textContent='Formula: Percentage = '+e.replace(/cgpa/g,'CGPA');
}
syncScheme();
</script>
"""
    data = [{"schemes": [[s[0], s[1], s[2]] for s in u["schemes"]], "expr": u.get("expr")} for u in UNIVERSITIES]
    body = (tpl.replace("__OPTS__", opts).replace("__AD__", AD)
               .replace("__TILES__", tiles)
               .replace("__DATA_JSON__", json.dumps(data)))
    return page("CGPA to Percentage Calculator \u2014 All Universities | Student Tools",
        "Convert CGPA to percentage for VTU, Mumbai, GTU, SPPU, AKTU, Anna, KTU, MAKAUT, JNTU, DU, RGPV, BPUT and more \u2014 each with its official formula. Plus SGPA and attendance calculators. Free, in your browser.",
        "CGPA to Percentage Calculator", body, "/student-tools/")

def sgpa_page():
    body = """<p class="lede">Work out a semester SGPA from your subject grades and credits. SGPA = &Sigma;(grade points &times; credits) &divide; &Sigma; credits.</p>
<div class="card">
<div id="rows"></div>
<button class="sec" onclick="addRow()">+ Add subject</button>
<button onclick="calc()">Calculate SGPA</button>
<div class="result" id="out"></div>
<div class="muted" id="det"></div>
</div>
<h2>CGPA from semester SGPAs</h2>
<div class="card">
<p class="muted">Enter each semester's SGPA. Add credits if you know them \u2014 CGPA is the credit-weighted average, as universities calculate it. Without credits it is a simple average.</p>
<div id="srows"></div>
<button class="sec" onclick="addSRow()">+ Add semester</button>
<button onclick="calcCGPA()">Calculate CGPA</button>
<div class="result" id="cout"></div>
</div>
<script src="../cgpa.js"></script>
<script>
var n=0;
function rowHTML(i){ return '<div class="row" id="r'+i+'"><div><label>Grade points (0-10)</label><input type="number" class="gp" min="0" max="10" step="0.5" value="9"></div><div><label>Credits</label><input type="number" class="cr" min="0" step="0.5" value="4"></div></div>'; }
function addRow(){ document.getElementById('rows').insertAdjacentHTML('beforeend', rowHTML(n++)); }
function calc(){ var gps=Array.prototype.map.call(document.querySelectorAll('.gp'), function(e){ return parseFloat(e.value); });
  var crs=Array.prototype.map.call(document.querySelectorAll('.cr'), function(e){ return parseFloat(e.value); });
  var r=VQCGPA.sgpa(gps,crs);
  if(r===null){ document.getElementById('out').textContent='Check your numbers \u2014 grade points 0-10, credits above 0.'; return; }
  document.getElementById('out').textContent='SGPA '+r.toFixed(2);
  document.getElementById('det').textContent='Sigma(grade points x credits) / Sigma credits'; }
var m=0;
function srowHTML(i){ return '<div class="row" id="s'+i+'"><div><label>Semester SGPA</label><input type="number" class="sg" min="0" max="10" step="0.01" value="8.5"></div><div><label>Credits (optional)</label><input type="number" class="sc" min="0" step="0.5" placeholder="leave blank"></div></div>'; }
function addSRow(){ document.getElementById('srows').insertAdjacentHTML('beforeend', srowHTML(m++)); }
function calcCGPA(){ var s=Array.prototype.map.call(document.querySelectorAll('.sg'), function(e){ return parseFloat(e.value); });
  var c=Array.prototype.map.call(document.querySelectorAll('.sc'), function(e){ var v=parseFloat(e.value); return isNaN(v)?null:v; });
  var r=VQCGPA.cgpaFromSgpa(s,c);
  document.getElementById('cout').textContent = r===null ? 'Enter at least one SGPA.' : 'CGPA '+r.toFixed(2); }
addRow(); addRow(); addRow(); addSRow(); addSRow(); calc();
</script>
"""
    return page("SGPA Calculator \u2014 Semester GPA from Grades & Credits",
        "Free SGPA calculator: enter subject grade points and credits to get your semester SGPA, then combine semester SGPAs into CGPA. Works in your browser.",
        "SGPA Calculator", body, "/student-tools/sgpa-calculator/")

def attendance_page():
    body = """<p class="lede">How many classes can you bunk and still hit 75%? Enter classes attended and total classes held \u2014 and see exactly how many more you can miss, or must attend.</p>
<div class="card">
<div class="row">
<div><label for="att">Classes attended</label><input type="number" id="att" min="0" value="60" oninput="calc()"></div>
<div><label for="tot">Total classes held</label><input type="number" id="tot" min="1" value="80" oninput="calc()"></div>
</div>
<label for="target">Required attendance</label>
<select id="target" onchange="calc()">
<option value="75" selected>75% \u2014 UGC / most universities</option>
<option value="85">85% \u2014 VTU</option>
<option value="65">65% \u2014 medical condonation</option>
<option value="80">80%</option>
<option value="90">90%</option>
</select>
<button onclick="calc()">Calculate</button>
<div class="result" id="out"></div>
<div class="muted" id="det"></div>
</div>
<h2>How it works</h2>
<p>Attendance % = classes attended &divide; total classes &times; 100. To find how many more classes you can bunk: keep bunking while (attended &divide; (total + bunked)) stays at or above your target. To recover: keep attending until attended &divide; total reaches the target.</p>
<script src="../cgpa.js"></script>
<script>
function calc(){ var a=parseFloat(document.getElementById('att').value);
  var t=parseFloat(document.getElementById('tot').value);
  var req=parseFloat(document.getElementById('target').value);
  if(isNaN(a)||isNaN(t)||t<=0||a<0||a>t){ document.getElementById('out').textContent='Check your numbers.'; return; }
  var r=VQCGPA.attendance(a,t,req);
  document.getElementById('out').innerHTML=r.pct.toFixed(1)+'% attendance';
  document.getElementById('det').innerHTML = r.status==='ok'
    ? 'You can bunk <b>'+r.bunks+'</b> more class'+(r.bunks===1?'':'es')+' and stay at or above '+req+'%.'
    : 'You need to attend the next <b>'+r.need+'</b> class'+(r.need===1?'':'es')+' in a row to reach '+req+'%.'; }
calc();
</script>
"""
    return page("Attendance Calculator \u2014 How Many Classes Can You Bunk? (75%)",
        "Free attendance calculator: see your percentage, how many classes you can bunk and still hit 75%, and how many you must attend to recover. VTU 85% and other presets included.",
        "Attendance Calculator", body, "/student-tools/attendance-calculator/")

# ---------------------------------------------------------------- shared JS
CGPA_JS = """/* VQCGPA — pure functions (shared by student-tools pages). Node-testable:
   node -e "const c=require('./cgpa.js'); ..." via module.exports guard. */
(function (root) {
  function ev(expr, cgpa) {
    // expr is one of the verified forms: "cgpa * N", "(cgpa - A) * N", "cgpa * A + B", "cgpa * N - C"
    var m;
    if ((m = /^cgpa \\* ([0-9.]+) \\+ ([0-9.]+)$/.exec(expr))) return cgpa * +m[1] + +m[2];
    if ((m = /^cgpa \\* ([0-9.]+) - ([0-9.]+)$/.exec(expr))) return cgpa * +m[1] - +m[2];
    if ((m = /^\\(cgpa - ([0-9.]+)\\) \\* ([0-9.]+)$/.exec(expr))) return (cgpa - +m[1]) * +m[2];
    if ((m = /^cgpa \\* ([0-9.]+)$/.exec(expr))) return cgpa * +m[1];
    return NaN;
  }
  function convert(cgpa, expr) { var p = ev(expr, cgpa); return isNaN(p) ? NaN : Math.min(100, Math.max(0, p)); }
  function reverse(pct, expr) {
    // invert the linear formula; null when unreachable
    var m;
    if ((m = /^cgpa \\* ([0-9.]+) \\+ ([0-9.]+)$/.exec(expr))) return (pct - +m[2]) / +m[1];
    if ((m = /^cgpa \\* ([0-9.]+) - ([0-9.]+)$/.exec(expr))) return (pct + +m[2]) / +m[1];
    if ((m = /^\\(cgpa - ([0-9.]+)\\) \\* ([0-9.]+)$/.exec(expr))) return pct / +m[2] + +m[1];
    if ((m = /^cgpa \\* ([0-9.]+)$/.exec(expr))) return pct / +m[1];
    return null;
  }
  function sgpa(gps, crs) {
    var num = 0, den = 0;
    for (var i = 0; i < gps.length; i++) {
      var g = gps[i], c = crs[i];
      if (isNaN(g) || isNaN(c) || g < 0 || g > 10 || c <= 0) return null;
      num += g * c; den += c;
    }
    return den === 0 ? null : num / den;
  }
  function cgpaFromSgpa(sgpas, credits) {
    var num = 0, den = 0, n = 0;
    for (var i = 0; i < sgpas.length; i++) {
      var s = sgpas[i]; if (isNaN(s) || s < 0 || s > 10) continue;
      var c = credits && credits[i] != null ? credits[i] : null;
      if (c != null && !isNaN(c) && c > 0) { num += s * c; den += c; } else { num += s; den += 1; }
      n++;
    }
    return n === 0 ? null : num / den;
  }
  function attendance(att, tot, req) {
    var pct = tot > 0 ? (att / tot) * 100 : 0;
    if (pct >= req) {
      // max extra bunked classes b with att/(tot+b)*100 >= req
      var b = Math.floor(att * 100 / req - tot);
      return { pct: pct, status: 'ok', bunks: Math.max(0, b), need: 0 };
    }
    // classes to attend in a row: (att+n)/(tot+n)*100 >= req
    var need = Math.ceil((req * tot - 100 * att) / (100 - req));
    return { pct: pct, status: 'low', bunks: 0, need: Math.max(0, need) };
  }
  var api = { convert: convert, reverse: reverse, sgpa: sgpa, cgpaFromSgpa: cgpaFromSgpa, attendance: attendance };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQCGPA = api;
})(typeof window !== 'undefined' ? window : globalThis);
"""

IELTS_JS = """/* VQIELTS — pure functions. Official rounding: average of the four bands,
   rounded to the nearest half band; .25 rounds up to the half, .75 up to the
   next whole band. Raw-score tables are the published indicative conversions
   (individual test versions vary by a mark or two). */
(function (root) {
  function overallBand(l, r, w, s) {
    var avg = (l + r + w + s) / 4;
    return Math.floor(avg * 2 + 0.5) / 2;
  }
  var TABLES = {
    listening: [[39, 9.0], [37, 8.5], [35, 8.0], [32, 7.5], [30, 7.0], [26, 6.5], [23, 6.0], [18, 5.5], [16, 5.0], [13, 4.5], [10, 4.0]],
    academic: [[39, 9.0], [37, 8.5], [35, 8.0], [33, 7.5], [30, 7.0], [27, 6.5], [23, 6.0], [19, 5.5], [15, 5.0], [13, 4.5], [10, 4.0]],
    gt: [[40, 9.0], [39, 8.5], [37, 8.0], [36, 7.5], [34, 7.0], [32, 6.5], [30, 6.0], [28, 5.5], [23, 5.0], [19, 4.5], [15, 4.0]]
  };
  function rawToBand(section, correct) {
    if (correct < 0 || correct > 40 || isNaN(correct)) return null;
    var t = TABLES[section]; if (!t) return null;
    for (var i = 0; i < t.length; i++) if (correct >= t[i][0]) return t[i][1];
    return null; // below 4.0: no published conversion
  }
  function requiredFourth(target, known3) {
    // smallest 4th-skill band (0..9 step 0.5) making overall >= target; null if impossible
    for (var v = 0; v <= 9.001; v += 0.5) {
      if (overallBand(known3[0], known3[1], known3[2], v) >= target - 1e-9) return Math.round(v * 2) / 2;
    }
    return null;
  }
  function cefr(band) {
    if (band >= 8.5) return 'C2';
    if (band >= 7) return 'C1';
    if (band >= 5.5) return 'B2';
    if (band >= 4) return 'B1';
    if (band >= 2.5) return 'A2';
    return 'A1';
  }
  var api = { overallBand: overallBand, rawToBand: rawToBand, requiredFourth: requiredFourth, cefr: cefr };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQIELTS = api;
})(typeof window !== 'undefined' ? window : globalThis);
"""

COMPRESS_JS = """/* VQCompress — client-side exact-KB image compression.
   Strategy: binary-search JPEG quality at full size; if even q=0.05 is too
   big, shrink dimensions by 10% and repeat. Never upscales. The pure search
   (searchQuality) is node-testable with an injected async measure fn. */
(function (root) {
  async function searchQuality(measure, targetBytes) {
    // measure(q) -> Promise<bytes at quality q>. Returns best q with size <= target, or null.
    var lo = 0.05, hi = 0.95, best = null;
    if ((await measure(0.05)) > targetBytes) return null;
    for (var i = 0; i < 10; i++) {
      var mid = (lo + hi) / 2;
      var size = await measure(mid);
      if (size <= targetBytes) { best = mid; lo = mid; } else { hi = mid; }
      if (hi - lo < 0.01) break;
    }
    return best;
  }
  function planScales(w, h) {
    var scales = [];
    for (var s = 1.0; s >= 0.1; s = Math.round((s - 0.1) * 100) / 100) scales.push(s);
    return scales;
  }
  async function compressToTarget(img, targetBytes, onProgress, maxW, maxH) {
    // img: HTMLImageElement (already loaded). maxW/maxH cap the pixel size (exam-form presets). Returns {blob, width, height, quality, scale, bytes} or {error}.
    var canvas = document.createElement('canvas');
    var ctx = canvas.getContext('2d');
    var baseW = img.naturalWidth, baseH = img.naturalHeight;
    if (maxW && baseW > maxW) { baseH = Math.round(baseH * maxW / baseW); baseW = maxW; }
    if (maxH && baseH > maxH) { baseW = Math.round(baseW * maxH / baseH); baseH = maxH; }
    var scales = planScales(baseW, baseH);
    for (var si = 0; si < scales.length; si++) {
      var scale = scales[si];
      var w = Math.max(1, Math.round(baseW * scale));
      var h = Math.max(1, Math.round(baseH * scale));
      canvas.width = w; canvas.height = h;
      ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, w, h);
      ctx.drawImage(img, 0, 0, w, h);
      var measure = function (q) {
        return new Promise(function (res) {
          canvas.toBlob(function (b) { res(b ? b.size : Infinity); }, 'image/jpeg', q);
        });
      };
      var q = await searchQuality(measure, targetBytes);
      if (q !== null) {
        var blob = await new Promise(function (res) { canvas.toBlob(res, 'image/jpeg', q); });
        return { blob: blob, width: w, height: h, quality: q, scale: scale, bytes: blob.size };
      }
      if (onProgress) onProgress(scale);
    }
    return { error: 'Even at minimum size and quality this image cannot reach the target. Smallest tried was above the target.' };
  }
  var api = { searchQuality: searchQuality, planScales: planScales, compressToTarget: compressToTarget };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQCompress = api;
})(typeof window !== 'undefined' ? window : globalThis);
"""

# ---------------------------------------------------------------- compressor
def compress_page(kb, title, desc, h1, intro, faq_extra=""):
    tpl = """<p class="lede">__INTRO__</p>
<div class="card">
<label for="file">Choose an image (JPG, PNG or WebP \u2014 HEIC is not supported in browsers)</label>
<input type="file" id="file" accept="image/jpeg,image/png,image/webp">
<div class="row">
<div><label for="target">Target size</label>
<select id="target">
<option value="100"__SEL100__>100 KB</option>
<option value="50"__SEL50__>50 KB</option>
<option value="200"__SEL200__>200 KB</option>
<option value="custom">Custom\u2026</option>
</select></div>
<div><label for="customKb">Custom target (KB)</label>
<input type="number" id="customKb" min="5" max="5000" value="__KB__"></div>
</div>
<p class="muted">Exam-form presets:</p>
<div>
<button class="sec" onclick="preset(50,200,230)">Form photo \u2014 200\u00d7230 px, \u226450 KB</button>
<button class="sec" onclick="preset(20,140,60)">Signature \u2014 140\u00d760 px, \u226420 KB</button>
</div>
<button onclick="run()">Compress image</button>
<div class="muted" id="status"></div>
<div class="result" id="out"></div>
<div class="muted" id="det"></div>
<p id="dl"></p>
</div>
<div class="note">Your image never leaves your device \u2014 compression runs entirely in your browser with the HTML canvas. Output is JPEG (PNG transparency is flattened onto white, which is what exam and government forms expect).</div>
<h2>How it works</h2>
<p>The tool binary-searches JPEG quality at full size, and only shrinks the pixel dimensions if even the lowest quality is still too big. The result is the largest file at or under your target \u2014 never above it. If a photo genuinely cannot reach the target (very detailed images at tiny targets), the tool says so instead of giving you an oversized file.</p>
<div class="faq"><h2>Frequently asked questions</h2>
<p><b>Will the compressed photo be accepted by exam forms?</b><br>Most Indian exam and government forms ask for a photo under a KB limit (often 20\u201350 KB) and sometimes a pixel size. Use the form-photo preset above \u2014 it sets both the pixels and the KB limit. Always check your form's exact rules.</p>
<p><b>Does quality suffer?</b><br>The tool keeps the highest quality that still fits your target. A photo compressed to 100 KB from a 2 MB original is visibly fine on screen and on forms; it is not meant for large prints.</p>
__FAQ_EXTRA__
</div>
__AD__
<script src="./compress.js"></script>
<script>
var img=null, imgName='photo.jpg', origBytes=0, origW=0, origH=0;
document.getElementById('file').addEventListener('change', function(e){
  var f=e.target.files[0]; if(!f) return;
  imgName=f.name.replace(/\\.[^.]+$/, '')+'.jpg'; origBytes=f.size;
  var url=URL.createObjectURL(f); var im=new Image();
  im.onload=function(){ img=im; origW=im.naturalWidth; origH=im.naturalHeight;
    document.getElementById('status').textContent='Loaded: '+f.name+' \u2014 '+origW+'\u00d7'+origH+' px, '+(origBytes/1024).toFixed(1)+' KB.'; };
  im.onerror=function(){ document.getElementById('status').textContent='Could not read that file as an image (HEIC photos are not supported in browsers \u2014 convert to JPG first).'; };
  im.src=url;
});
function preset(kb,mw,mh){ document.getElementById('target').value='custom'; document.getElementById('customKb').value=kb; window._maxW=mw; window._maxH=mh;
  document.getElementById('status').textContent='Preset: max '+mw+'\u00d7'+mh+' px, \u2264'+kb+' KB. Choose your image, then Compress.'; }
function targetBytes(){ var t=document.getElementById('target').value;
  var kb = t==='custom' ? parseFloat(document.getElementById('customKb').value) : parseFloat(t);
  return Math.round(kb*1024); }
async function run(){ if(!img){ document.getElementById('status').textContent='Choose an image first.'; return; }
  var tb=targetBytes();
  if(isNaN(tb)||tb<5120){ document.getElementById('status').textContent='Target must be at least 5 KB.'; return; }
  document.getElementById('status').textContent='Compressing\u2026';
  var r=await VQCompress.compressToTarget(img, tb, null, window._maxW||0, window._maxH||0);
  window._maxW=0; window._maxH=0;
  if(r.error){ document.getElementById('out').textContent=''; document.getElementById('det').textContent=r.error; document.getElementById('status').textContent=''; return; }
  document.getElementById('status').textContent='';
  document.getElementById('out').innerHTML=(r.bytes/1024).toFixed(1)+' KB <small>\u2014 under your '+(tb/1024).toFixed(0)+' KB target</small>';
  document.getElementById('det').textContent='Was '+(origBytes/1024).toFixed(1)+' KB at '+origW+'\u00d7'+origH+' px. Now '+r.width+'\u00d7'+r.height+' px, JPEG quality '+Math.round(r.quality*100)+'%.';
  var a=document.createElement('a'); a.href=URL.createObjectURL(r.blob); a.download=imgName;
  a.textContent='Download compressed image'; a.style.cssText='display:inline-block;margin-top:12px;font-weight:700';
  var dl=document.getElementById('dl'); dl.innerHTML=''; dl.appendChild(a);
}
</script>
"""
    body = (tpl.replace("__INTRO__", intro)
               .replace("__SEL100__", " selected" if kb == 100 else "")
               .replace("__SEL50__", " selected" if kb == 50 else "")
               .replace("__SEL200__", " selected" if kb == 200 else "")
               .replace("__KB__", str(kb))
               .replace("__FAQ_EXTRA__", faq_extra)
               .replace("__AD__", AD))
    return page(title, desc, h1, body, "/compress-image-to-%dkb/" % kb)

# ---------------------------------------------------------------- IELTS / PTE
def ielts_page():
    body = """<p class="lede">Work out your IELTS overall band from your four skill scores, convert Listening and Reading raw scores (out of 40) to bands, or plan what you need for a target band. Uses the official rounding rules.</p>
<div class="card">
<h3 style="margin-top:0">Overall band from skill scores</h3>
<div class="row">
<div><label for="l">Listening</label><select id="l"></select></div>
<div><label for="r">Reading</label><select id="r"></select></div>
<div><label for="w">Writing</label><select id="w"></select></div>
<div><label for="s">Speaking</label><select id="s"></select></div>
</div>
<button onclick="calcOverall()">Calculate overall band</button>
<div class="result" id="oout"></div>
<div class="muted" id="odet"></div>
</div>
<div class="card">
<h3 style="margin-top:0">Raw score to band (Listening &amp; Reading, out of 40)</h3>
<div class="row">
<div><label for="sec">Section</label><select id="sec">
<option value="listening">Listening</option>
<option value="academic">Academic Reading</option>
<option value="gt">General Training Reading</option>
</select></div>
<div><label for="raw">Correct answers (0\u201340)</label><input type="number" id="raw" min="0" max="40" value="30"></div>
</div>
<button onclick="calcRaw()">Convert to band</button>
<div class="result" id="rout"></div>
<div class="muted">Indicative table published by IELTS \u2014 individual test versions vary by a mark or two. Below band 4.0 there is no published conversion.</div>
</div>
<div class="card">
<h3 style="margin-top:0">Target planner \u2014 what must I score?</h3>
<p class="muted">Enter your target overall band and the three skill scores you already have. The planner tells you the minimum band you need in the fourth skill.</p>
<div class="row">
<div><label for="tgt">Target overall band</label><select id="tgt"></select></div>
<div><label for="k1">Known skill 1</label><select class="k"></select></div>
</div>
<div class="row">
<div><label for="k2">Known skill 2</label><select class="k"></select></div>
<div><label for="k3">Known skill 3</label><select class="k"></select></div>
</div>
<button onclick="calcPlan()">What do I need?</button>
<div class="result" id="pout"></div>
<div class="muted" id="pdet"></div>
</div>
<h2>How IELTS rounding works</h2>
<p>Your overall band is the average of the four skill bands, rounded to the nearest half band. An average ending in .25 rounds <b>up</b> to the next half band, and one ending in .75 rounds <b>up</b> to the next whole band. Examples: 6.5 + 6.5 + 5.0 + 7.0 = 6.25 \u2192 <b>6.5</b>; 7.0 + 7.0 + 6.5 + 6.5 = 6.75 \u2192 <b>7.0</b>; 6.5 + 6.5 + 6.5 + 6.0 = 6.375 \u2192 <b>6.5</b>.</p>
<h2>What your band means (CEFR, approximate)</h2>
<table><tr><th>Band</th><th>CEFR level</th><th>Meaning</th></tr>
<tr><td>9.0</td><td>C2</td><td>Expert user</td></tr>
<tr><td>7.0\u20138.5</td><td>C1</td><td>Good to very good user \u2014 most universities ask for 6.5\u20137.5</td></tr>
<tr><td>5.5\u20136.5</td><td>B2</td><td>Competent user \u2014 most immigration minimums sit here</td></tr>
<tr><td>4.0\u20135.0</td><td>B1</td><td>Modest user</td></tr>
<tr><td>Below 4.0</td><td>A2\u2013A1</td><td>Basic user</td></tr></table>
__AD__
<script src="./ielts.js"></script>
<script>
var BANDS=['0','0.5','1','1.5','2','2.5','3','3.5','4','4.5','5','5.5','6','6.5','7','7.5','8','8.5','9'];
function fill(id, def){ var el=document.getElementById(id);
  el.innerHTML=BANDS.map(function(b){ return '<option'+(b===def?' selected':'')+'>'+b+'</option>'; }).join(''); }
['l','r','w','s'].forEach(function(id){ fill(id,'7'); });
fill('tgt','7');
Array.prototype.forEach.call(document.querySelectorAll('.k'), function(el){ fill.call(null, el.id, '7'); });
function calcOverall(){ var v=['l','r','w','s'].map(function(id){ return parseFloat(document.getElementById(id).value); });
  var b=VQIELTS.overallBand(v[0],v[1],v[2],v[3]);
  var avg=((v[0]+v[1]+v[2]+v[3])/4).toFixed(3);
  document.getElementById('oout').textContent='Overall band '+b.toFixed(1);
  document.getElementById('odet').textContent='Average '+avg+' \u2192 rounded to '+b.toFixed(1)+' (official rounding). CEFR level: '+VQIELTS.cefr(b)+'.'; }
function calcRaw(){ var sec=document.getElementById('sec').value;
  var raw=parseInt(document.getElementById('raw').value,10);
  var b=VQIELTS.rawToBand(sec,raw);
  document.getElementById('rout').textContent = b===null ? 'Below band 4.0 \u2014 no published conversion for '+raw+'/40.' : 'Band '+b.toFixed(1)+' (indicative)'; }
function calcPlan(){ var tgt=parseFloat(document.getElementById('tgt').value);
  var k=Array.prototype.map.call(document.querySelectorAll('.k'), function(e){ return parseFloat(e.value); });
  var need=VQIELTS.requiredFourth(tgt,k);
  document.getElementById('pout').textContent = need===null ? 'Not possible \u2014 even a 9.0 in the fourth skill cannot reach '+tgt.toFixed(1)+'.' : 'You need at least '+need.toFixed(1)+' in the fourth skill.';
  document.getElementById('pdet').textContent = need===null ? 'Raise one of your known scores, or lower the target.' : 'With '+k.join(', ')+' and '+need.toFixed(1)+', your overall reaches '+tgt.toFixed(1)+'.'; }
calcOverall();
</script>
"""
    return page("IELTS Band Score Calculator \u2014 Overall, Raw Score & Target Planner",
        "Free IELTS band score calculator: overall band from your four skills with official rounding, Listening/Reading raw score (out of 40) to band, and a target planner. Works in your browser.",
        "IELTS Band Score Calculator", body, "/ielts-band-score-calculator/")

def pte_page():
    body = """<p class="lede">Work out your PTE Academic overall score from your four communicative skills. PTE scores each skill from 10 to 90; the overall score is the average of the four, reported as a whole number.</p>
<div class="card">
<div class="row">
<div><label for="pl">Listening (10\u201390)</label><input type="number" id="pl" min="10" max="90" value="70"></div>
<div><label for="pr">Reading (10\u201390)</label><input type="number" id="pr" min="10" max="90" value="65"></div>
</div>
<div class="row">
<div><label for="pw">Writing (10\u201390)</label><input type="number" id="pw" min="10" max="90" value="68"></div>
<div><label for="ps">Speaking (10\u201390)</label><input type="number" id="ps" min="10" max="90" value="72"></div>
</div>
<button onclick="calc()">Calculate overall score</button>
<div class="result" id="out"></div>
<div class="muted" id="det"></div>
</div>
<div class="note">PTE does not publish its exact internal rounding, so this calculator uses the standard approximation: the mean of the four communicative skills, rounded to the nearest whole number. Treat the result as an estimate of what your score report will show.</div>
<h2>What the score means</h2>
<table><tr><th>Overall</th><th>Roughly</th></tr>
<tr><td>79\u201390</td><td>Very high \u2014 20 points for Australian PR; top university requirements</td></tr>
<tr><td>65\u201378</td><td>Competent \u2014 most university and visa requirements sit here</td></tr>
<tr><td>50\u201364</td><td>Moderate \u2014 many diploma and work-visa minimums</td></tr>
<tr><td>36\u201349</td><td>Basic \u2014 below most visa thresholds</td></tr>
<tr><td>10\u201335</td><td>Low \u2014 well below requirements</td></tr></table>
<script>
function calc(){ var v=['pl','pr','pw','ps'].map(function(id){ return parseFloat(document.getElementById(id).value); });
  if(v.some(function(x){ return isNaN(x)||x<10||x>90; })){ document.getElementById('out').textContent='Enter four scores between 10 and 90.'; return; }
  var avg=(v[0]+v[1]+v[2]+v[3])/4; var ov=Math.round(avg);
  document.getElementById('out').textContent='Overall score '+ov;
  document.getElementById('det').textContent='Average of the four skills: '+avg.toFixed(1)+' \u2192 '+ov+'.'; }
calc();
</script>
"""
    return page("PTE Band Score Calculator \u2014 Overall Score from 4 Skills",
        "Free PTE Academic score calculator: enter Listening, Reading, Writing and Speaking (10\u201390) to get your overall score. Works in your browser.",
        "PTE Score Calculator", body, "/pte-band-score-calculator/")

# ---------------------------------------------------------------- main
def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def main():
    os.makedirs(OUT, exist_ok=True)
    write("student-tools/cgpa.js", CGPA_JS)
    write("student-tools/index.html", hub_page())
    for u in UNIVERSITIES:
        write("student-tools/%s-cgpa-to-percentage/index.html" % u["slug"], uni_page(u))
    write("student-tools/sgpa-calculator/index.html", sgpa_page())
    write("student-tools/attendance-calculator/index.html", attendance_page())
    for kb, title, desc, h1, intro in [
        (100, "Compress Image to 100KB \u2014 Free Online Photo Compressor",
         "Compress any image to exactly 100KB free, in your browser. JPG, PNG, WebP in \u2014 a file at or under 100KB out. Perfect for exam and government forms.",
         "Compress Image to 100KB",
         "Every Indian exam and government form wants your photo under a KB limit \u2014 usually 100KB, 50KB or 20KB. This tool shrinks your photo to exactly that size, in your browser, without uploading it anywhere. Pick a target, get a file at or under it."),
        (50, "Compress Image to 50KB \u2014 Free Online Photo Compressor",
         "Compress any image to exactly 50KB free, in your browser. The size most exam forms demand for photos and signatures. JPG, PNG, WebP in \u2014 a file at or under 50KB out.",
         "Compress Image to 50KB",
         "Most exam forms (GATE, UPSC, railways, banking) demand a photo under 50KB \u2014 and a signature under 20KB. This tool compresses your photo to exactly 50KB or less, in your browser, without uploading it anywhere. Use the form-photo and signature presets for the exact pixel sizes forms ask for."),
        (200, "Compress Image to 200KB \u2014 Free Online Photo Compressor",
         "Compress any image to exactly 200KB free, in your browser. For portals and job sites that cap uploads at 200KB. JPG, PNG, WebP in \u2014 a file at or under 200KB out.",
         "Compress Image to 200KB",
         "Job portals, college admission sites and document uploads often cap photos at 200KB. This tool shrinks your photo to 200KB or less, in your browser, without uploading it anywhere."),
    ]:
        write("compress-image-to-%dkb/index.html" % kb, compress_page(kb, title, desc, h1, intro))
        write("compress-image-to-%dkb/compress.js" % kb, COMPRESS_JS)
    write("ielts-band-score-calculator/index.html", ielts_page())
    write("ielts-band-score-calculator/ielts.js", IELTS_JS)
    write("pte-band-score-calculator/index.html", pte_page())
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("# vq-niche-tools\n\nFree client-side tools, $0 running cost, no uploads, no keys.\n\n- `student-tools/` \u2014 CGPA to percentage hub (15 university pages, each with its official formula), SGPA calculator, attendance calculator.\n- `compress-image-to-100kb/`, `compress-image-to-50kb/`, `compress-image-to-200kb/` \u2014 exact-KB image compression (canvas binary search, output at or under target).\n- `ielts-band-score-calculator/` \u2014 overall band (official rounding), raw-score to band tables, target planner, CEFR.\n- `pte-band-score-calculator/` \u2014 PTE Academic overall from the four skills (mean, rounded).\n\nAdSense publisher: %s (reused from the main site; slot on every page).\nFormulas verified 26 Nov 2026 (see build.py header). Build: `python3 build.py`.\n" % ADSENSE)
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print("built %d files in %s" % (n, OUT))

if __name__ == "__main__":
    main()
