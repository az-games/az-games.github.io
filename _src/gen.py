# Builds the AZ Games site into ./_out.
# Games listed in schedule.json stay hidden until their date (Vietnam time).
import datetime, json, os, sys, runpy, shutil
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
today = os.environ.get("BUILD_DATE") or datetime.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat()
sched = json.load(open("schedule.json"))

import data
data.NEW = [g for g in data.NEW if sched.get(g[0], "0000-00-00") <= today]

shutil.rmtree("_out", ignore_errors=True)
sys.argv = ["build.py", "_out"]
runpy.run_path("build.py", run_name="__main__")

sm = open("sitemap_base.xml").read()
add = ""
for slug, day in sorted(sched.items(), key=lambda x: x[1]):
    if day <= today and f"/{slug}<" not in sm:
        add += f"<url><loc>https://az-games.github.io/{slug}</loc><lastmod>{day}</lastmod><priority>0.8</priority></url>\n"
open("_out/sitemap.xml", "w").write(sm.replace("</urlset>", add + "</urlset>"))
print("build date", today, "games live:", len(data.NEW))
