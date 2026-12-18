"""Pull the Maternal and Infant Health Assessment (MIHA) Data Snapshots for the PHIL dashboard.

Writes data/out/miha.json for the MIHA section of the Maternal and Early Childhood Behavioral Health page.
Source: California Department of Public Health (CDPH), Maternal, Child and Adolescent Health Division,
MIHA Data Snapshots, one CSV of every indicator for the state, the nine MIHA regions, and the 35 counties
with the most births: https://www.cdph.ca.gov/documents/cfh/dmcah/miha/mihasnapshotsdata.csv
Dashboard page: https://www.cdph.ca.gov/cfh/dmcah/miha/data-snapshots-dashboard/

Rules followed here:
- Newest period the file publishes (three-year aggregate), total population rows only.
- Demographic distribution rows (topic area "Demographics") and the "Total row" are left out.
- Values, 95 percent confidence intervals, CDPH's reliability annotation, the two-of-three-years flag,
  and CDPH's own test against the remainder of California are written exactly as published.
  PHIL calculates nothing.
- Counties without a county estimate are shown the estimate for their MIHA region. Region membership is
  CDPH's published definition (About the Data: Maternal Mental Health, CDPH, April 2026:
  https://www.cdph.ca.gov/documents/cfh/dmcah/surveillance/data-dashboards/about-the-data-maternal-mental-health.pdf).
"""
import csv, io, urllib.request
from chhs_common import CTX, COUNTIES, write

SRC = "https://www.cdph.ca.gov/documents/cfh/dmcah/miha/mihasnapshotsdata.csv"
PAGE = "https://www.cdph.ca.gov/cfh/dmcah/miha/data-snapshots-dashboard/"
HOME = "https://www.cdph.ca.gov/cfh/dmcah/miha/"
INSTRUCTIONS = "https://www.cdph.ca.gov/cfh/dmcah/miha/dashboard-instructions/"
METHODS = "https://www.cdph.ca.gov/cfh/dmcah/miha/methods/"

# CDPH's nine MIHA regions, for the dashboard counties that have no county estimate.
REGION = {
    "North/Mountain Region": ["Alpine", "Amador", "Butte", "Calaveras", "Colusa", "Del Norte", "Glenn", "Humboldt",
                              "Inyo", "Lake", "Lassen", "Mariposa", "Mendocino", "Modoc", "Mono", "Nevada", "Plumas",
                              "Shasta", "Sierra", "Siskiyou", "Tehama", "Trinity", "Tuolumne"],
    "Greater Sacramento Region": ["El Dorado", "Placer", "Sacramento", "Sutter", "Yolo", "Yuba"],
    "San Francisco Bay Area": ["Alameda", "Contra Costa", "Marin", "Napa", "San Francisco", "San Mateo",
                               "Santa Clara", "Solano", "Sonoma"],
    "Southeastern California": ["Imperial", "Riverside", "San Bernardino"],
    "Los Angeles County/Region": ["Los Angeles"],
}
SKIP_TOPICS = {"Demographics", "Total"}
SIG = {"Higher than the rest of California": "higher", "Lower than the rest of California": "lower",
       "No statistical difference": "same"}


def num(v):
    v = (v or "").strip().replace(",", "")
    try:
        return float(v)
    except ValueError:
        return None


def main():
    with urllib.request.urlopen(SRC, context=CTX, timeout=300) as r:
        text = r.read().decode("utf-8-sig", errors="replace")
    rows = [{(k or "").strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(io.StringIO(text))]
    if not rows or "Indicator Name" not in rows[0]:
        raise SystemExit("MIHA file shape changed: no Indicator Name column")
    period = max({r["Year"] for r in rows}, key=lambda y: (int(y[-4:]), int(y[:4])))
    rows = [r for r in rows if r["Year"] == period and r["Subcategory"] == "Total Population"
            and r["Topic Area"] not in SKIP_TOPICS]
    have = {r["Geography"] for r in rows}

    geo = {}
    for c in COUNTIES:
        if c in have:
            geo[c] = {"type": "county", "name": c + " County"}
        else:
            reg = next((k for k, v in REGION.items() if c in v), None)
            if not reg or reg not in have:
                raise SystemExit(f"No MIHA estimate found for {c} County")
            geo[c] = {"type": "region", "name": reg, "region_counties": len(REGION[reg])}
    keep = {"California"} | {g["name"].replace(" County", "") if g["type"] == "county" else g["name"] for g in geo.values()}

    topics, index = [], {}
    for r in rows:
        if r["Geography"] not in keep:
            continue
        t = r["Topic Area"]
        if t not in index:
            index[t] = {"name": t, "measures": [], "_m": {}}
            topics.append(index[t])
        T = index[t]
        name, sub = r["Indicator Name"], r["Topic Area (Detailed)"]
        key = (sub, name)
        if key not in T["_m"]:
            T["_m"][key] = {"label": name, "group": sub, "values": {}}
            T["measures"].append(T["_m"][key])
        val = {"p": num(r["Percent"]), "lo": num(r["Lower 95% CI"]), "hi": num(r["Upper 95% CI"])}
        # Flags are written only when CDPH sets them, to keep the page small.
        if r.get("Annotation") == "Yes": val["caution"] = True
        if r.get("Uses 2 Years of Data") == "Yes": val["two_years"] = True
        if r.get("Change in Definition") == "Yes": val["def_change"] = True
        sig = SIG.get(r.get("Significant Difference from Remainder of CA", ""))
        if sig: val["sig"] = sig
        T["_m"][key]["values"][r["Geography"]] = val
    for T in topics:
        T.pop("_m")
        # Where CDPH uses one indicator name under several detailed topics (Medi-Cal, Private, Other, Uninsured
        # under each health insurance period), the label carries the detailed topic, in CDPH's own words.
        seen = {}
        for m in T["measures"]:
            seen[m["label"]] = seen.get(m["label"], 0) + 1
        for m in T["measures"]:
            if seen[m["label"]] > 1:
                m["label"] = m["group"] + ": " + m["label"]
    # Mental health first, then CDPH's own order. Within mental health, measures follow the path from
    # screening to symptoms to perceived need to receipt of care.
    topics.sort(key=lambda T: 0 if T["name"] == "Mental Health" else 1)
    MH_ORDER = ["Screened for mental health conditions, prenatal", "Screened for mental health conditions, postpartum",
                "Screened for mental health conditions, prenatal or postpartum", "Depression before pregnancy",
                "Prenatal depression symptoms", "Prenatal anxiety symptoms", "Postpartum depression symptoms",
                "Postpartum anxiety symptoms", "Anxiety or depression symptoms, prenatal or postpartum",
                "Perceived need for mental health care", "Receipt of mental health care when needed"]
    for T in topics:
        if T["name"] == "Mental Health":
            T["measures"].sort(key=lambda m: MH_ORDER.index(m["label"]) if m["label"] in MH_ORDER else len(MH_ORDER))
    n = sum(len(T["measures"]) for T in topics)
    write("miha", {
        "key": "miha", "period": period.replace("-", " to "), "source_url": SRC, "page_url": PAGE,
        "methods_url": METHODS, "home_url": HOME, "instructions_url": INSTRUCTIONS, "geo": geo, "topics": topics,
        "note": "Self-reported survey of people with a recent live birth in California, conducted by CDPH with the "
                "University of California, San Francisco (UCSF) Center for Health Equity. Three-year aggregated "
                "estimates with 95 percent confidence intervals, as published by CDPH.",
    })
    print(f"MIHA {period}: {len(topics)} topic areas, {n} measures, geographies: {sorted(keep)}")


if __name__ == "__main__":
    main()
