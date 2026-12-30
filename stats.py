import json, os, urllib.request
from collections import Counter
from datetime import date

LOGIN = "aliyahusnaf"
QUERY = """{user(login:"%s"){
  contributionsCollection{contributionCalendar{totalContributions} totalCommitContributions totalPullRequestContributions}
  repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount nodes{name primaryLanguage{name}}}}}""" % LOGIN

req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY}).encode(),
                             {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
user = json.load(urllib.request.urlopen(req))["data"]["user"]
c, repos = user["contributionsCollection"], user["repositories"]

figures = [(c["contributionCalendar"]["totalContributions"], "Contributions, last year"),
           (c["totalCommitContributions"], "Commits, last year"),
           (c["totalPullRequestContributions"], "Pull requests, last year"),
           (repos["totalCount"], "Public repositories")]
langs = Counter(n["primaryLanguage"]["name"] for n in repos["nodes"] if n["primaryLanguage"] and n["name"] != LOGIN).most_common()
top = langs[:5] + ([("Other", sum(n for _, n in langs[5:]))] if len(langs) > 5 else [])
total = sum(n for _, n in top)

THEMES = {"light": ("#1f2328", "#59636e", ["#0550ae", "#1f6feb", "#54aeff", "#80ccff", "#b6e3ff", "#d1d9e0"]),
          "dark": ("#f0f6fc", "#9198a1", ["#4493f8", "#3b7ddd", "#3469c0", "#2d58a0", "#284a85", "#3d444d"])}
W, BAR_Y = 880, 140

for mode, (ink, muted, ramp) in THEMES.items():
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="224" viewBox="0 0 {W} 224">',
           '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Helvetica Neue",Arial,sans-serif;font-variant-numeric:tabular-nums}</style>']
    for i, (value, label) in enumerate(figures):
        x = i * W // 4
        out += [f'<text x="{x}" y="44" font-size="32" font-weight="600" fill="{ink}">{value:,}</text>',
                f'<text x="{x}" y="70" font-size="14" fill="{muted}">{label}</text>']
    out.append(f'<text x="0" y="{BAR_Y - 16}" font-size="14" fill="{muted}">Main language of each public repository</text>')
    x = 0.0
    for i, (name, n) in enumerate(top):
        w = n / total * W
        out.append(f'<rect x="{x:.1f}" y="{BAR_Y}" width="{max(w - 3, 2):.1f}" height="10" rx="2" fill="{ramp[i]}"/>')
        label, lx = f"{name} {n}", i * W // 6
        out += [f'<circle cx="{lx + 5}" cy="{BAR_Y + 43}" r="5" fill="{ramp[i]}"/>',
                f'<text x="{lx + 16}" y="{BAR_Y + 48}" font-size="14" fill="{ink}">{label}</text>']
        x += w
    out += [f'<text x="0" y="214" font-size="12" fill="{muted}">Updated {date.today():%d %b %Y}</text>', "</svg>"]
    open(f"stats-{mode}.svg", "w").write("\n".join(out))
