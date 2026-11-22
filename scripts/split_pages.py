"""Split each PDF into per-page layout text so every extracted table can cite its PDF page."""
import subprocess, sys, os, json
RAW = "/mnt/user-data/uploads/Datathon Innovation"
docs = {
 "col2024": "COST OF LIVING INDICATORS.pdf",
 "col2023": "INDIKATOR KOS SARA HIDUP.pdf",
 "gs2024": "STATISTIK SISWAZAH.pdf",
 "skpg2024": "Laporan SKPG Tahun 2024.pdf",
 "spt2024": "Statistik Pendidikan Tinggi 2024.pdf",
 "mycol": "MyMahir-Malaysia-Critical-Occupations-List-MyCOL20242025-1773385490.pdf",
}
for key, fn in docs.items():
    path = os.path.join(RAW, fn)
    n = int([l for l in subprocess.run(["pdfinfo", path], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages")][0].split()[-1])
    os.makedirs(f"pages/{key}", exist_ok=True)
    out = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    parts = out.split("\f")
    for i, t in enumerate(parts[:n], start=1):
        open(f"pages/{key}/{i:03d}.txt", "w").write(t)
    print(key, n, "pages")
