#!/usr/bin/env python3
"""XCL HQ save service.

Listens on 127.0.0.1:8790 only. nginx puts it behind the same password lock
as the dashboard (/hq/api/) and passes the logged-in user in X-Remote-User,
which is how every change gets its name in the log.

Every change: validated, written atomically, previous status.json kept in
history/, page rebuilt straight away.

Endpoints (POST, JSON body, header X-HQ: 1 required):
  /hq/api/task    {"action":1,"item":0,"status":"done"}
  /hq/api/target  {"key":"telegram","current":61}
  /hq/api/x       {"date":"2026-12-19","followers":1170,"new":6,"lost":1,"impressions":140,"profileVisits":12}
  /hq/api/watch   {"index":0,"status":"In review","note":"optional"}
  /hq/api/lane    {"who":"Jason","add":"text"}  or  {"who":"Jason","done":0}
  /hq/api/log     {"text":"Posted the weekly update"}
GET /hq/api/status returns status.json.
"""
import datetime as dt
import fcntl
import json
import os
import re
import shutil
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOME = os.path.dirname(os.path.abspath(__file__))
STATUS = os.path.join(HOME, "status.json")
HIST = os.path.join(HOME, "history")
LOCK = os.path.join(HOME, ".lock")
sys.path.insert(0, HOME)
import hq  # noqa: E402

USERS = {"xcl": "Jason", "jason": "Jason", "grok": "Grok", "claude": "Claude"}
TASK_STATES = {"todo", "doing", "waiting", "check", "blocked", "done"}
MAX_TEXT = 300
KEEP_HISTORY = 300


class Bad(Exception):
    pass


def text(v, field, max_len=MAX_TEXT):
    if not isinstance(v, str):
        raise Bad(f"{field} must be text")
    v = " ".join(v.split())
    if not v:
        raise Bad(f"{field} is empty")
    if len(v) > max_len:
        raise Bad(f"{field} is longer than {max_len} characters")
    return v


def count(v, field, lo=0, hi=10**9, optional=False):
    if v is None or v == "":
        if optional:
            return None
        raise Bad(f"{field} is required")
    if isinstance(v, str):
        v = v.replace(",", "").strip()
    try:
        n = int(float(v))
    except (TypeError, ValueError):
        raise Bad(f"{field} must be a number")
    if not lo <= n <= hi:
        raise Bad(f"{field} is out of range")
    return n


def index(v, seq, field):
    i = count(v, field, 0, 10_000)
    if i >= len(seq):
        raise Bad(f"{field} not found")
    return i


def today():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=-6))).date().isoformat()


