"""Education indicators by county from the California Department of Education (CDE), with trends.

Keys written (data/out/<key>.json):
  cdeReady       Four-year adjusted cohort graduation files (https://www.cde.ca.gov/ds/ad/filesacgr.asp):
                 dropout rate, graduates meeting UC/CSU requirements (a-g), Seal of Biliteracy,
                 Golden State Seal Merit Diploma.
  cdeCollege     College-going rate within 12 months (https://www.cde.ca.gov/ds/ad/filescgr12.asp): all high
                 school completers, completers who met a-g, and completers who did not.
  cdeCollegeWhere Number of completers enrolled in college within 12 months, by segment (same files).
  cdeSusp        Suspension rate (https://www.cde.ca.gov/ds/ad/filessd.asp).
  cdeRfep        Annual reclassified fluent English proficient rate (https://www.cde.ca.gov/ds/ad/filesrfep.asp).
  cdeTK          Census Day transitional kindergarten enrollment (https://www.cde.ca.gov/ds/ad/filesenrcensus.asp).
  cdeTeach       Teaching assignment monitoring outcomes, clear assignments (https://www.cde.ca.gov/ds/ad/filestamo.asp).
  cdeTest        Smarter Balanced English language arts/literacy and mathematics, percent of students who met or exceeded
                 the standard, all grades tested (CAASPP research files, https://caaspp-elpac.ets.org/caaspp/ResearchFileListSB).
                 Records used: Type ID 05 (county) and 04 (state), Student Group 1 (all students), Grade 13 (all grades).

Rows used: Aggregate Level C (county) and T (state), all schools (charter and alternative status All), all students.
Every value is published by CDE. The RFEP file publishes the rate as a proportion; it is shown as a percent.
Each school year, add the new file to the front of the matching list (CDE sometimes posts -v2 or -v3 files)."""
import csv, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cde

D = "https://www3.cde.ca.gov/demo-downloads/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "out")
INV = {v: k for k, v in cde.COUNTIES.items()}

ACGR = [("2025-26", "acgr/acgr26-v2.txt"), ("2024-25", "acgr/acgr25.txt"), ("2023-24", "acgr/acgr24.txt"),
        ("2022-23", "acgr/acgr23-v2.txt"), ("2021-22", "acgr/acgr22-v3.txt"), ("2020-21", "acgr/acgr21.txt"),
        ("2019-20", "acgr/acgr20.txt"), ("2018-19", "acgr/acgr19.txt"), ("2017-18", "acgr/acgr18.txt"),
        ("2016-17", "acgr/acgr17.txt")]
CGR = [(f"20{y - 1:02d}-{y:02d}", f"cgr/cgr12mo{y:02d}.txt") for y in range(23, 14, -1)]
SUSP = [("2025-26", "discipline/suspension26.txt"), ("2024-25", "discipline/suspension25-v2.txt"),
        ("2023-24", "discipline/suspension24.txt"), ("2022-23", "discipline/suspension23.txt"),
        ("2021-22", "discipline/suspension22-v2.txt"), ("2020-21", "discipline/suspension21.txt"),
        ("2019-20", "discipline/suspension20.txt"), ("2018-19", "discipline/suspension19.txt"),
        ("2017-18", "discipline/suspension18.txt"), ("2016-17", "discipline/suspension17.txt")]
RFEP = [("2025-26", "rfep/rfep2526.xlsx"), ("2024-25", "rfep/rfep2425.xlsx")]
TK = [("2025-26", "census/cdenroll2526.txt"), ("2024-25", "census/cdenroll2425.txt"), ("2023-24", "census/cdenroll2324-v2.txt")]
TAMO = [("2024-25", "tamo/tamo2425.txt"), ("2023-24", "tamo/tamo2324.txt"), ("2022-23", "tamo/tamo2223.txt"),
        ("2021-22", "tamo/tamo2122-v2.txt"), ("2020-21", "tamo/tamo2021-v2.txt")]


def norm(k):
    return k.replace("\ufeff", "").replace(" ", "").replace("\n", "").strip().lower()


def field(rec, *starts):
    """Value of the first field whose normalized name starts with any of the given normalized prefixes."""
    for s in starts:
        for k, v in rec.items():
            if k.startswith(s):
                return v
    return None


def stream_rows(url):
    """Tab-delimited CDE file, streamed line by line (the teacher assignment files run 200 to 300 MB)."""
    r = cde.requests.get(url, stream=True, timeout=600, headers=cde.HEADERS)
    r.raise_for_status()
    lines = (ln.decode("utf-8-sig", errors="replace") for ln in r.iter_lines())
    hdr = [norm(h) for h in next(lines).split("\t")]
    for ln in lines:
        yield dict(zip(hdr, [x.strip() for x in ln.split("\t")]))


