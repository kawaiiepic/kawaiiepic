"""Puts the profile pictures together. Run every night by .github/workflows/profile.yml.

    pip install pillow fonttools brotli && GITHUB_TOKEN=$(gh auth token) python scripts/build.py

To change what is shown, edit the lists below. The alt texts are in README.md.
The metalwork in art/ is rendered by blender/goth.py and only needs rendering again to change how it looks.
"""
import base64
import io
import json
import math
import os
import urllib.request
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
USER = os.environ.get("GH_USER", "kawaiiepic")

TITLE = "Flutter apps and\nLinux fixes."
LEDE = "I'm Mia. Mostly I write Flutter apps, and I run\nVoid Linux, so some of what's here exists\nbecause something didn't work on Void."

PETAL = "An anime streaming client\nfor Linux, Windows,\nAndroid and iOS."
CARDS = [("Orchid", "A music player for finding songs, building\na library and playing from add-ons.", ["Dart", "Flutter"]),
         ("EACv2-Void-Linux", "Gets Easy Anti-Cheat running on Void Linux,\nwhich uses runit instead of systemd.", ["Python", "runit"])]
HEADINGS = [("projects", "Projects"), ("activity", "GitHub stats")]
COUNTS = ["followers", "following", "organizations", "sponsoring", "sponsors", "starredRepositories", "watching", "packages", "issueComments"]
LANG_SKIP = {"CMake", "HTML", "CSS", "SCSS", "MDX", "Shell", "Dockerfile", "Ruby", "C", "ASP.NET"}

BONE, SOFT, FAINT, BLOOD, LINE = (246, 232, 214), (196, 181, 164), (160, 144, 128), (212, 26, 22), (87, 74, 63)
FACES = {"black": "GrenzeGotisch-Medium.woff2", "serif": "Alegreya-SemiBold.woff2", "sans": "AlegreyaSans-Regular.woff2", "caps": "AlegreyaSans-SmallCaps.woff2"}


# ------------------------------------------------------------------- drawing

@lru_cache(maxsize=None)
def _face(name):
    f, buf = TTFont(HERE / "fonts" / FACES[name]), io.BytesIO()
    f.flavor = None
    f.save(buf)
    return buf.getvalue()


@lru_cache(maxsize=None)
def font(name, size):
    return ImageFont.truetype(io.BytesIO(_face(name)), size)


@lru_cache(maxsize=None)
def art(name):
    return Image.open(HERE / "art" / f"{name}.png").convert("RGBA")


def words(im, xy, text, face, size, fill, anchor="ls", gap=0, align="left", shadow=False):
    if shadow:
        m = Image.new("L", im.size)
        ImageDraw.Draw(m).multiline_text(xy, text, font=font(face, size), fill=255, anchor=anchor, spacing=gap, align=align)
        im.paste((0, 0, 0, 255), (0, 3), m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, v * 2)))
    ImageDraw.Draw(im).multiline_text(xy, text, font=font(face, size), fill=fill, anchor=anchor, spacing=gap, align=align)


def diamond(im, x, y, r):
    ImageDraw.Draw(im).polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=BLOOD)


def star(im, right, base, n):
    if not n:
        return
    words(im, (right, base), str(n), "sans", 32, BONE, "rs")
    cx, cy = right - font("sans", 32).getlength(str(n)) - 22, base - 11
    big = Image.new("L", (128, 128))
    ImageDraw.Draw(big).polygon([(64 + (60 if i % 2 == 0 else 25) * math.sin(math.pi * i / 5), 66 - (60 if i % 2 == 0 else 25) * math.cos(math.pi * i / 5)) for i in range(10)], fill=255)
    im.paste(BLOOD, (round(cx - 14), round(cy - 14)), big.resize((28, 28), Image.LANCZOS))


def tags(im, x, base, names, size=30):
    for i, t in enumerate(names):
        if i:
            diamond(im, x + 16, base - 9, 5)
            x += 32
        words(im, (x, base), t, "sans", size, FAINT)
        x += font("sans", size).getlength(t)


def shot(im, name, box):
    x, y, w, h = box
    s = Image.open(HERE / "shots" / f"{name}.webp").convert("RGB")
    k = max(w / s.width, h / s.height)
    s = s.resize((math.ceil(s.width * k), math.ceil(s.height * k)), Image.LANCZOS)
    im.paste(s.crop(((s.width - w) // 2, 0, (s.width - w) // 2 + w, h)), (x, y))
    ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), outline=LINE, width=2)


def save(im, name):
    im.save(OUT / f"{name}.webp", quality=88, method=6, alpha_quality=95)


def uri(im, q=86):
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=q, method=6, alpha_quality=95)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def svg(name, w, h, body, css="", defs=""):
    """For pictures that move, or that need bigger words when they are shown small, as on a phone."""
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs><style>.n{{display:none}}'
        f'@media(max-width:560px){{.n{{display:inline}}.w{{display:none}}}}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{defs}</defs>{body}</svg>\n')


