"""Pull ACS 5-year education indicators for the Education and Career Pathways page.

Usage: CENSUS_API_KEY=<key> python3 acs_edu.py [vintage]
Source: U.S. Census Bureau American Community Survey (ACS) 5-year estimates, subject tables, newest vintage.
Every value is published by the Census Bureau; counties and California come from the same table.

Keys and variables:
  acsPre     S1401_C02_014E  Percent of children ages 3 and 4 enrolled in school (nursery school, preschool, or kindergarten)
  acsAttain  S1501_C02_014E  Percent of adults 25 and older who are high school graduates or higher
             S1501_C02_015E  Percent of adults 25 and older with a bachelor's degree or higher
  acsEarnEd  S1501_C01_060E to S1501_C01_064E  Median earnings in the past 12 months of adults 25 and older with
             earnings, by educational attainment (inflation-adjusted dollars)
Reuses helpers from acs.py and acs_more.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acs  # noqa: E402
from acs import latest_vintage, get, subject_measure, COUNTIES  # noqa: E402
from acs_more import write, pull  # noqa: E402


def main():
    v = latest_vintage()
    period = f"{v - 4} to {v}"
    sub = f"https://api.census.gov/data/{v}/acs/acs5/subject"
    if not acs.KEY:
        raise SystemExit("Set the CENSUS_API_KEY environment variable.")
    src = "American Community Survey (ACS) 5-year estimates"

    write("acsPre", [pull(sub, "S1401_C02_014E", "S1401_C02_014M", "enrolled_3_4", "Children ages 3 and 4 enrolled in school",
                          period, f"{sub}?get=NAME,group(S1401)&for=county:*&in=state:06",
                          f"Percent of children ages 3 and 4 enrolled in nursery school, preschool, or kindergarten. {src}, table S1401.", False)])

    url = f"{sub}?get=NAME,group(S1501)&for=county:*&in=state:06"
    write("acsAttain", [
        pull(sub, "S1501_C02_014E", "S1501_C02_014M", "hs_or_higher", "Adults 25 and older with a high school diploma or higher",
             period, url, f"{src}, table S1501.", False),
        pull(sub, "S1501_C02_015E", "S1501_C02_015M", "ba_or_higher", "Adults 25 and older with a bachelor's degree or higher",
             period, url, f"{src}, table S1501.", False)])

    earn = []
    for i, lab in [(60, "less than a high school diploma"), (61, "a high school diploma or equivalency"),
                   (62, "some college or an associate degree"), (63, "a bachelor's degree"),
                   (64, "a graduate or professional degree")]:
        est, moe = f"S1501_C01_0{i}E", f"S1501_C01_0{i}M"
        d = get(sub, [est, moe])
        m = subject_measure(d, est, moe, f"earn_{i}", f"Median earnings, adults 25 and older with {lab}", period, url,
                            f"Median earnings in the past 12 months, in inflation-adjusted dollars, for adults 25 and older with earnings. {src}, table S1501.")
        m["unit"] = "dollars"
        m["higher_is_worse"] = False
        earn.append(m)
    write("acsEarnEd", earn)


if __name__ == "__main__":
    main()