def county_rows(files, keep, stream=False):
    """{year: {county or 'California': row}} for rows passing keep(row)."""
    out = {}
    for year, fn in files:
        rows = stream_rows(D + fn) if stream else ({norm(k): v for k, v in r.items()} for r in cde.rows(D + fn))
        got = {}
        for r in rows:
            lvl = r.get("aggregatelevel")
            if lvl not in ("T", "C") or not keep(r):
                continue
            if lvl == "T":
                got["California"] = r
            elif r.get("countycode") in INV:
                got[INV[r["countycode"]]] = r
        out[year] = got
        print(" ", fn, len(got))
    return out


def all_val(r, *names):
    return all((r.get(n) or "All").strip().lower() == "all" for n in names)


def num(v):
    return float(v) if isinstance(v, (int, float)) else cde.num(v)


def series_measure(data, files, getter, mid, label, unit, worse, note, url, period_suffix=" school year"):
    years = [y for y, _ in files][::-1]
    vals = {c: [num(getter(data[y][c])) if c in data[y] else None for y in years] for c in cde.COUNTIES}
    ca = [num(getter(data[y]["California"])) if "California" in data[y] else None for y in years]
    m = {"id": mid, "label": label, "unit": unit, "period": years[-1] + period_suffix,
         "values": {c: vals[c][-1] for c in cde.COUNTIES}, "california": ca[-1], "california_source": "published",
         "higher_is_worse": worse, "note": note, "source_url": url}
    if len(years) > 1:
        m["trend"] = {"periods": years, "values": vals, "california": ca}
    return m


def acgr():
    data = county_rows(ACGR, lambda r: all_val(r, "charterschool", "dass") and r.get("reportingcategory") == "TA")
    url = D + ACGR[0][1]
    base = ("Four-year adjusted cohort outcomes published by CDE for all students in the county. ")
    ms = [
        series_measure(data, ACGR, lambda r: field(r, "dropout(rate)"), "dropout_rate",
                       "Students in the four-year cohort who dropped out", "percent", True,
                       base + "Dropouts are cohort students who did not graduate, did not complete high school another way, and are not still enrolled.", url),
        series_measure(data, ACGR, lambda r: field(r, "metuc/csugradreq's(rate)", "metuc/csugradreq's(percent)"), "ag_rate",
                       "Graduates who met the UC and CSU admission requirements (a-g)", "percent", False,
                       base + "The percent of cohort graduates who completed the courses required for admission to the University of California and California State University.", url),
        series_measure(data, ACGR, lambda r: field(r, "sealofbiliteracy(rate)"), "biliteracy_rate",
                       "Graduates who earned the State Seal of Biliteracy", "percent", False,
                       base + "The State Seal of Biliteracy recognizes graduates who attain a high level of proficiency in two or more languages.", url),
        series_measure(data, ACGR, lambda r: field(r, "goldenstatesealmeritdiploma(rate"), "golden_state_rate",
                       "Graduates who earned the Golden State Seal Merit Diploma", "percent", False,
                       base + "The Golden State Seal Merit Diploma recognizes graduates who demonstrate mastery of the high school curriculum.", url),
    ]
    write("cdeReady", ms)


def cgr():
    def keep(ct):
        return lambda r: (all_val(r, "charterschool", "alternativeschoolaccountabilitystatus")
                          and r.get("reportingcategory") == "TA" and r.get("completertype") == ct)
    url = D + CGR[0][1]
    note = ("College-going rate published by CDE: the percent of high school completers in the county who enrolled in "
            "any college or university, in California or out of state, within 12 months of completing high school. CDE "
            "matches records with the National Student Clearinghouse and state college systems.")
    rate = lambda r: field(r, "collegegoingrate-total(12months)", "collegegoingrate(12months)")
    ta = county_rows(CGR, keep("TA"))
    agy = county_rows(CGR[:1], keep("AGY"))
    agn = county_rows(CGR[:1], keep("AGN"))
    write("cdeCollege", [
        series_measure(ta, CGR, rate, "cgr_all", "High school completers who enrolled in college within 12 months", "percent", False, note, url),
        series_measure(agy, CGR[:1], rate, "cgr_ag", "College-going rate for graduates who met the UC and CSU requirements (a-g)", "percent", False,
                       note + " This rate covers graduates who completed the a-g courses.", url),
        series_measure(agn, CGR[:1], rate, "cgr_not_ag", "College-going rate for graduates who did not meet the UC and CSU requirements", "percent", False,
                       note + " This rate covers graduates who did not complete the a-g courses.", url),
    ])
    seg_note = ("Number of the county's high school completers enrolled in each type of college within 12 months, as "
                "published by CDE. CDE publishes counts for each type of college; it publishes no percent by type.")
    segs = [("enrolleduc(12months)", "uc", "Enrolled at a University of California campus"),
            ("enrolledcsu(12months)", "csu", "Enrolled at a California State University campus"),
            ("enrolledccc(12months)", "ccc", "Enrolled at a California community college"),
            ("enrolledin-stateprivate", "private", "Enrolled at a private college in California"),
            ("enrolledout-of-state(12months)", "out_of_state", "Enrolled at a college outside California")]
    write("cdeCollegeWhere", [series_measure(ta, CGR[:1], (lambda k: lambda r: field(r, k))(k), "cgr_" + mid, lab, "count", None, seg_note, url)
                              for k, mid, lab in segs])


