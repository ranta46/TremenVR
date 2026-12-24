"""X24 printable cards - one command for all 3 IPs (CONTENT_VERSIONING.md s1).
    python3 build.py --preset {draft|standard|max} [ip ...]     then qa.py checks what was built
    python3 build.py --all     = standard (store files, committed) + max (masters/max, 600 dpi, git-ignored, ~3 min) + qa
Presets (cardlib.PRESETS): draft 150 dpi layout check (masters/draft) | standard 300 dpi store files in <ip>/ |
max 600 dpi with the art re-drawn at 2x (vector/engine re-render, never upsampled) in <ip>/masters/max.
Needs TheHush cloned next to TremenVR (Gloamrun engine) and pip cairocffi (Plink).
"""
import os, sys, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
IPS = ["ranta", "plink", "gloamrun"]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard")
    ap.add_argument("--all", action="store_true"); a = ap.parse_args()
    ips = a.ips or IPS
    rc = 0
    for pre in (["standard", "max"] if a.all else [a.preset]):
        for ip in ips:
            print(f"== {ip} {pre}", flush=True)
            subprocess.run([sys.executable, os.path.join(HERE, ip, "make_cards.py"), "--preset", pre], check=True)
        rc |= subprocess.run([sys.executable, os.path.join(HERE, "qa.py"), "--preset", pre, *ips]).returncode
    sys.exit(rc)
