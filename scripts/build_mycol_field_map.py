"""Map MyCOL 'preferred study background' (employer survey, ISCED-F narrow/broad field names) to ISCED-F broad field codes.
Gives an employer-reported occupation -> field link, compared with the team's indicative crosswalk."""
import re, pandas as pd
d = pd.read_csv("/home/claude/cw/out/mycol_occupation_skills.csv", dtype={"masco_4d": str})
# ordered: longer / more specific phrases first; each match is removed before the next search
KW = [
 ("06", ["information and communication technologies", "computer use", "database and network", "software and applications"]),
 ("10", ["hygiene and occupational health services", "occupational health and safety", "transport services", "personal services", "security services", "hygiene", "sports", "travel, tourism", "hotel", "domestic services"]),
 ("07", ["architecture, surveying and town planning", "surveying", "town planning", "engineering, manufacturing and construction", "engineering technology", "engineering and engineering trades", "environmental protection technology",
         "electricity and energy", "electronics and automation", "mechanics and metal trades", "motor vehicles, ships and aircraft", "chemical engineering",
         "manufacturing and processing", "architecture", "building and civil engineering", "materials", "mining and extraction", "food processing", "engineering", "construction", "manufacturing"]),
 ("04", ["business, administration and law", "business and administration", "business and management", "management and administration", "accounting and taxation", "finance, banking and insurance",
         "marketing and advertising", "wholesale and retail", "secretarial and office work", "work skills", "law", "business", "administration"]),
 ("05", ["natural sciences, mathematics and statistics", "mathematics and statistics", "physical sciences", "biological and related sciences", "chemistry", "physics", "earth sciences", "environment", "natural sciences", "statistics", "mathematics", "biology"]),
 ("09", ["medicine", "nursing and midwifery", "pharmacy", "therapy and rehabilitation", "medical diagnostic", "dental", "welfare", "health"]),
 ("08", ["agriculture", "forestry", "fisheries", "veterinary", "horticulture", "crop and livestock"]),
 ("03", ["social and behavioural sciences", "journalism and information", "economics", "psychology", "political sciences", "sociology", "library", "journalism"]),
 ("02", ["audio-visual techniques and media production", "fashion, interior and industrial design", "fine arts", "handicrafts", "music and performing arts",
         "languages", "humanities", "history", "philosophy", "religion", "arts"]),
 ("01", ["teacher training", "education science", "education"]),
 ("00", ["literacy and numeracy", "personal skills", "basic programmes", "generic programmes"]),
]
rows = []
for _, r in d.iterrows():
    txt = r.preferred_study_background.lower() if isinstance(r.preferred_study_background, str) else ""
    if not txt: continue
    rest, found = txt, []
    for code, kws in KW:
        for k in kws:
            if k in rest:
                if code not in found: found.append(code)
                rest = rest.replace(k, " ")
    for rank, code in enumerate(found, start=1):
        rows.append(dict(masco_4d=r.masco_4d, occupation=r.occupation, field_code=code, mention_order=rank,
                         preferred_study_background=r.preferred_study_background,
                         mapping_status="EMPLOYER-REPORTED (MyCOL CfE survey) - keyword-mapped to ISCED-F broad field"))
    leftover = re.sub(r"\b(and|not elsewhere classified|not further defined|or|qualifications|inter-disciplinary programmes|inter- disciplinary programmes|involving)\b|[,\s]+", " ", rest).strip()
    if leftover: print("unmapped text:", r.masco_4d, "->", leftover)
m = pd.DataFrame(rows)
m.to_csv("/home/claude/cw/out/map_mycol_occupation_to_field_SURVEY.csv", index=False)
ind = pd.read_csv("/home/claude/cw/final/02_processed/mappings/map_mycol_occupation_to_field_INDICATIVE.csv", dtype={"masco_4d": str, "field_code": str})
ip = ind[ind.relevance == "primary"].set_index("masco_4d").field_code
first = m[m.mention_order == 1].set_index("masco_4d").field_code
anyf = m.groupby("masco_4d").field_code.apply(set)
common = first.index.intersection(ip.index)
agree_first = (first.loc[common] == ip.loc[common]).mean()
agree_any = sum(ip.loc[c] in anyf.loc[c] for c in common) / len(common)
print(f"occupations mapped: {m.masco_4d.nunique()} | indicative primary == survey first-mentioned: {agree_first:.0%} | indicative primary among survey fields: {agree_any:.0%}")
dis = [c for c in common if ip.loc[c] not in anyf.loc[c]]
print("disagreements:", [(c, d.set_index('masco_4d').occupation[c], ip.loc[c], sorted(anyf.loc[c])) for c in dis])

# ---- BEST mapping: employer-reported where available, else the indicative crosswalk (5 narrative reports + 4 regional-only occupations)
best = m.assign(relevance=lambda x: x.mention_order.map(lambda k: "primary" if k == 1 else "secondary"),
                mapping_basis="EMPLOYER-REPORTED (MyCOL survey)")[["masco_4d","occupation","field_code","relevance","mapping_basis"]]
fallback = ind[~ind.masco_4d.isin(best.masco_4d)].rename(columns={"occupation_name_en":"occupation"}).assign(mapping_basis="INDICATIVE (team judgement) - no survey data")
best = pd.concat([best, fallback[["masco_4d","occupation","field_code","relevance","mapping_basis"]]], ignore_index=True)
best.to_csv("/home/claude/cw/final/02_processed/mappings/map_mycol_occupation_to_field_BEST.csv", index=False)
print("BEST mapping rows:", len(best), "| occupations:", best.masco_4d.nunique(), "|", best.drop_duplicates("masco_4d").mapping_basis.value_counts().to_dict())
