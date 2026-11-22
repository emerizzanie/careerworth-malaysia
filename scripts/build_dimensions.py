"""Build dimension / mapping tables for CareerWorth (written to 02_processed/mappings and 03_outputs/star_schema)."""
import pandas as pd, numpy as np, os
from common import STATE_CODE, STATES
from common import FIELDS
OUT = "/home/claude/cw/final"
os.makedirs(f"{OUT}/02_processed/mappings", exist_ok=True)

# ---- dim_state: DOSM state codes + MyCOL 2024/2025 regions (as defined in MyCOL regional findings, pp.24-26)
REGION = {"Perlis":"Northern","Kedah":"Northern","Pulau Pinang":"Northern","Perak":"Northern",
          "Selangor":"Central","W.P. Kuala Lumpur":"Central","W.P. Putrajaya":"Central","Negeri Sembilan":"Central","Melaka":"Central",
          "Kelantan":"Eastern","Terengganu":"Eastern","Pahang":"Eastern","Johor":"Southern","Sabah":"Sabah","Sarawak":"Sarawak",
          "W.P. Labuan":None}
dim_state = pd.DataFrame([dict(state_code=STATE_CODE[s], state_name=s,
                               is_federal_territory=s.startswith("W.P."),
                               mycol_region=REGION[s],
                               mycol_region_note=("Not assigned to a region in MyCOL 2024/2025" if REGION[s] is None else "As defined in MyCOL 2024/2025"))
                          for s in STATES]).sort_values("state_code")
dim_state.to_csv(f"{OUT}/02_processed/mappings/dim_state.csv", index=False)

# ---- dim_field_of_study: ISCED-F 2013 broad fields (MOHE labels)
dim_field = pd.DataFrame([dict(field_code=c, field_name_en=en, field_name_ms=ms,
                               classification="ISCED-F 2013 broad field") for c, (ms, en) in FIELDS.items()])
dim_field.to_csv(f"{OUT}/02_processed/mappings/dim_field_of_study.csv", index=False)

# ---- dim_occupation (MASCO-2013 major groups) + label crosswalk for each source
occ = [
 ("1","Managers","Skilled","managers","Managers","Pengurus"),
 ("2","Professionals","Skilled","professionals","Professionals","Profesional"),
 ("3","Technicians and associate professionals","Skilled","technicians","Technicians and associate professionals","Juruteknik dan profesional bersekutu"),
 ("4","Clerical support workers","Semi-skilled","clerical","Clerical support workers","Pekerja sokongan perkeranian"),
 ("5","Service and sales workers","Semi-skilled","service_sales","Service and sales workers","Pekerja perkhidmatan dan jualan"),
 ("6","Skilled agricultural, forestry, livestock and fishery workers","Semi-skilled","agriculture","Skilled agricultural, forestry, livestock and fishery workers","Pekerja mahir pertanian, perhutanan, penternakan dan perikanan"),
 ("7","Craft and related trades workers","Semi-skilled","craft","Craft and related trades workers","Pekerja kemahiran dan pekerja pertukangan yang berkaitan"),
 ("8","Plant and machine operators and assemblers","Semi-skilled","operators","Plant and machine operators and assemblers","Operator mesin dan loji, dan pemasang"),
 ("9","Elementary occupations","Low-skilled","elementary","Elementary Occupations","Pekerja asas"),
 ("0","Armed forces occupations","Not classified by DOSM skill level",None,None,"Angkatan tentera"),
]
dim_occ = pd.DataFrame(occ, columns=["masco_major","occupation_name_en","dosm_skill_level","opendosm_wages_key","jmi_label","skpg_label_ms"])
dim_occ.to_csv(f"{OUT}/02_processed/mappings/dim_occupation_major.csv", index=False)

# ---- MyCOL 4-digit occupations (national Table 7 + regional Table 10 + Tables 8/9 flags)
t7 = pd.read_csv("manual/mycol_table7_national.csv", dtype={"masco_4d": str})
t10 = pd.read_csv("manual/mycol_table10_regional.csv", dtype={"masco_4d": str})
NEW = {"2262","2264","3111","3118","7231"}; PERSIST = {"1211","1214","1511","2141","2144","2182","2512","2522","3115"}
codes = sorted(set(t7.masco_4d) | set(t10.masco_4d))
names = {**dict(zip(t10.masco_4d, t10.occupation)), **dict(zip(t7.masco_4d, t7.occupation))}
dim4 = pd.DataFrame(dict(masco_4d=codes))
dim4["occupation_name_en"] = dim4.masco_4d.map(names)
dim4["masco_major"] = dim4.masco_4d.str[0]
dim4["masco_submajor"] = dim4.masco_4d.str[:2]
dim4["in_mycol_national_2024_25"] = dim4.masco_4d.isin(t7.masco_4d)
dim4["in_mycol_regional_2024_25"] = dim4.masco_4d.isin(t10.masco_4d)
dim4["new_in_mycol_2024_25"] = dim4.masco_4d.isin(NEW)
dim4["in_every_mycol_edition"] = dim4.masco_4d.isin(PERSIST)
dim4.to_csv(f"{OUT}/02_processed/mappings/dim_occupation_4d_mycol.csv", index=False)

