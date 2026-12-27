AGE="Adjusted for age."
PL="CDC PLACES estimate for 2023, modeled from a national health survey and adjusted for age. PLACES publishes county estimates only, so the chart shows how the county ranks among California's 58 counties."
PQI="HCAI rate for 2024, adjusted for age, sex, and poverty. These hospital stays can often be prevented with good outpatient care. HCAI changed its method in 2023 and 2024, so earlier years are not shown."
ACS="U.S. Census Bureau American Community Survey estimate for 2020 to 2024. Estimates for small counties have wider margins of error."
SM="DHCS count for fiscal year 2022-23. DHCS publishes counts for this measure and does not publish rates. DHCS withholds small counts to protect privacy."
HP="The Health Resources and Services Administration (HRSA) designates places and populations with too few providers, and scores each designation from 0 to 25. A higher score means a greater shortage. A county can hold several designations: a geographic area, a population group such as low-income residents, or a clinic that serves underserved patients. The value shown is the score of the county's highest-scoring designation. A value of 0 means the county has no designation."
MC="U.S. Census Bureau American Community Survey estimate for 2020 to 2024. Includes Medi-Cal and other public health coverage based on income (means-tested coverage)."
CHU="County Health Rankings & Roadmaps March 2026 update. California is the statewide value published in the same file."
CHR="County Health Rankings & Roadmaps 2025 release. California is the statewide value published in the same file."
PL="CDC PLACES estimate, modeled from a national survey and adjusted for age. California is the state's own value from the direct BRFSS survey, so small differences should not be read as real differences."
PQC=PQI+" The chronic conditions rate combines hospital stays for diabetes, chronic obstructive pulmonary disease (COPD), asthma, high blood pressure, and heart failure. The diabetes rate combines stays for short-term and long-term diabetes complications, uncontrolled diabetes, and lower-limb amputation. HCAI withholds rates for counties with small numbers. Rates based on fewer than 11 hospital stays are statistically unstable; this applies to the Sierra County diabetes rate, which is based on 1 hospital stay."
P={
"hdmort":[("Heart disease deaths per 100,000 adults ages 35 and older","CDC rate for 2022 to 2024, adjusted for age. CDC smooths county rates using data from nearby counties so small-county rates are more stable.")],
"strokemort":[("Stroke deaths per 100,000 adults ages 35 and older","CDC rate for 2022 to 2024, adjusted for age. CDC smooths county rates using data from nearby counties so small-county rates are more stable.")],
"places":[("Adults with high blood pressure",PL),("Adults with high cholesterol, among adults who have ever been screened",PL)],
"placesRisk":[("Adults with obesity",PL),("Adults who smoke cigarettes",PL)],
"placesHeart":[("Adults with coronary heart disease",PL),("Adults who have had a stroke",PL)],
"placesChronic":[("Adults with diagnosed diabetes",PL),("Adults with chronic obstructive pulmonary disease (COPD)",PL),("Adults who have had cancer (other than skin cancer) or melanoma",PL)],
"placesChol":[("Adults who had their cholesterol checked in the past 5 years",PL)],
"placesBPmed":[("Adults with high blood pressure who take medicine for it",PL),("Adults with a routine checkup in the past year",PL)],
"placesSocial":[("Adults with food insecurity in the past year",PL),("Adults without reliable transportation in the past year",PL)],
"placesMH":[("Adults with frequent mental distress",PL),("Adults with depression",PL)],
"placesAlc":[("Adults who binge drink",PL),("Adults who smoke cigarettes",PL)],
"placesSupport":[("Adults who lack social and emotional support",PL),("Adults who feel lonely",PL)],
"placesHousing":[("Adults unable to pay rent, mortgage, or utility bills in the past year",PL)],
"placesAccess":[("Adults ages 18 to 64 without health insurance",PL),("Adults with a routine checkup in the past year",PL)],
"pqiCardiac":[("Preventable hospital stays for heart failure per 100,000 adults",PQI),("Preventable hospital stays for high blood pressure per 100,000 adults",PQI)],
"pqiChronic":[("Preventable hospital stays for chronic conditions per 100,000 adults",PQC),("Preventable hospital stays for diabetes per 100,000 adults",PQC),("Hospital stays for COPD or asthma per 100,000 adults ages 40 and older",PQC)],
"pqiAll":[("Preventable hospital stays per 100,000 adults, all conditions",PQI)],
"pqiKids":[("Preventable hospital stays per 100,000 children ages 6 to 17",PQI+" HCAI withholds rates for counties with small numbers."),("Asthma hospital stays per 100,000 children ages 2 to 17",PQI+" HCAI withholds rates for counties with small numbers.")],
"hpsaPC":[("Federal primary care shortage score for the county's highest-need area, population, or clinic. Higher scores mean a greater shortage.",HP)],
"hpsaMH":[("Federal mental health shortage score for the county's highest-need area, population, or clinic. Higher scores mean a greater shortage.",HP)],
"acsPov":[("People living below the federal poverty level",ACS),("People without health insurance",ACS)],
"acsChild":[("Children under 18 living below the federal poverty level",ACS)],
"acsYoung":[("Children under 5 living below the federal poverty level",ACS)],
"suicide":[("Suicide deaths per 100,000 residents","CDPH rate for 2021 to 2023, adjusted for age. CDPH flags rates based on a small number of deaths, which can change a lot from year to year. Flagged counties: Colusa, Del Norte, Glenn, Trinity, Sierra, Modoc, and Plumas.")],
"od":[("Drug overdose deaths per 100,000 residents","CDPH rate for 2021 to 2023, adjusted for age. CDPH flags rates based on a small number of deaths, which can change a lot from year to year. Flagged counties: Colusa, Trinity, Sierra, Modoc, and Plumas.")],
"births":[("Births to mothers ages 15 to 19 per 1,000 females ages 15 to 19","CDPH rate for 2021 to 2023. CDPH flags rates based on a small number of births, which can change a lot from year to year. Flagged counties: Modoc.")],
"smhs05":[("Number of Medi-Cal children ages 3 to 5 who received at least 1 specialty mental health service",SM),("Number of Medi-Cal children ages 3 to 5 who received at least 5 specialty mental health services",SM)],
"smhsYouth":[("Number of Medi-Cal children and youth ages 0 to 20 who received at least 1 specialty mental health service",SM),("Number of Medi-Cal children and youth ages 0 to 20 who received at least 5 specialty mental health services",SM)],
"medical":[("Residents with Medi-Cal or other income-based public coverage",MC)],
"medicalKids":[("Children and youth under 19 with Medi-Cal or other income-based public coverage",MC)],
"opioidED":[("Opioid overdose emergency department visits per 100,000 residents","DHCS age-adjusted rate for 2024, from the Behavioral Health Public County Profile. DHCS publishes no California rate."),("Opioid overdose hospitalizations per 100,000 residents","DHCS age-adjusted rate for 2024. DHCS publishes no California rate.")],
"cdeGrad":[("Students who graduated high school in four years","CDE four-year adjusted cohort graduation rate: students who earned a regular high school diploma within four years of starting grade 9.")],
"jailRate":[("People in jail per 100,000 residents ages 15 to 64","Vera Institute of Justice rate, from Bureau of Justice Statistics and state and local jail data. Average daily jail population.")],
"placesActivity":[("Adults with no leisure-time physical activity",PL)],
"placesScreen":[("Adults ages 45 to 75 screened for colorectal cancer",PL+" Data year 2022."),("Adults who visited a dentist in the past year",PL+" Data year 2022.")],
"chrFood":[("Food environment index, 0 (worst) to 10 (best)",CHU+" Combines limited access to healthy foods and food insecurity. Data years: 2019 and 2023."),("People who are low income and live far from a grocery store",CHR)],
"chrActive":[("People who live close to a park or recreational facility",CHR)],
"chrLunch":[("Public school students eligible for free or reduced-price lunch",CHU+" Data year: 2023-24 school year.")],
"chrPrevent":[("Medicare enrollees 65 and older who received a flu vaccination",CHU+" Data year: 2023. Fee-for-service Medicare enrollees only."),("Women ages 65 to 74 on Medicare who received a mammogram",CHU+" Data year: 2023. Fee-for-service Medicare enrollees only.")],
"chrDentists":[("Residents per dentist",CHR)],
"chrJobs":[("Unemployment rate, people ages 16 and older",CHU+" From the Bureau of Labor Statistics annual average for 2024.")],
"chrAir":[("Average daily fine particulate matter (PM2.5), micrograms per cubic meter",CHR+" From the CDC Environmental Public Health Tracking Network.")],
"chrReading":[("Average reading grade level, students in grades 3 to 8",CHR+" From the Stanford Education Data Archive. A value of 3.0 means third graders read at grade level on average.")],
"chrChildMort":[("Deaths among children under 18 per 100,000 children",CHU+" Four years of deaths pooled, 2020 to 2023; small counties may be unreliable.")],
"chrProviders":[("Residents per mental health provider","County Health Rankings & Roadmaps ratio. Mental health providers include psychiatrists, psychologists, licensed clinical social workers, counselors, marriage and family therapists, and advanced practice nurses specializing in mental health care."),("Residents per primary care physician","County Health Rankings & Roadmaps ratio. Primary care physicians practice general practice, family medicine, internal medicine, or pediatrics.")],
"acsUnins6":[("Children under 6 without health insurance","Census ACS 5-year estimate, published with a margin of error.")],
"cdeAbs":[("Students in grades K to 12 who were chronically absent","CDE rate. A student is chronically absent after missing 10 percent or more of school days. CDE published no data for 2019-20 because of COVID-19.")],
"cdeHomeless":[("Number of students who experienced homelessness during the school year","CDE count, including students living doubled up, in shelters, in motels, or unsheltered. CDE changed how districts confirm housing status in 2025-26, so the 2025-26 count is not directly comparable with earlier years.")],
"bhHousing":[("Medi-Cal members who experienced homelessness, per 10,000 members","DHCS rate for fiscal year 2024-25. Sutter and Yuba counties show the combined Sutter-Yuba value DHCS publishes."),("Medi-Cal members with significant behavioral health needs who experienced homelessness, per 10,000 of these members","DHCS rate for fiscal year 2024-25. Sutter and Yuba counties show the combined Sutter-Yuba value DHCS publishes.")],
"hdis":[("People experiencing homelessness who used homeless response services","Homeless Data Integration System count for 2025. The count covers the whole Continuum of Care, so counties that share a Continuum of Care show the same number.")],
"ecm":[("Medi-Cal managed care members who received Enhanced Care Management (ECM)","DHCS county rate for the 12-month period shown. DHCS publishes a statewide member count and does not publish a statewide rate."),("Number of members who received ECM","DHCS count for the 12-month period shown.")],
}

