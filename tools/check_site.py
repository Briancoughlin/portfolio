"""Check a built copy of the site: python tools/check_site.py _site"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

BASE = "/portfolio/"
# Addresses that have been shared, so they must keep working.
ADDRESSES = """index.html achievements.html experience.html projects.html references.html how-i-work.html
artifacts/ai-infrastructure.html artifacts/ai-pm-playbook.html
artifacts/ai-product-cycle.html artifacts/change-management.html
artifacts/data-sovereignty.html artifacts/engagement-metrics.html
artifacts/whitepapers.html artifacts/built-it-anyway.html artifacts/bagtriage.html
assets/focusboard.png assets/spellloom.png assets/spellloom-card.png
endorsements/larry-hryb.html endorsements/osman.html
assets/ai-cycle-chart.png assets/Brian-Coughlin-CV.pdf""".split()
TRACKERS = ("googletagmanager", "google-analytics", "gtag(", "fonts.googleapis", "fonts.gstatic")


def problems(site):
    site = Path(site).resolve()
    found = [f"missing: {a}" for a in ADDRESSES if not (site / a).is_file()]
    for page in sorted(site.rglob("*.html")):
        name = page.relative_to(site).as_posix()
        text = page.read_text(encoding="utf-8")
        found += [f"{name}: loads {t}" for t in TRACKERS if t in text]
        if text.count('<nav class="site-nav"') != 1:
            found.append(f"{name}: needs exactly one menu")
        if text.count("</footer>") != 1:
            found.append(f"{name}: needs exactly one footer")
        if text.startswith("---") or "{{" in text or "{%" in text:
            found.append(f"{name}: template code was not rendered")
        for link in re.findall(r'(?:href|src)="([^"]*)"', text):
            path = unquote(link.split("#")[0].split("?")[0])
            if not path or re.match(r"[a-z]+:|//", path):
                continue
            if path.startswith(BASE):
                target = site / path[len(BASE):]
            elif path.startswith("/"):
                found.append(f"{name}: link outside the site: {link}")
                continue
            else:
                target = page.parent / path
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                found.append(f"{name}: broken link: {link}")
    return found


if __name__ == "__main__":
    issues = problems(sys.argv[1])
    print("\n".join(issues) or "Site check passed")
    sys.exit(1 if issues else 0)
