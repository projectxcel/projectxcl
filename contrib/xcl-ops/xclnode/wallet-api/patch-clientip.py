#!/usr/bin/env python3
"""Applied Dec 6, 2026 (security audit M2): rate limits use the real visitor IP.

The wallet API's rate limiter and token binding took the FIRST X-Forwarded-For entry,
which visitors control, so limits could be bypassed. nginx sets X-Real-IP to
$remote_addr (overwriting anything the visitor sent), so use that.
Run in /opt/xcl-wallet-api, then: node --check server.js && pm2 restart xcl-wallet-api
"""
s = open('server.js').read()
old1 = '''function clientIp(req) {
  const xff = (req.headers["x-forwarded-for"] || "").toString();
  return ((xff.split(",")[0] || req.ip || "").trim() || "unknown");'''
new1 = '''function clientIp(req) {
  // nginx sets X-Real-IP to the real visitor address and overwrites any value the
  // visitor sent, so it can't be spoofed. (The first X-Forwarded-For entry can be.)
  const real = (req.headers["x-real-ip"] || "").toString().trim();
  if (real) return real;
  const xff = (req.headers["x-forwarded-for"] || "").toString().split(",").map(function (s) { return s.trim(); }).filter(Boolean);
  return ((xff[xff.length - 1] || req.ip || "").trim() || "unknown");'''
old2 = '''    const xff = (req.headers["x-forwarded-for"] || "").toString();
    const ip = (xff.split(",")[0] || req.ip || "").trim() || "unknown";

    const key = ip'''
new2 = '''    const ip = clientIp(req); // real visitor IP from nginx (see clientIp)

    const key = ip'''
for o, n in ((old1, new1), (old2, new2)):
    if o in s:
        s = s.replace(o, n)
open('server.js', 'w').write(s)
print('ok')
