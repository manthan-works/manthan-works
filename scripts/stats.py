"""Render the two profile calendars using GitHub's repository-scoped Actions token.

    python3 scripts/stats.py OUTPUT_DIR

Use only the built-in token of the public profile repository. A personal token
could give the calendar access to activity not visible to other people.
"""
import json
import subprocess
import sys
from datetime import date, timedelta
from math import ceil
from pathlib import Path
from xml.etree import ElementTree

LOGIN = "manthan-works"
QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    repositories(first: 1, privacy: PUBLIC, ownerAffiliations: [OWNER]) { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
COLORS = ["#1c3051", "#416db7", "#7abdf5", "#ff9565", "#ffdc8e"]
ICONS = [
    "M11 2Q12 11 20 12Q12 13 11 22Q10 13 2 12Q10 11 11 2Z M20 2v5m-2.5-2.5h5",
    "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM7 2v5M17 2v5M3 10h18M9 15l2 2 4-4",
    "M12 22C3 22 1 13 8 7q0 4 2 5Q14 8 12 2C24 11 22 22 12 22Z M12 22q-5-1 0-8q5 7 0 8",
    "M5 19V5q0-2 2-2h12v15H7a2 2 0 0 0 0 4h12v-4M9 7h.2M9 11h.2M9 15h.2",
]


def read_calendar(user):
    """Reject partial responses so a failed refresh leaves the last good chart live."""
    if user["login"] != LOGIN:
        raise ValueError("Unexpected account")
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = []
    streak = longest = active = total = 0
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            when = date.fromisoformat(day["date"])
            count = day["contributionCount"]
            level = LEVELS.index(day["contributionLevel"])
            if days and when != days[-1][0] + timedelta(days=1):
                raise ValueError("Missing or duplicate day")
            if count < 0 or bool(level) != bool(count):
                raise ValueError("Invalid contribution level")
            total += count
            streak = streak + 1 if count else 0
            longest = max(longest, streak)
            active += int(count > 0)
            days.append((when, count, level))
    if not 365 <= len(days) <= 378 or total != calendar["totalContributions"]:
        raise ValueError("Incomplete year or contribution total mismatch")
    repos = int(user["repositories"]["totalCount"])
    stats = [("Contributions", total), ("Active days", active),
             ("Longest streak", longest), ("Public repos", repos)]
    return days, stats


def label(x, y, text, size=20, color="#b4c7e9", anchor="start", weight=500):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')


def horizon(width, y):
    """A small sun, layered mountain silhouettes and a drifting point of light."""
    scale = width / 1280
    return f"""
<g transform="translate(0 {y}) scale({scale} 1)" clip-path="url(#sky)">
  <ellipse cx="1140" cy="0" rx="425" ry="143" fill="url(#sunlight)"/>
  <g transform="translate(1140 0) scale({1/scale} 1)">
    <circle class="sun" r="32" fill="url(#solar)"/>
    <circle r="40" stroke="#ffd8a1" stroke-opacity=".32" fill="none"/>
  </g>
  <path fill="#c98189" fill-opacity=".5" d="M0 0L615 -6L673 -3L812 -18L883 -9L944 -24L995 -28L1012 -35L1060 -22L1080 -22L1110 -10L1152 -3L1186 -18L1222 -21L1272 -40L1280 -40V0Z"/>
  <path fill="#59496e" d="M0 0L386 -4L451 -15L483 -9L505 -10L600 -1L726 -11L829 -4L924 -16L980 -12L1022 -24L1070 -10L1118 -6L1198 -14L1236 -28L1250 -25L1280 -36V0Z"/>
  <path fill="#233860" d="M0 -23L130 -6L242 -13L300 -8L410 -11L558 -2L696 -7L825 -1L949 -8L1039 -4L1100 -8L1152 -2L1236 -15L1280 -23V0H0Z"/>
</g>
<g transform="translate(0 {y}) scale({scale} 1)">
  <path d="M0 0H1280" stroke="url(#dusk)" stroke-width="2"/>
  <path class="trail" d="M0 0H1280" stroke="#fff2b5" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="5 1283"/>
</g>"""


def render(user, compact=False):
    days, stats = read_calendar(user)
    start, end = days[0][0], days[-1][0]
    sunday = start - timedelta(days=start.isoweekday() % 7)
    n_weeks = (end - sunday).days // 7 + 1
    rows, width, height = (2, 640, 846) if compact else (1, 1280, 470)
    columns = ceil(n_weeks / rows)
    x0, ridge = (73, 305) if compact else (91, 163)
    step = (width - x0 - (30 if compact else 46)) / columns
    period = f"{start:%d %b %Y} – {end:%d %b %Y}"
    summary = ", ".join(f"{name} {value:,}" for name, value in stats)
    parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">GitHub activity · {LOGIN}</title>
<desc id="desc">{period}. {summary}. Each square represents a day. Warmer colours indicate more contributions.</desc>
<defs>
  <clipPath id="sky"><rect y="{-ridge}" width="1280" height="{ridge}"/></clipPath>
  <clipPath id="edge"><rect width="{width}" height="{height}" rx="21"/></clipPath>
  <linearGradient id="night" x2="0" y2="1">
    <stop stop-color="#060c1c"/><stop offset=".37" stop-color="#12244a"/><stop offset=".38" stop-color="#0d1b35"/><stop offset="1" stop-color="#070e1e"/>
  </linearGradient>
  <radialGradient id="sunlight"><stop stop-color="#ffba74" stop-opacity=".95"/><stop offset=".38" stop-color="#f18080" stop-opacity=".36"/><stop offset="1" stop-color="#f37c91" stop-opacity="0"/></radialGradient>
  <linearGradient id="solar" x2="0" y2="1"><stop stop-color="#fff7c1"/><stop offset=".55" stop-color="#ff9655"/></linearGradient>
  <linearGradient id="dusk"><stop stop-color="#4163ab"/><stop offset=".67" stop-color="#739cdc"/><stop offset=".89" stop-color="#ffe3a1"/><stop offset="1" stop-color="#9d7591"/></linearGradient>
</defs>
<style>
  text {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif }}
  @media (prefers-reduced-motion: no-preference) {{
    .trail {{ animation: glide 12s linear infinite }}
    .sun {{ animation: rise 9s ease-in-out infinite }}
    .lit {{ animation: glint 10s ease-in-out infinite }}
    @keyframes glide {{ from {{ stroke-dashoffset: 1288 }} to {{ stroke-dashoffset: 0 }} }}
    @keyframes rise {{ 0%,100% {{ transform:translateY(3px) }} 50% {{ transform:translateY(-3px) }} }}
    @keyframes glint {{ 0%,12%,100% {{ fill-opacity:0 }} 6% {{ fill-opacity:.28 }} }}
  }}