def layer(im, cls="", w=828, x=0, y=0):
    return f'<image class="{cls}" x="{x}" y="{y}" width="{w}" height="{im.height * w / im.width:g}" href="{uri(im)}"/>'


# ------------------------------------------------------------------ pictures

def hero():
    base = art("frame-hero").copy()
    words(base, (828, 87), USER, "black", 60, BONE, "ms")
    wide, narrow = Image.new("RGBA", base.size), Image.new("RGBA", base.size)
    words(wide, (108, 176), TITLE, "black", 108, BONE, "la", 2, shadow=True)
    words(wide, (112, 500), LEDE, "sans", 36, SOFT, "la", 12)
    words(narrow, (84, 150), TITLE.replace(" and\n", "\nand ").replace("Linux ", "Linux\n"), "black", 138, BONE, "la", 0, shadow=True)
    x, y, size = 478, 52, 322
    r = size * 2.06 / 7
    level, turn = r * .92, 2 * r

    def wave(lift, high):
        pts = " ".join(f"{i * 4} {level + lift + high * math.sin(i * 4 / turn * math.tau):.1f}" for i in range(int(2 * turn / 4) + 2))
        return f"M0 {level + lift:.1f}L{pts}V{turn}H0z"
    body = (layer(base) + f'<g transform="translate({x + size / 2 - r:.1f} {y + size / 2 - r:.1f})"><g clip-path="url(#ball)"><rect width="{turn:.1f}" height="{turn:.1f}" fill="url(#glass)"/>'
            f'<path class="sway back" d="{wave(-7, 4)}" fill="#4a0508"/><path class="sway" d="{wave(0, 5)}" fill="url(#blood)"/>'
            f'<circle class="glow" cx="{r:.1f}" cy="{turn * .86:.1f}" r="{r * .8:.1f}" fill="url(#lamp)"/><circle cx="{r:.1f}" cy="{r:.1f}" r="{r:.1f}" fill="url(#rim)"/>'
            f'<ellipse cx="{r * .62:.1f}" cy="{r * .42:.1f}" rx="{r * .34:.1f}" ry="{r * .17:.1f}" transform="rotate(-32 {r * .62:.1f} {r * .42:.1f})" fill="url(#shine)"/></g></g>'
            + layer(art("orb"), "", size, x, y) + layer(wide, "w") + layer(narrow, "n"))
    svg("hero", 828, 392, body,
        f".sway{{animation:s 7s linear infinite}}.back{{animation-duration:11s;animation-direction:reverse}}@keyframes s{{to{{transform:translateX(-{turn:.1f}px)}}}}"
        ".glow{animation:g 4.5s ease-in-out infinite alternate}@keyframes g{0%{opacity:.35}to{opacity:1}}",
        f'<clipPath id="ball"><circle cx="{r:.1f}" cy="{r:.1f}" r="{r:.1f}"/></clipPath><radialGradient id="glass" cy=".3"><stop stop-color="#1c1211"/><stop offset="1" stop-color="#050304"/></radialGradient>'
        '<linearGradient id="blood" x2="0" y2="1"><stop stop-color="#d81d1a"/><stop offset=".1" stop-color="#9c0b0f"/><stop offset=".55" stop-color="#6a0509"/><stop offset="1" stop-color="#2c0104"/></linearGradient>'
        '<radialGradient id="lamp"><stop stop-color="#ff4a2c" stop-opacity=".75"/><stop offset="1" stop-color="#ff2a18" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="rim"><stop offset=".72" stop-opacity="0"/><stop offset="1" stop-opacity=".8"/></radialGradient>'
        '<linearGradient id="shine" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".32"/><stop offset="1" stop-color="#fff" stop-opacity=".02"/></linearGradient>')


def petal(n):
    base = art("frame-wide").copy()
    shot(base, "petal", (56, 56, 960, 540))
    wide = Image.new("RGBA", base.size)
    words(wide, (1064, 166), "Petal", "black", 112, BONE)
    star(wide, 1588, 160, n)
    words(wide, (1066, 214), PETAL, "sans", 39, SOFT, "la", 10)
    tags(wide, 1066, 420, ["Dart", "Flutter", "media_kit"], 32)
    b = art("blade").crop((0, 0, 740, 64)).resize((532, 46), Image.LANCZOS)
    tube(wide, 1056, 520, 532 / 740, 1)
    wide.alpha_composite(b, (1056, 520))
    narrow = art("frame-wide").copy()
    shot(narrow, "petal", (56, 56, 1544, 540))
    dusk = Image.new("L", (1, 540))
    for y in range(540):
        dusk.putpixel((0, y), max(0, min(245, int((y - 160) * .85))))
    narrow.paste((8, 5, 6, 255), (56, 56), dusk.resize((1544, 540)))
    words(narrow, (104, 540), "Petal", "black", 200, BONE)
    svg("petal", 828, 326, layer(base, "w") + layer(wide, "w") + layer(narrow, "n"))