def susp():
    data = county_rows(SUSP, lambda r: all_val(r, "charteryn", "charterschool") and r.get("reportingcategory") == "TA")
    write("cdeSusp", [series_measure(
        data, SUSP, lambda r: field(r, "suspensionrate(total)"), "suspension_rate",
        "Students suspended at least once during the school year", "percent", True,
        ("Suspension rate published by CDE: the unduplicated number of students suspended divided by cumulative "
         "enrollment for all students in the county."), D + SUSP[0][1])])


def rfep():
    import openpyxl
    data = {}
    for year, fn in RFEP:
        r = cde.get(D + fn)
        wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=True, data_only=True)
        ws = [w for w in wb.worksheets if "RFEP Rates" in w.title and "File" not in w.title][0]
        it = ws.iter_rows(values_only=True)
        hdr = None
        for row in it:
            if row and row[0] and str(row[0]).startswith("Academic"):
                hdr = [norm(str(h)) for h in row]
                break
        got = {}
        for row in it:
            rec = dict(zip(hdr, row))
            if str(rec.get("charter(all/y/n)")).upper() != "ALL" or str(rec.get("dass(all/y/n)")).upper() != "ALL":
                continue
            rate = rec.get("annualreclassificationrate")
            v = {"rate": round(float(rate) * 100, 1) if isinstance(rate, (int, float)) else None}
            if rec.get("aggtype") == "T":
                got["California"] = v
            elif rec.get("aggtype") == "C" and str(rec.get("countycode")).zfill(2) in INV:
                got[INV[str(rec.get("countycode")).zfill(2)]] = v
        data[year] = got
        print(" ", fn, len(got))
    write("cdeRfep", [series_measure(
        data, RFEP, lambda r: r["rate"], "rfep_rate", "English learners reclassified as fluent English proficient during the year",
        "percent", False,
        ("Annual reclassification rate published by CDE: students reclassified as fluent English proficient divided by "
         "English learners enrolled. CDE publishes the rate as a proportion; it is shown here as a percent. CDE did not "
         "produce annual reclassification rates from 2020 to 2024."), D + RFEP[0][1])])


def tk():
    data = county_rows(TK, lambda r: (r.get("charter") or "").upper() == "ALL" and r.get("reportingcategory") == "TA")
    write("cdeTK", [series_measure(
        data, TK, lambda r: field(r, "gr_tk"), "tk_enrollment", "Students enrolled in transitional kindergarten on Census Day",
        "count", None,
        ("Census Day enrollment published by CDE for public schools, including charter schools. Census Day is the first "
         "Wednesday in October. CDE began collecting transitional kindergarten as its own grade in 2023-24."), D + TK[0][1])])


def tamo():
    keep = lambda r: (all_val(r, "charterschool", "dass") and (r.get("schoolgradespan") or "").upper() == "ALL"
                      and (r.get("teacherexperiencelevel") or "").upper() == "ALL"
                      and (r.get("teachercredentiallevel") or "").upper() == "ALL" and r.get("subjectarea") == "TA")
    data = county_rows(TAMO, keep, stream=True)
    write("cdeTeach", [series_measure(
        data, TAMO, lambda r: field(r, "clearfte(percent)"), "tamo_clear",
        "Teaching assignments filled by a teacher fully prepared for the assignment (clear)", "percent", False,
        ("Teaching Assignment Monitoring Outcomes published by CDE: the share of full-time equivalent classroom teaching "
         "assignments, all subjects, with a clear outcome, meaning the teacher holds the credential or authorization the "
         "assignment requires. Other outcomes are out-of-field, intern, ineffective, incomplete, and unknown."), D + TAMO[0][1])])


CAASPP = "https://caaspp-elpac.ets.org/caaspp/"