BHP="DHCS Behavioral Health Transformation performance measure for fiscal year 2024-25, from the Behavioral Health Public County Profile. California is the DHCS statewide value. DHCS withholds small counts to protect privacy."
PLAN="From the county's Behavioral Health Services Act (BHSA) Integrated Plan for fiscal year 2026-27, as published by DHCS in the Behavioral Health Public County Profile. Counties submit these plans; DHCS publishes no statewide value."
CHSP="CDPH County Health Status Profiles, 2021 to 2023, adjusted for age. CDPH flags rates based on a small number of deaths, which can change a lot from year to year."
P.update({
"chdmort":[("Coronary heart disease deaths per 100,000 residents",CHSP+" Flagged counties: Sierra.")],
"clrdmort":[("Chronic lower respiratory disease deaths per 100,000 residents",CHSP+" Includes COPD and asthma. Flagged counties: Sierra.")],
"cancermort":[("Cancer deaths per 100,000 residents, all cancers",CHSP)],
"livermort":[("Chronic liver disease and cirrhosis deaths per 100,000 residents",CHSP+" Flagged counties: Colusa, Trinity, Sierra, Lassen, Modoc, and Plumas.")],
"alzmort":[("Alzheimer's disease deaths per 100,000 residents",CHSP+" Flagged counties: Del Norte, Trinity, Sierra, Lassen, Modoc, and Plumas.")],
"diabmort":[("Diabetes deaths per 100,000 residents",CHSP+" Flagged counties: Colusa, Trinity, Sierra, and Modoc.")],
"infmort":[("Infant deaths per 1,000 live births","CDPH County Health Status Profiles, births in 2020 to 2022. CDPH withholds rates for small counties and flags rates based on a small number of infant deaths, which can change a lot from year to year. Flagged counties: Glenn, Humboldt, Mendocino, Tehama, Marin, Napa, and Yolo.")],
"lbw":[("Babies born at low birthweight","CDPH County Health Status Profiles, 2021 to 2023. Low birthweight means under 2,500 grams (5.5 pounds).")],
"prenatal":[("Births with prenatal care that began in the first trimester","CDPH County Health Status Profiles, 2021 to 2023.")],
"firearm":[("Firearm deaths per 100,000 residents",CHSP+" Flagged counties: Colusa, Del Norte, Glenn, Trinity, Sierra, Lassen, Modoc, and Plumas.")],
"homicide":[("Homicide deaths per 100,000 residents",CHSP+" CDPH flags the rate in 17 of the dashboard counties.")],
"mvc":[("Motor vehicle crash deaths per 100,000 residents",CHSP+" Flagged counties: Colusa, Del Norte, Glenn, Trinity, Sierra, Modoc, and Plumas.")],
"bhPerfAccess":[("Emergency visits for mental illness followed by a mental health service within 7 days",BHP),("Emergency visits for substance use followed by a substance use service within 7 days",BHP),("Hospital stays for mental illness followed by a mental health service within 7 days",BHP),("New substance use disorder episodes with treatment started within 14 days",BHP)],
"bhPerfServices":[("Medi-Cal members with significant mental health needs who received at least 1 behavioral health service",BHP),("Medi-Cal members with significant mental health needs who received at least 3 behavioral health services",BHP),("Medi-Cal members with significant behavioral health needs experiencing or at risk of homelessness who received housing services",BHP)],
"bhPerfFoster":[("Children and youth ages 0 to 20 in foster care, per 10,000 Medi-Cal members ages 0 to 20",BHP),("Children and youth in foster care who received specialty mental health services",BHP)],
"bhPlanServed":[("People the county plans to serve in housing services",PLAN),("People the county plans to serve in mental health services",PLAN),("People the county plans to serve in substance use disorder services",PLAN)],
"bhPlanRevenue":[("Projected BHSA revenue",PLAN+" The trend shows the three fiscal years of the plan period.")],
"bhPlanReserve":[("Estimated prudent reserve at the end of the plan period",PLAN),("Maximum prudent reserve allowed for the county",PLAN)],
"bhPlanCost":[("Planned spending on housing services",PLAN),("Planned spending on mental health services",PLAN),("Planned spending on substance use disorder services",PLAN)],
"bhPlanAlloc":[("Share of planned Behavioral Health Services Act (BHSA) funds for Behavioral Health Services and Supports",PLAN+" The three shares add to 100 percent."),("Share of planned BHSA funds for Full Service Partnerships",PLAN),("Share of planned BHSA funds for Housing Interventions",PLAN)],
"bhPen":[("Medi-Cal members who received county mental health services","DHCS Behavioral Health Public County Profile, calendar year 2024. DHCS publishes no statewide value. Sutter and Yuba counties share one behavioral health system."),("Medi-Cal members who received substance use disorder treatment through the county","DHCS Behavioral Health Public County Profile, calendar year 2024. DHCS publishes no statewide value. Sutter and Yuba counties share one behavioral health system.")],
"wic":[("Number of pregnant people enrolled in WIC","CDPH count of certified WIC participants in December 2024. WIC is the Special Supplemental Nutrition Program for Women, Infants, and Children."),("Number of infants under age 1 enrolled in WIC","CDPH count of certified WIC participants in December 2024.")],
"hdis":[("Number of people who experienced homelessness and used homeless response services, Continuum of Care region","Homeless Data Integration System count for 2025. The count covers the whole Continuum of Care, so counties that share a Continuum of Care show the same number."),("Number of people who moved from homelessness into permanent housing, Continuum of Care region","Homeless Data Integration System count for 2025, for the whole Continuum of Care."),("People who returned to homelessness within 6 months of moving into permanent housing, Continuum of Care region","Homeless Data Integration System rate for 2025, for the whole Continuum of Care.")],
"asthmaED":[("Asthma emergency department visits per 10,000 residents","CDPH California Breathing rate, adjusted for age, using HCAI emergency department data."),("Asthma emergency department visits per 10,000 children ages 0 to 17","CDPH California Breathing rate using HCAI emergency department data.")],
"acsHousing":[("Renter households paying 35 percent or more of income on rent","U.S. Census Bureau American Community Survey estimate for 2020 to 2024. The Census Bureau publishes this band directly."),("Homeowners with a mortgage paying 35 percent or more of income on housing","U.S. Census Bureau American Community Survey estimate for 2020 to 2024.")],
"acsVehicle":[("Households with no vehicle","U.S. Census Bureau American Community Survey estimate for 2020 to 2024. Estimates for small counties have wider margins of error.")],
"acsBroadband":[("Households with a broadband internet subscription","U.S. Census Bureau American Community Survey estimate for 2020 to 2024.")],
"acsDisability":[("People with a disability","U.S. Census Bureau American Community Survey estimate for 2020 to 2024.")],
"acsLanguage":[("People age 5 and older who speak English less than very well","U.S. Census Bureau American Community Survey estimate for 2020 to 2024. Estimates for small counties have wider margins of error.")],
})