def apply(st, path, body, who):
    """Change st in place; return the log line describing the change."""
    if path == "task":
        a = next((x for x in st["actions"] if x["n"] == count(body.get("action"), "action", 1, 99)), None)
        if not a:
            raise Bad("action not found")
        it = a["items"][index(body.get("item"), a["items"], "item")]
        new = body.get("status")
        if new not in TASK_STATES:
            raise Bad("unknown status")
        if it["status"] == new:
            return None
        it["status"] = new
        if new == "done":
            it["doneAt"] = today()
        else:
            it.pop("doneAt", None)
        return f'{hq.STATUS_LABEL[new]}: {it["text"]}'

    if path == "target":
        t = next((x for x in st["targets"] if x["key"] == body.get("key")), None)
        if not t:
            raise Bad("target not found")
        if t.get("live"):
            raise Bad("this target is filled in automatically")
        n = count(body.get("current"), "current")
        if t.get("current") == n:
            return None
        t["current"] = n
        return f'{t["label"]}: {n:,}'

    if path == "x":
        x = st.setdefault("x", {"handle": "ProjectXCL", "days": []})
        date = body.get("date") or today()
        if not re.fullmatch(r"20\d\d-\d\d-\d\d", str(date)):
            raise Bad("date must look like 2026-12-19")
        fields = {}
        for k in ("followers", "new", "lost", "impressions", "profileVisits"):
            v = count(body.get(k), k, optional=True)
            if v is not None:
                fields[k] = v
        if not fields:
            raise Bad("enter at least one number")
        day = next((d for d in x["days"] if d["date"] == date), None)
        if not day:
            day = {"date": date}
            x["days"].append(day)
            x["days"].sort(key=lambda d: d["date"])
        day.update(fields)
        return "X " + date + ": " + ", ".join(f"{k} {v:,}" for k, v in fields.items())

    if path == "watch":
        w = st["watch"][index(body.get("index"), st["watch"], "index")]
        w["status"] = text(body.get("status"), "status", 60)
        if body.get("note"):
            w["note"] = text(body.get("note"), "note")
        return f'{w["name"]}: {w["status"]}'

    if path == "lane":
        lane = next((x for x in st["lanes"] if x["who"].lower() == str(body.get("who", "")).lower()), None)
        if not lane:
            raise Bad("lane not found")
        if "add" in body:
            t = text(body["add"], "task")
            if len(lane["next"]) >= 12:
                raise Bad("that list is full; finish something first")
            lane["next"].append(t)
            return f'Added for {lane["who"]}: {t}'
        i = index(body.get("done"), lane["next"], "task")
        t = lane["next"].pop(i)
        return f'Finished: {t}'

    if path == "log":
        return text(body.get("text"), "note")

    raise Bad("unknown endpoint")


def save(st, line, who):
    os.makedirs(HIST, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    if os.path.exists(STATUS):
        shutil.copyfile(STATUS, os.path.join(HIST, f"status-{stamp}.json"))
        old = sorted(os.listdir(HIST))
        for f in old[:-KEEP_HISTORY]:
            os.remove(os.path.join(HIST, f))
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    st["updated"], st["updatedBy"] = now, who
    if line:
        st.setdefault("log", []).insert(0, {"date": today(), "who": who, "text": line})
        del st["log"][200:]
    tmp = STATUS + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)
    os.replace(tmp, STATUS)


class H(BaseHTTPRequestHandler):
    server_version = "xcl-hq"

    def send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def who(self):
        return USERS.get((self.headers.get("X-Remote-User") or "").lower())

    def do_GET(self):
        if not self.who():
            return self.send(403, {"error": "not signed in"})
        if self.path.split("?")[0].rstrip("/") == "/hq/api/status":
            with open(STATUS) as f:
                return self.send(200, json.load(f))
        self.send(404, {"error": "not found"})

    def do_POST(self):
        who = self.who()
        if not who:
            return self.send(403, {"error": "not signed in"})
        # Custom header + JSON only: a browser can't send these cross-site without a CORS preflight, which we never allow.
        if self.headers.get("X-HQ") != "1" or "application/json" not in (self.headers.get("Content-Type") or ""):
            return self.send(400, {"error": "send JSON with the X-HQ: 1 header"})
        n = int(self.headers.get("Content-Length") or 0)
        if n > 8192:
            return self.send(413, {"error": "too large"})
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(body, dict):
                raise Bad("body must be a JSON object")
            path = self.path.split("?")[0].rstrip("/").rsplit("/", 1)[-1]
            with open(LOCK, "w") as lk:
                fcntl.flock(lk, fcntl.LOCK_EX)
                with open(STATUS) as f:
                    st = json.load(f)
                line = apply(st, path, body, who)
                save(st, line, who)
            try:
                hq.main()
            except Exception as e:  # the 2-minute job will catch up
                print("rebuild failed:", e, file=sys.stderr)
            self.send(200, {"ok": True, "logged": line, "by": who})
        except Bad as e:
            self.send(400, {"error": str(e)})
        except Exception as e:
            print("error:", repr(e), file=sys.stderr)
            self.send(500, {"error": "server error"})

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.headers.get("X-Remote-User") or "-", fmt % args))


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8790), H).serve_forever()
