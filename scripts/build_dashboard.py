"""
STEP 3 - Dashboard builder.

Turns the 4 metrics files (+ the agents' findings, if they exist) into ONE self-contained
HTML page: output/<run_date>/dashboard.html

Page structure follows design/pm-spec.md v3 (product-manager agent): Today (cover label + ticket + plan),
Order, Run-outs, Sales, Stuck cash, Data check. The look is DESIGN.md ("Shipping label": paper, ink, one
safety orange), implemented in scripts/theme/ (ui-designer agent): dashboard.css, dashboard.js,
icons.py (UI icons, product line-art, barcodes, box stack, Open Peeps clerk), usmap.py (US tile map).
Every figure is computed here from the metrics, so the page stays right on every daily run.

No libraries needed: charts are plain HTML/SVG. Fonts (Archivo, IBM Plex Sans, IBM Plex Mono) load from
Google Fonts when online; offline the page falls back to system fonts.

Run:  python scripts/build_dashboard.py
"""
import html
import json
import re
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from common import FINDINGS, METRICS, OUT, ROOT, RUN_DATE, UNIFIED
from theme.icons import badge, barcode, box_stack, carrier, peep, peep_symbol, product_kind, symbols, ui_icon
from theme.usmap import COLS, NAMES, ROWS, TILES

CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
M = {n: json.loads((METRICS / f"{n}.json").read_text(encoding="utf-8")) for n in ("reorder", "movement", "deadstock", "forecast")}
SNAP = json.loads(UNIFIED.read_text(encoding="utf-8"))
esc = html.escape
SAMPLE = CONFIG.get("mode") == "sample"
COMPANY = CONFIG.get("company_name", "")


# =============================================================== formatting (US)
def usd(x):
    """Exact dollars and cents: for tables and copied text only."""
    return f"${x:,.2f}"


