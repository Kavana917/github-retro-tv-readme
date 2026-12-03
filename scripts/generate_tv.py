import html
import json
import os
import urllib.request

USERNAME = os.environ.get("GH_USERNAME") or os.environ.get("GITHUB_REPOSITORY_OWNER")
TOKEN = os.environ.get("GITHUB_TOKEN")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    bio
    location
    company
    followers { totalCount }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          primaryLanguage { name }
        }
      }
    }
    repositories(first: 25, ownerAffiliations: OWNER, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
      nodes {
        name
        description
        primaryLanguage { name }
        languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_github_data():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Retro-TV-README-Generator",
        },
    )
    with urllib.request.urlopen(req) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def esc(text, max_len=None):
    text = str(text or "").strip()
    if max_len and len(text) > max_len:
        text = text[: max_len - 1].rstrip() + "…"
    return html.escape(text)


def shared_defs(clip_id, sx, sy, sw, sh, rx, uid):
    return f'''
  <defs>
    <pattern id="scanlines_{uid}" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.28"/>
    </pattern>
    <radialGradient id="crtGlow_{uid}" cx="50%" cy="50%" r="65%">
      <stop offset="0%" stop-color="#193322"/>
      <stop offset="75%" stop-color="#0d1a12"/>
      <stop offset="100%" stop-color="#060c08"/>
    </radialGradient>
    <linearGradient id="sweepGrad_{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#4ade80" stop-opacity="0"/>
      <stop offset="50%" stop-color="#4ade80" stop-opacity="0.22"/>
      <stop offset="85%" stop-color="#86efac" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#4ade80" stop-opacity="0"/>
    </linearGradient>
    <filter id="phosphor_{uid}" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="1.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="{clip_id}">
      <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="{rx}"/>
    </clipPath>
  </defs>'''


def scanning_beam(sx, sy, sw, sh, uid, dur="3.8s"):
    return f'''
    <g>
      <rect x="{sx}" y="{sy - 24}" width="{sw}" height="24" fill="url(#sweepGrad_{uid})"/>
      <line x1="{sx}" y1="{sy - 3}" x2="{sx + sw}" y2="{sy - 3}" stroke="#86efac" stroke-width="1.4" stroke-opacity="0.65"/>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="0 {sh + 28}" dur="{dur}" repeatCount="indefinite"/>
    </g>'''


def brown_plaque_shell(uid, height, header_left, header_right, inner_svg, dur="4.0s"):
    sx, sy, sw, sh = 26, 22, 748, height - 44
    clip_id = f"clip_{uid}"
    return f'''<svg width="800" height="{height}" viewBox="0 0 800 {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  {shared_defs(clip_id, sx, sy, sw, sh, 16, uid)}

  <!-- Compact Brown Wooden Frame -->
  <rect x="4" y="4" width="792" height="{height - 8}" rx="22" fill="#6b442a" stroke="#3d2414" stroke-width="4"/>
  <rect x="11" y="11" width="778" height="{height - 22}" rx="17" fill="#593720" stroke="#7d5235" stroke-width="1.5"/>

  <!-- Dark Bezel -->
  <rect x="19" y="16" width="762" height="{height - 32}" rx="18" fill="#1c1917" stroke="#2e2925" stroke-width="2"/>

  <!-- CRT Screen -->
  <g clip-path="url(#{clip_id})">
    <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#crtGlow_{uid})"/>

    <!-- Header -->
    <text x="48" y="48" fill="#4ade80" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="15" font-weight="700" letter-spacing="2.2" filter="url(#phosphor_{uid})">{esc(header_left)}</text>
    <text x="752" y="48" text-anchor="end" fill="#86efac" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12" font-weight="700" letter-spacing="1.4" opacity="0.85">{esc(header_right)}</text>
    <line x1="48" y1="57" x2="752" y2="57" stroke="#22c55e" stroke-opacity="0.25" stroke-width="1"/>

    {inner_svg}

    {scanning_beam(sx, sy, sw, sh, uid, dur)}
    <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#scanlines_{uid})"/>
  </g>
</svg>'''


