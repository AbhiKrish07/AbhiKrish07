import json, os, urllib.request, datetime
U = os.environ["USER_LOGIN"]; T = os.environ["GH_TOKEN"]
FEATURED = [("LEARNLOOPPROD", "LearnLoop", "A place to learn and practise new topics"),
            ("capturerecursion", "Capture", "Save and organise moments on web and phone"),
            ("IBMQUANT", "Quantum", "Experiments with IBM quantum computers"),
            ("campus_quicksplit", "QuickSplit", "Split shared costs with friends on campus")]
def gql(q, v):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": v}).encode(), {"Authorization": f"bearer {T}"})
    return json.load(urllib.request.urlopen(r))["data"]
d = gql("""query($l:String!){user(login:$l){name followers{totalCount}
 contributionsCollection{totalCommitContributions restrictedContributionsCount contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false){totalCount nodes{name stargazerCount pushedAt primaryLanguage{name color}
  languages(first:10,orderBy:{field:SIZE,direction:DESC}){totalSize edges{size node{name color}}}}}}}""", {"l": U})["user"]
cc = d["contributionsCollection"]; repos = d["repositories"]["nodes"]
days = [x["contributionCount"] for w in cc["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
best = cur = 0
for n in days:
    cur = cur + 1 if n else 0; best = max(best, cur)
total = cc["contributionCalendar"]["totalContributions"]
langs = {}
for r in repos:
    for e in r["languages"]["edges"]:
        langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"; MONO = "Menlo,Consolas,monospace"
BG, LINE, GREEN, VIOLET, TXT, DIM = "#0b0d17", "#272b45", "#7ee787", "#a78bfa", "#e6edf3", "#8b93b8"
def frame(w, h, title, right, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="e" x1="0" x2="1" spreadMethod="repeat"><stop offset="0" stop-color="{GREEN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{GREEN}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0" dur="6s" repeatCount="indefinite"/></linearGradient>
<style>.f{{animation:up .7s ease-out backwards}}@keyframes up{{from{{opacity:0;transform:translateY(8px)}}}}</style></defs>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{BG}" stroke="url(#e)" stroke-width="1.5"/>
<text x="24" y="34" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{GREEN}">{title}</text>
<text x="{w-24}" y="34" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}">{right}</text>
<line x1="24" x2="{w-24}" y1="48" y2="48" stroke="{LINE}"/>{body}</svg>'''
os.makedirs("dist", exist_ok=True)
# stats strip
stats = [(len(repos), "PROJECTS"), (total, "CONTRIBUTIONS"), (best, "BEST STREAK"), (len(langs), "LANGUAGES")]
b = ""
for i, (v, k) in enumerate(stats):
    x = 24 + i * 213
    b += f'''<g class="f" style="animation-delay:{i*.15}s"><rect x="{x}" y="66" width="197" height="86" rx="12" fill="#12152a" stroke="{LINE}"/>
<text x="{x+98}" y="110" text-anchor="middle" font-family="{SANS}" font-size="30" font-weight="800" fill="{TXT}">{v}</text>
<text x="{x+98}" y="136" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{DIM}">{k}</text></g>'''
open("dist/stats.svg", "w").write(frame(900, 176, "AT A GLANCE", "last 12 months", b))
# projects
by = {r["name"]: r for r in repos}
b = ""
for i, (slug, title, desc) in enumerate(FEATURED):
    r = by.get(slug, {}); col, row = i % 2, i // 2
    x, y = 24 + col * 432, 66 + row * 132
    lang = (r.get("primaryLanguage") or {"name": "Code", "color": DIM})
    tot = (r.get("languages") or {}).get("totalSize") or 1
    pct = round(100 * ((r.get("languages") or {}).get("edges") or [{"size": tot}])[0]["size"] / tot)
    days_ago = (datetime.datetime.utcnow() - datetime.datetime.strptime(r["pushedAt"], "%Y-%m-%dT%H:%M:%SZ")).days if r.get("pushedAt") else 0
    when = "today" if days_ago == 0 else f"{days_ago}d ago" if days_ago < 30 else f"{days_ago//30}mo ago"
    C = 2 * 3.1416 * 22
    b += f'''<g class="f" style="animation-delay:{i*.15}s"><rect x="{x}" y="{y}" width="420" height="118" rx="12" fill="#12152a" stroke="{LINE}"/>
<circle cx="{x+404}" cy="{y+16}" r="3.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>
<text x="{x+20}" y="{y+34}" font-family="{SANS}" font-size="19" font-weight="700" fill="{TXT}">{title}</text>
<text x="{x+20}" y="{y+56}" font-family="{SANS}" font-size="13" fill="{DIM}">{desc}</text>
<rect x="{x+20}" y="{y+72}" width="{len(lang['name'])*7.5+18}" height="20" rx="10" fill="none" stroke="{lang['color'] or DIM}"/>
<text x="{x+29}" y="{y+86}" font-family="{MONO}" font-size="11" fill="{lang['color'] or DIM}">{lang['name']}</text>
<text x="{x+20}" y="{y+108}" font-family="{MONO}" font-size="11" fill="{DIM}">updated {when}</text>
<circle cx="{x+370}" cy="{y+66}" r="22" fill="none" stroke="{LINE}" stroke-width="5"/>
<circle cx="{x+370}" cy="{y+66}" r="22" fill="none" stroke="{lang['color'] or GREEN}" stroke-width="5" stroke-linecap="round" transform="rotate(-90 {x+370} {y+66})" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C*(1-pct/100):.1f}">
<animate attributeName="stroke-dashoffset" from="{C:.1f}" to="{C*(1-pct/100):.1f}" dur="1.2s" fill="freeze"/></circle>
<text x="{x+370}" y="{y+70}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{TXT}">{pct}%</text></g>'''
open("dist/projects.svg", "w").write(frame(900, 344, "PROJECTS", f"{len(FEATURED)} featured", b))
# contribution city
weeks = cc["contributionCalendar"]["weeks"][-26:]
mx = max([x["contributionCount"] for w in weeks for x in w["contributionDays"]] + [1])
ox, oy, s = 470, 120, 11
b = f'''<text x="24" y="90" font-family="{SANS}" font-size="42" font-weight="800" fill="{TXT}">{total}</text>
<text x="24" y="114" font-family="{SANS}" font-size="13" fill="{DIM}">contributions in the last year</text>
<text x="24" y="136" font-family="{SANS}" font-size="13" fill="{DIM}">Each tower is one day. Taller means busier.</text>'''
tiles = []
for wi, w in enumerate(weeks):
    for di, x in enumerate(w["contributionDays"]):
        tiles.append((wi, di, x["contributionCount"]))
tiles.sort(key=lambda t: (t[0] + t[1]))
for wi, di, n in tiles:
    cx = ox + (wi - di) * s; cy = oy + (wi + di) * s * .5
    h = 3 + 70 * n / mx
    top = GREEN if n else "#1c2040"; left = "#3fa35a" if n else "#151830"; right = "#2b7a42" if n else "#10122a"
    if n and n / mx > .5: top, left, right = VIOLET, "#7c5cd6", "#5b3fb0"
    delay = (wi * 7 + di) * .006
    pts = lambda p: " ".join(f"{a:.1f},{c:.1f}" for a, c in p)
    b += f'''<g class="f" style="animation-delay:{delay:.2f}s"><polygon points="{pts([(cx,cy-h),(cx+s,cy+s*.5-h),(cx+s,cy+s*.5),(cx,cy)])}" fill="{right}"/>
<polygon points="{pts([(cx,cy-h),(cx-s,cy+s*.5-h),(cx-s,cy+s*.5),(cx,cy)])}" fill="{left}"/>
<polygon points="{pts([(cx,cy-h),(cx+s,cy+s*.5-h),(cx,cy+s-h),(cx-s,cy+s*.5-h)])}" fill="{top}"/></g>'''
open("dist/city.svg", "w").write(frame(900, 330, "CONTRIBUTION CITY", "last 6 months", b))
