"""Shared helpers for the CareerWorth extraction pipeline.
Each extractor reads per-page layout text (pdftotext -layout) so every row keeps its source PDF page."""
import re, os
import pandas as pd

PAGES = os.environ.get("CW_PAGES", "/home/claude/cw/pages")

STATES = ["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Pulau Pinang","Perak",
          "Perlis","Selangor","Terengganu","Sabah","Sarawak","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya"]

# DOSM state codes (as used in OpenDOSM / DOSM publications)
STATE_CODE = {"Johor":"01","Kedah":"02","Kelantan":"03","Melaka":"04","Negeri Sembilan":"05","Pahang":"06",
              "Pulau Pinang":"07","Perak":"08","Perlis":"09","Selangor":"10","Terengganu":"11","Sabah":"12",
              "Sarawak":"13","W.P. Kuala Lumpur":"14","W.P. Labuan":"15","W.P. Putrajaya":"16","Malaysia":"00"}

STATE_ALIASES = {"wp kuala lumpur":"W.P. Kuala Lumpur","w.p kuala lumpur":"W.P. Kuala Lumpur","kuala lumpur":"W.P. Kuala Lumpur",
                 "w.p. kuala lumpur":"W.P. Kuala Lumpur","wp labuan":"W.P. Labuan","w.p labuan":"W.P. Labuan","labuan":"W.P. Labuan",
                 "w.p. labuan":"W.P. Labuan","wp putrajaya":"W.P. Putrajaya","w.p putrajaya":"W.P. Putrajaya","putrajaya":"W.P. Putrajaya",
                 "w.p. putrajaya":"W.P. Putrajaya","penang":"Pulau Pinang","pulau pinang":"Pulau Pinang","malaysia":"Malaysia",
                 "jumlah":"Malaysia","total":"Malaysia",
                 "wilayah persekutuan kuala lumpur":"W.P. Kuala Lumpur","wilayah persekutuan labuan":"W.P. Labuan",
                 "wilayah persekutuan putrajaya":"W.P. Putrajaya","luar negara":"Abroad"}

def std_state(name):
    n = re.sub(r"\s+", " ", str(name)).strip()
    key = n.lower()
    if key in STATE_ALIASES: return STATE_ALIASES[key]
    for s in STATES:
        if s.lower() == key: return s
    return None

def page(doc, p):
    return open(f"{PAGES}/{doc}/{p:03d}.txt").read()

NUM = r"-?[\d,]+(?:\.\d+)?|n\.a\.|-"

def to_num(tok):
    tok = tok.strip()
    if tok in ("n.a.", "-", "", "n.a"): return None
    return float(tok.replace(",", ""))

def split_row(line):
    """Split a layout line into a leading label and trailing numeric tokens."""
    parts = [p for p in re.split(r"\s{2,}", line.strip()) if p != ""]
    if not parts: return None, []
    # collect numeric tokens from the right
    vals = []
    while parts and re.fullmatch(NUM, parts[-1].strip()):
        vals.insert(0, parts.pop())
    # tokens may be space-separated numbers in one chunk
    if parts:
        tail = parts[-1].split()
        extra = []
        while tail and re.fullmatch(NUM, tail[-1]):
            extra.insert(0, tail.pop())
        if extra and tail and re.search(r"[A-Za-z]", " ".join(tail)):
            parts[-1] = " ".join(tail); vals = extra + vals
    label = " ".join(parts).strip()
    return label, vals

def indent(line):
    return len(line) - len(line.lstrip(" "))

# ISCED-F 2013 broad field codes (official UNESCO classification used by MOHE)
FIELDS = {
 "00": ("Program dan kelayakan generik", "Generic programmes and qualifications"),
 "01": ("Pendidikan", "Education"),
 "02": ("Sastera dan kemanusiaan", "Arts and humanities"),
 "03": ("Sains sosial, kewartawanan dan maklumat", "Social sciences, journalism and information"),
 "04": ("Perniagaan, pentadbiran dan perundangan", "Business, administration and law"),
 "05": ("Sains semulajadi, matematik dan statistik", "Natural sciences, mathematics and statistics"),
 "06": ("Teknologi maklumat dan komunikasi", "Information and communication technologies"),
 "07": ("Kejuruteraan, pembuatan dan pembinaan", "Engineering, manufacturing and construction"),
 "08": ("Pertanian, perhutanan, perikanan dan veterinar", "Agriculture, forestry, fisheries and veterinary"),
 "09": ("Kesihatan dan kebajikan", "Health and welfare"),
 "10": ("Perkhidmatan", "Services"),
}

# ---- find an original download anywhere under the raw folder (works before and after 01_raw/ is organised into sub-folders)
import os as _os
RAW_DIR = _os.environ.get("CW_RAW", "/mnt/user-data/uploads/Datathon Innovation")
def find_raw(name, raw_dir=None):
    for root, _, files in _os.walk(raw_dir or RAW_DIR):
        if name in files:
            return _os.path.join(root, name)
    raise FileNotFoundError(f"{name} not found under {raw_dir or RAW_DIR}")
