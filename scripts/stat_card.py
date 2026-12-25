"""Draw stats.svg from public GitHub data. Needs the gh CLI: python scripts/stat_card.py"""
import json, subprocess
from collections import Counter
from datetime import date
from pathlib import Path

USER = "voidee07"
LANGS = {"Python": "#ff9d5c", "JavaScript": "#ffd166", "TypeScript": "#c792ff", "C++": "#ff6f91"}
QUERY = """{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions
weeks{contributionDays{contributionCount}}}}
repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){nodes{name languages(first:20){nodes{name}}}}}}""" % USER


def gh(*args):
    return json.loads(subprocess.run(["gh", "api", *args], check=True, capture_output=True, encoding="utf-8").stdout)


user = gh("graphql", "-f", "query=" + QUERY)["data"]["user"]
merged = gh(f"search/issues?q=author:{USER}+is:pr+is:merged+is:public+-user:{USER}&per_page=1")["total_count"]
calendar = user["contributionsCollection"]["contributionCalendar"]
total = calendar["totalContributions"]
weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in calendar["weeks"]][-52:]
langs = Counter(l["name"] for r in user["repositories"]["nodes"] if r["name"] != USER for l in r["languages"]["nodes"])

out = []
peak = max(weeks) or 1
for i, n in enumerate(weeks):
    h = 4 + 66 * n / peak
    color = "#3d2560" if n == 0 else "#ff8a3d" if n == peak else "#a56bff"
    out.append(f'<rect x="{40 + i * 8.6:.1f}" y="{246 - h:.1f}" width="6" height="{h:.1f}" rx="1.5" fill="{color}"/>')
for i, (name, color) in enumerate(LANGS.items()):
    y, n = 92 + i * 41, langs[name]
    out.append(f'<text x="540" y="{y}" class="t">{name}</text><text x="800" y="{y}" class="m" text-anchor="end">{n} repos</text>')
    out.append(f'<rect x="540" y="{y + 9}" width="260" height="7" rx="3.5" fill="#3d2560"/>')
    out.append(f'<rect x="540" y="{y + 9}" width="{260 * n / max(langs[l] for l in LANGS):.0f}" height="7" rx="3.5" fill="{color}"/>')

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 290" role="img" aria-labelledby="a">
<title id="a">{total} contributions in the last year, {merged} pull requests merged into public projects. Repos using {", ".join(f"{l}: {langs[l]}" for l in LANGS)}.</title>
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.n{{font-size:44px;font-weight:700;fill:#ff9d5c}} .t{{font-size:15px;fill:#f4ecff}} .m{{font-size:13px;fill:#b9a3da}}
.g{{animation:f 2.6s ease-in-out infinite}} @keyframes f{{50%{{opacity:.55}}}}
@media (prefers-reduced-motion:reduce){{.g{{animation:none}}}}
</style>
<rect x="1" y="1" width="838" height="288" rx="14" fill="#1b1030" stroke="#4a2d75" stroke-width="2"/>
<text x="40" y="82" class="n">{total}</text><text x="40" y="108" class="m">contributions, last year</text>
<text x="262" y="82" class="n">{merged}</text><text x="262" y="108" class="m">open source PRs merged</text>
<text x="540" y="56" class="m">languages across my public repos</text>
{"".join(out)}
<text x="40" y="268" class="m">weekly activity</text>
<text x="486" y="268" class="m" text-anchor="end">best week: {peak}</text>
<g transform="translate(448 34) scale(3)" shape-rendering="crispEdges"><path fill="#6fbf73" d="M5 0h2v2H5z"/><path fill="#ff8a3d" d="M2 2h8v1h1v1h1v5h-1v1h-1v1H2v-1H1V9H0V4h1V3h1z"/><path class="g" fill="#ffe08a" d="M3 5h2v2H3zM7 5h2v2H7zM3 8h6v1H3z"/></g>
</svg>
"""
Path(__file__).resolve().parent.parent.joinpath("stats.svg").write_text(svg, encoding="utf-8", newline="\n")
print(f"{date.today()}: {total} contributions, {merged} merged PRs, {dict(langs.most_common(6))}")
