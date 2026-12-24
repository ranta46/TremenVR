"""X25 2027 calendar pack - one command for all 3 IPs (CONTENT_VERSIONING.md s1).
    python3 build.py --preset {draft|standard|max} [ip ...]   then qa.py checks what was built
    python3 build.py --all    = standard (print PDFs, 4 variants x 13 pages per IP) + qa ; add --max for 600 dpi masters
Presets (callib.PRESETS): draft 120 dpi A4-Sunday only (masters/draft) | standard 300 dpi print PDFs in <ip>/print |
max 600 dpi PNG page masters with the art re-drawn at 2x (masters/max, git-ignored).
Each IP also builds its 12 monthly WALLPAPERS (wallib.py, X25b: phone 1170x2532 + 1080x2400, desktop 1920x1080, Sun + Mon) -> <ip>/wallpapers/; qa_walls.py checks them.
Output PDFs + wallpapers are git-ignored (72 MB, rebuilt in ~3 min): run this before packaging (docs.py makes the zips in dist/).
Needs TheHush cloned next to TremenVR (Gloamrun engine) and pip cairocffi (Plink).
"""
import os, sys, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
IPS = ["ranta", "plink", "gloamrun"]
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard")
    ap.add_argument("--all", action="store_true"); ap.add_argument("--max", action="store_true"); a = ap.parse_args()
    ips = a.ips or IPS
    presets = (["standard"] + (["max"] if a.max else [])) if a.all else [a.preset]
    rc = 0
    for pre in presets:
        for ip in ips:                                     # one IP at a time: 3 parallel jobs (52 pages of 300 dpi each in memory) hit the 8 GB cloud limit
            for part in ("print", "walls"):
                rc |= subprocess.run([sys.executable, os.path.join(HERE, ip, "make_calendar.py"), "--preset", pre, "--part", part]).returncode
        rc |= subprocess.run([sys.executable, os.path.join(HERE, "qa.py"), "--preset", pre, *ips]).returncode
        rc |= subprocess.run([sys.executable, os.path.join(HERE, "qa_walls.py"), "--preset", pre, *ips]).returncode   # X25b wallpapers
    sys.exit(rc)