def full_tv_shell(uid, channel_num, title, username, inner_svg):
    height = 340
    sx, sy, sw, sh = 38, 34, 574, 272
    clip_id = f"clip_{uid}"
    return f'''<svg width="800" height="{height}" viewBox="0 0 800 {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  {shared_defs(clip_id, sx, sy, sw, sh, 22, uid)}

  <!-- Compact Wooden TV Cabinet -->
  <rect x="6" y="6" width="788" height="{height - 12}" rx="28" fill="#6b442a" stroke="#3d2414" stroke-width="4.5"/>
  <rect x="15" y="15" width="770" height="{height - 30}" rx="22" fill="#593720" stroke="#7d5235" stroke-width="1.5"/>

  <!-- Screen Bezel -->
  <rect x="29" y="26" width="592" height="{height - 52}" rx="26" fill="#1c1917" stroke="#2e2925" stroke-width="2.5"/>

  <!-- CRT Screen -->
  <g clip-path="url(#{clip_id})">
    <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#crtGlow_{uid})"/>

    <!-- Header Bar -->
    <text x="64" y="66" fill="#4ade80" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="17" font-weight="700" letter-spacing="2.5" filter="url(#phosphor_{uid})">{esc(title)}</text>
    <text x="586" y="66" text-anchor="end" fill="#4ade80" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="14" font-weight="700" letter-spacing="1.8" opacity="0.85">CH {channel_num}</text>
    <line x1="64" y1="77" x2="586" y2="77" stroke="#22c55e" stroke-opacity="0.25" stroke-width="1"/>

    {inner_svg}

    <!-- LIVE Indicator -->
    <circle cx="546" cy="290" r="3.5" fill="#ef4444" opacity="0.9"/>
    <text x="555" y="294" fill="#4ade80" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="10.5" letter-spacing="1.4" opacity="0.7">LIVE</text>

    {scanning_beam(sx, sy, sw, sh, uid, dur="3.3s")}
    <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#scanlines_{uid})"/>
    <path d="M46 42 Q325 55 604 42 L604 74 Q325 62 46 74 Z" fill="#ffffff" fill-opacity="0.03"/>
  </g>

  <!-- Right Control Panel -->
  <g transform="translate(698, 86)">
    <circle r="26" fill="#262322" stroke="#141211" stroke-width="3.5"/>
    <circle r="19" fill="#332f2d"/>
    <g transform="rotate(-45)">
      <rect x="-2.5" y="-17" width="5" height="11" rx="2" fill="#e7e5e4"/>
    </g>
    <text y="41" text-anchor="middle" fill="#d6c7b2" font-family="ui-monospace, monospace" font-size="10" font-weight="700" letter-spacing="1.5">CH</text>
  </g>

  <g transform="translate(698, 170)">
    <circle r="26" fill="#262322" stroke="#141211" stroke-width="3.5"/>
    <circle r="19" fill="#332f2d"/>
    <g transform="rotate(20)">
      <rect x="-2.5" y="-17" width="5" height="11" rx="2" fill="#e7e5e4"/>
    </g>
    <text y="41" text-anchor="middle" fill="#d6c7b2" font-family="ui-monospace, monospace" font-size="10" font-weight="700" letter-spacing="1.5">VOL</text>
  </g>

  <g fill="#2b190e">
    <rect x="662" y="226" width="72" height="4.5" rx="2"/>
    <rect x="662" y="236" width="72" height="4.5" rx="2"/>
    <rect x="662" y="246" width="72" height="4.5" rx="2"/>
    <rect x="662" y="256" width="72" height="4.5" rx="2"/>
    <rect x="662" y="266" width="72" height="4.5" rx="2"/>
  </g>

  <text x="698" y="302" text-anchor="middle" fill="#d6c7b2" font-family="ui-monospace, monospace" font-size="10" font-weight="700" letter-spacing="1.4">@{esc(username.upper(), 14)}</text>
</svg>'''