def _r(v, places):
    """Round half up (5,250 -> 5.3K), the way people round, not banker's rounding."""
    return Decimal(str(v)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def short(x):
    """Rounded for reading on screen: $57.8K, $1.5K, $820."""
    a, sign = abs(x), "-" if x < 0 else ""
    if _r(a / 1e6, 1) >= 1000:
        return f"{sign}${_r(a / 1e9, 1)}B"
    if _r(a / 1e3, 1) >= 1000:
        return f"{sign}${_r(a / 1e6, 1)}M"
    if _r(a, 0) >= 1000:
        return f"{sign}${_r(a / 1e3, 1)}K"
    return f"{sign}${int(_r(a, 0)):,}"


def d_long(d):
    return f"{d:%b} {d.day}, {d.year}"


def d_short(d):
    return f"{d:%b} {d.day}"


def pdate(s):
    return date.fromisoformat(s) if s else None


def plural(n, word, many=None):
    return f"{n:,} {word if n == 1 else (many or word + 's')}"


def per_day(x):
    """Rates for reading: '~3 a day' (never '2.92 units')."""
    n = int(_r(x, 0))
    return "under 1 a day" if n < 1 else f"~{n:,} a day"


def nb(s):
    """Join every number to the word after it so a line never ends on a bare number."""
    return re.sub(r"(\d) (?=\S)", "\\1\u00a0", s)


def pct_change(now, before):
    return None if not before else (now - before) / before * 100


def md_inline(s):
    """Escape, then **bold** -> <strong>. Words stay exactly as the analyst wrote them."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(s))


def up(s):
    return esc(s.upper())


# =============================================================== findings (analysts' words, verbatim)
SECTION_KEYS = {"what we see": "see", "do today": "do", "watch out": "watch", "issues": "issues"}


def findings(name):
    f = FINDINGS / f"{name}.md"
    if not f.exists():
        return None
    out = {"headline": None, "status": None, "see": [], "do": [], "watch": [], "issues": []}
    sec = None
    for line in f.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        if m := re.match(r"\*\*Headline:\*\*\s*(.+)$", s):
            out["headline"] = m.group(1).strip()
        elif m := re.match(r"\*\*Status:\*\*\s*([A-Za-z]+)", s):
            out["status"] = m.group(1).upper()
        elif s.startswith("## "):
            sec = SECTION_KEYS.get(s[3:].strip().lower())
        elif sec and (s.startswith("- ") or re.match(r"\d+\.\s", s)):
            out[sec].append(re.sub(r"^(-|\d+\.)\s+", "", s))
    return out


F = {n: findings(n) for n in ("reorder", "movement", "deadstock", "forecast", "data_quality")}

# =============================================================== shared data
ro, mv, ds, fc = M["reorder"], M["movement"], M["deadstock"], M["forecast"]
rs, ms, dss, fs = ro["summary"], mv["summary"], ds["summary"], fc["summary"]
SKU = {s["sku"]: s for s in SNAP["skus"]}
PER = {p["sku"]: p for p in mv["per_sku"]}
FCA = {r["sku"]: r for r in fc.get("all_skus", [])} | {r["sku"]: r for r in fc["at_risk"]}
run = RUN_DATE
horizon = int(fc.get("horizon_days", CONFIG["thresholds"].get("forecast_horizon_days", 30)))
TZ_ABBR = {"America/New_York": "ET", "America/Chicago": "CT", "America/Denver": "MT", "America/Phoenix": "MT",
           "America/Los_Angeles": "PT", "America/Anchorage": "AKT", "Pacific/Honolulu": "HT"}
tz = TZ_ABBR.get(CONFIG.get("timezone", ""), "")


def clock(hh_mm):
    h, m = (int(x) for x in hh_mm.split(":"))
    return f"{(h % 12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


gen = ro.get("generated_at") or SNAP.get("generated_at")
gen_dt = datetime.fromisoformat(gen) if gen else None
gen_clock = f"{clock(gen_dt.strftime('%H:%M'))} {tz}".strip() if gen_dt else ""
updated = f"Updated {d_short(gen_dt)}, {gen_clock}" if gen_dt else ""
schedule = f"Runs daily at {clock(CONFIG.get('schedule_local_time', '12:01'))} {tz}".strip()

# =============================================================== small HTML helpers
USED = set()  # product symbols used on the page
POP = {}      # popover content, keyed (rendered by dashboard.js)
COPY = {}     # copy-to-clipboard texts
# stamp glyphs: x critical, ! warning, tick good; ink stamps get a box / info glyph
STAMP_IC = {"critical": "st-x", "warning": "st-bang", "good": "st-tick", "ink": "box", "info": "info"}
_rot = [0]


def stamp(kind, word, cls="", rot=None):
    """Big rotated rubber stamp (headline-level status only, <= 3 per screen). Rotation alternates -3/-5 deg."""
    if rot is None:
        _rot[0] += 1
        rot = -3 if _rot[0] % 2 else -5
    return (f'<span class="stamp {kind} {cls}" style="--rot:{rot}deg">{ui_icon(STAMP_IC[kind], "si")}'
            f'<b>{esc(word)}</b></span>')


def chip(kind, word, cls=""):
    """Flat stamp chip: same words as stamps, single border, sits right after the item name."""
    return f'<span class="chip {kind} {cls}">{ui_icon(STAMP_IC[kind], "si")}{esc(word)}</span>'


def lkey(kind, word, icon=None):
    """Legend entry: status-coloured icon + mono word in ink, NO border (a bordered chip always means an item's status)."""
    return f'<span class="lk {kind}">{ui_icon(icon or STAMP_IC[kind], "si")}<span>{esc(word)}</span></span>'


def kind_of(title, cat=None):
    sym, cw = product_kind(title, cat)
    USED.add(sym)
    return sym, cw


def thumb(title, cat=None, status=None, size=""):
    sym, cw = kind_of(title, cat)
    b = badge(status) if status else ""
    return (f'<span class="th cw-{cw} {size}"><svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">'
            f'<use href="#{sym}"/></svg>{b}</span>')


def pop_item(key, title, cat, facts, status=None, sku=None, note=None):
    sym, cw = kind_of(title, cat)
    e = {"t": title, "s": sym, "c": cw, "f": facts[:4],
         "h": " · ".join(x for x in ((f"SKU {sku}" if sku else ""), (cat or "").upper()) if x)}
    if status:
        e["k"] = list(status)
    if sku:
        e["sku"] = sku
        if sku in PER and PER[sku].get("daily_units_30d"):
            e["sp"] = PER[sku]["daily_units_30d"]
    if note:
        e["n"] = note
    POP[key] = e
    return key


def btn_primary(label, attrs, tag="button"):
    """THE orange button. Exactly four on the page (cta-orders, po-copy-all, rush-copy, clear-copy)."""
    if tag == "a":
        return f'<a class="btn primary" {attrs}><span>{esc(label)}</span></a>'
    return f'<button class="btn primary" type="button" {attrs}>{ui_icon("copy")}<span>{esc(label)}</span></button>'


def toggle(target, label, open_label, tid, cls=""):
    """Quiet disclosure toggle (mono, triangle turns 90 deg on open), bottom-left of its object.
    Each toggle controls exactly one panel id (polish rule 18)."""
    return (f'<button class="q tgl {cls}" id="{tid}" type="button" aria-expanded="false" aria-controls="{target}" '
            f'data-label="{esc(label)}" data-open-label="{esc(open_label)}"><span>{esc(label)}</span>{ui_icon("tri", "tri")}</button>')


def qlink(href, label, lid="", cls=""):
    return (f'<a class="q {cls}" href="{href}"{f" id={chr(34)}{lid}{chr(34)}" if lid else ""}><span>{esc(label)}</span>'
            f'{ui_icon("tri", "tri")}</a>')


def table(headers, rows, num_cols=(), code_cols=()):
    th = "".join(f'<th scope="col" class="{"num" if i in num_cols else ""}">{esc(h)}</th>' for i, h in enumerate(headers))
    trs = "".join("<tr>" + "".join(
        f'<td class="{"num" if i in num_cols else ""}{" code" if i in code_cols else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>"
        for r in rows)
    return f'<div class="tablewrap" tabindex="0" role="region" aria-label="Table"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


BYLINE = {"reorder": "Reorder analyst", "movement": "Movement analyst", "deadstock": "Deadstock analyst",
          "forecast": "Forecast analyst"}


def sec_head(sid, num, tag, name, fallback):
    """Every section: mono tag -> the analyst's headline verbatim (Archivo) -> mono byline. No buttons, no icons."""
    f = F.get(name) if name else None
    if f and f["headline"]:
        h, by = md_inline(f["headline"]), BYLINE[name]
    else:
        h, by = esc(fallback), ("From today's figures" if name else "Data quality check")
    return (f'<header class="sec-head reveal"><p class="tag">{num} / {esc(tag)}</p>'
            f'<h2 id="{sid}-h">{h}</h2><p class="byline">— {up(by)}</p></header>')


def watch_and_notes(name, notes_id):
    """Caution slip (Watch out) + quiet 'Analyst notes' toggle bottom-left, both verbatim."""
    f = F.get(name)
    out = []
    if f and f["watch"]:
        # ONE caution slip per section: one WATCH OUT chip, the bullets as lines inside it (pm-spec 3.8, review v3 FIX 2b)
        rows = "".join(f'<li>{md_inline(w)}</li>' for w in f["watch"][:3])
        out.append(f'<aside class="caution reveal" aria-label="Watch out">{chip("warning", "WATCH OUT")}<ul>{rows}</ul></aside>')
    if f and f["see"]:
        pid = f"{notes_id}-panel"
        lis = "".join(f"<li>{md_inline(w)}</li>" for w in f["see"])
        out.append(f'<div class="notes"><div class="panel" id="{pid}" hidden><ul class="bul">{lis}</ul></div>'
                   f'{toggle(pid, "Analyst notes", "Hide analyst notes", notes_id)}</div>')
    return "".join(out)


def strip(fields, extra=""):
    """Mono label header strip: FIELD value · FIELD value (field names ink-2, values ink).
    Each field (name + value) is one nowrap unit; separators are CSS ::before and vanish when a field starts a line.
    A long unnamed phrase (a caption) may wrap inside itself."""
    parts = "".join(f'<span class="fld{" long" if not k and len(v) > 30 else ""}">{f"<i>{esc(k)}</i> " if k else ""}{esc(v)}</span>'
                    for k, v in fields)
    return f'<div class="strip"><p class="flds">{parts}</p>{extra}</div>'


# ---------- tiny SVG charts
def donut(parts, size=120, stroke=14, gap=1.6):
    """parts: (value, css class). Drawn with pathLength=100 arcs so CSS can animate them."""
    total = sum(v for v, _ in parts) or 1
    r = (size - stroke) / 2
    c = size / 2
    segs, start, k = [], 0.0, 0
    shown = [(v, cls) for v, cls in parts if v > 0]
    for v, cls in shown:
        L = v / total * 100
        g = gap if len(shown) > 1 else 0
        segs.append(f'<circle class="arc {cls}" cx="{c}" cy="{c}" r="{r}" pathLength="100" '
                    f'stroke-dasharray="{max(L - g, .01):.2f} {100 - max(L - g, .01):.2f}" stroke-dashoffset="{-start:.2f}" '
                    f'style="--i:{k}" stroke-width="{stroke}"/>')
        start += L
        k += 1
    return (f'<svg class="donut" viewBox="0 0 {size} {size}" aria-hidden="true">'
            f'<circle class="arc-bg" cx="{c}" cy="{c}" r="{r}" stroke-width="{stroke}"/>'
            f'<g transform="rotate(-90 {c} {c})">{"".join(segs)}</g></svg>')


def spark(values, w=240, h=56, emph=30, cls="spark"):
    mx = max(values) or 1
    mn = min(values)
    rng = (mx - mn) or 1
    n = len(values)
    xs = [i * w / (n - 1) for i in range(n)]
    ys = [h - 4 - (v - mn) / rng * (h - 10) for v in values]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    k = max(n - emph, 0)
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect class="sp-band" x="{xs[k]:.1f}" y="0" width="{w - xs[k]:.1f}" height="{h}"/>'
            f'<polyline class="sp-line draw" points="{pts}" pathLength="1"/>'
            f'<circle class="sp-end" cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3"/></svg>')


def nice_top(mx, ticks=4):
    step = max(10 ** (len(str(int(mx))) - 2), 1) if mx >= 1 else 1
    return next(k * step for k in (1, 2, 2.5, 5, 10, 20) if k * step * ticks >= mx)


# =============================================================== status words (pm-spec 2.3 vocabulary)
def runs_out_words(so):
    n = (so - run).days
    return "RUNS OUT TODAY" if n <= 0 else ("RUNS OUT TOMORROW" if n == 1 else f"RUNS OUT IN {n} DAYS")


def fc_status(r):
    """Run-out glyph kind (calendar legend: critical / warning / good) + plain words for labels."""
    if r["po_arrives_in_time"]:
        return "good", "open order arrives in time"
    if r["on_hand"] == 0:
        return "critical", "sold out"
    if r["days_left"] < r["lead_time_days"]:
        return "critical", "runs out before any order can arrive"
    return "warning", "order now, still time"


def fc_chip(r):
    so = pdate(r["stockout_date"])
    if r["on_hand"] == 0:
        return "critical", "SOLD OUT"
    if r["po_arrives_in_time"]:
        return "good", "ARRIVES IN TIME"
    if so and (r["days_left"] <= 7 or fc_status(r)[0] == "critical"):
        return "critical", runs_out_words(so)
    return "warning", "REORDER SOON"


def ro_chip(r, arrival=False):
    """Reorder rows: SOLD OUT / ~N DAYS SHORT / REORDER SOON / ARRIVES IN TIME."""
    if r["on_hand"] == 0:
        return "critical", "SOLD OUT"
    if r["days_of_cover"] < r["lead_time_days"]:
        return "critical", f'~{int(_r(r["lead_time_days"] - r["days_of_cover"], 0))} DAYS SHORT'
    if r["status"] == "REORDER" and not arrival:
        return "warning", "REORDER SOON"
    return "good", "ARRIVES IN TIME"


STATUS_RO = {"CRITICAL": "critical", "REORDER": "warning", "OK": "good"}


def trend_words(t):
    if t is None:
        return "-"
    p = round((t - 1) * 100)
    return "Steady" if p == 0 else (f"Selling {p}% faster" if p > 0 else f"Selling {-p}% slower")


def runout_facts(r):
    """At most 4 facts, plain words. Runs out, sales at risk, open PO, on hand."""
    eta = pdate(r["open_po_eta"])
    so = pdate(r["stockout_date"])
    rate = per_day(r["forecast_daily_demand"])
    if r["on_hand"] == 0:
        facts = [["Stock", f"Sold out · sells {rate}"]]
    else:
        facts = [["Runs out", ("Today" if so == run else d_short(so)) if so else f"Not within {horizon} days"]]
    facts.append(["Sales at risk, 30 days", short(r["revenue_at_risk_30d"]) if r["revenue_at_risk_30d"] else "None"])
    facts.append(["Open order", (d_short(eta) + (" · in time" if r["po_arrives_in_time"] else " · too late")) if eta else "None"])
    if r["on_hand"]:
        facts.append(["On hand", f'{plural(r["on_hand"], "unit")} · sells {rate}'])
    return facts


def fc_pop(r, prefix="f"):
    return pop_item(f'{prefix}:{r["sku"]}', r["title"], r["category"], runout_facts(r), fc_chip(r), r["sku"])


# =============================================================== REGION 1: Today (cover label + ticket)
at_risk = fc["at_risk"]
sold_out = [r for r in at_risk if r["on_hand"] == 0]
n7 = fs["stockouts_within_7d"]
more = n7 - len(sold_out)
if sold_out:
    hero_head = (f"{plural(len(sold_out), 'item')} {'is' if len(sold_out) == 1 else 'are'} sold out"
                 + (f"; {more} more run{'s' if more == 1 else ''} out this week." if more > 0 else "."))
elif n7 > 0:
    hero_head = f"{plural(n7, 'item')} run{'s' if n7 == 1 else ''} out this week."
else:
    hero_head = "Nothing runs out this week."
hero_head = nb(hero_head)
n_order_items = len(ro["items_to_order"])
# one highlight only: the order money, the same figure as the button (pm-spec 3.1)
hero_sub_html = nb(f"{short(fs['revenue_at_risk_30d'])} in sales at risk over 30 days. "
                   f"Today's orders: {plural(n_order_items, 'item')}, ") + f"<mark>{short(rs['total_order_cost'])}</mark>."
hero_sub = (f"{short(fs['revenue_at_risk_30d'])} in sales at risk over 30 days. "
            f"Today's orders: {plural(n_order_items, 'item')}, {short(rs['total_order_cost'])}.")

fire_now = [r for r in at_risk if r["days_left"] == 0]
fire_week = [r for r in at_risk if 0 < r["days_left"] < 7]


def fire_item(r):
    key = fc_pop(r)
    k, words = fc_chip(r)
    so = pdate(r["stockout_date"])
    when = ("OUT TODAY" if so == run else d_short(so).upper()) if so else ""
    return (f'<li><button class="fi" id="fire-{r["sku"]}" type="button" data-pop="{key}" '
            f'aria-label="{esc(r["title"])}: {esc(words.lower())}, details">'
            f'{thumb(r["title"], r["category"], None, "lg")}<span class="fn">{esc(r["title"])}</span>'
            f'<span class="when">{esc(when)}</span></button></li>')


groups_html = ""
if fire_now:
    groups_html += (f'<div class="grp g-now">{stamp("critical", "SOLD OUT", "grp-st")}'
                    f'<ul class="fire-row">{"".join(fire_item(r) for r in fire_now)}</ul></div>')
if fire_week:
    groups_html += (f'<div class="grp g-week">{stamp("critical", "RUNS OUT THIS WEEK", "grp-st")}'
                    f'<ul class="fire-row">{"".join(fire_item(r) for r in fire_week)}</ul></div>')
if not groups_html:
    groups_html = f'<p class="empty-line">{chip("good", "ARRIVES IN TIME")} Nothing runs out this week.</p>'

# --- tear-off ticket (vitals): 4 different stubs, one label
tracked = rs["critical"] + rs["reorder"] + rs.get("ok", 0)
ring = donut([(rs["critical"], "critical"), (rs["reorder"], "warning"), (rs.get("ok", 0), "good")], size=104, stroke=11)
rev_ch = pct_change(ms["revenue_30d"], ms["revenue_prev_30d"])


def delta(p, label="", units=""):
    if p is None:
        return ""
    upw = p >= 0
    return (f'<span class="delta {"up" if upw else "down"}"><b>{"▲" if upw else "▼"}{units} {abs(p):.0f}%</b>'
            f'{" " + esc(label) if label else ""}</span>')


stub_stock = (
    f'<a class="stub s-stock" id="vital-stock" href="#order"><span class="fname">Stock health</span>'
    f'<span class="stub-row"><span class="ring-wrap">{ring}<span class="ring-c"><b class="big" data-count>{rs["critical"] + rs["reorder"]}</b>'
    f'<span class="ring-l">to order</span></span></span>'
    f'<span class="mini-key">{lkey("critical", f"{rs['critical']} critical")}{lkey("warning", f"{rs['reorder']} low")}'
    f'{lkey("good", f"{rs.get('ok', 0)} OK")}<span class="mk-n">of {plural(tracked, "item")} selling now</span></span></span>'
    f'<span class="note">{rs["critical"]} can\'t be restocked in time</span></a>')

stub_sales = (
    f'<a class="stub s-sales" id="vital-sales" href="#sales"><span class="fname">Sales · 30 days</span>'
    f'<b class="big" data-count>{short(ms["revenue_30d"])}</b>'
    f'<span class="vis">{spark(mv["daily_revenue_90d"], 240, 44, 30, "spark")}</span>'
    f'<span class="note">{delta(rev_ch, "vs previous 30 days")}</span></a>')

stuck = dss["dead_stock_value"] + dss["slow_stock_value"] + dss["overstock_value"]
total_val = dss["total_inventory_value"]
moving = total_val - stuck
stuck_share = stuck / total_val * 100 if total_val else 0
stub_cash = (
    f'<a class="stub s-cash" id="vital-cash" href="#stuck"><span class="fname">Cash on shelves</span>'
    f'<b class="big" data-count>{short(total_val)}</b>'
    f'<span class="vis"><span class="stencil" aria-hidden="true"><span class="mv grow-x" style="flex:{moving}"></span>'
    f'<span class="tu grow-x" style="flex:{stuck}"></span></span>'
    f'<span class="stencil-l"><span><i class="sw mv"></i>Moving {short(moving)}</span><span><i class="sw tu"></i>Tied up {short(stuck)}</span></span></span>'
    f'<span class="note">{stuck_share:.0f}% is overstock, slow or dead</span></a>')

steps = [(fs["stockouts_within_7d"], "7 days"), (fs["stockouts_within_14d"], "14 days"), (fs["stockouts_within_30d"], "30 days")]
smax = max(v for v, _ in steps) or 1
stub_risk = (
    f'<a class="stub s-risk" id="vital-risk" href="#runouts"><span class="fname">Sales at risk</span>'
    f'<b class="big" data-count>{short(fs["revenue_at_risk_30d"])}</b>'
    f'<span class="vis"><span class="steps" role="img" aria-label="Items running out: '
    + ", ".join(f"{v} within {l}" for v, l in steps) + '">'
    + "".join(f'<span class="step" style="--h:{v / smax * 100:.1f}%;--i:{i}"><span class="sb grow-y"></span>'
              f'<span class="sv">{v} <em>· {l}</em></span></span>' for i, (v, l) in enumerate(steps))
    + f'</span></span><span class="note">Open orders save {fs["saved_by_open_po"]} of {fs["stockouts_within_30d"]}</span></a>')


def hero3d_host():
    """Hero 3D host (animator agent). dashboard.js may mount a three.js kraft box stack here on desktop; this inline
    SVG (the same stack, drawn isometric: kraft faces, ink edges, orange tape) is the static fallback for reduced
    motion, lite mode, no WebGL or an offline CDN."""
    return f'<div class="hero3d" aria-hidden="true" data-parallax="0.1"><div class="hero3d-fallback">{box_stack()}</div></div>'


ord_short = short(rs["total_order_cost"])
hero_html = f"""
<section class="hero" id="today" aria-labelledby="hero-h">
<div class="cover label">
{strip([("REPORT", "DAILY INVENTORY"), ("FOR", "STORE OWNER & OPS"), ("", COMPANY.upper()),("UPDATED", (d_short(gen_dt) + ", " + gen_clock).upper() if gen_dt else d_short(run).upper())],
       f'<span class="bcw" aria-hidden="true">{barcode(run.isoformat(), 104)}<i class="scan" data-motion="scan"></i></span>')}
<dl class="mfields"><div><dt>REPORT</dt><dd>Daily inventory</dd></div><div><dt>FOR</dt><dd>Store owner</dd></div>
<div><dt>DATE</dt><dd>{d_long(run)}</dd></div><div><dt>UPDATED</dt><dd>{esc(gen_clock or schedule)}</dd></div></dl>
<div class="box-m" aria-hidden="true" data-parallax="0.08" data-parallax-max="16">{box_stack("boxes")}<i class="tape tape-m" data-motion="tape"></i></div>
<h1 id="hero-h">{esc(hero_head)}</h1>
<p class="hero-sub">{hero_sub_html}</p>
<div class="hero-act">{btn_primary(f"Review today's orders · {ord_short}", 'id="cta-orders" href="#order" data-focus="sup-0"', "a")}
{qlink("#runouts", "What runs out next", "link-runouts")}</div>
<div class="contents"><div class="perf" aria-hidden="true"></div><p class="fname">Contents · on fire</p><div class="groups">{groups_html}</div></div>
</div>
<div class="art" aria-hidden="true"><i class="tape tape-art" data-motion="tape"></i>{peep("clerk").replace("<svg ", '<svg data-parallax="0.1" ', 1)}{hero3d_host()}<i class="floor" data-parallax="0.1"></i></div>
<nav class="ticket label" aria-label="Vitals">{stub_stock}{stub_sales}{stub_cash}{stub_risk}</nav>
</section>"""

# =============================================================== Today's plan (clipboard)
PLAN_AREAS = [("reorder", "order", "Order", "#order"), ("forecast", "runouts", "Run-outs", "#runouts"),
              ("movement", "sales", "Sales", "#sales"), ("deadstock", "stuck", "Stuck cash", "#stuck")]
TICK = ('<svg class="tick" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
        '<path class="tk-ink" d="M4.5 12.8c2 1.4 3.4 3 4.6 5.2 2.6-5.6 6.2-9.6 10.6-12.6" pathLength="1"/>'
        '<path class="tk-or" d="M4.5 12.8c2 1.4 3.4 3 4.6 5.2 2.6-5.6 6.2-9.6 10.6-12.6" pathLength="1"/></svg>')
plan_groups, n_plan = [], 0
for name, ic, label, href in PLAN_AREAS:
    f = F.get(name)
    items = f["do"] if f else []
    more_btn = ""
    if items:
        lis = []
        for i, t in enumerate(items):
            cid = f"plan-{ic}-{i}"
            lis.append(f'<li><label class="todo" for="{cid}"><input type="checkbox" id="{cid}" data-plan="{cid}" data-area="{esc(label)}">'
                       f'<span class="box" aria-hidden="true">{TICK}</span><span class="tt">{md_inline(t)}</span></label></li>')
            n_plan += 1
        body = f'<ul class="todos" id="todos-{ic}">{"".join(lis)}</ul>'
        if len(items) > 1:
            # phones show the first to-do per group; the rest sit behind this quiet toggle (desktop shows all)
            more_btn = (f'<button class="q tgl pg-more" id="plan-more-{ic}" type="button" aria-expanded="false" aria-controls="todos-{ic}" '
                        f'data-open-class="open" data-label="{len(items) - 1} more" data-open-label="Show less">'
                        f'<span>{len(items) - 1} more</span>{ui_icon("tri", "tri")}</button>')
    else:
        body = '<p class="muted">Plan not written yet</p>'
    plan_groups.append(f'<div class="pg" data-pg><h3 class="fname">{esc(label)}</h3>{body}'
                       f'<div class="pg-foot">{more_btn}{qlink(href, "Go to " + label, "plan-go-" + ic)}</div></div>')

CLIP = ('<svg class="clip" viewBox="0 0 120 44" aria-hidden="true" focusable="false">'
        '<path class="clip-b" d="M10 40V24c0-4 3-7 7-7h22l6-11h30l6 11h22c4 0 7 3 7 7v16z"/>'
        '<circle class="clip-h" cx="60" cy="13" r="4.5"/></svg>')
plan_html = f"""
<section class="plan" id="plan" aria-labelledby="plan-h" data-run="{run.isoformat()}">
<div class="board reveal">{CLIP}<div class="sheet">
<header class="sheet-h"><div><p class="tag">00 / Today's plan</p><h2 id="plan-h">Today's plan</h2></div>
<div class="tally"><p class="fname" aria-live="polite"><span id="plan-done">0</span> of {n_plan} done</p><span class="tally-bar" aria-hidden="true"><i id="plan-bar"></i></span></div>
<button class="btn secondary" type="button" id="plan-copy" data-copy="plan">{ui_icon("copy")}<span>Copy plan</span></button></header>
<div class="plan-grid">{"".join(plan_groups)}</div>
</div></div>
</section>"""

# =============================================================== REGION 2: Order (label stack + packing slip)
def ro_pop(r):
    f = FCA.get(r["sku"])
    if f:
        facts = runout_facts(f)
    else:  # not in the forecast: fall back to the reorder figures (still 4 facts)
        facts = [["Stock", "Sold out" if r["on_hand"] == 0 else f'{plural(r["on_hand"], "unit")} · sells {per_day(r["avg_daily_demand"])}'],
                 ["Delivery time", plural(r["lead_time_days"], "day")],
                 ["Open order", plural(r["open_po_qty"], "unit") if r["open_po_qty"] else "None"],
                 ["Order today", f'{plural(r["suggested_order_qty"], "unit")} · {short(r["order_cost"])}']]
    return pop_item(f'o:{r["sku"]}', r["title"], r["category"], facts, ro_chip(r), r["sku"])


items_by_sup = {}
for r in ro["items_to_order"]:
    items_by_sup.setdefault(r["supplier"], []).append(r)
    ro_pop(r)

hdr = f"{'SAMPLE DATA · ' if SAMPLE else ''}"


def po_block(s, lines):
    out = [f'{s["supplier"]} · {plural(s["lines"], "line")} · {s["units"]:,} units · {usd(s["cost"])}']
    contact = " · ".join(x for x in (s.get("email"), s.get("phone")) if x)
    if contact:
        out.append(f"  Contact: {contact}")
    for r in lines:
        out.append(f'  {r["sku"]:<10}{r["title"]:<28}{r["suggested_order_qty"]:>6,} units{usd(r["order_cost"]):>13}')
    return "\n".join(out)


sups = ro["purchase_orders_by_supplier"]
total_lines = sum(s["lines"] for s in sups)
po_head = f"{hdr}Purchase orders · {d_long(run)} · {COMPANY}"
COPY["po_all"] = {
    "text": po_head + "\n\n" + "\n\n".join(po_block(s, items_by_sup.get(s["supplier"], [])) for s in sups)
    + f'\n\nTotal: {plural(len(sups), "supplier")} · {plural(total_lines, "line")} · {rs["total_order_units"]:,} units · {usd(rs["total_order_cost"])}',
    "toast": f'Copied · {len(sups)} POs · {plural(total_lines, "line")} · {usd(rs["total_order_cost"])}'}

# SEND FIRST: the supplier with critical lines and the longest max lead time
crit_sups = [(max(r["lead_time_days"] for r in items_by_sup.get(s["supplier"], [])), s["supplier"]) for s in sups
             if any(r["status"] == "CRITICAL" for r in items_by_sup.get(s["supplier"], []))]
send_first = max(crit_sups)[1] if crit_sups else None

sup_cards = []
for i, s in enumerate(sups):
    lines = items_by_sup.get(s["supplier"], [])
    COPY[f"po_{i}"] = {"text": f"{hdr}Purchase order · {d_long(run)} · {COMPANY}\n\n" + po_block(s, lines),
                       "toast": f'Copied · {s["supplier"]} PO · {plural(s["lines"], "line")} · {usd(s["cost"])}'}
    lead = max((r["lead_time_days"] for r in lines), default=0)
    share = s["cost"] / rs["total_order_cost"] * 100 if rs["total_order_cost"] else 0
    stack = "".join(f'<button class="tb" type="button" data-pop="o:{r["sku"]}" aria-label="{esc(r["title"])}: details">'
                    f'{thumb(r["title"], r["category"], STATUS_RO[r["status"]], "sm")}</button>' for r in lines[:4])
    if len(lines) > 4:
        stack += f'<span class="more">+{len(lines) - 4}</span>'
    rows = "".join(
        f'<li><button class="line" type="button" data-pop="o:{r["sku"]}">{thumb(r["title"], r["category"], None, "xs")}'
        f'<span class="nm">{esc(r["title"])}</span>{chip(*ro_chip(r))}'
        f'<span class="qty">{r["suggested_order_qty"]:,}</span><span class="cost">{short(r["order_cost"])}</span></button></li>' for r in lines)
    arr = d_short(run + timedelta(days=lead))
    # email and phone are separate nowrap fields: a phone number never breaks across lines
    contact_html = "".join(f'<span class="fld">{esc(x)}</span>' for x in (s.get("email"), s.get("phone")) if x)
    first = stamp("critical", "SEND FIRST", "sup-st", -4) if s["supplier"] == send_first else ""
    eta_t = f"Arrives ~{arr} if you send the PO today ({lead} days)"
    sup_cards.append(
        f'<article class="sup label reveal{" first" if first else ""}" id="sup-{i}" tabindex="-1" aria-labelledby="sup-{i}-h">'
        + strip([("FROM", s["supplier"].upper()), ("TO", COMPANY.upper()), ("", "PO DRAFT")], barcode(s["supplier"], 72, 20))
        + first
        + f'<div class="sup-body"><div class="sup-id"><h3 id="sup-{i}-h">{esc(s["supplier"])}</h3>'
        f'<p class="contact">{contact_html}</p></div>'
        f'<div class="sup-amt"><button class="q" type="button" id="sup-{i}-copy" data-copy="po_{i}" '
        f'aria-label="Copy {esc(s["supplier"])} purchase order"><span>Copy PO</span></button>'
        f'<b class="big" data-count>{short(s["cost"])}</b></div></div>'
        f'<div class="sup-row"><div class="stack">{stack}</div>'
        f'<p class="mono flds2" title="{esc(eta_t)}" aria-label="{plural(len(lines), "line")}, {s["units"]:,} units, {esc(eta_t)}">'
        f'<span><i>LINES</i> {s["lines"]}</span><span><i>UNITS</i> {s["units"]:,}</span><span><i>ARRIVES</i> ~{arr.upper()}</span></p></div>'
        f'<div class="panel" id="sup-{i}-lines" hidden><ul class="mini-slip">'
        f'<li class="ms-h" aria-hidden="true"><span></span><span>ITEM</span><span>QTY</span><span>COST</span></li>{rows}</ul></div>'
        f'<div class="foot">{toggle(f"sup-{i}-lines", "Show " + plural(len(lines), "item"), "Hide items", f"sup-{i}-toggle")}</div>'
        f'<span class="share" title="{share:.0f}% of today\'s orders" aria-hidden="true"><i class="grow-x" style="--w:{share:.1f}%"></i></span>'
        f'</article>')

# The slip total is a sibling of the label carousel (not inside it): on desktop .sups is display:contents, so the total
# is the stack's 6th grid cell; on phones the labels scroll sideways and the total + its button sit under them, in view.
st_line = f'Total · {plural(len(sups), "supplier")} · {plural(total_lines, "line")} · {rs["total_order_units"]:,} units'
slip_total = (
    f'<div class="slip-total{" span2" if len(sups) % 2 == 0 else ""} reveal">'
    f'<div class="st-box"><p class="fname">{nb(st_line)}</p>'
    f'<b class="big" data-count>{ord_short}</b></div>'
    + btn_primary("Copy all purchase orders", 'id="po-copy-all" data-copy="po_all"') + '</div>')

# "Will it arrive in time?" packing slip
SCALE = 30
arr_rows = []
for i, r in enumerate(ro["items_to_order"]):
    cov, lead = r["days_of_cover"], r["lead_time_days"]
    k, words = ro_chip(r, arrival=True)
    bw = min(cov, SCALE) / SCALE * 100
    lx = min(lead, SCALE) / SCALE * 100
    gap = f'<span class="gap" style="--l:{bw:.2f}%;--w:{max(lx - bw, 0):.2f}%"></span>' if cov < lead else ""
    arr_rows.append(
        f'<li><button class="arow" id="arrive-{r["sku"]}" type="button" data-pop="o:{r["sku"]}">'
        f'{thumb(r["title"], r["category"], None, "sm")}'
        f'<span class="nm">{esc(r["title"])}</span>'
        f'<span class="track" role="img" aria-label="{cov:.1f} days of stock left, delivery takes {lead} days">'
        f'<span class="bar grow-x" style="--w:{bw:.2f}%"></span>{gap}<span class="lead" style="--l:{lx:.2f}%">{ui_icon("box", "lb")}</span></span>'
        f'{chip(k, words)}</button></li>')
SHOW = 6
arr_axis = "".join(f'<span style="--l:{d / SCALE * 100:.2f}%">{lbl}</span>' for d, lbl in
                   ((0, "TODAY"), (7, "1 WK"), (14, "2 WKS"), (21, "3 WKS"), (28, "4 WKS")))
ro_table = table(["Status", "SKU", "Item", "Supplier", "On hand", "Open PO", "Per day", "Days left", "Lead time", "Order qty", "Order cost"],
                 [[chip(*ro_chip(r)), r["sku"], esc(r["title"]), esc(r["supplier"]), f'{r["on_hand"]:,}', f'{r["open_po_qty"]:,}',
                   f'{r["avg_daily_demand"]:g}', f'{r["days_of_cover"]:.1f}', f'{r["lead_time_days"]} days', f'{r["suggested_order_qty"]:,}',
                   usd(r["order_cost"])] for r in ro["items_to_order"]], (4, 5, 6, 7, 8, 9, 10), (1,))
n_items = len(ro["items_to_order"])
arrive_html = (
    f'<div class="slip label reveal" id="arrive">'
    f'<div class="slip-h"><h3>Will it arrive in time?</h3><p class="sub">Days of stock left vs. delivery time if you order today</p></div>'
    f'<div class="slip-cols" aria-hidden="true"><span>ITEM</span><span class="ax">STOCK LEFT vs DELIVERY TIME<span class="axis">{arr_axis}</span></span><span>STATUS</span></div>'
    f'<ul class="arows">{"".join(arr_rows[:SHOW])}</ul>'
    f'<div class="panel" id="arrive-more-panel" hidden><ul class="arows">{"".join(arr_rows[SHOW:])}</ul>'
    f'<h4 class="tbl-t">Full reorder list</h4>{ro_table}</div>'
    f'<div class="slip-foot">{toggle("arrive-more-panel", f"View all {n_items} items", "Show fewer", "arrive-more")}'
    f'<p class="legend" aria-hidden="true"><span><i class="lg-bar"></i>Days of stock left</span><span>{ui_icon("box", "lg-box")}Delivery time</span>'
    f'<span><i class="lg-gap"></i>Sold out while waiting</span></p></div></div>')

order_html = (
    f'<section class="sec" id="order" aria-labelledby="order-h">'
    + sec_head("order", "01", "ORDER", "reorder", f'{rs["critical"]} items can\'t be restocked in time; order {n_items} today.')
    + f'<div class="stackgrid"><div class="sups">{"".join(sup_cards)}</div>{slip_total}</div>{arrive_html}{watch_and_notes("reorder", "notes-reorder")}</section>')

# =============================================================== REGION 3: Run-outs (calendar strip)
for r in at_risk:
    fc_pop(r, "r")
days = horizon + 1  # Dec 27 .. Jan 26 inclusive
col = {}
tiles_c, trucks = [], []
for r in at_risk:
    so = pdate(r["stockout_date"])
    if not so:
        continue
    di = min(max((so - run).days, 0), days - 1)
    lvl = col.get(di, 0)
    col[di] = lvl + 1
    k, words = fc_status(r)
    eta = pdate(r["open_po_eta"])
    tiles_c.append(f'<button class="ct" id="tl-{r["sku"]}" type="button" data-pop="r:{r["sku"]}" style="--d:{di};--s:{lvl}" '
                   f'aria-label="{esc(r["title"])}: runs out {"today" if so == run else d_short(so)}, {esc(words)}">'
                   f'{thumb(r["title"], r["category"], k, "sm")}</button>')
    if eta:
        trucks.append((min(max((eta - run).days, 0), days - 1), di, r, eta))
max_stack = max(col.values(), default=1)
# Open POs (review v3 FIX 2a): each PO is a STRAIGHT horizontal hairline in its own lane under the axis, from the truck
# mark (ETA) to the run-out tick. Late ones are --critical + dashed, with the PO LATE stamp just right of the line's end
# (the truck: a late PO arrives after the run-out). Lanes are packed so no two lines, marks or stamps touch.
PO_PAD, STAMP_DAYS = .45, 2.7        # day units: clearance around a line (truck/tick half-width) and a stamp's width


def pack_lanes(items):
    """items: (key, a, b, late) in day units. Returns key -> lane, and the lane count. Late POs go first (middle lanes
    preferred, so their stamps never reach the axis); a stamp reserves its own lane and the lanes either side of it."""
    for n in range(2, 12):
        occ, lane_of, ok_all = [[] for _ in range(n)], {}, True
        mid = sorted(range(n), key=lambda i: abs(i - (n - 1) / 2))
        for key, a, b, late in sorted(items, key=lambda t: (not t[3], t[1])):
            span = (a - PO_PAD, b + PO_PAD + (STAMP_DAYS + .3 if late else 0))
            for ln in (mid if late else range(n)):
                rows = [ln] + ([x for x in (ln - 1, ln + 1) if 0 <= x < n] if late else [])
                need = [(span if x == ln else (b + PO_PAD, span[1]), x) for x in rows]
                if all(s[1] <= o[0] or s[0] >= o[1] for s, x in need for o in occ[x]):
                    for s, x in need:
                        occ[x].append(s)
                    lane_of[key] = ln
                    break
            else:
                ok_all = False
                break
        if ok_all:
            return lane_of, n
    return {k: 0 for k, *_ in items}, 1


lane_of, n_lanes = pack_lanes([(r["sku"], min(ei, di) + .5, max(ei, di) + .5, not r["po_arrives_in_time"]) for ei, di, r, eta in trucks])
LANE_PITCH = 14 if n_lanes <= 3 else 7          # 14px apart when 3 lanes suffice; denser so the strip stays <= 44px
po_lines, po_marks = [], []
for ei, di, r, eta in sorted(trucks, key=lambda t: (lane_of[t[2]["sku"]], t[0])):
    ok = r["po_arrives_in_time"]
    k_ = "good" if ok else "critical"
    a, b = min(ei, di), max(ei, di)
    y = 4 + lane_of[r["sku"]] * LANE_PITCH
    po_lines.append(f'<i class="po-ln {k_}" style="--a:{a};--b:{b};--y:{y}px"></i><i class="po-tk" style="--d:{di};--y:{y}px"></i>')
    po_marks.append(
        f'<button class="truck {k_}" id="tl-po-{r["sku"]}" type="button" data-pop="r:{r["sku"]}" style="--d:{ei};--y:{y}px" '
        f'aria-label="Open order for {esc(r["title"])} arrives {d_short(eta)}{"" if ok else ", after it runs out"}">{ui_icon("truck")}</button>'
        + ("" if ok else f'<span class="po-late" style="--d:{ei};--y:{y}px">{stamp("critical", "PO LATE", "po-st", -3)}</span>'))
po_h = 8 + (n_lanes - 1) * LANE_PITCH
day_ticks = "".join(
    f'<span class="dk{" wk" if i % 7 == 0 else ""}" style="--d:{i}">'
    + (f'<b>{d_short(run + timedelta(days=i)).upper()}</b>' if i % 7 == 0 else "") + '</span>' for i in range(days))
cal_html = (
    f'<div class="cal" style="--days:{days};--stack:{max_stack}">'
    f'<span class="today-col" aria-hidden="true"><b>TODAY</b></span>'
    f'<div class="cal-tiles">{"".join(tiles_c)}</div>'
    f'<div class="cal-axis" aria-hidden="true">{day_ticks}</div>'
    f'<div class="cal-po" role="group" aria-label="Open orders" style="--po-h:{po_h}px">'
    f'<span class="po-lines" aria-hidden="true">{"".join(po_lines)}</span>{"".join(po_marks)}</div></div>')

# phones: vertical strip, one week per group. Each row = one date: run-out tiles first, then (after a gap) the truck mark
# of every open PO arriving that day, each followed by a PO LATE chip when it arrives after its item runs out (FIX 6).
end_day = run + timedelta(days=days - 1)
by_day = {}
for r in at_risk:
    so = pdate(r["stockout_date"])
    if so:
        by_day.setdefault(max(so, run), {"out": [], "po": []})["out"].append(r)
for ei, di, r, eta in trucks:
    by_day.setdefault(min(max(eta, run), end_day), {"out": [], "po": []})["po"].append(r)


def wk_label(ws, we):
    """DEC 27 – JAN 2 · JAN 3 – 9 (the month is not repeated inside one month)."""
    return f"{d_short(ws)} – {we.day if we.month == ws.month else d_short(we)}".upper()


def truck_m(r):
    ok = r["po_arrives_in_time"]
    eta = pdate(r["open_po_eta"])
    return (f'<button class="truck-m {"good" if ok else "critical"}" id="tlm-po-{r["sku"]}" type="button" data-pop="r:{r["sku"]}" '
            f'aria-label="Open order for {esc(r["title"])} arrives {d_short(eta)}{"" if ok else ", after it runs out"}">'
            f'{ui_icon("truck", "ci")}{thumb(r["title"], r["category"], None, "xs")}</button>'
            + ("" if ok else chip("critical", "PO LATE")))


vlist = []
for w in sorted({(d_ - run).days // 7 for d_ in by_day}):
    ws = run + timedelta(days=w * 7)
    we = min(ws + timedelta(days=6), end_day)
    rows_ = "".join(
        f'<li{" class=is-today" if d_ == run else ""}><span class="vd">{"TODAY" if d_ == run else d_short(d_).upper()}</span><span class="vt">'
        + "".join(f'<button class="ct" id="tlm-{r["sku"]}" type="button" data-pop="r:{r["sku"]}" aria-label="{esc(r["title"])}: {esc(fc_status(r)[1])}">'
                  f'{thumb(r["title"], r["category"], fc_status(r)[0], "sm")}</button>' for r in v["out"])
        + (f'<span class="vpo">{"".join(truck_m(r) for r in v["po"])}</span>' if v["po"] else "")
        + '</span></li>' for d_, v in sorted(by_day.items()) if (d_ - run).days // 7 == w)
    vlist.append(f'<li class="wk"><h4 class="fname">{"This week · " if w == 0 else ""}{wk_label(ws, we)}</h4><ul>{rows_}</ul></li>')
cal_mobile = f'<ol class="vcal">{"".join(vlist)}</ol>'

# details: open orders vs run-out lanes, then the table sorted by sales at risk (inline ink bar)
lanes = "".join(
    f'<li><span class="ln-n">{thumb(r["title"], r["category"], None, "xs")}{esc(r["title"])}</span>'
    f'<span class="ln-t" style="--a:{min(ei, di)};--b:{max(ei, di)};--days:{days}"><span class="ln-s {"good" if r["po_arrives_in_time"] else "critical"}"></span>'
    f'<i class="ln-truck" style="--d:{ei}">{ui_icon("truck", "ci")}</i><i class="ln-out" style="--d:{di}"></i></span>'
    f'{chip("good", "ARRIVES IN TIME") if r["po_arrives_in_time"] else chip("critical", "PO LATE")}</li>'
    for ei, di, r, eta in sorted(trucks, key=lambda t: t[1]))
lanes_html = (f'<div class="po-lanes"><h4 class="tbl-t">Open orders vs. run-out dates</h4>'
              f'<p class="sub">Truck = the day the open order arrives · the tick = the day the item runs out</p><ul>{lanes}</ul></div>') if trucks else ""
risk_sorted = sorted(at_risk, key=lambda r: -r["revenue_at_risk_30d"])
rmax = max((r["revenue_at_risk_30d"] for r in at_risk), default=0) or 1
fc_tbl = table(["Sales at risk", "Item", "SKU", "On hand", "Per day (forecast)", "Trend", "Days left", "Runs out", "Lead time", "Open PO ETA", "Saved by PO?"],
               [[f'<span class="tbar"><span class="tbar-b" style="--w:{r["revenue_at_risk_30d"] / rmax * 100:.1f}%"></span>'
                 f'<span>{usd(r["revenue_at_risk_30d"])}</span></span>',
                 f'<button class="tcell" type="button" data-pop="r:{r["sku"]}">{thumb(r["title"], r["category"], fc_status(r)[0], "xs")}<span>{esc(r["title"])}</span></button>',
                 r["sku"], f'{r["on_hand"]:,}', f'{r["forecast_daily_demand"]:g}', trend_words(r.get("trend_vs_30d")),
                 f'{r["days_left"]:.1f}', d_long(pdate(r["stockout_date"])) if r["stockout_date"] else "-", f'{r["lead_time_days"]} days',
                 d_long(pdate(r["open_po_eta"])) if r["open_po_eta"] else "-",
                 (chip("good", "ARRIVES IN TIME") if r["po_arrives_in_time"] else chip("critical", "PO LATE")) if r["open_po_eta"] else "No open PO"]
                for r in risk_sorted],
               (0, 3, 4, 6, 8), (2,))

rush = [r for r in at_risk if r["days_left"] <= 7 and not r["po_arrives_in_time"]]
rush_lines = []
for r in rush:
    s = SKU.get(r["sku"], {})
    so = pdate(r["stockout_date"])
    contact = " · ".join(x for x in (s.get("supplier_email"), s.get("supplier_phone")) if x)
    rush_lines.append(f'{r["title"]} · {s.get("supplier", "supplier unknown")} · {r["days_left"]:.1f} days left · '
                      f'runs out {d_long(so) if so else "-"} · lead time {r["lead_time_days"]} days · {usd(r["revenue_at_risk_30d"])} sales at risk'
                      + (f"\n  Contact: {contact}" if contact else ""))
COPY["rush"] = {
    "text": f"{hdr}Rush list (ask suppliers to expedite or air-freight) · {d_long(run)} · {COMPANY}\n\n" + "\n".join(rush_lines)
    + f"\n\nTotal: {plural(len(rush), 'item')} · {usd(sum(r['revenue_at_risk_30d'] for r in rush))} sales at risk",
    "toast": f"Copied · rush list · {plural(len(rush), 'item')} · {usd(sum(r['revenue_at_risk_30d'] for r in rush))}"}

rush_line = f'Rush list · {plural(len(rush), "item")} · no PO in time'
cal_card = (
    f'<div class="calcard label reveal">'
    + strip([("", f"{d_short(run).upper()} – {d_short(run + timedelta(days=days - 1)).upper()}"), ("ITEMS", str(len(at_risk))),
             ("", "EACH ITEM SITS ON THE DAY IT RUNS OUT")])
    + f'<div class="cal-scroll">{cal_html}</div>{cal_mobile}'
    f'<p class="legend lkeys">{lkey("critical", "Runs out before any order can arrive")}{lkey("warning", "Order now · still time")}'
    f'{lkey("good", "Open PO arrives in time")}{lkey("ink", "Open order", "truck")}</p>'
    f'<div class="panel" id="runouts-more-panel" hidden>{lanes_html}'
    f'<h4 class="tbl-t">All {len(at_risk)} items running out within {horizon} days · biggest sales at risk first</h4>{fc_tbl}</div>'
    f'<div class="total-line">{toggle("runouts-more-panel", f"View all {len(at_risk)} items", "Show fewer", "runouts-more")}'
    f'<p class="fname">{nb(rush_line)}</p>'
    + btn_primary("Copy rush list", 'id="rush-copy" data-copy="rush"') + '</div></div>')

runouts_html = (
    f'<section class="sec" id="runouts" aria-labelledby="runouts-h">'
    + sec_head("runouts", "02", "RUN-OUTS", "forecast", f'{fs["stockouts_within_7d"]} items run out within 7 days; {short(fs["revenue_at_risk_30d"])} in sales at risk.')
    + f'{cal_card}{watch_and_notes("forecast", "notes-forecast")}</section>')

# =============================================================== REGION 4: Sales (tile map + till receipt)
states = mv["by_state_30d"]
st_total = sum(v["revenue"] for v in states.values()) or 1
ranked = sorted(states.items(), key=lambda kv: -kv[1]["revenue"])
top3 = ranked[:3]
vals = sorted(v["revenue"] for v in states.values())


def q(p):
    return vals[min(int(p * len(vals)), len(vals) - 1)]


cuts = [q(.2), q(.4), q(.6), q(.8)]


def step_of(v):
    return 1 + sum(v >= c for c in cuts)


wh_units = mv["by_warehouse_units_30d"]
wh_value = ds.get("value_by_warehouse", {})
wh_state = {w.split(",")[-1].strip(): w for w in wh_units}
tiles = []
for code, (c, rr) in TILES.items():
    v = states.get(code)
    rank = next((i + 1 for i, (k, _) in enumerate(top3) if k == code), 0)
    if v:
        POP[f"st:{code}"] = {"t": f"{NAMES[code]} ({code})", "h": f"STATE · {code}",
                             "f": [["Sales, last 30 days", short(v["revenue"])], ["Units", f'{v["units"]:,}'],
                                   ["Share of US sales", f'{v["revenue"] / st_total * 100:.1f}%']]}
        cls = f"m{step_of(v['revenue'])}"
        lab = f'{NAMES[code]}: {short(v["revenue"])}'
    else:
        POP[f"st:{code}"] = {"t": f"{NAMES[code]} ({code})", "h": f"STATE · {code}", "f": [], "n": "No sales in 30 days"}
        cls = "none"
        lab = f"{NAMES[code]}: no sales in 30 days"
    val = f'<span class="tv">{short(v["revenue"])}</span>' if rank else ""
    tiles.append(f'<button class="st {cls}{" top" if rank else ""}" id="map-{code}" type="button" style="grid-area:{rr + 1}/{c + 1}" '
                 f'data-pop="st:{code}" aria-label="{esc(lab)}{f", number {rank} state" if rank else ""}"><b>{code}</b>{val}</button>')
pins = []
for stc, w in wh_state.items():
    POP[f"wh:{stc}"] = {"t": f"Warehouse · {w}", "h": "WAREHOUSE", "ic": "box",
                        "f": [["Units shipped, 30 days", f"{wh_units[w]:,}"]] + ([["Stock value at cost", short(wh_value[w])]] if w in wh_value else [])}
    if stc in TILES:
        c, rr = TILES[stc]
        pins.append(f'<button class="whb" id="wh-{stc}" type="button" style="grid-area:{rr + 1}/{c + 1}" data-pop="wh:{stc}" '
                    f'aria-label="Warehouse {esc(w)}: details">{ui_icon("box")}</button>')
top_share = sum(v["revenue"] for _, v in top3) / st_total * 100
top_names = [k for k, _ in top3]
cap_names = ", ".join(top_names[:-1]) + (" and " if len(top_names) > 1 else "") + top_names[-1] if top_names else ""
bins_lo = [vals[0]] + cuts
map_key = ('<p class="map-key" aria-hidden="true">'
           + "".join(f'<span class="mk"><i class="m{i + 1}"></i>{short(lo)}+</span>' for i, lo in enumerate(bins_lo))
           + '<span class="mk"><i class="none"></i>No sales</span><span class="mk"><i class="topk"></i>Top 3</span>'
           f'<span class="mk">{ui_icon("box", "ci")}Warehouse</span></p>')
top_list = "".join(f'<li><b>{i + 1}</b> {k} <span>{short(v["revenue"])}</span></li>' for i, (k, v) in enumerate(top3))
map_html = (
    f'<div class="mapcard label reveal">'
    + strip([("", "WHERE CUSTOMERS BUY"), ("", "SALES BY STATE · LAST 30 DAYS"), ("", "TAP A STATE")])
    + f'<div class="usmap" style="--cols:{COLS};--rows:{ROWS}" role="group" aria-label="US map of sales by state">{"".join(tiles)}{"".join(pins)}</div>'
    f'<ol class="top3 mono">{top_list}</ol>'
    f'<p class="map-cap">{esc(cap_names)} bring {top_share:.0f}% of sales.</p>{map_key}</div>')

rev90, units90 = mv["daily_revenue_90d"], mv["daily_units_90d"]
start90 = run - timedelta(days=len(rev90) - 1)


def area_chart(values):
    W, H, L, R, T, B = 480, 128, 44, 6, 6, 20
    pw, ph = W - L - R, H - T - B
    top = nice_top(max(values)) * 4
    n = len(values)
    xs = [L + i * pw / (n - 1) for i in range(n)]
    ys = [T + ph - v / top * ph for v in values]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    area = f"M{xs[0]:.1f},{T + ph} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys)) + f" L{xs[-1]:.1f},{T + ph} Z"
    k = max(n - 30, 0)
    g = [f'<svg viewBox="0 0 {W} {H}" class="chart area-chart" role="img" aria-label="Daily sales, last {n} days">']
    g.append(f'<rect class="band" x="{xs[k]:.1f}" y="{T}" width="{xs[-1] - xs[k]:.1f}" height="{ph}"/>')
    for j in range(5):
        y = T + ph - j * ph / 4
        g.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" class="{"axis" if j == 0 else "grid"}"/>'
                 f'<text x="{L - 6}" y="{y + 4:.1f}" class="tick" text-anchor="end">{short(j * top / 4) if j else "$0"}</text>')
    for i in range(n):
        d = start90 + timedelta(days=i)
        if d.day == 1:
            g.append(f'<text x="{xs[i]:.1f}" y="{H - 5}" class="tick" text-anchor="middle">{d:%b}</text>')
    g.append(f'<text class="tick band-t" x="{xs[k] + 5:.1f}" y="{T + 13}">LAST 30</text>')
    g.append(f'<path d="{area}" class="area"/><polyline points="{pts}" class="line draw" pathLength="1"/>')
    g.append(f'<circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3.5" class="enddot"/>')
    g.append(f'<line class="xhair" x1="0" x2="0" y1="{T}" y2="{T + ph}" style="display:none"/><circle class="xdot" r="4" style="display:none"/>')
    g.append(f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" class="overlay" tabindex="0" aria-label="Move along the chart with the arrow keys"/></svg>')
    return "".join(g)


u7 = pct_change(ms["units_7d"], ms["units_prev_7d"])

s_in, s_out = ms["stock_in_30d"], ms["stock_out_30d"]
io_max = max(s_in, s_out) or 1
ratio = s_out / s_in if s_in else None
inout_html = (
    f'<div class="inout"><h4 class="tbl-t">Stock in vs. out <span class="muted">· units, last 30 days</span></h4>'
    f'<div class="io"><span class="io-l">Shipped</span><span class="io-t"><span class="io-b out" style="--w:{s_out / io_max * 100:.1f}%"></span></span><b>{s_out:,}</b></div>'
    f'<div class="io"><span class="io-l">Received</span><span class="io-t"><span class="io-b in" style="--w:{s_in / io_max * 100:.1f}%"></span></span><b>{s_in:,}</b></div>'
    + (f'<p class="io-cap">Shipped {ratio:.1f}× what came in.</p>' if ratio else "") + '</div>')

cats = sorted(mv["by_category"], key=lambda c: -c["revenue_30d"])
cat_rev_total = sum(c["revenue_30d"] for c in cats) or 1
segs = []
for i, c in enumerate(cats):
    name = c["category"]
    sh = c["revenue_30d"] / cat_rev_total * 100
    ch = c["change_30d_pct"]
    POP[f"cat:{name}"] = {"t": name, "h": "CATEGORY", "ic": name if name in ("Apparel", "Footwear", "Accessories", "Home") else "order",
                          "f": [["Sales, last 30 days", short(c["revenue_30d"])], ["Share of sales", f"{sh:.0f}%"],
                                ["Units sold, last 30 days", f'{c["units_30d"]:,}']]}
    if ch is not None:
        POP[f"cat:{name}"]["n"] = f'Units sold {"▲" if ch >= 0 else "▼"}{abs(ch):.0f}% vs prior 30 days'
    ic = ui_icon(name, "ci") if name in ("Apparel", "Footwear", "Accessories", "Home") else ui_icon("order", "ci")
    segs.append(f'<button class="cseg" id="cat-{esc(name)}" type="button" style="flex:{c["revenue_30d"]}" data-pop="cat:{esc(name)}" '
                f'aria-label="{esc(name)}: {sh:.0f}% of sales, details"><span class="cb o{min(i, 3) + 1} grow-x"></span>'
                f'<span class="cl">{ic}<span class="cn">{esc(name)}</span><b>{sh:.0f}%</b></span></button>')

receipt_html = (
    f'<div class="receipt reveal"><div class="rc-in">'
    f'<p class="rc-h">SALES · LAST 90 DAYS</p>'
    f'<div id="trend" data-rev=\'{json.dumps(rev90)}\' data-units=\'{json.dumps(units90)}\' data-start="{start90.isoformat()}">{area_chart(rev90)}</div>'
    f'<ul class="rc-lines"><li><span>LAST 30 DAYS</span><i></i><b>{short(ms["revenue_30d"])}</b>{delta(rev_ch)}</li>'
    f'<li><span>LAST 7 DAYS</span><i></i><b>{ms["units_7d"]:,} UNITS</b>{delta(u7)}</li></ul>'
    f'<p class="rc-h">BY CATEGORY · LAST 30 DAYS</p><div class="cbar">{"".join(segs)}</div>'
    f'</div><svg class="zz" viewBox="0 0 400 10" preserveAspectRatio="none" aria-hidden="true">'
    f'<polygon class="zz-f" points="0,0 400,0 ' + " ".join(f"{400 - j * 10 - 5},{10 if j % 2 == 0 else 0}" for j in range(40)) + ' 0,0"/>'
    f'<polyline class="zz-s" points="' + " ".join(f"{j * 5},{0 if j % 2 == 0 else 10}" for j in range(81)) + '"/></svg></div>')

ABC_WORD = {"A": "A (top sellers)", "B": "B (middle)", "C": "C (long tail)"}


def mv_pop(p):
    facts = [["Units, last 30 days", f'{p["units_30d"]:,} (was {p["units_prev_30d"]:,})'],
             ["Units, last 7 days", f'{p["units_7d"]:,} (was {p["units_prev_7d"]:,})'],
             ["Sales, last 30 days", short(p["revenue_30d"])], ["Sales rank", ABC_WORD.get(p["abc_class"], p["abc_class"])]]
    return pop_item(f'm:{p["sku"]}', p["title"], p["category"], facts, None, p["sku"])


def mover_li(p):
    key = mv_pop(p)
    upw = p["change_30d_pct"] >= 0
    return (f'<li><button class="mrow" id="mv-{p["sku"]}" type="button" data-pop="{key}" '
            f'aria-label="{esc(p["title"])}: units {"up" if upw else "down"} {abs(p["change_30d_pct"]):.0f}%, details">'
            f'{thumb(p["title"], p["category"], None, "xs")}<span class="nm">{esc(p["title"])}</span>'
            f'<span class="delta {"up" if upw else "down"}"><b>{"▲" if upw else "▼"} {abs(p["change_30d_pct"]):.0f}%</b></span></button></li>')


ris, fal = mv["top_risers"], mv["top_fallers"]
sku_table = table(["SKU", "Item", "Category", "Sales rank", "Units 7 d", "Prev 7 d", "Units 30 d", "Prev 30 d", "Change 30 d", "Sales 30 d", "Received 30 d"],
                  [[p["sku"], esc(p["title"]), esc(p["category"]), p["abc_class"], f'{p["units_7d"]:,}', f'{p["units_prev_7d"]:,}',
                    f'{p["units_30d"]:,}', f'{p["units_prev_30d"]:,}',
                    f'{p["change_30d_pct"]:+.0f}%' if p["change_30d_pct"] is not None else "-", usd(p["revenue_30d"]), f'{p["received_30d"]:,}']
                   for p in mv["per_sku"]], (4, 5, 6, 7, 8, 9, 10), (0,))
abc = ms.get("abc_counts", {})
movers_html = (
    f'<div class="movers label reveal">'
    + strip([("", "MOVERS · UNITS, LAST 30 DAYS vs PREVIOUS 30")])
    + f'<div class="mcols"><div><h4 class="fname">Rising ▲</h4><ul class="mlist">{"".join(mover_li(p) for p in ris[:3])}</ul></div>'
    f'<div><h4 class="fname">Falling ▼</h4><ul class="mlist">{"".join(mover_li(p) for p in fal[:3])}</ul></div></div>'
    f'<div class="panel" id="mv-more-panel" hidden><div class="mcols">'
    f'<div><h4 class="fname">More rising ▲</h4><ul class="mlist">{"".join(mover_li(p) for p in ris[3:])}</ul></div>'
    f'<div><h4 class="fname">More falling ▼</h4><ul class="mlist">{"".join(mover_li(p) for p in fal[3:])}</ul></div></div>'
    f'{inout_html}<h4 class="tbl-t">All {len(mv["per_sku"])} products</h4>'
    f'<p class="muted small">Sales rank: A {abc.get("A", 0)} · B {abc.get("B", 0)} · C {abc.get("C", 0)} products. '
    f'Units shipped by warehouse: ' + " · ".join(f"{esc(w)} {q_:,}" for w, q_ in wh_units.items()) + f'.</p>{sku_table}</div>'
    f'<div class="foot">{toggle("mv-more-panel", "View all products", "Show fewer", "mv-more")}</div></div>')

mv_dir = "up" if (rev_ch or 0) >= 0 else "down"
sales_html = (
    f'<section class="sec" id="sales" aria-labelledby="sales-h">'
    + sec_head("sales", "03", "SALES", "movement", f"Sales are {mv_dir} {abs(rev_ch or 0):.0f}% on the previous 30 days.")
    + f'<div class="sales-row">{map_html}<div class="sales-side">{receipt_html}{movers_html}</div></div>'
    f'{watch_and_notes("movement", "notes-movement")}</section>')

# =============================================================== REGION 5: Stuck cash (boxes on a pallet)
TYPE = {"dead": ("critical", "DEAD", "st-x"), "slow": ("warning", "SLOW", "st-bang"), "over": ("ink", "OVERSTOCK", "box")}
stuck_items = ([("dead", r) for r in ds["dead_stock"]] + [("slow", r) for r in ds["slow_stock"]] + [("over", r) for r in ds["overstock"]])


def stuck_chip(t, r):
    if t == "over":
        return "ink", "OVERSTOCK"
    d = r["days_since_last_sale"]
    k = "critical" if t == "dead" else "warning"
    return k, ("NO SALE ON RECORD" if d is None else f"NO SALE IN {d} DAYS")


def stuck_pop(t, r):
    facts = [["Value at cost", short(r["value_at_cost"])], ["Units on hand", f'{r["on_hand"]:,}']]
    if t == "over":
        facts.append(["Days of stock", f'{r["days_of_cover"]:,}' if r["days_of_cover"] is not None else "-"])
    else:
        facts.append(["Days since last sale", f'{r["days_since_last_sale"]:,}' if r["days_since_last_sale"] is not None else "No sale on record"])
    facts.append(["Suggested action", r["action"]])
    return pop_item(f's:{r["sku"]}', r["title"], r["category"], facts, stuck_chip(t, r), r["sku"])


def squarify(items, x, y, w, h):
    """Squarified treemap. items: (key, area) with sum(area) == w*h. Returns (key, x, y, w, h)."""
    out, items = [], [it for it in items if it[1] > 0]
    while items:
        side = min(w, h)

        def worst(row):
            s = sum(a for _, a in row)
            return max(max(side * side * a / (s * s), s * s / (side * side * a)) for _, a in row)

        row, i = [items[0]], 1
        while i < len(items) and worst(row + [items[i]]) <= worst(row):
            row.append(items[i])
            i += 1
        items = items[i:]
        s = sum(a for _, a in row)
        if w >= h:
            cw, cy = s / h, y
            for k, a in row:
                out.append((k, x, cy, cw, a / cw))
                cy += a / cw
            x, w = x + cw, w - cw
        else:
            rh, cx = s / w, x
            for k, a in row:
                out.append((k, cx, y, a / rh, rh))
                cx += a / rh
            y, h = y + rh, h - rh
    return out


over_items = [(r["sku"], r["value_at_cost"]) for t, r in stuck_items if t == "over"]
not_selling = [(r["sku"], r["value_at_cost"]) for t, r in stuck_items if t != "over"]
groups = [g for g in (("over", over_items), ("not", not_selling)) if g[1]]
# Pixel boxes the pallet really has (cell sizes decide what a cell can show without truncating anything)
PAL_D, PAL_T, PAL_M = (1196, 260), (700, 320), (312, 400)   # desktop 1440 / tablet / phone 375 (phone: groups stacked)


def group_shares(floor_share):
    total = sum(v for _, its in groups for _, v in its) or 1
    adj = {g: [(k, max(v, total * floor_share)) for k, v in its] for g, its in groups}
    at = sum(v for its in adj.values() for _, v in its) or 1
    return adj, {g: sum(v for _, v in its) / at for g, its in adj.items()}


def group_layout(its, gw, gh):
    """Squarify one group inside its own box. Returns key -> (x%, y%, w%, h%, w px, h px), relative to the group box."""
    scale = gw * gh / (sum(v for _, v in its) or 1)
    return {k: (x / gw * 100, y / gh * 100, w / gw * 100, h / gh * 100, w, h)
            for k, x, y, w, h in squarify(sorted(((k, v * scale) for k, v in its), key=lambda t: -t[1]), 0, 0, gw, gh)}


ADJ_W, SH_W = group_shares(.022)          # desktop/tablet: groups side by side, widths by value
ADJ_M, SH_M = group_shares(.035)          # phones: groups stacked; a larger floor keeps every box tappable
# phones: each group is its own block under its own header; "Not selling" gets at least 150px so its boxes stay usable
GH_M = {g: max(SH_M[g] * PAL_M[1], 150) for g in SH_M}
if len(GH_M) > 1:
    big = max(GH_M, key=GH_M.get)
    GH_M[big] = PAL_M[1] - sum(v for g, v in GH_M.items() if g != big)
else:
    GH_M = {g: PAL_M[1] for g in GH_M}
L_D, L_T, L_M = {}, {}, {}
for g, _ in groups:
    L_D |= group_layout(ADJ_W[g], PAL_D[0] * SH_W[g], PAL_D[1])
    L_T |= group_layout(ADJ_W[g], PAL_T[0] * SH_W[g], PAL_T[1])
    L_M |= group_layout(ADJ_M[g], PAL_M[0], GH_M[g])


def text_lines(s, width, cw=7.4):
    """Greedy word wrap estimate (13px IBM Plex Sans 500 ~ 7.4px/char). Returns lines, or 99 if a word can't fit."""
    lines, cur = 1, 0
    for w_ in s.split():
        n = len(w_) * cw
        if n > width:
            return 99
        if cur and cur + cw + n > width:
            lines, cur = lines + 1, n
        else:
            cur = cur + (cw if cur else 0) + n
    return lines


def cell_mode(w, h, name, value):
    """What a pallet box shows (review v3 FIX 3). w, h = the drawn box (px). Never a truncated name:
    n  = thumbnail, full name (wrapped, <= 2 lines), value   (only boxes >= 110 wide and >= 60 tall, and only if it fits)
    r  = thumbnail beside full name + value                  (same rule, for short wide boxes)
    v  = thumbnail + mono value, no name (the name is in the hang tag, one tap away); vt = same under the corner glyph,
    vr = same side by side (short wide boxes)
    g  = corner glyph only (box too small for a thumbnail and a value)"""
    w, h = w - 4, h - 4
    vw = len(value) * 7.9 + 2                      # 13px IBM Plex Mono 600
    if w >= 110 and h >= 60:
        n = text_lines(name, w - 16)
        if n <= 2 and h >= 16 + 34 + 6 + n * 16 + 3 + 14:
            return "n"
        n = text_lines(name, w - 16 - 34 - 8 - 24)
        if n <= 2 and h >= 16 + max(34, n * 16 + 3 + 14):
            return "r"
    if w - 12 >= max(26 + 4 + 22, vw) and h - 12 >= 26 + 4 + 14:
        return "v"
    if w - 12 >= max(26, vw) and h - 12 >= 22 + 4 + 26 + 4 + 14:
        return "vt"
    if w - 12 >= 26 + 6 + vw + 26 and h - 12 >= 26:
        return "vr"
    return "g"


dead_sku = ds["dead_stock"][0]["sku"] if ds["dead_stock"] else None
cells = {g: [] for g, _ in groups}
for i, (t, r) in enumerate(sorted(stuck_items, key=lambda tr: -tr[1]["value_at_cost"])):
    key = stuck_pop(t, r)
    k, word, ic = TYPE[t]
    xd, yd, wd, hd, pwd, phd = L_D[r["sku"]]
    xt, yt, wt, ht, pwt, pht = L_T[r["sku"]]
    xm, ym, wm, hm, pwm, phm = L_M[r["sku"]]
    nm_, val_ = r["title"], short(r["value_at_cost"])
    cells["over" if t == "over" else "not"].append(
        f'<button class="cell {t} d-{cell_mode(pwd, phd, nm_, val_)} t-{cell_mode(pwt, pht, nm_, val_)} m-{cell_mode(pwm, phm, nm_, val_)}" '
        f'id="tm-{r["sku"]}" type="button" data-pop="{key}" '
        f'style="--x:{xd:.2f}%;--y:{yd:.2f}%;--w:{wd:.2f}%;--h:{hd:.2f}%;--tx:{xt:.2f}%;--ty:{yt:.2f}%;--tw:{wt:.2f}%;--th:{ht:.2f}%;'
        f'--mx:{xm:.2f}%;--my:{ym:.2f}%;--mw:{wm:.2f}%;--mh:{hm:.2f}%;--i:{i}" '
        f'aria-label="{esc(r["title"])}: {esc(stuck_chip(t, r)[1].lower())}, {short(r["value_at_cost"])} at cost">'
        f'{thumb(r["title"], r["category"], None, "sm")}'
        f'<span class="cl"><span class="cn">{esc(r["title"])}</span><b class="cv">{short(r["value_at_cost"])}</b></span>'
        f'<i class="cg">{ui_icon(ic, "ci")}</i></button>')
over_v = sum(v for _, v in over_items)
not_v = sum(v for _, v in not_selling)
n_slow = len(ds["slow_stock"])
n_dead = len(ds["dead_stock"])
slow_days = [r["days_since_last_sale"] for r in ds["slow_stock"] if r["days_since_last_sale"] is not None]
slow_floor = (min(slow_days) // 10 * 10) if slow_days else CONFIG["thresholds"].get("slow_stock_days", 30)

# Pallet = a grid: desktop "header | header" over "boxes | boxes" (column widths = group value shares);
# phones: two stacked blocks, each header directly over its own boxes. One pallet base under both.
pallet_parts = ""
if over_items:
    pallet_parts += (f'<div class="gh over"><p><b>Too much stock (still selling)</b> {short(over_v)} · {plural(len(over_items), "item")}</p>'
                     f'<div class="gh-st">{stamp("ink", "OVERSTOCK", "g-st", -3)}</div></div>'
                     f'<div class="tm over" style="--mgh:{GH_M["over"]:.0f}px">{"".join(cells["over"])}</div>')
if not_selling:
    # the DEAD stamp sits in this header line, right after SLOW: it no longer covers any box (FIX 3);
    # its box keeps the critical hatch and the x glyph, so the link stays clear
    pallet_parts += (f'<div class="gh not"><p><b>Not selling</b> {short(not_v)} · {n_slow} slow, {n_dead} dead</p>'
                     f'<div class="gh-st">{stamp("warning", f"SLOW · NO SALE IN {slow_floor}+ DAYS", "g-st", -4)}'
                     + (stamp("critical", "DEAD", "dead-st", -3) if dead_sku else "") + '</div></div>'
                     f'<div class="tm not" style="--mgh:{GH_M["not"]:.0f}px">{"".join(cells["not"])}</div>')
pal_cols = " ".join(f"minmax(0,{SH_W[g] * 100:.2f}fr)" for g, _ in groups)

stuck_rows = [[chip(*stuck_chip(t, r)) if t != "dead" else chip("critical", "DEAD"), r["sku"], esc(r["title"]), esc(r["supplier"]), f'{r["on_hand"]:,}',
               (f'{r["days_of_cover"]} days of stock' if t == "over" else
                (f'{r["days_since_last_sale"]} days since sale' if r["days_since_last_sale"] is not None else "No sale on record")),
               usd(r["value_at_cost"]), esc(r["action"])] for t, r in stuck_items]
stuck_tbl = table(["Type", "SKU", "Item", "Supplier", "On hand", "Age", "Value at cost", "Suggested action"], stuck_rows, (4, 6), (1,))
ageing = ds["value_by_ageing_bucket"]
AGE_LBL = {"0-30 days": "Sold in last 30 days", "31-60 days": "Last sale 31–60 days ago", "61-90 days": "Last sale 61–90 days ago",
           "90+ days": "No sale in 90+ days"}
age_total = sum(ageing.values()) or 1
age_bar = ('<div class="segbar" aria-hidden="true">' + "".join(
    f'<span class="seg o{i + 1}" style="flex:{v}"></span>' for i, (k_, v) in enumerate(ageing.items()) if v > 0) + '</div>'
    '<ul class="age-l">' + "".join(f'<li><i class="sw o{i + 1}"></i>{esc(AGE_LBL.get(k_, k_))} · <b>{short(v)}</b> '
                                   f'<span class="muted">({v / age_total * 100:.0f}%)</span></li>' for i, (k_, v) in enumerate(ageing.items())) + '</ul>')
n_stuck = len(stuck_items)


def bar_list(title, data):
    mx = max(data.values(), default=0) or 1
    lis = "".join(f'<li><span>{esc(k_)}</span><span class="bl-t"><span style="--w:{v / mx * 100:.1f}%"></span></span><b>{short(v)}</b></li>'
                  for k_, v in sorted(data.items(), key=lambda kv: -kv[1]))
    return f'<div class="bl"><h5 class="fname">{esc(title)}</h5><ul>{lis}</ul></div>'


cl_lines = []
for t, r in sorted(stuck_items, key=lambda tr: -tr[1]["value_at_cost"]):
    cl_lines.append(f'{TYPE[t][1].title():<10} {r["title"]:<26} {r["on_hand"]:>6,} units {usd(r["value_at_cost"]):>13}  {r["action"]}')
COPY["clearance"] = {
    "text": f"{hdr}Clearance list · {d_long(run)} · {COMPANY}\n\n" + "\n".join(cl_lines)
    + f"\n\nTotal: {plural(n_stuck, 'item')} · {usd(stuck)} at cost",
    "toast": f"Copied · clearance list · {plural(n_stuck, 'item')} · {usd(stuck)}"}

cl_line = f'Clearance list · {plural(n_stuck, "item")} · {short(stuck)} at cost'
if stuck_items:
    pallet_html = (
        f'<div class="palletcard label reveal">'
        + strip([("", "PALLET"), ("TOTAL", short(stuck)), ("", "EACH BOX IS ONE ITEM, SIZED BY ITS VALUE AT COST")])
        + f'<div class="pallet" role="group" aria-label="Treemap of tied-up stock" style="--pal-cols:{pal_cols}">{pallet_parts}'
        f'<i class="pallet-base" aria-hidden="true"></i></div>'
        f'<div class="panel" id="stuck-more-panel" hidden><h4 class="tbl-t">Where all stock sits · value at cost, {short(total_val)}</h4>'
        f'<div class="sits">{bar_list("By category", ds["value_by_category"])}{bar_list("By warehouse", ds["value_by_warehouse"])}</div>'
        f'<h4 class="tbl-t">All {n_stuck} items</h4>{stuck_tbl}'
        f'<h4 class="tbl-t">All stock by time since last sale · {short(total_val)}</h4>{age_bar}</div>'
        f'<div class="total-line">{toggle("stuck-more-panel", f"View all {n_stuck} items", "Show fewer", "stuck-more")}'
        f'<p class="fname">{nb(cl_line)}</p>'
        + btn_primary("Copy clearance list", 'id="clear-copy" data-copy="clearance"') + '</div></div>')
else:
    pallet_html = f'<div class="empty label">{carrier()}<p>Nothing stuck. Nice.</p></div>'

stuck_html = (
    f'<section class="sec" id="stuck" aria-labelledby="stuck-h">'
    + sec_head("stuck", "04", "STUCK CASH", "deadstock", f"{short(stuck)} of {short(total_val)} is tied up in overstock, slow or dead stock.")
    + f'{pallet_html}{watch_and_notes("deadstock", "notes-deadstock")}</section>')

# =============================================================== REGION 6: Data check (QC slip)
dq = F.get("data_quality")
if dq and dq["issues"]:
    issues = dq["issues"]
else:
    issues = list(SNAP.get("data_quality_issues", []))
dq_status = (dq["status"] if dq and dq["status"] else ("WARNING" if issues else "OK"))
dq_kind = {"OK": "good", "WARNING": "warning", "BLOCKING": "critical"}.get(dq_status, "warning")
n_iss = len(issues)
# plain case in the source ("Warning · 3 issues"); chips uppercase it in CSS, so copy and screen readers get real words
dq_word = f"{dq_status.capitalize()} · {plural(n_iss, 'issue')}" if n_iss else "All checks OK"


def cap1(t):
    return t[:1].upper() + t[1:]


def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return (m.group(1) if m else t), (t[m.end():].strip() if m else "")


def who(fix):
    """The 'who' part of the analyst's Fix sentence (the full sentence stays in Full details)."""
    return re.split(r",? (?:to|should|must|needs to|will) ", fix, maxsplit=1)[0]


iss_rows, iss_full = [], []
for t in issues:
    head_, sep, rest = t.partition(": ")
    if not sep or len(head_) > 40:
        head_, rest = "Issue", t
    body_, _, fix = rest.partition(" Fix: ")
    sku_, _, where_ = head_.partition(" at ")
    first, more_ = first_sentence(cap1(body_))
    iss_rows.append(f'<li class="iss"><span class="qcbox {dq_kind}" aria-hidden="true">{ui_icon(STAMP_IC[dq_kind], "si")}</span>'
                    f'<p class="iss-t"><b class="iss-k mono">{md_inline(sku_)}' + (f' · {md_inline(where_.upper())}' if where_ else "") + '</b>'
                    f' · {md_inline(first)}</p>'
                    + (f'<p class="iss-w"><i>WHO FIXES IT</i> {md_inline(cap1(who(fix)))}</p>' if fix else "") + '</li>')
    iss_full.append(f'<li><b class="code">{md_inline(head_)}</b>: {md_inline(cap1(body_))}'
                    + (f' <span class="muted">Fix: {md_inline(fix)}</span>' if fix else "") + '</li>')
hist = date.fromisoformat(SNAP["history_start"])
credits = ('<li>Type: Archivo (Omnibus-Type), IBM Plex Sans and IBM Plex Mono (IBM), via Google Fonts, SIL Open Font License.</li>'
           '<li>Illustration: Open Peeps by Pablo Stanley (CC0), openpeeps.com, recoloured to ink.</li>'
           '<li>Motion (when online): Anime.js (MIT) and three.js (MIT), from cdnjs.</li>')
data_html = f"""
<section class="sec data" id="data" aria-labelledby="data-h">
{sec_head("data", "05", "DATA CHECK", None, "Can I trust today's numbers?")}
<div class="qc label reveal">
{strip([("", "QC CHECK"), ("", plural(len(SNAP["sources"]), "SOURCE")), ("", plural(len(SNAP["skus"]), "ITEM")), ("HISTORY", f"{d_short(hist).upper()} – {d_long(run).upper()}")],
       barcode("data-check", 96, 22))}
<div class="qc-st">{chip(dq_kind, dq_word, "qc-chip")}<p class="qc-sum">{plural(n_iss, "data issue")} to fix · {esc(schedule)}{" · " + esc(updated) if updated else ""}</p></div>
{f'<ul class="iss-l">{"".join(iss_rows)}</ul>' if iss_rows else f'<div class="empty">{carrier()}<p>All checks passed.</p></div>'}
<div class="panel" id="dq-more-panel" hidden><ul class="bul">{"".join(iss_full)}</ul></div>
<div class="panel" id="src-more-panel" hidden><h4 class="tbl-t">Sources</h4><ul class="bul">{"".join(f'<li class="code">{esc(s)}</li>' for s in SNAP["sources"])}</ul>
<h4 class="tbl-t">Method</h4><ul class="bul"><li>Forecast = 60% × last-14-day + 40% × last-30-day average daily sales.</li>
<li>Numbers are computed by the scripts in <code>scripts/</code>; the written notes come from the analyst agents.</li></ul>
<h4 class="tbl-t">Credits</h4><ul class="bul">{credits}</ul></div>
<div class="foot">{toggle("dq-more-panel", "Full details", "Hide details", "dq-more") if issues else ""}{toggle("src-more-panel", "Sources & method", "Hide sources & method", "src-more")}</div>
</div>
{'<p class="sample-line">Sample data: figures are generated, not real.</p>' if SAMPLE else ""}
</section>"""

# =============================================================== App bar + bottom tabs
TABS = [("today", "today", "Today"), ("order", "order", "Order"), ("runouts", "runouts", "Run-outs"), ("sales", "sales", "Sales"),
        ("stuck", "stuck", "Stuck cash")]
tabs = "".join(f'<a href="#{a}" id="tab-{a}" data-spy="{a}">{esc(l)}</a>' for a, _, l in TABS)
btabs = "".join(f'<a href="#{a}" id="btab-{a}" data-spy="{a}">{ui_icon(ic)}<span>{esc(l)}</span></a>' for a, ic, l in TABS)
POP["__ic"] = ({k: ui_icon(v, "si") for k, v in STAMP_IC.items()} | {"x": ui_icon("x")}
               | {c: ui_icon(c, "ci") for c in ("Apparel", "Footwear", "Accessories", "Home", "order", "box")})
POP["sample"] = {"t": "Sample data", "h": "NOTE", "ic": "info", "f": [], "n": "Figures are generated sample data, not real."}
health_chip = (f'<a class="chip {dq_kind} hchip" id="dq-chip" href="#data" aria-label="{esc(dq_word.title())}: see the data check">'
               f'{ui_icon(STAMP_IC[dq_kind], "si")}<span class="hl-long">{esc(dq_word)}</span>'
               f'<span class="hl-short" aria-hidden="true">{n_iss if n_iss else "OK"}</span></a>')
sample_chip = ('<button class="stamp ink sample" id="sample-chip" type="button" data-pop="sample" style="--rot:-2deg" '
               'aria-label="Sample data: what this means">'
               f'{ui_icon("info", "si")}<b class="hl-long">SAMPLE DATA</b><b class="hl-short" aria-hidden="true">SAMPLE</b></button>') if SAMPLE else ""
appbar = f"""
<header class="appbar"><div class="ab-in">
<a class="brand" id="brand" href="#top" aria-label="Inventory, {d_long(run)}: back to top">{ui_icon("box", "logo")}
<b>Inventory</b><span class="brand-d mono"><span class="hl-long">{d_long(run).upper()}</span><span class="hl-short" aria-hidden="true">{d_short(run).upper()}</span></span></a>
<nav class="tabs" aria-label="Sections">{tabs}</nav>
<div class="ab-r">{health_chip}{sample_chip}
<button class="theme-toggle" id="theme-toggle" type="button" role="switch" aria-checked="false" aria-label="Night shift (dark theme)">
<span class="tt-l" aria-hidden="true">DAY</span><span class="tt-track" aria-hidden="true"><i></i></span><span class="tt-l" aria-hidden="true">NIGHT</span></button></div>
</div></header>
<nav class="btabs" aria-label="Sections">{btabs}</nav>"""

# =============================================================== page
THEME = Path(__file__).resolve().parent / "theme"
THEME_CSS = (THEME / "dashboard.css").read_text(encoding="utf-8")
THEME_JS = (THEME / "dashboard.js").read_text(encoding="utf-8")


def js_json(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


search_desc = (f"A daily inventory briefing for a US store owner, designed like a shipping label: warm paper, black ink and one "
               f"safety-orange button per screen. A cover label says what is sold out or runs out this week under rubber stamps, "
               f"beside a kraft box stack and a hand-drawn stock clerk; a tear-off ticket of vitals, a clipboard checklist, supplier "
               f"shipping labels, a 30-day run-out calendar strip, a US tile map with a till receipt, a pallet treemap of stuck cash. "
               f"Day and night shift themes. Also called a stock report or inventory dashboard.")
assert len(search_desc) < 600, len(search_desc)
og_desc = f"{hero_head} {hero_sub}"
og_svg = ("data:image/svg+xml;utf8," + "<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='630'><rect width='1200' height='630' fill='%23F4EFE6'/>"
          "<rect x='60' y='60' width='1080' height='510' rx='10' fill='%23FBF8F2' stroke='%23141414' stroke-width='4'/>"
          "<line x1='60' y1='130' x2='1140' y2='130' stroke='%23141414' stroke-width='2'/>"
          f"<text x='100' y='108' font-family='IBM Plex Mono,monospace' font-size='26' fill='%23141414'>DAILY INVENTORY · {d_long(run).upper()}</text>"
          f"<text x='100' y='300' font-family='Archivo,Arial' font-size='64' font-weight='800' fill='%23141414'>{esc(hero_head).replace('#', '')}</text>"
          "<rect x='100' y='420' width='520' height='76' rx='8' fill='%23FF5A1F' stroke='%23141414' stroke-width='3'/>"
          f"<text x='130' y='470' font-family='Archivo,Arial' font-size='32' font-weight='700' fill='%23141414'>Review today's orders</text></svg>")

FONTS = ("https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,500..900"
         "&family=IBM+Plex+Mono:wght@500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap")
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Inventory report: {run.isoformat()}</title>
<meta name="description" content="{esc(og_desc)}">
<meta property="og:title" content="Inventory · {d_long(run)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:type" content="website">
<meta property="og:image" content="{esc(og_svg)}">
<meta name="theme-color" content="#F4EFE6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#16140F" media="(prefers-color-scheme: dark)">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{esc(FONTS)}" rel="stylesheet">
<style>{THEME_CSS}</style>
<script>
{THEME_JS}
</script></head><body>
{symbols(USED).replace("</defs>", peep_symbol() + "</defs>")}
{appbar}
<main class="wrap" id="top">
{hero_html}
{plan_html}
{order_html}
{runouts_html}
{sales_html}
{stuck_html}
{data_html}
</main>
<div id="pop" class="pop" role="dialog" aria-modal="false" aria-labelledby="pop-t" hidden></div>
<div id="tip" role="tooltip"></div>
<div id="toast" class="toast" role="status" aria-live="polite"></div>
<div id="copy-modal" class="modal" role="dialog" aria-modal="true" aria-labelledby="cm-t" hidden><div class="modal-in label">
<div class="strip"><p class="flds"><span class="fld">PACKING SLIP · COPY BY HAND</span></p></div>
<h2 id="cm-t">Copy this text</h2><p class="muted">Your browser blocked automatic copying. The text is selected: press <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>⌘</kbd><kbd>C</kbd>.</p>
<textarea id="cm-text" readonly rows="12" spellcheck="false" wrap="off" aria-label="Text to copy"></textarea>
<div class="modal-b"><button class="btn secondary" type="button" id="cm-done">Done</button></div></div></div>
<script type="application/json" id="pop-data">{js_json(POP)}</script>
<script type="application/json" id="copy-data">{js_json({"sample": SAMPLE, "date": d_long(run), "company": COMPANY, "items": COPY})}</script>
</body></html>"""

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "dashboard.html").write_text(page, encoding="utf-8")
print(f"wrote {(OUT / 'dashboard.html').relative_to(ROOT)}  ({len(page) / 1024:.0f} KB)")
