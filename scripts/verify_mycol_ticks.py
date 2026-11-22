"""Independent pixel-level verification of the manual transcription of MyCOL Table 10 (tick matrix).
Cell grid is found from the orange table lines; a cell is 'ticked' if it holds enough navy pixels."""
import numpy as np, pandas as pd, sys
from PIL import Image
IMG_DIR = sys.argv[1] if len(sys.argv) > 1 else "."
man = pd.read_csv("/mnt/user-data/outputs/scripts/manual/mycol_table10_regional.csv")
REG = ["northern","central","eastern","southern","sabah","sarawak"]
def runs(m, gap=3):
    idx = np.where(m)[0]; g = [[idx[0]]]
    for i in idx[1:]: (g[-1].append(i) if i - g[-1][-1] <= gap else g.append([i]))
    return [int(np.mean(x)) for x in g]
def grid_ticks(path):
    im = np.array(Image.open(path).convert("RGB")).astype(int); R, G, B = im[:,:,0], im[:,:,1], im[:,:,2]
    orange = (R>200)&(G>120)&(G<200)&(B<120); navy = (B>R+20)&(R<90)&(G<90); h, w = orange.shape
    v = sorted(runs(orange.sum(axis=0) > h*0.25)); hl = runs(orange.sum(axis=1) > w*0.35)
    cb = v[2:] + [v[-1] + (v[-1] - v[-2])]          # 6 region columns; right border has no orange line
    assert len(cb) == 7, (path, v)
    # hl[0]/hl[1] are header lines; the last data row has no bottom border, so add one at median row height
    bounds = hl[1:]
    step = int(np.median(np.diff(bounds)))
    bounds = bounds + [bounds[-1] + step]
    out = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        if b - a < 25: continue
        out.append([int(navy[a+3:b-3, cb[i]+3:cb[i+1]-3].sum() > 60) for i in range(6)])
    return out
det = []
for img in ["t10-046-L.png","t10-046-R.png","t10-047-L.png","t10-047-R.png"]:
    det += grid_ticks(f"{IMG_DIR}/{img}")
det = pd.DataFrame(det, columns=REG)
assert len(det) == len(man), (len(det), len(man))
diff = det.values != man[REG].values
print(f"rows={len(det)} cells={diff.size} mismatches={int(diff.sum())}")
for r, c in zip(*np.where(diff)):
    print("  MISMATCH row", man.no[r], man.occupation[r], REG[c], "manual", man[REG].values[r,c], "pixel", det.values[r,c])