def build_01_about_banner(user):
    name = esc(user.get("name") or user["login"], 28)
    bio = user.get("bio") or "CS Student | AI & Software Development | Creative Problem Solver"
    words = bio.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 74:
            cur = f"{cur} {w}".strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    bio_svg = ""
    for i, line in enumerate(lines[:2]):
        bio_svg += f'<text x="48" y="{112 + i * 18}" fill="#86efac" font-family="ui-monospace, monospace" font-size="13">{esc(line)}</text>\n'

    loc = esc(user.get("location") or "Bengaluru", 24)
    inner = f'''
    <text x="48" y="88" fill="#4ade80" font-family="ui-monospace, monospace" font-size="22" font-weight="700" filter="url(#phosphor_about)">{name} (@{esc(user["login"])})</text>
    {bio_svg}
    <text x="48" y="150" fill="#4ade80" font-family="ui-monospace, monospace" font-size="12" opacity="0.85">LOC: {loc}  ·  STATUS: BUILDING &amp; SHIPPING</text>
    '''
    return brown_plaque_shell("about", 174, "NOW SHOWING // ABOUT ME", f"@{user['login']}", inner, dur="3.5s")


def get_pinned_or_top_repos(user):
    pinned = [n for n in (user.get("pinnedItems", {}).get("nodes") or []) if n]
    if pinned:
        return pinned[:4]
    return (user.get("repositories", {}).get("nodes") or [])[:4]


def get_top_languages(user):
    lang_sizes = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_sizes[name] = lang_sizes.get(name, 0) + edge["size"]
    sorted_langs = sorted(lang_sizes.items(), key=lambda x: x[1], reverse=True)[:5]
    total = sum(s for _, s in sorted_langs) or 1
    return [(lang, round((size / total) * 100, 1)) for lang, size in sorted_langs]


def build_02_tv_scroller(user):
    repos = get_pinned_or_top_repos(user)
    langs = get_top_languages(user)
    cal = user["contributionsCollection"]["contributionCalendar"]
    total_year = cal["totalContributions"]
    recent_26 = sum(d["contributionCount"] for w in cal["weeks"][-26:] for d in w["contributionDays"])

    feed_lines = [
        f">> PROFILE: {user.get('name') or user['login']} (@{user['login']})",
        f">> LOCATION: {user.get('location') or 'Bengaluru'}",
        "--------------------------------------------------",
        ">> PINNED PROJECTS:",
    ]
    for r in repos:
        lang = (r.get("primaryLanguage") or {}).get("name") or "Code"
        feed_lines.append(f"   • {r['name']} [{lang}]")

    feed_lines.append("--------------------------------------------------")
    feed_lines.append(">> TOP LANGUAGES:")
    for lang, pct in langs:
        feed_lines.append(f"   • {lang:<14} {pct:>5.1f}%")

    feed_lines.append("--------------------------------------------------")
    feed_lines.append(f">> CONTRIBUTIONS: {recent_26} (26w) / {total_year} (1y)")
    feed_lines.append(">> SIGNAL: ALL CHANNELS ACTIVE")
    feed_lines.append("--------------------------------------------------")

    line_h = 20
    block_h = len(feed_lines) * line_h

    def render_block(y_offset):
        out = ""
        for idx, text in enumerate(feed_lines):
            y = y_offset + idx * line_h
            color = "#4ade80" if text.startswith(">>") else "#86efac"
            weight = "700" if text.startswith(">>") else "400"
            out += f'<text x="64" y="{y}" fill="{color}" font-family="ui-monospace, monospace" font-size="13" font-weight="{weight}">{esc(text, 50)}</text>\n'
        return out

    inner = f'''
    <clipPath id="tickerClip">
      <rect x="56" y="84" width="538" height="190"/>
    </clipPath>
    <g clip-path="url(#tickerClip)">
      <g>
        {render_block(102)}
        {render_block(102 + block_h)}
        <animateTransform attributeName="transform" type="translate" from="0 0" to="0 -{block_h}" dur="13s" repeatCount="indefinite"/>
      </g>
    </g>
    <text x="64" y="294" fill="#86efac" font-family="ui-monospace, monospace" font-size="11.5" opacity="0.8">auto-scrolling telemetry feed</text>
    '''
    return full_tv_shell("tvfeed", "01", "LIVE FEED", user["login"], inner)


