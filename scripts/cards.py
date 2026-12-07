import json, os, urllib.request
U = os.environ["USER_LOGIN"]; T = os.environ["GH_TOKEN"]
q = """query($l:String!){user(login:$l){
 contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions restrictedContributionsCount contributionCalendar{totalContributions}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false){totalCount nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""
r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": U}}).encode(),
    {"Authorization": f"bearer {T}"})
u = json.load(urllib.request.urlopen(r))["data"]["user"]
c = u["contributionsCollection"]; repos = u["repositories"]
stars = sum(n["stargazerCount"] for n in repos["nodes"])
langs = {}
for n in repos["nodes"]:
    for e in n["languages"]["edges"]:
        k = e["node"]["name"]; langs.setdefault(k, [0, e["node"]["color"] or "#888"])[0] += e["size"]
top = sorted(langs.items(), key=lambda x: -x[1][0])[:6]; tot = sum(v[0] for _, v in top) or 1
F = "-apple-system,'SF Pro Display',Helvetica,Arial,sans-serif"
def win(title, body, w=420, h=210):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{F}">
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="#14070b" stroke="#3a1520"/>
<rect x="1" y="1" width="{w-2}" height="30" rx="13" fill="#1f0c12"/>
<circle cx="20" cy="16" r="5.5" fill="#ff5f57"/><circle cx="38" cy="16" r="5.5" fill="#febc2e"/><circle cx="56" cy="16" r="5.5" fill="#28c840"/>
<text x="{w/2}" y="20" text-anchor="middle" font-size="12" fill="#c9a3ab">{title}</text>{body}</svg>'''
rows = [("Total Stars", stars), ("Commits (1y)", c["totalCommitContributions"] + c["restrictedContributionsCount"]),
        ("Pull Requests", c["totalPullRequestContributions"]), ("Issues", c["totalIssueContributions"]),
        ("Contributions", c["contributionCalendar"]["totalContributions"]), ("Repositories", repos["totalCount"])]
b = ""
for i, (k, v) in enumerate(rows):
    y = 62 + i * 24
    b += f'<g opacity="0"><set attributeName="opacity" to="1" begin="{.2+i*.15:.2f}s" fill="freeze"/><text x="24" y="{y}" font-size="14" fill="#c9a3ab">{k}</text><text x="230" y="{y}" font-size="14" font-weight="700" fill="#ffe4e8" text-anchor="end">{v}</text></g>'
score = min(1, rows[4][1] / 1000); circ = 2 * 3.1416 * 46
b += f'''<circle cx="330" cy="120" r="46" fill="none" stroke="#3a1520" stroke-width="8"/>
<circle cx="330" cy="120" r="46" fill="none" stroke="#ff6b81" stroke-width="8" stroke-linecap="round" transform="rotate(-90 330 120)" stroke-dasharray="{circ}" stroke-dashoffset="{circ}">
<animate attributeName="stroke-dashoffset" from="{circ}" to="{circ*(1-max(score,.15))}" dur="1.4s" fill="freeze"/></circle>
<text x="330" y="128" text-anchor="middle" font-size="22" font-weight="800" fill="#ffe4e8">{rows[4][1]}</text>
<text x="330" y="186" text-anchor="middle" font-size="11" fill="#c9a3ab">contributions</text>'''
os.makedirs("dist", exist_ok=True)
open("dist/stats.svg", "w").write(win("My GitHub Stats", b))
b = ""
for i, (k, (sz, col)) in enumerate(top):
    y = 58 + i * 25; pct = sz / tot * 100; wd = 372 * pct / 100
    b += f'''<text x="24" y="{y}" font-size="12" fill="#ffe4e8">{k}</text><text x="396" y="{y}" font-size="11" fill="#c9a3ab" text-anchor="end">{pct:.1f}%</text>
<rect x="24" y="{y+5}" width="372" height="6" rx="3" fill="#2a1016"/><rect x="24" y="{y+5}" width="0" height="6" rx="3" fill="{col}">
<animate attributeName="width" from="0" to="{wd:.1f}" begin="{.2+i*.12:.2f}s" dur="1s" fill="freeze"/></rect>'''
open("dist/langs.svg", "w").write(win("Most Used Languages", b))
