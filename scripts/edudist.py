"""School district data for the Education and Career Pathways page (data/out/edudist.json).

Sources
  California Cradle-to-Career Data System (C2C), Student Pathways dataset
    https://c2c.ca.gov/query-builder-student-pathways-dataset/  (CSV files; links are read from that page each run,
    because C2C names each file with its academic year)
    Files: enrollment, award type, degree time, wages enrolled, wages postgrad. Rows used: school districts
    (DISTRICT_TYPE School District) and the statewide row (DISTRICT_TYPE All), DEMO_CATEGORY All, STUDENT_POPULATION All.
  California School Dashboard College/Career Indicator (CCI), CDE
    https://www.cde.ca.gov/ta/ac/cm/ccidatafiles.asp  (ccidownloadYYYY.txt; district records rtype D, state record
    rtype X, student group ALL). currstatus and priorstatus are the published percent of graduates placed in the
    Prepared level for the current and prior year.

Districts are matched to counties by the first two digits of the seven-digit district code (the county code).
Every value is published by C2C or CDE. Blank values are groups C2C or CDE does not publish (C2C withholds groups of
10 or fewer students). PHIL adds no county totals."""
import csv, datetime, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cde

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "out")
C2C_PAGE = "https://c2c.ca.gov/query-builder-student-pathways-dataset/"
C2C_HOME = "https://c2c.ca.gov/cradle-to-career-dashboards/"
C2C_DOCS = "https://c2c.ca.gov/wp-content/uploads/2026/04/Query-Builder-Documentation.pdf"
C2C_FILES = {"enroll": "enrollment_data_detail", "award": "award_type_data_detail", "time": "degreetime_data_detail",
             "work": "wages_enrolled_data_detail", "wage": "wages_postgrad_data_detail"}
FALLBACK = {"enroll": "https://c2c.ca.gov/wp-content/uploads/2026/04/enrollment_data_detail_23-24AY.csv",
            "award": "https://c2c.ca.gov/wp-content/uploads/2026/04/award_type_data_detail_23-24AY.csv",
            "time": "https://c2c.ca.gov/wp-content/uploads/2026/04/degreetime_data_detail_23-24.csv",
            "work": "https://c2c.ca.gov/wp-content/uploads/2026/04/wages_enrolled_data_detail_23-24AY.csv",
            "wage": "https://c2c.ca.gov/wp-content/uploads/2026/04/wages_postgrad_data_detail_23-24AY.csv"}
CCI_BASE = "https://www3.cde.ca.gov/researchfiles/cadashboard/"
CCI_PAGE = "https://www.cde.ca.gov/ta/ac/cm/ccidatafiles.asp"
CODES = set(cde.COUNTIES.values())
INV = {v: k for k, v in cde.COUNTIES.items()}
AWARDS = [("Community College Certificate", "cert", "Community college certificate"),
          ("Associate Degree", "assoc", "Associate degree"),
          ("Bachelor's Degree - Transferred", "ba_transfer", "Bachelor's degree, after transferring from a community college"),
          ("Bachelor's Degree - Did Not Transfer", "ba_direct", "Bachelor's degree, without transferring")]
COLLEGES = [("CA Public 2-Year College", "two", "Community colleges"), ("CA Public 4-Year College", "four", "Public universities (UC and CSU)")]


def c2c_urls():
    urls = dict(FALLBACK)
    try:
        html = cde.get(C2C_PAGE).text
        for k, stem in C2C_FILES.items():
            found = sorted(set(re.findall(r'https?://[^"\']+/' + stem + r'[^"\'/]*\.csv', html)))
            if found:
                urls[k] = found[-1]
    except Exception as e:  # keep the last known file names if the page cannot be read
        print("C2C page not read:", e)
    return urls


def c2c_rows(url):
    txt = cde.get(url).content.decode("utf-8-sig", errors="replace")
    for r in csv.DictReader(io.StringIO(txt)):
        if r.get("DEMO_CATEGORY") != "All" or r.get("STUDENT_POPULATION") != "All":
            continue
        t = r.get("DISTRICT_TYPE")
        if t == "All":
            yield "state", r
        elif t == "School District" and (r.get("DISTRICT_CODE") or "")[:2] in CODES:
            yield r["DISTRICT_CODE"], r


def val(x):
    x = (x or "").strip().replace(",", "")
    if x == "":
        return None
    f = float(x)
    return int(f) if f.is_integer() else f