def build_03_projects_plaque(user):
    repos = get_pinned_or_top_repos(user)
    rows = ""
    for idx, repo in enumerate(repos):
        y = 86 + idx * 33
        r_name = esc(repo["name"], 24)
        desc = esc(repo.get("description") or "Pinned repository", 46)
        lang = esc((repo.get("primaryLanguage") or {}).get("name") or "Code", 14)

        rows += f'''
        <g transform="translate(48, {y})">
          <text x="0" y="0" fill="#4ade80" font-family="ui-monospace, monospace" font-size="14" font-weight="700">0{idx+1}. {r_name}</text>
          <text x="275" y="0" fill="#86efac" font-family="ui-monospace, monospace" font-size="12.5" opacity="0.8">{desc}</text>
          <text x="704" y="0" text-anchor="end" fill="#4ade80" font-family="ui-monospace, monospace" font-size="13" font-weight="700">[{lang}]</text>
        </g>
        '''

    inner = f'''
    {rows}
    '''
    return brown_plaque_shell("projects", 218, "PROJECTS // PINNED REPOSITORIES", "PRIMARY LANGUAGE", inner, dur="4.2s")


def build_04_languages_plaque(user):
    langs = get_top_languages(user)
    rows = ""
    total_squares = 10  # Condensed 10-column square bar so active bars look fuller

    for idx, (lang, pct) in enumerate(langs):
        y = 86 + idx * 27
        filled = max(1, round((pct / 100) * total_squares))
        squares = ""
        for s in range(total_squares):
            sx = 250 + s * 32
            fill_color = "#4ade80" if s < filled else "#1b3324"
            fill_op = "1.0" if s < filled else "0.55"
            squares += f'<rect x="{sx}" y="{y - 11}" width="22" height="13" rx="2" fill="{fill_color}" fill-opacity="{fill_op}"/>'

        rows += f'''
        <text x="48" y="{y}" fill="#4ade80" font-family="ui-monospace, monospace" font-size="14" font-weight="700">{esc(lang, 15)}</text>
        {squares}
        <text x="752" y="{y}" text-anchor="end" fill="#86efac" font-family="ui-monospace, monospace" font-size="13.5" font-weight="700">{pct:>5.1f}%</text>
        '''

    inner = f'''
    {rows}
    '''
    return brown_plaque_shell("langs", 220, "LANGUAGES", "CODEBASE SHARE", inner, dur="3.8s")


