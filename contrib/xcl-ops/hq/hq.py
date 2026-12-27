#!/usr/bin/env python3
"""XCL HQ: the shared growth dashboard for Jason, Claude and Grok.

Runs every 2 minutes on the pool server. Reads the plan status (status.json,
kept up to date by hand) and live numbers (our pool, Kobold Pool, Zalmex, the chain,
the DEX market, the BasicSwap PR), then writes:

  /var/www/pool/hq/index.html   full page, readable without JavaScript
  /var/www/pool/hq/live.json    live numbers only
  /var/www/pool/hq/status.json  copy of the plan status

Served at https://pool.projectxcl.com/hq/
"""
import datetime as dt
import html
import json
import os
import shutil
import urllib.request

HOME = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("HQ_OUT", "/var/www/pool/hq")
UA = {"User-Agent": "xcl-hq/1.0 (+https://pool.projectxcl.com/hq/)"}


def get(url, timeout=15):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except Exception:
        return None


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return None


def hashrate(h):
    if h is None:
        return "–"
    for unit in ["H/s", "kH/s", "MH/s", "GH/s", "TH/s", "PH/s"]:
        if abs(h) < 1000:
            return f"{h:.2f} {unit}" if h < 100 else f"{h:.0f} {unit}"
        h /= 1000
    return f"{h:.0f} EH/s"


def num(n, d=0):
    if n is None:
        return "–"
    return f"{n:,.{d}f}"


def e(s):
    return html.escape(str(s), quote=True)


def collect():
    now = dt.datetime.now(dt.timezone.utc)
    live = {"updatedAt": now.isoformat(timespec="seconds")}

    p = get("http://127.0.0.1:4000/api/pools/xcl") or get("https://pool.projectxcl.com/api/pools/xcl")
    if p and "pool" in p:
        ps, ns = p["pool"].get("poolStats", {}), p["pool"].get("networkStats", {})
        live["pool"] = {
            "miners": ps.get("connectedMiners"),
            "hashrate": ps.get("poolHashrate"),
            "networkHashrate": ns.get("networkHashrate"),
            "height": ns.get("blockHeight"),
            "difficulty": ns.get("networkDifficulty"),
            "blocks": p["pool"].get("totalBlocks"),
        }

    k = get("https://koboldpool.com/api/xcl/stats")
    if k:
        live["kobold"] = {
            "miners": len(k.get("miners") or []),
            "hashrate": (k.get("hashrate") or 0) + (k.get("solo_hashrate") or 0),
            "blocks": k.get("blocks_accepted"),
            "online": bool(k.get("node_online")) and not k.get("stale"),
            "fee": k.get("fee_percent"),
        }

    z = get("https://zalmex.online/api/currencies")
    zx = (z or {}).get("XCL") if isinstance(z, dict) else None
    if zx:
        live["zalmex"] = {
            "miners": int(zx.get("miners") or 0),
            "hashrate": float(zx.get("hashrate") or 0),
            "blocks24h": zx.get("24h_blocks"),
            "fee": zx.get("fees"),
        }

    s = load("/var/www/community/data/stats.json") or get("https://community.projectxcl.com/data/stats.json")
    if s and s.get("chain"):
        live["chain"] = {"supply": s["chain"].get("supply"), "maxSupply": s["chain"].get("maxSupply")}
        try:
            live["community"] = {"balance": s["community"]["balance"]}
        except Exception:
            pass

    m = load("/var/www/community/data/market.json") or get("https://community.projectxcl.com/data/market.json")
    if m:
        last = m.get("last") or {}
        live["market"] = {
            "lastUsd": last.get("usd") or last.get("usdAtTrade"),
            "lastTime": last.get("time"),
            "trades": len(m.get("trades") or []),
        }

    pr = get("https://api.github.com/repos/basicswap/basicswap/pulls/941")
    if pr:
        live["basicswap"] = {
            "state": "merged" if pr.get("merged") else pr.get("state"),
            "comments": (pr.get("comments") or 0) + (pr.get("review_comments") or 0),
            "updatedAt": pr.get("updated_at"),
        }
    return live


STATUS_LABEL = {"done": "Done", "doing": "In progress", "waiting": "Waiting", "todo": "To do",
                "blocked": "On hold", "check": "Check"}


