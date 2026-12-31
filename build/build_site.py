"""Build the standalone dashboard page: public/index.html plus runtime and images.
Reads data/out/*.json (indicators), data/out/hpi_page.json and hpi_geo/ (Healthy Places Index), data/out/ecm_tab.json, data/manual/resources.json, data/manual/actions.json."""
import os, json, shutil, subprocess, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
subprocess.check_call([sys.executable, os.path.join(HERE, "build_inddata.py")])
ind = open(os.path.join(HERE, "inddata.json")).read()
tab = json.load(open(os.path.join(ROOT, "data", "out", "ecm_tab.json")))
res = json.load(open(os.path.join(ROOT, "data", "manual", "resources.json"))); res.pop("_about", None)
act = json.load(open(os.path.join(ROOT, "data", "manual", "actions.json"))); act.pop("_about", None)
strata = json.load(open(os.path.join(ROOT, "data", "out", "strata.json")))
def _nice(d): return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")
def _next_refresh(today):
    for y in (today.year, today.year + 1):
        for mth in (2, 5, 8, 11):
            d = datetime.date(y, mth, 15)
            if d > today: return d
rf = json.load(open(os.path.join(ROOT, "data", "out", "_refresh.json"))) if os.path.exists(os.path.join(ROOT, "data", "out", "_refresh.json")) else {"refreshed": datetime.date.today().isoformat()}
rdate = datetime.date.fromisoformat(rf["refreshed"])
refresh_line = "Data last refreshed " + _nice(rdate) + ". Next scheduled refresh: " + _nice(_next_refresh(datetime.date.today())) + "."
mcp = json.load(open(os.path.join(ROOT, "data", "out", "mcp_plans.json")))
bhinfo = json.load(open(os.path.join(ROOT, "data", "out", "bhPlanInfo.json")))
miha_path = os.path.join(ROOT, "data", "out", "miha.json")
miha = json.load(open(miha_path)) if os.path.exists(miha_path) else {"topics": [], "geo": {}}
edu_path = os.path.join(ROOT, "data", "out", "edudist.json")
edud = json.load(open(edu_path)) if os.path.exists(edu_path) else {"districts": {}, "cards": []}
def load_tk():
    tk = json.load(open(os.path.join(ROOT, "data", "manual", "toolkit.json"))); ph = json.load(open(os.path.join(ROOT, "data", "manual", "toolkit_phases.json")))
    return {"calendar": sorted(tk["calendar"], key=lambda x: x["sort"]), "moves": tk["moves"], "phases": ph["phases"], "fit": ph["fit"], "howto": ph["howto"], "after": ph["after"], "support": ph["support"]}
tkd = load_tk()
pguide = json.load(open(os.path.join(ROOT, "data", "manual", "profile_guide.json"))); pguide.pop("_about", None)
hpi_path = os.path.join(ROOT, "data", "out", "hpi_page.json")
hpip = json.load(open(hpi_path)) if os.path.exists(hpi_path) else {"cite": "", "pulled": "", "domains": [], "ind": {}}
tpl = open(os.path.join(ROOT, "site", "template.html")).read()
J = lambda o: json.dumps(o, separators=(",", ":"))
page = (tpl.replace("__INDD__", ind).replace("__ECM_USE__", J(tab["ECM_USE"])).replace("__ECMD_PUB__", J(tab["ECMD_PUB"]))
        .replace("__ECMD__", J(tab["ECMD"])).replace("__MCP_PLANS__", J(mcp)).replace("__RES__", J(res)).replace("__ACT__", J(act)).replace("__STRATA__", J(strata)).replace("__BHSA_INFO__", J(bhinfo)).replace("__TK__", J(tkd)).replace("__PGUIDE__", J(pguide)).replace("__HPI__", J(hpip)).replace("__MIHA__", J(miha)).replace("__EDUDIST__", J(edud)).replace("__REFRESH_LINE__", refresh_line).replace("__BUILD_DATE__", datetime.date.today().isoformat()))
for ph in ["__INDD__", "__ECM_USE__", "__ECMD_PUB__", "__ECMD__", "__RES__", "__ACT__", "__STRATA__", "__MCP_PLANS__", "__BHSA_INFO__", "__TK__", "__PGUIDE__", "__HPI__", "__MIHA__", "__EDUDIST__", "__REFRESH_LINE__"]:
    assert ph not in page, ph
if "–" in page or "—" in page:
    raise SystemExit("dash character found in page")
pub = os.path.join(ROOT, "public")
os.makedirs(os.path.join(pub, "assets"), exist_ok=True)
open(os.path.join(pub, "index.html"), "w").write(page)
shutil.copy(os.path.join(ROOT, "site", "runtime.js"), os.path.join(pub, "runtime.js"))
shutil.copy(os.path.join(ROOT, "site", "docx.umd.js"), os.path.join(pub, "docx.umd.js"))
for f in os.listdir(os.path.join(ROOT, "site", "assets")):
    shutil.copy(os.path.join(ROOT, "site", "assets", f), os.path.join(pub, "assets", f))
geo = os.path.join(ROOT, "data", "out", "hpi_geo")
if os.path.isdir(geo):
    os.makedirs(os.path.join(pub, "hpi"), exist_ok=True)
    for f in os.listdir(geo): shutil.copy(os.path.join(geo, f), os.path.join(pub, "hpi", f))
open(os.path.join(pub, ".nojekyll"), "w").write("")
cname = os.path.join(ROOT, "site", "CNAME")
if os.path.exists(cname): shutil.copy(cname, os.path.join(pub, "CNAME"))
print("built public/index.html", len(page), "bytes")
