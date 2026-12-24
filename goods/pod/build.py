"""One command for all POD products (CONTENT_VERSIONING.md s1):
    python3 build.py --preset {draft|standard|max} [ip ...]      then qa.py runs on what was built.
    python3 build.py --all        = standard (store files) + max (masters/max) + qa + contact sheet
Presets (podlib.PRESETS): draft = 150 dpi layout check in masters/draft (not committed); standard = store files at 300 dpi
(tees 4500x5400, die-cuts, A5 sheet, acrylic 600 dpi) in each IP folder; max = masters/max die-cuts + sheet at up to 600 dpi
(never past the art's native resolution: Plink is vector -> true 600 dpi; Ranta/Gloamrun scenes cap at their render size).
"""
import os, sys, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
IPS = ["ranta", "plink", "gloamrun"]

def run(ip, preset):
    print(f"== {ip} {preset}", flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, ip, "make_pod.py"), "--preset", preset], check=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard")
    ap.add_argument("--all", action="store_true"); a = ap.parse_args()
    ips = a.ips or IPS
    for pre in (["standard", "max"] if a.all else [a.preset]):
        for ip in ips: run(ip, pre)
        sub = [] if pre == "standard" else ["--dir", f"masters/{pre}"]
        subprocess.run([sys.executable, os.path.join(HERE, "qa.py"), *ips, *sub, "--json"])
    if a.all or a.preset == "standard":
        subprocess.run([sys.executable, os.path.join(HERE, "sheets.py")], check=True)
