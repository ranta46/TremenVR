"""One command for the digital packs (CONTENT_VERSIONING.md s1).
    python3 build.py --preset {draft|standard|max} [ip ...]   -> builds, then qa.py on what was built
    python3 build.py --all     = standard (store files in <ip>/) + max (masters/max/<ip>/) + qa + check sheets + zips
Presets (digilib.PRESETS): draft = half size in masters/draft (git-ignored);
standard = store files: phone 1170x2532 + Android 1080x2400, story 1080x1920, desktop 1920x1080, icons 1024;
max = masters/max: phone 1290x2796 + 1440x3200, story 1440x2560, desktop 2560x1440 + 3840x2160, icons 1024.
"""
import os, sys, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
IPS = ["ranta", "plink", "gloamrun"]
py = lambda *a: subprocess.run([sys.executable, *a], check=True, stdout=subprocess.DEVNULL)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard")
    ap.add_argument("--all", action="store_true"); a = ap.parse_args(); ips = a.ips or IPS
    for pre in (["standard", "max"] if a.all else [a.preset]):
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(lambda ip: py(os.path.join(HERE, ip, "make_digital.py"), "--preset", pre), ips))
        print(f"built {pre}: {', '.join(ips)}", flush=True)
        subprocess.run([sys.executable, os.path.join(HERE, "qa.py"), *ips, "--json", *([] if pre == "standard" else ["--dir", f"masters/{pre}"])])
    if a.all or a.preset == "standard":
        for ip in ips: py(os.path.join(HERE, "check.py"), ip)
        py(os.path.join(HERE, "sheet_all.py")); subprocess.run([sys.executable, os.path.join(HERE, "package.py")], check=True)