def card(name, text, langs, n):
    im = art("frame-card").copy()
    shot(im, name.lower(), (50, 50, 722, 414))
    words(im, (58, 536), name, "serif", 50, BONE)
    star(im, 764, 532, n)
    words(im, (58, 556), text, "sans", 34, SOFT, "la", 7)
    tags(im, 58, 676, langs)
    save(im, f"card-{name.lower()}")


def tube(im, x, y, k, full):
    """The inside of a blade, and the blood in it."""
    x0, x1, y0, y1 = x + 112 * k, x + 692 * k, y + 32 * k - 10 * k, y + 32 * k + 10 * k
    d = ImageDraw.Draw(im)
    d.rectangle((x0, y0, x1, y1), fill=(9, 5, 6, 255))
    end = x0 + max(8, (x1 - x0) * full)
    for i in range(int(y1 - y0) + 1):
        t = i / (y1 - y0)
        c = tuple(round(a + (b - a) * abs(t - .3) / .7) for a, b in zip((226, 34, 28), (74, 4, 8)))
        d.line((x0, y0 + i, end - i * .6, y0 + i), fill=(*c, 255))


def since(d):
    """Account facts, and the last fourteen days, brighter for more contributions."""
    im = art("frame-tools").copy()
    for i, (label, n) in enumerate((("Joined GitHub", f"{d['years']} years ago"), ("Followed by", f"{d['followers']} users"), ("Contributed to", f"{d['contributed']} repositories"))):
        y = 142 + i * 58
        words(im, (70, y), label, "sans", 38, SOFT)
        words(im, (752, y), n, "serif", 41, BONE, "rs")
    words(im, (70, 316), "Last 14 days", "sans", 38, SOFT)
    shades, top = [(24, 15, 15), (84, 10, 14), (132, 14, 17), (184, 20, 20), (240, 48, 34)], max(1, *d["days"])
    for i, n in enumerate(d["days"]):
        x = 70 + i * 49.4
        ImageDraw.Draw(im).rounded_rectangle((x, 336, x + 39, 375), 5, fill=shades[math.ceil(4 * n / top)], outline=LINE, width=2)
    save(im, "since")


def ledger(name, title, rows):
    im = art("frame-stats").copy()
    words(im, (411, 122), title, "black", 58, BONE, "ms")
    step = 446 / (len(rows) - 1)
    for i, (label, n) in enumerate(rows):
        y = round(186 + i * step)
        words(im, (84, y), label, "sans", 38, SOFT)
        words(im, (738, y), n if isinstance(n, str) else f"{n:,}", "serif", 41, BONE, "rs")
        if i:
            ImageDraw.Draw(im).line((84, y - step * .7, 738, y - step * .7), fill=(52, 41, 36), width=1)
    save(im, name)


def blades(d):
    im = art("frame-tools").copy()
    total = sum(d["langs"].values())
    for i, (name, size) in enumerate(sorted(d["langs"].items(), key=lambda kv: -kv[1])[:3]):
        y = 104 + i * 94
        words(im, (150, y + 28), name, "sans", 38, BONE)
        words(im, (740, y + 28), f"{size / total:.1%}", "sans", 36, SOFT, "rs")
        tube(im, 48, y + 32, .97, size / total)
        im.alpha_composite(art("blade").resize((718, 62), Image.LANCZOS), (48, y + 32))
    save(im, "blades")


def heading(slug, title):
    for theme, ink in (("dark", BONE), ("light", (42, 16, 12))):
        im = Image.new("RGBA", (1656, 150))
        words(im, (828, 104), title, "black", 92, ink, "ms")
        half = font("black", 92).getlength(title) / 2 + 40
        t = art("thorn")
        im.alpha_composite(t, (round(828 - half - t.width), 46))
        im.alpha_composite(t.transpose(Image.FLIP_LEFT_RIGHT), (round(828 + half), 46))
        save(im, f"h-{slug}-{theme}")


def button(name, label, look):
    im = art(f"button-{look}").copy()
    words(im, (220, 58), label, "serif", 36, BONE, "ms")
    save(im, f"button-{name}")


