import json, os, sys, urllib.request, datetime

USER = os.environ.get("GH_USER", "qusai-Kagalwala")
QUERY = """query($u:String!){user(login:$u){
 repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    tok = os.environ["GH_TOKEN"]
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {tok}", "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))["data"]["user"]

def stats(u):
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    today = datetime.date.today().isoformat()
    days = [d for d in days if d["date"] <= today]
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur = 0
    for d in reversed(days):
        if d["contributionCount"]: cur += 1
        elif d["date"] == today: continue
        else: break
    return cal["totalContributions"], cur, best, u["repositories"]["totalCount"]

def svg(score, cur, best, repos):
    level = max(1, score // 100)
    mono = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
    cells = [("SCORE", f"{score:06d}", "#58a6ff"), ("STREAK", f"{cur:02d}d", "#f2b01e"),
             ("BEST", f"{best:02d}d", "#3fb950"), ("REPOS", f"{repos:02d}", "#c9d1d9"), ("LEVEL", f"{level:02d}", "#d2a8ff")]
    w = 900; cw = w / len(cells)
    out = []
    for i, (k, v, c) in enumerate(cells):
        cx = cw * i + cw / 2
        out.append(f'<text x="{cx:.0f}" y="24" text-anchor="middle" fill="#6e7681" font-family="{mono}" font-size="11" letter-spacing="3">{k}</text>')
        out.append(f'<text x="{cx:.0f}" y="52" text-anchor="middle" fill="{c}" font-family="{mono}" font-size="24" font-weight="700" letter-spacing="2">{v}'
                   f'<animate attributeName="opacity" values="1;.78;1" dur="{2.4+i*.3:.1f}s" repeatCount="indefinite"/></text>')
        if i: out.append(f'<rect x="{cw*i:.0f}" y="14" width="1" height="46" fill="#30363d"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 74" width="{w}" height="74" role="img" aria-label="contribution score">'
            f'<rect width="{w}" height="74" rx="12" fill="#0d1117" stroke="#30363d"/>' + "".join(out) + '</svg>')

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/hud.svg"
    s = stats(fetch())
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w").write(svg(*s)); print(s)