# ---- Indicative crosswalk: MyCOL occupation -> most relevant field(s) of study.
# Team judgement based on ISCED-F 2013 detailed-field content and MASCO-2013 sub-major group definitions.
# NOT an official crosswalk; used only to surface "critical occupations to explore" for a field.
RULES_SUBMAJOR = {"11":("04",None),"12":("04",None),"14":("04","10"),"15":("06",None),"21":("07",None),"22":("09",None),"23":("01",None),
                  "24":("04",None),"25":("06",None),"26":("03","02"),"31":("07",None),"32":("09",None),"33":("04",None),"35":("06",None),
                  "72":("07",None),"73":("02","07"),"74":("07",None),"81":("07",None),"83":("10","07")}
OVERRIDE = {"1311":("08",None),"1321":("07",None),"1324":("04","10"),"1213":("04","03"),
            "2113":("05",None),"2121":("05","06"),"2166":("02","06"),"2263":("09","05"),"2311":("ANY",None),"2426":("05","07"),
            "2431":("04","03"),"2432":("03","04"),"2541":("02","06"),"2542":("06","02"),"2543":("02","06"),
            "3111":("05","07"),"3134":("07",None),"3221":("09",None),"7322":("02",None),
            "8332":("10",None),"8341":("08","07"),"8343":("07","10")}
cw = []
for _, r in dim4.iterrows():
    prim, sec = OVERRIDE.get(r.masco_4d, RULES_SUBMAJOR.get(r.masco_submajor, (None, None)))
    basis = "4-digit override" if r.masco_4d in OVERRIDE else "MASCO sub-major group rule"
    for code, rel in [(prim, "primary"), (sec, "secondary")]:
        if code: cw.append(dict(masco_4d=r.masco_4d, occupation_name_en=r.occupation_name_en, field_code=code, relevance=rel,
                                basis=basis, mapping_status="INDICATIVE - team judgement, not an official crosswalk"))
cw = pd.DataFrame(cw)
missing = set(dim4.masco_4d) - set(cw.masco_4d)
assert not missing, missing
cw.to_csv(f"{OUT}/02_processed/mappings/map_mycol_occupation_to_field_INDICATIVE.csv", index=False)

# ---- Industry: JMI uses MSIC 2008 sections; SKPG/SWS use 5 broad sectors -> map sections to broad sectors
MSIC = [("A","Agriculture, forestry and fishing","agriculture"),("B","Mining and quarrying","mining"),("C","Manufacturing","manufacturing"),
        ("D","Electricity, gas, steam and air conditioning supply","services"),("E","Water supply, sewerage, waste management and remediation activities","services"),
        ("F","Construction","construction"),("G","Wholesale and retail trade; repair of motor vehicles and motorcycles","services"),
        ("H","Transportation and storage","services"),("I","Accommodation and food service activities","services"),("J","Information and communication","services"),
        ("K","Financial and insurance/ takaful activities","services"),("L","Real estate activities","services"),
        ("M","Professional, scientific and technical activities","services"),("N","Administrative and support service activities","services"),
        ("O","Public administration and defence; compulsory social security","services"),("P","Education","services"),
        ("Q","Human health and social work activities","services"),("R","Arts, entertainment and recreation","services"),
        ("S","Other service activities","services"),("T","Activities of households as employers","services"),
        ("U","Activities of extraterritorial organizations and bodies","services"),("X","Unclassified",None)]
dim_ind = pd.DataFrame(MSIC, columns=["msic_section","industry_name_en","broad_sector"])
dim_ind["broad_sector_note"] = "DOSM convention: Electricity/gas/water (D,E) counted under Services in the 5-sector split"
dim_ind.to_csv(f"{OUT}/02_processed/mappings/dim_industry.csv", index=False)
print("dim_state", len(dim_state), "| dim_field", len(dim_field), "| dim_occ", len(dim_occ), "| mycol 4d", len(dim4),
      "(national", dim4.in_mycol_national_2024_25.sum(), "regional", dim4.in_mycol_regional_2024_25.sum(), ") | crosswalk rows", len(cw))
print(cw.groupby(["field_code","relevance"]).size().unstack(fill_value=0))
