"""Extract the 66 MyCOL 2024/2025 occupation reports (skills, tools, qualification, hard-to-fill reasons).
Reports appear in the same order as Table 7 (national list); each starts with 'This occupation is included in the MyCOL.'"""
import re, glob, pandas as pd
PAGES = "/home/claude/cw/pages/mycol"
t7 = pd.read_csv("/mnt/user-data/outputs/scripts/manual/mycol_table7_national.csv", dtype={"masco_4d": str})

def clean(t):
    t = t.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'")
    t = re.sub(r"-\n\s*", "", t)              # hyphenated line breaks
    t = re.sub(r"\s+", " ", t)
    return t

reports = []
for f in sorted(glob.glob(f"{PAGES}/*.txt")):
    p = int(f[-7:-4])
    txt = open(f).read()
    if "This occupation is included in the MyCOL" in txt:
        reports.append((p, clean(txt)))
print("reports found:", len(reports))

def grab(pattern, text):
    m = re.search(pattern, text, flags=re.I)
    return m.group(1).strip(" .,") if m else None

PAT = {
 "job_titles_nominated": r"job titles nominated reflect mostly the need for (.+?)\.\s+(?:ii\.|The majority)",
 "experience_level_main": r"predominantly at the (.+?) level",
 "experience_years": r"equivalent to (.+?) of working experience",
 "minimum_qualification": r"A minimum of (.+?) qualification is required",
 "preferred_study_background": r"Priority is given to those with backgrounds? in (.+?)\.\s",
 "top_basic_skills": r"top basic skills needed for this occupation(?: group)? are (.+?)\.\s",
 "top_specific_skills": r"In terms of specific skills, the top requirements? (?:are|is) (?:expertise in )?(.+?)\.\s",
 "top_technology_tools": r"top technology tools nominated were (.+?)\.\s",
 "automation_outlook": r"majority of (?:the )?firms are (.+?) to automate",
 "hard_to_fill_vs_last_year": r"(?:claimed|mentioned) that this occupation is (.+?) as compared to a year ago",
 "average_time_to_fill": r"average time taken to fill these vacancies ranges? between (.+?)\.\s",
 "hard_to_fill_reasons": r"main reasons? (?:the|this) occupation is hard to fill (?:are|is) (.+?)\.\s",
 "employer_responses": r"firms are looking to (.+?)\.\s",
}
rows = []
for i, (p, text) in enumerate(reports):
    code = t7.masco_4d.iloc[i] if i < len(t7) else None
    r = dict(report_no=i+1, masco_4d=code, occupation=t7.occupation.iloc[i] if i < len(t7) else None, source_pdf_page=p)
    for k, pat in PAT.items():
        r[k] = grab(pat, text)
    r["report_format"] = "Employer survey template" if r["top_basic_skills"] else "Stakeholder consultation narrative (no structured skills fields)"
    body = text.split("This occupation is included in the MyCOL.", 1)[-1]
    r["report_text"] = re.sub(r"\s\d{2,3}\s*$", "", body).strip()
    rows.append(r)
df = pd.DataFrame(rows)
df["source"] = "TalentCorp MyCOL 2024/2025 occupation reports (CfE employer survey)"
df.to_csv("/home/claude/cw/out/mycol_occupation_skills.csv", index=False)
print("filled per field (of", len(df), "):"); print(df.drop(columns=["report_no","masco_4d","occupation","source_pdf_page","source"]).notna().sum().to_string())