def caaspp():
    import re, zipfile, datetime
    years, data, down = [], {}, 0
    for y in range(datetime.date.today().year + 1, 2014, -1):
        if y == 2020:
            continue  # no statewide testing in 2019-20
        if down >= 2:
            break  # the site is down; stop asking
        try:
            html = cde.get(CAASPP + f"ResearchFileListSB?ps=true&lstTestYear={y}&lstTestType=B&lstCounty=00&lstDistrict=00000&lstFocus=a").text
            down = 0
        except Exception:
            down += 1
            continue
        links = re.findall(r'href="([^"]*sb_ca%d_1_csv_v\d+\.zip)"' % y, html)
        if not links:
            continue
        url = links[-1] if links[-1].startswith("http") else CAASPP + links[-1].lstrip("/")
        z = zipfile.ZipFile(io.BytesIO(cde.get(url).content))
        name = [n for n in z.namelist() if "_1_csv" in n and n.endswith(".txt")][0]
        raw = z.read(name).decode("utf-8-sig", errors="replace")
        delim = "^" if "^" in raw.split("\n", 1)[0] else ","
        got = {1: {}, 2: {}}
        for r0 in csv.DictReader(io.StringIO(raw), delimiter=delim):
            r = {norm(k): (v or "").strip() for k, v in r0.items() if k}
            if (r.get("studentgroupid") or r.get("subgroupid")) != "1" or r.get("grade") != "13":
                continue
            tid = int(r.get("testid") or 0)
            if tid not in got:
                continue
            cc = r.get("countycode", "")
            if "typeid" in r:
                typ = r["typeid"].zfill(2)
            else:  # files before 2021 have no Type ID: county records carry district 00000 and school 0000000
                typ = ("04" if cc == "00" else "05") if r.get("districtcode") == "00000" and r.get("schoolcode") == "0000000" else "07"
            row = {"v": field(r, "percentagestandardmetandabove", "percentageproficientandabove"),
                   "levels": "new" if "percentageproficientandabove" in r else "old"}
            if typ == "04":
                got[tid]["California"] = row
            elif typ == "05" and cc in INV:
                got[tid][INV[cc]] = row
        label = f"{y - 1}-{str(y)[2:]}"
        years.append((label, url))
        data[label] = got
        print(" ", url, len(got[1]), len(got[2]))
    # If the test score site is down for some or all years, stop here so the last saved file stays as it is.
    try:
        saved = json.load(open(os.path.join(OUT, "cdeTest.json")))["measures"]
    except Exception:
        saved = []
    have = {p for m in saved for p in ((m.get("trend") or {}).get("periods") or [m["period"].replace(" school year", "")])}
    lost = sorted(have - set(data))
    if not data or lost:
        raise SystemExit("CAASPP site did not return every year (missing: " + (", ".join(lost) or "all") + "). Keeping the last saved test scores.")
    # CDE renamed the achievement levels in 2025-26 (Advanced, Proficient, Developing, Minimal). Years reported with the
    # earlier levels (standard exceeded, met, nearly met, not met) form one trend; years with the new levels form another.
    new = [(y, u) for y, u in years if data[y][1].get("California", {}).get("levels") == "new"]
    old = [(y, u) for y, u in years if (y, u) not in new]
    base = ("Smarter Balanced Summative Assessment results published for the county, all grades tested (grades 3 to 8 and 11), "
            "all students. California did not test students in 2019-20, and in 2020-21 many districts gave local assessments in "
            "place of Smarter Balanced, so 2020-21 results cover fewer students.")
    ms = []
    for tid, subj in [(1, "English language arts/literacy"), (2, "mathematics")]:
        if new:
            ms.append(series_measure({y: data[y][tid] for y, _ in new}, new, lambda r: r["v"], f"t{tid}_prof",
                                     f"Students at Proficient or Advanced in {subj}", "percent", False,
                                     base + " Beginning in 2025-26, results are reported in four achievement levels: Advanced, "
                                     "Proficient, Developing, and Minimal. Years reported with the earlier levels appear as a separate measure.", new[0][1]))
        if old:
            ms.append(series_measure({y: data[y][tid] for y, _ in old}, old, lambda r: r["v"], f"t{tid}_met",
                                     f"Students who met or exceeded the {subj} standard" + (f", through {old[0][0]}" if new else ""), "percent", False,
                                     base + " Met or exceeded means the student scored at standard met or standard exceeded, the levels used through "
                                     + old[0][0] + ".", old[0][1]))
    write("cdeTest", ms)


def write(key, ms):
    if not ms:
        raise SystemExit(key + ": no measures to write. Keeping the last saved file.")
    json.dump({"key": key, "measures": ms}, open(os.path.join(OUT, key + ".json"), "w"), indent=1)
    print("wrote", key, ms[0]["period"], ms[0]["values"].get("Lake"), ms[0]["california"])


if __name__ == "__main__":
    which = sys.argv[1:] or ["acgr", "cgr", "susp", "rfep", "tk", "tamo", "caaspp"]
    for w in which:
        globals()[w]()