def x_section(st):
    x = st.get("x")
    if not x:
        return ""
    days = x.get("days", [])
    fol = [d for d in days if d.get("followers") is not None]
    latest = fol[-1] if fol else {}
    first = fol[0] if fol else {}
    net = (latest.get("followers", 0) - first.get("followers", 0)) if len(fol) > 1 else None
    recent = [d for d in days if d.get("new") is not None or d.get("lost") is not None][-7:]
    if recent:
        new = sum(d.get("new") or 0 for d in recent); lost = sum(d.get("lost") or 0 for d in recent)
        plabel = f"last {len(recent)} day(s)"
    elif x.get("periods"):
        p = x["periods"][-1]; new, lost, plabel = p.get("new"), p.get("lost"), p["label"]
    else:
        new = lost = None; plabel = ""
    netc = "" if net is None else (" up" if net > 0 else (" down" if net < 0 else ""))
    nets = "–" if net is None else f"{net:+,}"

    imp = [d for d in days if d.get("impressions") is not None][-14:]
    svg = ""
    if imp:
        W, H, pad = 420, 120, 18
        mx = max(d["impressions"] for d in imp) or 1
        bw = (W - pad) / len(imp)
        bars = ""
        for i, d in enumerate(imp):
            h = max(2, (H - 30) * d["impressions"] / mx)
            x0 = pad / 2 + i * bw + bw * 0.18
            bars += (f'<rect x="{x0:.1f}" y="{H-18-h:.1f}" width="{bw*0.64:.1f}" height="{h:.1f}" rx="4" fill="url(#xg)"><title>{e(d["date"])}: {d["impressions"]:,}</title></rect>'
                     f'<text x="{x0+bw*0.32:.1f}" y="{H-22-h:.1f}" fill="#c7d2e3" font-size="10" text-anchor="middle">{d["impressions"]:,}</text>'
                     f'<text x="{x0+bw*0.32:.1f}" y="{H-4}" fill="#8a97ad" font-size="10" text-anchor="middle">{e(d["date"][5:])}</text>')
        svg = (f'<svg viewBox="0 0 {W} {H}" width="100%" height="{H}" preserveAspectRatio="none" role="img" aria-label="Daily impressions">'
               f'<defs><linearGradient id="xg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="#818cf8"/></linearGradient></defs>{bars}</svg>')
    asof = e(latest.get("date", "")) if latest else "no data yet"
    return f'''<h2>X @{e(x.get("handle","ProjectXCL"))}</h2>
<div class="xgrid">
  <div class="xk"><span>Followers</span><b>{num(latest.get("followers")) if latest else "–"}</b><small>as of {asof}</small></div>
  <div class="xk"><span>New follows</span><b class="up">{"–" if new is None else f"+{new:,}"}</b><small>{e(plabel)}</small></div>
  <div class="xk"><span>Unfollows</span><b class="down">{"–" if lost is None else f"-{lost:,}"}</b><small>{e(plabel)}</small></div>
  <div class="xk"><span>Net since plan start</span><b class="{netc.strip()}">{nets}</b><small>from {num(first.get("followers")) if first else "–"}</small></div>
  <div class="xchart"><span>Daily impressions</span>{svg or '<p class="xnote">No impression data yet.</p>'}</div>
</div>
<p class="xnote">{e(x.get("notes",""))} Numbers from {e(x.get("source",""))}.</p>
<form class="xform"><span>Add a day</span><input name="date" type="date" value="{e(dt.datetime.now(dt.timezone(dt.timedelta(hours=-6))).date().isoformat())}">
<input name="followers" type="number" min="0" placeholder="Followers"><input name="new" type="number" min="0" placeholder="New"><input name="lost" type="number" min="0" placeholder="Lost">
<input name="impressions" type="number" min="0" placeholder="Impressions"><input name="profileVisits" type="number" min="0" placeholder="Profile visits"><button>Save</button></form>'''