def build_series(rows, year_col, opt_of, value_of):
    """rows: [(code or 'state', row)]. Returns {option: {years, state, d}} with values per year (oldest first)."""
    years = sorted({r[year_col] for _, r in rows})
    out = {}
    for code, r in rows:
        for opt, v in value_of(r, opt_of(r)):
            if opt is None:
                continue
            s = out.setdefault(opt, {"years": years, "state": [None] * len(years), "d": {}})
            i = years.index(r[year_col])
            if code == "state":
                s["state"][i] = v
            else:
                s["d"].setdefault(code, [None] * len(years))[i] = v
    return out


def label_year(y):
    return y.replace("-20", "-", 1) if re.match(r"\d{4}-\d{4}$", y) else y


def main():
    names = {}
    urls = c2c_urls()
    data = {k: list(c2c_rows(u)) for k, u in urls.items()}
    for k, rows in data.items():
        for code, r in rows:
            if code != "state":
                names[code] = r["DISTRICT_NAME"]
    cards = []
    note_c2c = ("California Cradle-to-Career Data System (C2C) Student Pathways data for students who graduated from the "
                "district's public high schools. C2C withholds values for groups of 10 or fewer students. "
                "Districts with no published value are listed as not published by C2C.")

    # First-time college enrollment: DENOMINATOR on the All-students row is the number of first-time enrollees.
    s = build_series(data["enroll"], "ENROLL_YEAR",
                     lambda r: {"All": "all", "CA Public 2-Year College": "two", "CA Public 4-Year College": "four"}.get(r["INSTITUTION_TYPE"]),
                     lambda r, o: [(o, val(r["DENOMINATOR"]))])
    cards.append({"id": "c2c_enroll", "stage": "College Enrollment", "title": "First-Time College Students from Each District",
                  "label": "Graduates of the district's high schools who enrolled in a California public college for the first time",
                  "unit": "count", "compare": False, "src": "C2C", "url": urls["enroll"],
                  "dims": [{"id": "type", "label": "College type", "options": [["all", "All public colleges"], ["two", "Community colleges"], ["four", "Public universities (UC and CSU)"]]}],
                  "series": s, "note": note_c2c + " Counts cover California public colleges only."})

    # Degrees and certificates earned: NUMERATOR by award type, DENOMINATOR is all awards.
    def award_vals(r, o):
        res = [(o, val(r["NUMERATOR"]))]
        if r["AWARD_CATEGORY"] == AWARDS[0][0]:
            res.append(("all", val(r["DENOMINATOR"])))
        return res
    s = build_series(data["award"], "AWARD_YEAR", lambda r: dict((a, b) for a, b, _ in AWARDS).get(r["AWARD_CATEGORY"]), award_vals)
    cards.append({"id": "c2c_award", "stage": "College Completion", "title": "Degrees and Certificates Earned",
                  "label": "Degrees and certificates California public colleges awarded to graduates of the district's high schools",
                  "unit": "count", "compare": False, "src": "C2C", "url": urls["award"],
                  "dims": [{"id": "award", "label": "Award", "options": [["all", "All degrees and certificates"]] + [[b, c] for _, b, c in AWARDS]}],
                  "series": s, "note": note_c2c + " Counts are awards made in the award year."})

    # Median years to a degree or certificate.
    s = build_series(data["time"], "AWARD_YEAR", lambda r: dict((a, b) for a, b, _ in AWARDS).get(r["AWARD_CATEGORY"]),
                     lambda r, o: [(o, val(r["MEDIAN_YEAR"]))])
    cards.append({"id": "c2c_time", "stage": "College Completion", "title": "Time to Finish a Degree or Certificate",
                  "label": "Median years from first enrolling at the awarding college to earning the award",
                  "unit": "years", "compare": True, "src": "C2C", "url": urls["time"],
                  "dims": [{"id": "award", "label": "Award", "options": [[b, c] for _, b, c in AWARDS]}],
                  "series": s, "note": note_c2c + " C2C publishes medians as whole years."})

    # Working while enrolled.
    def work_vals(r, o):
        return [((o + "|pct") if o else None, val(r["PERCENT_WORKING"])), ((o + "|wage") if o else None, val(r["MEDIAN_ANNUAL_WAGE"]))]
    s = build_series(data["work"], "ACADEMIC_YEAR", lambda r: dict((a, b) for a, b, _ in COLLEGES).get(r["INSTITUTION_TYPE"]), work_vals)
    cards.append({"id": "c2c_work", "stage": "Work and Earnings", "title": "College Students Working While Enrolled",
                  "label": "Graduates of the district's high schools enrolled in a California public college who worked during the year",
                  "unit": {"pct": "percent", "wage": "dollars"}, "compare": True, "src": "C2C", "url": urls["work"],
                  "dims": [{"id": "type", "label": "College type", "options": [[b, c] for _, b, c in COLLEGES]},
                           {"id": "measure", "label": "Measure", "options": [["pct", "Percent working"], ["wage", "Median annual wage"]]}],
                  "series": s, "note": note_c2c + " Working means W-2 wages in at least 3 of the 4 quarters of the year. The median wage includes students with wages in all four quarters, adjusted for inflation."})

    # Wages after graduation, 1 to 5 years.
    def wage_vals(r, o):
        return [((o + "|" + str(i)) if o else None, val(r[str(i)])) for i in range(1, 6)]
    s = build_series(data["wage"], "ACADEMIC_YEAR", lambda r: dict((a, b) for a, b, _ in AWARDS).get(r["AWARD_CATEGORY"]), wage_vals)
    cards.append({"id": "c2c_wage", "stage": "Work and Earnings", "title": "Earnings after College",
                  "label": "Median annual wages of the district's graduates who earned a degree or certificate and work in California",
                  "unit": "dollars", "compare": True, "src": "C2C", "url": urls["wage"], "zero_note": True,
                  "dims": [{"id": "award", "label": "Award", "options": [[b, c] for _, b, c in AWARDS]},
                           {"id": "after", "label": "Years after graduation", "options": [[str(i), f"{i} year" + ("s" if i > 1 else "")] for i in range(1, 6)]}],
                  "series": s, "note": note_c2c + " Years in the chart are the year the group graduated. Wages include graduates with earnings in all four quarters, adjusted for inflation. C2C lists 0 for some district groups; the page shows those as C2C lists them."})

    # College/Career Indicator, newest file available.
    cci = None
    for y in range(datetime.date.today().year + 1, 2022, -1):
        try:
            cci = (y, cde.get(CCI_BASE + f"ccidownload{y}.txt").content.decode("utf-8-sig", errors="replace"))
            break
        except Exception:
            continue
    y, txt = cci
    years = [f"{y - 2}-{str(y - 1)[2:]}", f"{y - 1}-{str(y)[2:]}"]
    s = {"all": {"years": years, "state": [None, None], "d": {}}}
    for r in csv.DictReader(io.StringIO(txt), delimiter="\t"):
        if r.get("studentgroup") != "ALL":
            continue
        pair = [val(r.get("priorstatus")), val(r.get("currstatus"))]
        if r.get("rtype") == "X":
            s["all"]["state"] = pair
        elif r.get("rtype") == "D" and r["cds"][:2] in CODES:
            code = r["cds"][:7]
            s["all"]["d"][code] = pair
            names.setdefault(code, r.get("districtname"))
    cards.append({"id": "cci", "stage": "College and Career Readiness", "title": "Graduates Prepared for College or Career",
                  "label": "Graduates placed at the Prepared level of the California School Dashboard College/Career Indicator",
                  "unit": "percent", "compare": True, "src": "CDE", "url": CCI_BASE + f"ccidownload{y}.txt", "page": CCI_PAGE,
                  "dims": [], "series": s,
                  "note": ("California School Dashboard College/Career Indicator published by CDE for each district and the state. "
                           "Graduates are Prepared through measures such as completing the UC and CSU course requirements with an "
                           "additional measure, college credit courses, career technical education pathways, test scores, or the "
                           "State Seal of Biliteracy. CDE publishes this indicator for schools, districts, and the state only.")})

    districts = {}
    for code, name in names.items():
        districts.setdefault(INV[code[:2]], []).append({"code": code, "name": name})
    for c in districts:
        districts[c].sort(key=lambda d: d["name"])
    for card in cards:
        for opt in card["series"].values():
            opt["years"] = [label_year(x) for x in opt["years"]]
    out = {"c2c_page": C2C_PAGE, "c2c_home": C2C_HOME, "c2c_docs": C2C_DOCS, "districts": districts, "cards": cards}
    json.dump(out, open(os.path.join(OUT, "edudist.json"), "w"), separators=(",", ":"))
    print("wrote edudist", {c: len(v) for c, v in districts.items()}, os.path.getsize(os.path.join(OUT, "edudist.json")))


if __name__ == "__main__":
    main()
