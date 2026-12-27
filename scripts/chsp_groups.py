"""Cancer deaths by type, sexually transmitted infections, and people living with HIV, from the CDPH County Health
Status Profiles (data.chhs.ca.gov dataset county-health-status-profiles), newest edition, with a trend across published
editions. Death rates are the published age-adjusted rates; case rates are the published crude case rates. Several
measures share one file and one dashboard card. No values are calculated by PHIL."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chhs_common import write, COUNTIES
from chsp_common import newest_edition, indicator_rows, published, trend, num

AA = ("Age-Adjusted_Rate", "Age-Adjusted_Rate_Label", "Age-Adjusted Death Rate")
CR = ("Rate/Percentage", "Rate/Percentage_Label", "Crude Case Rate")
R = "rate per 100,000"
# key: [(Health_Indicator_Desc, columns, unit, higher_is_worse, measure id, label)]
FILES = {
    "cancertypes": [
        ("Deaths Due to Lung Cancer", AA, R, True, "lung_cancer_death_rate_aa",
         "Lung cancer deaths per 100,000 residents"),
        ("Deaths Due to Female Breast Cancer", AA, R, True, "breast_cancer_death_rate_aa",
         "Female breast cancer deaths per 100,000 female residents"),
        ("Deaths Due to Colorectal Cancer", AA, R, True, "colorectal_cancer_death_rate_aa",
         "Colorectal cancer deaths per 100,000 residents"),
        ("Deaths Due to Prostate Cancer", AA, R, True, "prostate_cancer_death_rate_aa",
         "Prostate cancer deaths per 100,000 male residents"),
    ],
    "sti": [
        ("Reported Incidence of Chlamydia", CR, R, True, "chlamydia_rate",
         "Reported chlamydia cases per 100,000 residents"),
        ("Reported Incidence of Gonorrhea among Females 15 to 44 Years Old", CR, R, True, "gonorrhea_f_rate",
         "Reported gonorrhea cases per 100,000 females ages 15 to 44"),
        ("Reported Incidence of Gonorrhea among Males 15 to 44 Years Old", CR, R, True, "gonorrhea_m_rate",
         "Reported gonorrhea cases per 100,000 males ages 15 to 44"),
        ("Reported Incidence of Primary and Secondary Syphilis among Females 15 to 44 Years Old", CR, R, True, "syphilis_f_rate",
         "Reported primary and secondary syphilis cases per 100,000 females ages 15 to 44"),
        ("Reported Incidence of Primary and Secondary Syphilis among Males All Ages", CR, R, True, "syphilis_m_rate",
         "Reported primary and secondary syphilis cases per 100,000 males of all ages"),
    ],
    "hiv": [
        ("Reported Prevalence of Persons Living with HIV/AIDS among Ages 13 Years and Older", CR, R, None, "hiv_prevalence_rate",
         "People living with HIV or AIDS per 100,000 residents ages 13 and older"),
    ],
}
SHORT = {"lung_cancer_death_rate_aa": "lung cancer", "breast_cancer_death_rate_aa": "female breast cancer",
         "colorectal_cancer_death_rate_aa": "colorectal cancer", "prostate_cancer_death_rate_aa": "prostate cancer",
         "chlamydia_rate": "chlamydia", "gonorrhea_f_rate": "gonorrhea in females", "gonorrhea_m_rate": "gonorrhea in males",
         "syphilis_f_rate": "syphilis in females", "syphilis_m_rate": "syphilis in males", "hiv_prevalence_rate": "HIV or AIDS"}

FLAGS = (" CDPH flags rates based on a small number of events, which can change a lot from year to year, and withholds "
         "rates based on fewer than 11 events.")
LEAD = {
    "cancertypes": "CDPH County Health Status Profiles {pub}, {period}, adjusted for age." + FLAGS,
    "sti": "CDPH County Health Status Profiles {pub}, {period}, not adjusted for age. Rates count cases that were diagnosed "
           "and reported to CDPH, so they also reflect how much testing takes place." + FLAGS,
    "hiv": "CDPH County Health Status Profiles {pub}, {period}, not adjusted for age. The rate counts everyone living with "
           "diagnosed HIV or AIDS, including people diagnosed in earlier years, so it can rise as people live longer with treatment." + FLAGS,
}


def names(cs):
    return cs[0] if len(cs) == 1 else (" and ".join(cs) if len(cs) == 2 else ", ".join(cs[:-1]) + ", and " + cs[-1])


def main():
    pub, rid, src = newest_edition()
    for key, specs in FILES.items():
        out = []
        for desc, (col, lab_col, lab), unit, worse, mid, label in specs:
            r = indicator_rows(rid, desc)
            assert r is not None, (key, desc)
            ca = r["California"]
            assert ca[lab_col] == lab and ca["Rate_Multiplier"] == "100000", (key, desc, ca[lab_col])
            yrs = ca["Numerator_Year_Period"]
            period = yrs.replace("-", " to ")
            vals, flagged, supp, zero = {}, [], [], []
            for c in COUNTIES:
                row = r.get(c)
                assert row is None or row["Numerator_Year_Period"] == yrs
                v, code = published(row, col)
                vals[c] = v
                if code == "4" and isinstance(v, float): flagged.append(c)
                if v == "suppressed": supp.append(c)
                if v is None and code == "3": zero.append(c)
            ca_val, _ = published(ca, col)
            assert isinstance(ca_val, float), (key, desc)
            tr, used, _unrel = trend(desc, col, lab_col, lab, "100000")
            assert tr["periods"][-1] == period and tr["california"][-1] == ca_val
            hp = {(x.get("Healthy_People_Objective_Number"), x.get("Healthy_People_Objective_Target")) for x in r.values()}
            assert len(hp) == 1, (key, hp)
            hpo, hpt = hp.pop()
            s = SHORT[mid]
            note = LEAD[key].format(pub=pub, period=period) if not out else ""
            if flagged: note += f" Flagged {s} rates: {names(flagged)}."
            if supp: note += f" Withheld {s} rates: {names(supp)}."
            if zero: note += f" No {s} reported, so CDPH calculates no rate: {names(zero)}."
            note = note.strip()
            out.append({"id": f"{mid}_{yrs.replace('-', '_')}", "label": label, "unit": unit, "period": period, "values": vals,
                        "california": ca_val, "california_source": "published", "higher_is_worse": worse,
                        "hp_target": num(hpt), "hp_objective": hpo or None, "note": note, "source_url": src, "trend": tr})
        write(key, {"key": key, "measures": out})


if __name__ == "__main__":
    main()