</style>
<g clip-path="url(#edge)">
<rect width="{width}" height="{height}" fill="url(#night)"/>
"""]
    add = parts.append
    for i in range(48 if compact else 76):
        x = (i * 937 + 23) % width
        y = (i * i * 113 + 45) % ridge
        add(f'<circle cx="{x}" cy="{y}" r="{1 if i % 6 else 1.6}" opacity=".29" fill="#fffadb"/>')
    add(horizon(width, ridge))
    add(f'<rect y="{ridge+1}" width="{width}" height="{height-ridge}" fill="#091329"/>')
    add(f'<ellipse cx="{width*0.891}" cy="{ridge+1}" rx="163" ry="42" fill="url(#sunlight)" opacity=".37"/>')
    for i, (name, value) in enumerate(stats):
        row, col = divmod(i, 2 if compact else 4)
        x, y = 48 + col * 309, 37 + row * 138
        if col:
            add(f'<path d="M{x-37} {y}v80" stroke="#6282b1" opacity=".37"/>')
        add(f'<path transform="translate({x} {y-4}) scale(1.12)" d="{ICONS[i]}" stroke="#ffb677" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
        add(label(x+39, y+17, name, 24 if compact else 22, "#dae8ff"))
        add(label(x-1, y+83, f"{value:,}", 60, "#fff5e9", weight=650))
        if name == "Longest streak":
            add(label(x+len(str(value))*35+9, y+81, "day" if value == 1 else "days", 24, "#ffcb93"))

    for row in range(rows):
        top = ridge + 63 + row*218
        for index, day_label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            add(label(x0-13, top+index*21+15, day_label, 20 if compact else 18, anchor="end"))
        first = sunday + timedelta(weeks=row*columns)
        last = min(end, first + timedelta(weeks=columns) - timedelta(days=1))
        previous = -4
        for col in range(columns):
            date_in_week = first + timedelta(weeks=col)
            if date_in_week > last:
                break
            month = min(last, date_in_week + timedelta(days=6))
            if (month.day <= 7 or (col == 0 and month.day <= 17)) and col-previous >= 3 and col+1 < columns:
                add(label(round(x0+col*step), top-16, month.strftime("%b"), 20 if compact else 19))
                previous = col
        for when, count, level in days:
            if not first <= when <= last:
                continue
            col, weekday = divmod((when-first).days, 7)
            x = x0 + step*col
            y = top + weekday*21
            box = f'x="{x:.1f}" y="{y}" width="{step-3.8:.1f}" height="17.2" rx="4"'
            add(f'<rect {box} fill="{COLORS[level]}"><title>{when} · {count}</title></rect>')
            if count:
                add(f'<rect {box} class="lit" fill="#fff6d8" fill-opacity="0" style="animation-delay:{-10+col*7/columns+weekday*.07:.2f}s"/>')
    baseline = height-34
    add(label(32 if compact else 47, baseline, period, 22 if compact else 20))
    add(label(width-225, baseline, "Less", 20, anchor="end"))
    for n, color in enumerate(COLORS):
        add(f'<rect x="{width-211+n*24}" y="{baseline-16}" width="18" height="18" rx="4" fill="{color}"/>')
    add(label(width-82, baseline, "More", 20))
    add("</g>\n</svg>\n")
    svg = "\n".join(parts)
    ElementTree.fromstring(svg)
    return svg


def main(output):
    response = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={LOGIN}"],
        timeout=40,
    )
    data = json.loads(response)
    if data.get("errors"):
        raise RuntimeError("GitHub did not return complete activity data")
    user = data["data"]["user"]
    output.mkdir(parents=True, exist_ok=True)
    for compact, name in [(False, "activity.svg"), (True, "activity-compact.svg")]:
        (output / name).write_text(render(user, compact), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