def render(st, live):
    start = dt.date.fromisoformat(st["plan"]["start"])
    end = dt.date.fromisoformat(st["plan"]["end"])
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-6))).date()
    total = (end - start).days
    day = max(1, min(total, (today - start).days + 1))
    pct_time = day / total

    items = [i for a in st["actions"] for i in a["items"]]
    done = sum(1 for i in items if i["status"] == "done")
    pct_done = done / len(items) if items else 0

    pool, kob, zal = live.get("pool", {}), live.get("kobold", {}), live.get("zalmex", {})
    chain, mkt = live.get("chain", {}), live.get("market", {})

    def target_row(t):
        cur = pool.get("miners") if t.get("live") == "poolMiners" else t.get("current")
        cur = t["start"] if cur is None else cur
        span = max(1, t["target"] - t["start"])
        prog = max(0.0, min(1.0, (cur - t["start"]) / span))
        hit = cur >= t["target"]
        if t.get("live") == "poolMiners":
            val = f'<b data-live="pool.miners">{num(cur)}</b><i class="auto">auto</i>'
        else:
            val = f'<input class="tin" type="number" min="0" value="{cur}" data-key="{e(t["key"])}" aria-label="{e(t["label"])}">'
        return f'''<div class="tgt{' hit' if hit else ''}">
  <div class="tgt-top"><span>{e(t["label"])}</span><span class="tgt-num">{val} / {num(t["target"])}</span></div>
  <div class="bar"><i style="width:{prog*100:.0f}%"></i></div>
  <div class="tgt-sub">started at {num(t["start"])}{' · target reached' if hit else ''}</div>
</div>'''

    def action_card(a):
        n_done = sum(1 for i in a["items"] if i["status"] == "done")
        def sel(i, k):
            opts = "".join(f'<option value="{v}"{" selected" if v == i["status"] else ""}>{lab}</option>' for v, lab in STATUS_LABEL.items())
            return f'<select class="pill p-{e(i["status"])}" data-a="{a["n"]}" data-i="{k}" aria-label="Status">{opts}</select>'
        rows = "".join(
            f'<li class="s-{e(i["status"])}"><input type="checkbox" class="chk" data-a="{a["n"]}" data-i="{k}"{" checked" if i["status"] == "done" else ""} aria-label="Done">'
            f'<span class="txt">{e(i["text"])}{(" <small>" + e(i["doneAt"]) + "</small>") if i.get("doneAt") else ""}</span>{sel(i, k)}</li>'
            for k, i in enumerate(a["items"]))
        return f'''<article class="card act">
  <header><span class="act-n">{a["n"]}</span><h3>{e(a["title"])}</h3><span class="act-c">{n_done}/{len(a["items"])}</span></header>
  <div class="bar thin"><i style="width:{(n_done/len(a["items"])*100) if a["items"] else 0:.0f}%"></i></div>
  <ul>{rows}</ul>
</article>'''

    def watch_row(wi, w):
        status = w["status"]
        if w.get("live") == "basicswap" and live.get("basicswap"):
            b = live["basicswap"]
            status = {"open": "Open", "closed": "Closed", "merged": "Merged"}.get(b["state"], b["state"])
            status += f' · {b["comments"]} comments'
        editable = "" if w.get("live") else f' contenteditable="true" spellcheck="false" data-w="{wi}" title="Click to edit"'
        return f'''<div class="watch">
  <div><a href="{e(w["url"])}" target="_blank" rel="noopener"><b>{e(w["name"])} &#8599;</b></a><span>{e(w["note"])}</span></div><em{editable}>{e(status)}</em></div>'''

    lanes = "".join(f'''<article class="card lane lane-{e(l["who"].lower())}">
  <header><span class="avatar">{e(l["who"][0])}</span><div><h3>{e(l["who"])}</h3><span>{e(l["role"])}</span></div></header>
  <ul class="todo">{"".join(f'<li><input type="checkbox" class="lchk" data-who="{e(l["who"])}" data-i="{k}" aria-label="Done"><span>{e(x)}</span></li>' for k, x in enumerate(l["next"]))}</ul>
  <form class="add" data-who="{e(l["who"])}"><input name="t" maxlength="300" placeholder="Add a task for {e(l["who"])}"><button>Add</button></form></article>''' for l in st["lanes"])

    log = "".join(f'<li><time>{e(x["date"])}</time><span>{("<b class=who>" + e(x["who"]) + "</b> ") if x.get("who") else ""}{e(x["text"])}</span></li>' for x in st["log"][:15])
    rules = "".join(f"<li>{e(r)}</li>" for r in st["rules"])

    kob_state = "online" if kob.get("online") else ("unknown" if not kob else "offline")
    ring = 2 * 3.14159 * 52

    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>XCL HQ · Day {day} of {total}</title>
