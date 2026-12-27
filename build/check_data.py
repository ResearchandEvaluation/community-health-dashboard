"""Checks the pulled data before the site is built. Exits nonzero on a problem.
- every expected indicator file exists and has all dashboard counties
- no measure is entirely empty
- no data period is OLDER than the version committed in git (a source going backwards means a pull broke)
"""
import os, json, glob, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "data", "out")
COUNTIES = ["Butte","Colusa","Del Norte","Glenn","Humboldt","Lake","Mendocino","Shasta","Tehama","Trinity","Siskiyou","Sierra","Lassen","Modoc","Plumas","Nevada","Los Angeles","San Bernardino","Sonoma","Marin","Sutter","Napa","Yolo","Solano","Placer","Yuba","Alameda"]
EXPECTED = ["hdmort","strokemort","places","placesRisk","placesBPmed","placesSocial","placesMH","placesAlc","placesSupport","placesHousing","placesAccess","od","pqiCardiac","pqiAll","pqiKids","hpsaPC","hpsaMH","acsPov","acsChild","acsYoung","medical","medicalKids","suicide","births","smhs05","smhsYouth","bhHousing","hdis","cdeAbs","cdeHomeless","ecm","ecm_tab","chdmort","diabmort","infmort","lbw","prenatal","firearm","homicide","mvc","bhPerf","bhPlan","bhPen","wic","asthmaED","acsHousing","acsVehicle","acsBroadband","acsDisability","acsLanguage","mcp_plans","strata","cdeGrad","jailRate","chrProviders","acsUnins6","opioidED","placesActivity","placesScreen","chrFood","chrActive","chrLunch","chrPrevent","chrDentists","chrJobs","chrAir","chrReading","chrChildMort","bhPlanInfo","hpiCardio","hpiEarly","hpiYouth","hpiHousing","placesHeart","placesChronic","placesChol","pqiChronic","clrdmort","cancermort","livermort","alzmort","cdeReady","cdeCollege","cdeCollegeWhere","cdeSusp","cdeRfep","cdeTK","cdeTeach","cdeTest","acsPre","acsAttain","acsEarnEd","cancertypes","sti","hiv"]
# Counties waiting on a source that is down. Remove an entry once its values are in.
PENDING = {"cdeTest": ["Lassen","Modoc","Plumas","Nevada","Yolo","Solano","Placer","Yuba"]}
problems = []
if not os.path.exists(os.path.join(OUT, "hpi_page.json")): problems.append("hpi_page: file missing")
# MIHA (Maternal and Infant Health Assessment): every dashboard county maps to a published county or regional estimate,
# the California column is present, and the survey period never goes backwards.
# Education district file (C2C Student Pathways and the College/Career Indicator): every card present, every county mapped.
_ef = os.path.join(OUT, "edudist.json")
if not os.path.exists(_ef): problems.append("edudist: file missing")
else:
    _e = json.load(open(_ef))
    _ids = {c["id"] for c in _e.get("cards", [])}
    for _id in ("cci", "c2c_enroll", "c2c_award", "c2c_time", "c2c_work", "c2c_wage"):
        if _id not in _ids: problems.append(f"edudist: card {_id} missing")
    for _c in COUNTIES:
        if not _e.get("districts", {}).get(_c): problems.append(f"edudist: no districts for {_c}")
_mf = os.path.join(OUT, "miha.json")
if not os.path.exists(_mf): problems.append("miha: file missing")
else:
    _m = json.load(open(_mf))
    _n = sum(len(t["measures"]) for t in _m.get("topics", []))
    if _n < 60: problems.append(f"miha: only {_n} measures")
    for _c in COUNTIES:
        _g = _m.get("geo", {}).get(_c)
        if not _g: problems.append(f"miha: no geography for {_c}"); continue
        _k = _c if _g["type"] == "county" else _g["name"]
        if not any(isinstance(mm["values"].get(_k, {}).get("p"), (int, float)) for t in _m["topics"] for mm in t["measures"]):
            problems.append(f"miha: no values for {_c} ({_k})")
    if not all("California" in mm["values"] for t in _m["topics"] for mm in t["measures"]): problems.append("miha: California missing for a measure")
    try:
        _old = json.loads(subprocess.check_output(["git", "show", "HEAD:data/out/miha.json"], cwd=ROOT, stderr=subprocess.DEVNULL))
        if int(_old["period"][-4:]) > int(_m["period"][-4:]): problems.append("miha: period older than committed")
    except Exception: pass
def committed(path):
    try:
        return json.loads(subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT, stderr=subprocess.DEVNULL))
    except Exception: return None
for key in EXPECTED:
    f = os.path.join(OUT, key + ".json")
    if not os.path.exists(f): problems.append(f"{key}: file missing"); continue
    d = json.load(open(f))
    if key == "mcp_plans":
        if len([c for c in d if c != "month"]) != len(COUNTIES): problems.append("mcp_plans: county count")
        continue
    if key == "bhPlanInfo":
        if [c for c in COUNTIES if c not in d.get("info", {})]: problems.append("bhPlanInfo: missing counties")
        continue
    if key == "strata":
        if len(d["measures"]) < 5: problems.append("strata: fewer than 5 measures")
        for m in d["measures"]:
            for dm in m["dims"]:
                for g in dm["groups"]:
                    if [c for c in COUNTIES if c not in g["county"]]: problems.append(f"strata {m['id']}: missing counties")
        continue
    if key == "ecm_tab":
        if len(d["ECMD"]["counties"]) != len(COUNTIES): problems.append("ecm_tab: county count")
        continue
    old = committed(f"data/out/{key}.json")
    for i, m in enumerate(d["measures"]):
        missing = [c for c in COUNTIES if c not in m["values"] and c not in PENDING.get(key, [])]
        if missing: problems.append(f"{key}[{i}]: missing counties {missing}")
        if all(v is None for v in m["values"].values()): problems.append(f"{key}[{i}]: all values empty")
        codes = [c for c, v in m["values"].items() if isinstance(v, (int, float)) and v <= -100000000]
        if codes: problems.append(f"{key}[{i}]: Census Bureau code in place of a value for {codes}")
        if old and i < len(old["measures"]):
            op, np_ = str(old["measures"][i].get("period") or ""), str(m.get("period") or "")
            if op and np_ and np_ < op and op[:4].isdigit() and np_[:4].isdigit(): problems.append(f"{key}[{i}]: period went backwards {op} -> {np_}")
if problems:
    print("DATA CHECK FAILED"); [print("  " + p) for p in problems]; sys.exit(1)
print("data check ok:", len(EXPECTED), "files")