def build_05_tools_plaque():
    tools = [
        ("Python", '<circle cx="15" cy="14" r="6.5" stroke="#4ade80" stroke-width="2"/><circle cx="21" cy="20" r="6.5" stroke="#86efac" stroke-width="2"/>'),
        ("TypeScript", '<rect x="7" y="7" width="22" height="22" rx="4" stroke="#4ade80" stroke-width="2"/><text x="18" y="22" text-anchor="middle" fill="#4ade80" font-family="monospace" font-size="11" font-weight="700">TS</text>'),
        ("React", '<circle cx="18" cy="18" r="2.5" fill="#4ade80"/><ellipse cx="18" cy="18" rx="11" ry="4.5" stroke="#4ade80" stroke-width="1.6"/><ellipse cx="18" cy="18" rx="11" ry="4.5" transform="rotate(60 18 18)" stroke="#4ade80" stroke-width="1.6"/><ellipse cx="18" cy="18" rx="11" ry="4.5" transform="rotate(120 18 18)" stroke="#4ade80" stroke-width="1.6"/>'),
        ("Next.js", '<circle cx="18" cy="18" r="11" stroke="#4ade80" stroke-width="2"/><path d="M13 23V13L23 24M22 13V19" stroke="#86efac" stroke-width="1.8"/>'),
        ("FastAPI", '<circle cx="18" cy="18" r="11" stroke="#4ade80" stroke-width="2"/><path d="M19 11L13 18.5H18L17 25L23 17.5H18L19 11Z" fill="#4ade80"/>'),
        ("Docker", '<rect x="8" y="17" width="20" height="7" rx="2" stroke="#4ade80" stroke-width="1.8"/><rect x="11" y="12.5" width="3.5" height="3.5" fill="#4ade80"/><rect x="16" y="12.5" width="3.5" height="3.5" fill="#4ade80"/><rect x="21" y="12.5" width="3.5" height="3.5" fill="#4ade80"/>'),
        ("AWS", '<path d="M9 21C13.5 24.5 22.5 24.5 27 21" stroke="#4ade80" stroke-width="2" stroke-linecap="round"/><text x="18" y="17" text-anchor="middle" fill="#86efac" font-family="monospace" font-size="9.5" font-weight="700">AWS</text>'),
        ("PostgreSQL", '<ellipse cx="18" cy="11" rx="9" ry="3.5" stroke="#4ade80" stroke-width="1.8"/><path d="M9 11V22C9 24 13 25.5 18 25.5C23 25.5 27 24 27 22V11" stroke="#4ade80" stroke-width="1.8"/><path d="M9 16.5C9 18.5 13 20 18 20C23 20 27 18.5 27 16.5" stroke="#86efac" stroke-width="1.5"/>'),
        ("Supabase", '<path d="M19 7L10 19H18L17 29L26 17H18L19 7Z" stroke="#4ade80" stroke-width="1.8" fill="#4ade80" fill-opacity="0.25"/>'),
        ("Git", '<rect x="18" y="7" width="15" height="15" rx="2" transform="rotate(45 18 7)" stroke="#4ade80" stroke-width="1.8"/><circle cx="18" cy="13.5" r="1.8" fill="#86efac"/><circle cx="18" cy="21.5" r="1.8" fill="#86efac"/><line x1="18" y1="13.5" x2="18" y2="21.5" stroke="#86efac" stroke-width="1.6"/>'),
        ("Linux", '<rect x="8" y="8" width="20" height="20" rx="4" stroke="#4ade80" stroke-width="1.8"/><text x="18" y="22" text-anchor="middle" fill="#4ade80" font-family="monospace" font-size="11" font-weight="700">&gt;_</text>'),
        ("Blender", '<circle cx="18" cy="19" r="7.5" stroke="#4ade80" stroke-width="2"/><circle cx="18" cy="19" r="2.8" fill="#86efac"/><line x1="8" y1="14.5" x2="15" y2="14.5" stroke="#4ade80" stroke-width="1.8"/><line x1="10.5" y1="10.5" x2="16" y2="13.5" stroke="#4ade80" stroke-width="1.8"/>'),
    ]

    grid = ""
    cols = 6
    for idx, (name, icon_svg) in enumerate(tools):
        col = idx % cols
        row = idx // cols
        x = 58 + col * 116
        y = 72 + row * 68
        grid += f'''
        <g transform="translate({x}, {y})">
          <title>{esc(name)}</title>
          <rect x="0" y="0" width="96" height="56" rx="7" fill="#0d2115" stroke="#22c55e" stroke-opacity="0.45" stroke-width="1.4"/>
          <g transform="translate(30, 3)">
            {icon_svg}
          </g>
          <text x="48" y="48" text-anchor="middle" fill="#86efac" font-family="ui-monospace, monospace" font-size="10.5" font-weight="700">{esc(name, 12)}</text>
        </g>
        '''

    inner = f'''
    {grid}
    '''
    return brown_plaque_shell("tools", 226, "TOOLS &amp; STACK", "FAVORITE TECH", inner, dur="4.4s")


def main():
    os.makedirs("assets", exist_ok=True)
    user = fetch_github_data()

    outputs = {
        "assets/01-about.svg": build_01_about_banner(user),
        "assets/02-tv-feed.svg": build_02_tv_scroller(user),
        "assets/03-projects.svg": build_03_projects_plaque(user),
        "assets/04-languages.svg": build_04_languages_plaque(user),
        "assets/05-tools.svg": build_05_tools_plaque(),
    }
    for path, content in outputs.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