<link rel="icon" href="https://projectxcl.com/favicon.ico">
<style>
:root{{--bg:#05080f;--card:rgba(255,255,255,.035);--line:rgba(255,255,255,.08);--txt:#e6edf7;--mut:#8a97ad;
--a:#38bdf8;--b:#818cf8;--ok:#34d399;--warn:#fbbf24;--bad:#f87171;--grad:linear-gradient(120deg,#38bdf8,#818cf8 55%,#c084fc)}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--txt);font:15px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
background-image:radial-gradient(900px 500px at 10% -10%,rgba(56,189,248,.16),transparent 60%),radial-gradient(800px 500px at 100% 0,rgba(129,140,248,.14),transparent 60%),radial-gradient(700px 600px at 50% 110%,rgba(192,132,252,.08),transparent 60%);background-attachment:fixed}}
body:before{{content:"";position:fixed;inset:0;pointer-events:none;background-image:linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);background-size:48px 48px;mask-image:radial-gradient(circle at 50% 0,#000,transparent 75%)}}
.wrap{{max-width:1240px;margin:0 auto;padding:28px 22px 60px;position:relative}}
a{{color:inherit}}
.top{{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:26px}}
.brand{{display:flex;align-items:center;gap:12px;font-weight:700;letter-spacing:.02em}}
.logo{{width:38px;height:38px;border-radius:11px;background:var(--grad);display:grid;place-items:center;color:#05080f;font-weight:900;box-shadow:0 0 30px rgba(56,189,248,.45)}}
.brand small{{display:block;color:var(--mut);font-weight:500;font-size:12px;letter-spacing:.08em;text-transform:uppercase}}
.live-dot{{display:inline-flex;align-items:center;gap:8px;font-size:12px;color:var(--mut);border:1px solid var(--line);padding:6px 12px;border-radius:99px;background:var(--card)}}
.live-dot i{{width:8px;height:8px;border-radius:50%;background:var(--ok);box-shadow:0 0 10px var(--ok);animation:p 2s infinite}}
@keyframes p{{50%{{opacity:.35}}}}
.hero{{display:grid;grid-template-columns:auto 1fr;gap:34px;align-items:center;padding:30px;border:1px solid var(--line);border-radius:26px;background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.015));backdrop-filter:blur(8px);margin-bottom:22px;position:relative;overflow:hidden}}
.hero:after{{content:"";position:absolute;right:-120px;top:-120px;width:360px;height:360px;border-radius:50%;background:var(--grad);opacity:.12;filter:blur(40px)}}
.ring{{position:relative;width:132px;height:132px}}
.ring svg{{transform:rotate(-90deg)}}
.ring .c{{position:absolute;inset:0;display:grid;place-items:center;text-align:center}}
.ring b{{font-size:38px;line-height:1;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}}
.ring span{{display:block;color:var(--mut);font-size:12px;letter-spacing:.06em;text-transform:uppercase;margin-top:4px}}
.hero h1{{margin:0 0 8px;font-size:clamp(26px,3.6vw,42px);line-height:1.1;letter-spacing:-.02em}}
.hero h1 em{{font-style:normal;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}}
.hero p{{margin:0;color:var(--mut);max-width:720px}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}}
.chip{{font-size:12px;padding:6px 11px;border-radius:99px;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--txt)}}
.chip b{{color:var(--a)}}
.stats{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-bottom:22px}}
.stat{{padding:16px 16px 14px;border:1px solid var(--line);border-radius:18px;background:var(--card);position:relative;overflow:hidden}}
.stat:before{{content:"";position:absolute;inset:0 0 auto;height:2px;background:var(--grad);opacity:.7}}
.stat>span{{display:block;color:var(--mut);font-size:11.5px;letter-spacing:.07em;text-transform:uppercase}}
.stat b{{display:block;font-size:22px;margin-top:6px;letter-spacing:-.01em;font-variant-numeric:tabular-nums}}
.stat small{{color:var(--mut);font-size:12px}}
.st-on{{color:var(--ok)}}.st-off{{color:var(--bad)}}
h2{{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--mut);margin:34px 0 14px;display:flex;align-items:center;gap:10px}}
h2:after{{content:"";flex:1;height:1px;background:var(--line)}}
.grid2{{display:grid;grid-template-columns:1.1fr .9fr;gap:16px}}
.card{{border:1px solid var(--line);border-radius:20px;background:var(--card);padding:18px}}
.tgts{{display:grid;grid-template-columns:repeat(2,1fr);gap:14px 20px}}
.tgt-top{{display:flex;justify-content:space-between;gap:10px;font-size:14px}}
.tgt-num{{color:var(--mut);font-variant-numeric:tabular-nums}}.tgt-num b{{color:var(--txt)}}
.tgt-sub{{color:var(--mut);font-size:12px;margin-top:5px}}
.tgt.hit .tgt-num b,.tgt.hit .tgt-sub{{color:var(--ok)}}
.bar{{height:8px;border-radius:99px;background:rgba(255,255,255,.06);margin-top:8px;overflow:hidden}}
.bar.thin{{height:4px;margin:10px 0 6px}}
.bar i{{display:block;height:100%;border-radius:99px;background:var(--grad);box-shadow:0 0 14px rgba(56,189,248,.5);min-width:4px}}
.tgt.hit .bar i{{background:linear-gradient(90deg,#34d399,#22d3ee)}}
.acts{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:16px}}
.act header{{display:flex;align-items:center;gap:12px}}
.act h3{{margin:0;font-size:16px;flex:1}}
.act-n{{width:30px;height:30px;border-radius:9px;display:grid;place-items:center;background:var(--grad);color:#05080f;font-weight:800}}
.act-c{{color:var(--mut);font-size:13px;font-variant-numeric:tabular-nums}}
.act ul{{list-style:none;margin:0;padding:0}}
.act li{{display:grid;grid-template-columns:14px 1fr auto;gap:10px;align-items:start;padding:9px 0;border-top:1px dashed var(--line);font-size:14px}}
.act li:first-child{{border-top:0}}
.dot{{width:9px;height:9px;border-radius:50%;margin-top:6px;background:var(--mut)}}
.s-done .dot{{background:var(--ok);box-shadow:0 0 8px var(--ok)}}.s-done .txt{{color:var(--mut)}}
.s-doing .dot{{background:var(--a);box-shadow:0 0 8px var(--a)}}
.s-waiting .dot,.s-check .dot{{background:var(--warn)}}.s-blocked .dot{{background:#64748b}}
.pill{{font-size:11px;padding:3px 9px;border-radius:99px;border:1px solid var(--line);white-space:nowrap;color:var(--mut)}}
.p-done{{color:var(--ok);border-color:rgba(52,211,153,.35)}}.p-doing{{color:var(--a);border-color:rgba(56,189,248,.35)}}
.p-waiting,.p-check{{color:var(--warn);border-color:rgba(251,191,36,.35)}}
.lanes{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.lane header{{display:flex;gap:12px;align-items:center;margin-bottom:10px}}
.lane h3{{margin:0;font-size:16px}}.lane header div span{{color:var(--mut);font-size:12.5px}}
.avatar{{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;font-weight:800;font-size:18px;color:#fff!important;text-shadow:0 1px 2px rgba(0,0,0,.35)}}
.lane-jason .avatar{{background:linear-gradient(135deg,#fbbf24,#f97316)}}
.lane-claude .avatar{{background:linear-gradient(135deg,#f0abfc,#d97757)}}
.lane-grok .avatar{{background:linear-gradient(135deg,#e5e7eb,#94a3b8)}}
.lane ol{{margin:0;padding-left:20px;font-size:14px}}.lane li{{margin:6px 0}}
.watch{{display:flex;justify-content:space-between;gap:14px;align-items:center;padding:12px 14px;border:1px solid var(--line);border-radius:14px;text-decoration:none;margin-bottom:10px;background:rgba(255,255,255,.02);transition:.2s}}
.watch:hover{{border-color:rgba(56,189,248,.45);transform:translateY(-1px)}}
.watch b{{display:block;font-size:14px}}.watch span{{color:var(--mut);font-size:12.5px}}
.watch em{{font-style:normal;font-size:12px;color:var(--warn);white-space:nowrap}}
.rules{{margin:0;padding-left:18px;font-size:14px}}.rules li{{margin:7px 0}}
.log{{list-style:none;margin:0;padding:0}}
.log li{{display:grid;grid-template-columns:92px 1fr;gap:10px;padding:8px 0;border-top:1px solid var(--line);font-size:14px}}
.log li:first-child{{border-top:0}}.log time{{color:var(--mut);font-variant-numeric:tabular-nums}}
.xgrid{{display:grid;grid-template-columns:repeat(4,1fr) 2fr;gap:12px;align-items:stretch}}
.xk{{padding:16px;border:1px solid var(--line);border-radius:18px;background:var(--card)}}
.xk span{{display:block;color:var(--mut);font-size:11.5px;letter-spacing:.07em;text-transform:uppercase}}
.xk b{{display:block;font-size:24px;margin-top:6px;font-variant-numeric:tabular-nums}}
.xk small{{color:var(--mut);font-size:12px}}
.up{{color:var(--ok)!important}}.down{{color:var(--bad)!important}}
.xchart{{padding:14px 16px;border:1px solid var(--line);border-radius:18px;background:var(--card)}}
.xchart span{{color:var(--mut);font-size:11.5px;letter-spacing:.07em;text-transform:uppercase}}
.xnote{{color:var(--mut);font-size:13px;margin:10px 2px 0}}
@media(max-width:1000px){{.xgrid{{grid-template-columns:repeat(2,1fr)}}.xchart{{grid-column:1/-1}}}}
.act li{{grid-template-columns:18px 1fr auto!important}}
.chk,.lchk{{appearance:none;width:17px;height:17px;border-radius:6px;border:1.5px solid rgba(255,255,255,.28);margin:2px 0 0;cursor:pointer;display:grid;place-items:center;transition:.15s;background:transparent}}
.chk:hover,.lchk:hover{{border-color:var(--a)}}
.chk:checked,.lchk:checked{{background:linear-gradient(135deg,#34d399,#22d3ee);border-color:transparent}}
.chk:checked:after,.lchk:checked:after{{content:"";width:5px;height:9px;border:solid #05080f;border-width:0 2px 2px 0;transform:rotate(45deg) translate(-1px,-1px)}}
.act .txt small{{color:var(--ok);margin-left:6px;font-size:11px}}
select.pill{{appearance:none;background:transparent;cursor:pointer;font:inherit;font-size:11px;padding:3px 9px}}
select.pill option{{background:#0b1220;color:#e6edf7}}
.tin{{width:76px;background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:8px;color:var(--txt);font:inherit;font-weight:700;text-align:right;padding:1px 6px}}
.tin:focus,.add input:focus,.xform input:focus{{outline:none;border-color:var(--a);box-shadow:0 0 0 3px rgba(56,189,248,.15)}}
.auto{{font-style:normal;font-size:10px;color:var(--mut);border:1px solid var(--line);border-radius:6px;padding:0 5px;margin-left:6px}}
.todo{{list-style:none;margin:0;padding:0;font-size:14px}}
.todo li{{display:grid;grid-template-columns:18px 1fr;gap:10px;margin:8px 0;align-items:start}}
.add{{display:flex;gap:8px;margin-top:12px}}
.add input{{flex:1;min-width:0;background:rgba(255,255,255,.03);border:1px solid var(--line);border-radius:10px;color:var(--txt);font:inherit;font-size:13px;padding:7px 10px}}
.add button,.xform button{{border:0;border-radius:10px;padding:7px 14px;font:inherit;font-size:13px;font-weight:700;color:#05080f;background:var(--grad);cursor:pointer}}
.add.note{{margin:0 0 10px}}
.xform{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:12px;padding:12px;border:1px dashed var(--line);border-radius:14px}}
.xform span{{color:var(--mut);font-size:12px;letter-spacing:.07em;text-transform:uppercase;margin-right:4px}}
.xform input{{width:120px;background:rgba(255,255,255,.03);border:1px solid var(--line);border-radius:10px;color:var(--txt);font:inherit;font-size:13px;padding:6px 9px;color-scheme:dark}}
.watch a{{text-decoration:none}}.watch a:hover b{{color:var(--a)}}
.watch em[contenteditable]{{cursor:text;border-bottom:1px dashed rgba(251,191,36,.4);outline:none}}
.watch em[contenteditable]:focus{{color:var(--txt);border-bottom-color:var(--a)}}
.who{{font-size:11px;font-weight:700;padding:1px 7px;border-radius:6px;background:rgba(56,189,248,.12);color:var(--a);margin-right:4px}}
.toast{{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);opacity:0;padding:10px 16px;border-radius:12px;background:#0f1a2e;border:1px solid var(--line);box-shadow:0 10px 30px rgba(0,0,0,.4);font-size:14px;transition:.25s;z-index:9}}
.toast.on{{opacity:1;transform:translateX(-50%)}}.toast.err{{border-color:rgba(248,113,113,.5);color:#fecaca}}
.foot{{margin-top:36px;color:var(--mut);font-size:12.5px;display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:space-between}}
.foot a{{color:var(--a)}}
@media(max-width:1000px){{.stats{{grid-template-columns:repeat(3,1fr)}}.grid2,.lanes{{grid-template-columns:1fr}}}}
@media(max-width:640px){{.hero{{grid-template-columns:1fr}}.stats{{grid-template-columns:repeat(2,1fr)}}.tgts{{grid-template-columns:1fr}}.acts{{grid-template-columns:1fr}}}}
</style></head>
<body><div class="wrap">

<div class="top">
  <div class="brand"><div class="logo">X</div><div>XCL HQ<small>Growth dashboard · Jason · Claude · Grok</small></div></div>
  <div class="live-dot"><i></i>Live · <span data-live="updated">{e(live["updatedAt"][11:16])} UTC</span></div>
</div>

<section class="hero">
  <div class="ring">
    <svg width="132" height="132" viewBox="0 0 132 132"><defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="#c084fc"/></linearGradient></defs>
      <circle cx="66" cy="66" r="52" fill="none" stroke="rgba(255,255,255,.07)" stroke-width="10"/>
      <circle cx="66" cy="66" r="52" fill="none" stroke="url(#g)" stroke-width="10" stroke-linecap="round" stroke-dasharray="{ring*pct_time:.1f} {ring:.1f}"/></svg>
    <div class="c"><div><b>{day}</b><span>of {total} days</span></div></div>
  </div>
  <div>
    <h1>{e(st["plan"]["name"])}: <em>{done} of {len(items)} tasks done</em></h1>
    <p>{e(st["plan"]["mission"])}</p>
    <div class="chips">
      <span class="chip">Plan <b>{start:%b %d}</b> to <b>{end:%b %d, %Y}</b></span>
      <span class="chip">Tasks <b>{pct_done*100:.0f}%</b> done</span>
      <span class="chip">Status updated <b>{e(st["updated"][:10])}</b> by {e(st["updatedBy"])}</span>
    </div>
  </div>
</section>

<div class="stats">
  <div class="stat"><span>Pool miners</span><b data-live="pool.miners">{num(pool.get("miners"))}</b><small>pool.projectxcl.com</small></div>
  <div class="stat"><span>Pool hashrate</span><b data-live="pool.hashrate">{hashrate(pool.get("hashrate"))}</b><small>our pool</small></div>
  <div class="stat"><span>Network</span><b data-live="pool.networkHashrate">{hashrate(pool.get("networkHashrate"))}</b><small>block <span data-live="pool.height">{num(pool.get("height"))}</span></small></div>
  <div class="stat"><span>Kobold Pool</span><b data-live="kobold.hashrate">{hashrate(kob.get("hashrate"))}</b><small><span data-live="kobold.miners">{num(kob.get("miners"))}</span> miners · <span class="{'st-on' if kob_state=='online' else 'st-off'}">{kob_state}</span></small></div>
  <div class="stat"><span>Zalmex</span><b data-live="zalmex.hashrate">{hashrate(zal.get("hashrate"))}</b><small><span data-live="zalmex.miners">{num(zal.get("miners"))}</span> miners · <span data-live="zalmex.blocks24h">{num(zal.get("blocks24h"))}</span> blocks/24h</small></div>
  <div class="stat"><span>Mined so far</span><b>{num(chain.get("supply"))}</b><small>of {num(chain.get("maxSupply"))} XCL</small></div>
  <div class="stat"><span>Last DEX trade</span><b>{"$%.6f" % mkt["lastUsd"] if mkt.get("lastUsd") else "–"}</b><small>{num(mkt.get("trades"))} trade(s) recorded</small></div>
</div>

<h2>Targets by {end:%b %d}</h2>
<div class="card"><div class="tgts">{"".join(target_row(t) for t in st["targets"])}</div></div>

{x_section(st)}

<h2>The five actions</h2>
<div class="acts">{"".join(action_card(a) for a in st["actions"])}</div>

<h2>Who's on what</h2>
<div class="lanes">{lanes}</div>

<div class="grid2">
  <div><h2>Watchlist</h2>{"".join(watch_row(i, w) for i, w in enumerate(st["watch"]))}</div>
  <div><h2>Ground rules</h2><div class="card"><ul class="rules">{rules}</ul></div></div>
</div>

<h2>Log</h2>
<div class="card"><form class="add note"><input name="t" maxlength="300" placeholder="Add a note to the log"><button>Add note</button></form><ul class="log">{log}</ul></div>

<div class="foot">
  <span>For bots: plan status at <a href="status.json">/hq/status.json</a>, live numbers at <a href="live.json">/hq/live.json</a>. The page rebuilds every 2 minutes. Changes save instantly and are logged with who made them; bots can also POST JSON to /hq/api/ (see hq_api.py).</span>
  <span><a href="https://projectxcl.com">projectxcl.com</a> · <a href="https://community.projectxcl.com">open books</a> · <a href="https://pool.projectxcl.com">pool</a></span>
</div>
</div>
<script>
function hr(h){{if(h==null)return"–";const u=["H/s","kH/s","MH/s","GH/s","TH/s","PH/s"];let i=0;while(Math.abs(h)>=1000&&i<u.length-1){{h/=1000;i++}}return(h<100?h.toFixed(2):h.toFixed(0))+" "+u[i]}}
async function tick(){{try{{const r=await fetch("live.json?t="+Date.now());const L=await r.json();
const f={{"pool.miners":L.pool?.miners,"pool.hashrate":hr(L.pool?.hashrate),"pool.networkHashrate":hr(L.pool?.networkHashrate),"pool.height":L.pool?.height?.toLocaleString(),"kobold.hashrate":hr(L.kobold?.hashrate),"kobold.miners":L.kobold?.miners,"zalmex.hashrate":hr(L.zalmex?.hashrate),"zalmex.miners":L.zalmex?.miners,"zalmex.blocks24h":L.zalmex?.blocks24h,"updated":(L.updatedAt||"").slice(11,16)+" UTC"}};
document.querySelectorAll("[data-live]").forEach(el=>{{const v=f[el.dataset.live];if(v!=null)el.textContent=v}})}}catch(e){{}}}}
setInterval(tick,60000);
const toast=document.createElement("div");toast.className="toast";document.body.appendChild(toast);
function say(m,err){{toast.textContent=m;toast.className="toast on"+(err?" err":"");clearTimeout(say.t);say.t=setTimeout(()=>toast.className="toast",2600)}}
async function api(path,body){{try{{const r=await fetch("api/"+path,{{method:"POST",headers:{{"Content-Type":"application/json","X-HQ":"1"}},body:JSON.stringify(body)}});
const j=await r.json().catch(()=>({{}}));if(!r.ok){{say(j.error||("Error "+r.status),1);return false}}say(j.logged?("Saved: "+j.logged):"No change");setTimeout(()=>location.reload(),900);return true}}catch(e){{say("Could not save: "+e.message,1);return false}}}}
document.querySelectorAll(".chk").forEach(c=>c.addEventListener("change",()=>api("task",{{action:+c.dataset.a,item:+c.dataset.i,status:c.checked?"done":"todo"}})));
document.querySelectorAll("select.pill").forEach(s=>s.addEventListener("change",()=>api("task",{{action:+s.dataset.a,item:+s.dataset.i,status:s.value}})));
document.querySelectorAll(".tin").forEach(i=>{{const save=()=>{{if(i.value!==i.defaultValue&&i.value!=="")api("target",{{key:i.dataset.key,current:i.value}})}};i.addEventListener("change",save);i.addEventListener("keydown",ev=>{{if(ev.key==="Enter")i.blur()}})}});
document.querySelectorAll(".lchk").forEach(c=>c.addEventListener("change",()=>api("lane",{{who:c.dataset.who,done:+c.dataset.i}})));
document.querySelectorAll("form.add").forEach(f=>f.addEventListener("submit",ev=>{{ev.preventDefault();const t=f.t.value.trim();if(!t)return;f.classList.contains("note")?api("log",{{text:t}}):api("lane",{{who:f.dataset.who,add:t}})}}));
document.querySelectorAll(".watch em[contenteditable]").forEach(el=>{{const old=el.textContent;el.addEventListener("keydown",ev=>{{if(ev.key==="Enter"){{ev.preventDefault();el.blur()}}}});el.addEventListener("blur",()=>{{const v=el.textContent.trim();if(v&&v!==old)api("watch",{{index:+el.dataset.w,status:v}});else el.textContent=old}})}});
const xf=document.querySelector(".xform");if(xf)xf.addEventListener("submit",ev=>{{ev.preventDefault();const b={{date:xf.date.value}};["followers","new","lost","impressions","profileVisits"].forEach(k=>{{if(xf[k].value!=="")b[k]=xf[k].value}});api("x",b)}});

</script>
</body></html>'''


def main():
    os.makedirs(OUT, exist_ok=True)
    st = load(os.path.join(HOME, "status.json"))
    live = collect()
    tmp = os.path.join(OUT, ".live.json.tmp")
    with open(tmp, "w") as f:
        json.dump(live, f, indent=1)
    os.replace(tmp, os.path.join(OUT, "live.json"))
    shutil.copyfile(os.path.join(HOME, "status.json"), os.path.join(OUT, ".status.tmp"))
    os.replace(os.path.join(OUT, ".status.tmp"), os.path.join(OUT, "status.json"))
    page = render(st, live)
    tmp = os.path.join(OUT, ".index.tmp")
    with open(tmp, "w") as f:
        f.write(page)
    os.replace(tmp, os.path.join(OUT, "index.html"))


if __name__ == "__main__":
    main()