def footer():
    im = art("frame-foot").copy()
    halo = Image.new("L", im.size)
    ImageDraw.Draw(halo).ellipse((528, 130, 1128, 650), fill=120)
    halo = halo.filter(ImageFilter.GaussianBlur(90))
    inside = Image.new("L", im.size)
    inside.paste(halo.crop((52, 52, 1604, 348)), (52, 52))
    im.paste((190, 22, 18, 255), (0, 0), inside)
    im.alpha_composite(art("rose").resize((560, 280), Image.LANCZOS), (548, 69))
    im.alpha_composite(art("frame-foot").crop((0, 342, 1655, 400)), (0, 342))
    save(im, "footer")


# ---------------------------------------------------------------------- data

def ask(url, body=None):
    # METRICS_TOKEN belongs to the account, so its totals include private work. Only totals are drawn.
    req = urllib.request.Request("https://api.github.com/" + url, body and json.dumps(body).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-build"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit(f"GitHub said no: {out['errors']}")
    return out


def collect():
    q = f"""{{user(login:"{USER}"){{createdAt {' '.join(f"{k}{{totalCount}}" for k in COUNTS)}
      contributed:repositoriesContributedTo(first:1,includeUserRepositories:true,contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){{totalCount}}
      contributionsCollection{{restrictedContributionsCount totalPullRequestContributions totalPullRequestReviewContributions totalIssueContributions
        contributionCalendar{{weeks{{contributionDays{{contributionCount}}}}}}}}
      repositories(first:100,ownerAffiliations:OWNER){{totalCount totalDiskUsage nodes{{name isPrivate isFork stargazerCount forkCount watchers{{totalCount}}
        releases{{totalCount}} licenseInfo{{spdxId}} languages(first:20){{edges{{size node{{name}}}}}}}}}}}}}}"""
    u = ask("graphql", {"query": q})["data"]["user"]
    c, all_repos = u["contributionsCollection"], u["repositories"]
    own = [r for r in all_repos["nodes"] if not r["isFork"]]
    public = [r for r in own if not r["isPrivate"] and r["name"] != USER]
    langs, licenses = {}, {}
    for r in public:
        for e in r["languages"]["edges"]:
            if e["node"]["name"] not in LANG_SKIP:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    for r in own:
        spdx = (r["licenseInfo"] or {}).get("spdxId")
        if spdx and spdx != "NOASSERTION":
            licenses[spdx] = licenses.get(spdx, 0) + 1
    n = {k: u[k]["totalCount"] for k in COUNTS}
    # The same sum lowlighter/metrics used, so the number carries on from the old card.
    commits = ask(f"search/commits?q=author:{USER}&per_page=1")["total_count"] + c["restrictedContributionsCount"]
    born, now = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")), datetime.now(timezone.utc)
    return {
        "stars": {r["name"]: r["stargazerCount"] for r in public}, "langs": langs, "followers": n["followers"], "contributed": u["contributed"]["totalCount"],
        "years": now.year - born.year - ((now.month, now.day) < (born.month, born.day)),
        "days": [x["contributionCount"] for w in c["contributionCalendar"]["weeks"] for x in w["contributionDays"]][-14:],
        "activity": [("Commits", commits), ("Pull requests reviewed", c["totalPullRequestReviewContributions"]), ("Pull requests opened", c["totalPullRequestContributions"]),
                     ("Issues opened", c["totalIssueContributions"]), ("Issue comments", n["issueComments"])],
        "community": [("Organizations", n["organizations"]), ("Following", n["following"]), ("Sponsoring", n["sponsoring"]),
                      ("Starred repositories", n["starredRepositories"]), ("Watching", n["watching"])],
        "repositories": [("Repositories", all_repos["totalCount"]), ("Preferred license", max(licenses, key=licenses.get, default="none")),
                         ("Releases", sum(r["releases"]["totalCount"] for r in own)), ("Packages", n["packages"]), ("Storage used", f"{all_repos['totalDiskUsage'] / 1e6:.2f} GB"),
                         ("Sponsors", n["sponsors"]), ("Stargazers", sum(r["stargazerCount"] for r in own)), ("Forkers", sum(r["forkCount"] for r in own)),
                         ("Watchers", sum(r["watchers"]["totalCount"] for r in own))]}


def main():
    d = collect()
    OUT.mkdir(exist_ok=True)
    hero()
    petal(d["stars"].get("Petal", 0))
    for name, *rest in CARDS:
        card(name, *rest, d["stars"].get(name, 0))
    for h in HEADINGS:
        heading(*h)
    button("projects", "All projects", "red")
    button("discord", "Petal Discord", "black")
    since(d)
    ledger("stats-activity", "Activity and community", d["activity"] + d["community"])
    ledger("stats-repositories", "Repositories", d["repositories"])
    blades(d)
    footer()


if __name__ == "__main__":
    main()
