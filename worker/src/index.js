import PASS_BUNDLE from "./pass_bundle.js";
// Platinum Pass payment Worker (Cloudflare Workers + KV), PayPal edition.
// Secrets live only in Cloudflare (wrangler secret put): PAYPAL_SECRET, SIGNING_KEY, ADMIN_TOKEN.
// Public settings are in wrangler.toml [vars]: PAYPAL_CLIENT_ID (public by design), PAYPAL_ENV ("sandbox" | "live"), PAYPAL_WEBHOOK_ID.
// Nothing secret is in this file.
//
// Flow: site -> POST /api/checkout {email, accept, lang} -> our order + a PayPal order (USD 1.99, custom_id = our order)
//       buyer approves in the PayPal buttons on our page
//       site -> POST /api/capture {o, id} -> Worker captures the PayPal order server-to-server,
//               checks status / amount / currency / custom_id -> licence code
//       site -> POST /api/claim {o} -> licence code (done page)
//       PayPal -> POST /api/pp-webhook (signature verified with PayPal) -> late completions issue, refunds/reversals revoke
//       site -> POST /api/activate {code, device} -> signed token (max 3 devices)
//       site -> POST /api/check {token} -> still valid?
//       site -> POST /api/bundle {token} -> the Pass tools code, only for a valid token (the public page does not contain it)
// PayPal needs no fixed outbound IP.

const PRICE = "1.99";
const CURRENCY = "USD";
const MAX_DEVICES = 3;
const SITE = "https://gta6platinum.com";
const ALLOWED_ORIGINS = [SITE, "https://www.gta6platinum.com"];
const BLOCKED_COUNTRIES = new Set(["IR", "KP", "SY", "CU"]); // comprehensive sanctions
const ORDER_RE = /^[0-9a-f]{32}$/;
const PP_ID_RE = /^[A-Z0-9]{8,40}$/;

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const origin = req.headers.get("Origin") || "";
    const cors = corsHeaders(origin);
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    try {
      if (req.method !== "POST") return json({ error: "method" }, 405, cors);
      const path = url.pathname;
      if (path === "/api/pp-webhook") return await webhook(req, env);
      if (path.startsWith("/api/admin/")) return await admin(req, env, path);
      if (!ALLOWED_ORIGINS.includes(origin)) return json({ error: "origin" }, 403, cors);
      const ip = req.headers.get("CF-Connecting-IP") || "0";
      if (!(await rateOk(env, ip, path))) return json({ error: "rate" }, 429, cors);
      const body = await readJson(req);
      if (path === "/api/checkout") return json(await checkout(req, env, body), 200, cors);
      if (path === "/api/capture") return json(await capture(env, body), 200, cors);
      if (path === "/api/claim") return json(await claim(env, body), 200, cors);
      if (path === "/api/activate") return json(await activate(env, body), 200, cors);
      if (path === "/api/check") return json({ ok: (await check(env, body)).ok }, 200, cors);
      if (path === "/api/bundle") { const c = await check(env, body); ctx.waitUntil(passStat(env, c, body)); return json(c.ok ? { ok: true, code: PASS_BUNDLE } : { ok: false }, 200, cors); }
      return json({ error: "not_found" }, 404, cors);
    } catch (e) {
      if (e instanceof UserError) return json({ error: e.message }, e.status, cors);
      console.log("error", e && e.stack || e);
      return json({ error: "server" }, 500, cors);
    }
  },
};

class UserError extends Error { constructor(msg, status = 400) { super(msg); this.status = status; } }

function corsHeaders(origin) {
  const h = { "Vary": "Origin", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400" };
  if (ALLOWED_ORIGINS.includes(origin)) h["Access-Control-Allow-Origin"] = origin;
  return h;
}
function json(obj, status = 200, extra = {}) {
  return new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...extra } });
}
async function readJson(req) {
  const t = await req.text();
  if (t.length > 20000) throw new UserError("too_large", 413);
  try { return t ? JSON.parse(t) : {}; } catch { throw new UserError("bad_json"); }
}

// ---------- rate limit: 20 requests / minute / IP / endpoint ----------
async function rateOk(env, ip, path) {
  const k = "rl:" + path + ":" + ip + ":" + Math.floor(Date.now() / 60000);
  const n = parseInt((await env.KV.get(k)) || "0", 10);
  if (n >= 20) return false;
  await env.KV.put(k, String(n + 1), { expirationTtl: 120 });
  return true;
}

// ---------- helpers ----------
function rand(n) { const a = new Uint8Array(n); crypto.getRandomValues(a); return a; }
const ALPH = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
function newCode() { const b = rand(12); let s = ""; for (let i = 0; i < 12; i++) s += ALPH[b[i] % ALPH.length]; return "PLAT-" + s.slice(0, 4) + "-" + s.slice(4, 8) + "-" + s.slice(8); }
function newId() { return [...rand(16)].map(x => x.toString(16).padStart(2, "0")).join(""); }
function b64u(buf) { return btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
function b64uText(s) { return b64u(new TextEncoder().encode(s)); }
function unb64uText(s) { s = s.replace(/-/g, "+").replace(/_/g, "/"); while (s.length % 4) s += "="; return new TextDecoder().decode(Uint8Array.from(atob(s), c => c.charCodeAt(0))); }
async function hmac(key, msg) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return b64u(await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(msg)));
}
function safeEq(a, b) { a = String(a || ""); b = String(b || ""); if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }
const EMAIL_RE = /^[^\s@<>"]{1,64}@[^\s@<>"]{1,190}\.[A-Za-z]{2,24}$/;
const CODE_RE = /^PLAT-[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}$/;
const DEV_RE = /^[A-Za-z0-9_-]{8,64}$/;

// ---------- PayPal REST ----------
function ppBase(env) { return env.PAYPAL_ENV === "live" ? "https://api-m.paypal.com" : "https://api-m.sandbox.paypal.com"; }
async function ppToken(env) {
  const cached = await env.KV.get("pp:token:" + (env.PAYPAL_ENV || "sandbox"));
  if (cached) return cached;
  const r = await fetch(ppBase(env) + "/v1/oauth2/token", {
    method: "POST",
    headers: { "Authorization": "Basic " + btoa(env.PAYPAL_CLIENT_ID + ":" + env.PAYPAL_SECRET), "Content-Type": "application/x-www-form-urlencoded" },
    body: "grant_type=client_credentials",
  });
  const d = await r.json().catch(() => ({}));
  if (!r.ok || !d.access_token) { console.log("pp token", r.status); throw new Error("pp_auth"); }
  const ttl = Math.max(60, Math.min(Number(d.expires_in || 0) - 300, 28000));
  await env.KV.put("pp:token:" + (env.PAYPAL_ENV || "sandbox"), d.access_token, { expirationTtl: ttl });
  return d.access_token;
}
async function pp(env, method, path, body, extraHeaders = {}) {
  const r = await fetch(ppBase(env) + path, {
    method,
    headers: { "Authorization": "Bearer " + (await ppToken(env)), "Content-Type": "application/json", ...extraHeaders },
    body: body ? JSON.stringify(body) : undefined,
  });
  const d = await r.json().catch(() => ({}));
  return { ok: r.ok, status: r.status, d };
}

// ---------- checkout: our order + a PayPal order ----------
async function checkout(req, env, body) {
  const country = (req.cf && req.cf.country) || req.headers.get("CF-IPCountry") || "";
  if (BLOCKED_COUNTRIES.has(country)) throw new UserError("country_blocked", 451);
  const email = String(body.email || "").trim().toLowerCase();
  if (!EMAIL_RE.test(email)) throw new UserError("bad_email");
  if (body.accept !== true) throw new UserError("must_accept_terms");
  const lang = ["ar", "es"].includes(body.lang) ? body.lang : "en";
  const o = newId();
  const r = await pp(env, "POST", "/v2/checkout/orders", {
    intent: "CAPTURE",
    purchase_units: [{
      reference_id: "pass", custom_id: o, invoice_id: "GTA6P-" + o,
      description: "Platinum Pass - GTA Guide to Platinum (gta6platinum.com)",
      amount: { currency_code: CURRENCY, value: PRICE },
    }],
    application_context: { brand_name: "GTA Guide to Platinum", shipping_preference: "NO_SHIPPING", user_action: "PAY_NOW" },
  }, { "PayPal-Request-Id": "create-" + o });
  if (!r.ok || !PP_ID_RE.test(String(r.d.id || ""))) { console.log("pp create", r.status, JSON.stringify(r.d).slice(0, 300)); throw new Error("pp_create"); }
  const order = { o, email, lang, created: Date.now(), code: null, pp: r.d.id };
  await env.KV.put("order:" + o, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 400 });
  await env.KV.put("pporder:" + r.d.id, o, { expirationTtl: 60 * 60 * 24 * 400 });
  return { o, id: r.d.id, client_id: env.PAYPAL_CLIENT_ID, currency: CURRENCY, price: PRICE };
}

// ---------- capture after the buyer approves ----------
function captureOk(c, o) {
  if (!c || c.status !== "COMPLETED") return false;
  if (!c.amount || c.amount.currency_code !== CURRENCY || c.amount.value !== PRICE) return false;
  if (c.custom_id !== undefined && c.custom_id !== o) return false;
  return true;
}
async function capture(env, body) {
  const o = String(body.o || ""), id = String(body.id || "");
  if (!ORDER_RE.test(o) || !PP_ID_RE.test(id)) throw new UserError("bad_order");
  const order = JSON.parse((await env.KV.get("order:" + o)) || "null");
  if (!order || order.pp !== id) throw new UserError("unknown_order", 404);
  if (order.code) return { code: order.code, email: order.email };
  let r = await pp(env, "POST", "/v2/checkout/orders/" + id + "/capture", {}, { "PayPal-Request-Id": "capture-" + o });
  if (!r.ok && r.status === 422) r = await pp(env, "GET", "/v2/checkout/orders/" + id);   // already captured -> read it
  if (!r.ok) { console.log("pp capture", r.status, JSON.stringify(r.d).slice(0, 300)); throw new UserError("not_paid", 402); }
  const pu = (r.d.purchase_units || [])[0] || {};
  const c = ((pu.payments || {}).captures || [])[0];
  if (pu.custom_id && pu.custom_id !== o) throw new UserError("unknown_order", 404);
  if (c && c.status === "PENDING") {
    await env.KV.put("ppcap:" + c.id, o, { expirationTtl: 60 * 60 * 24 * 400 });
    throw new UserError("not_paid", 402);                      // the webhook issues it when PayPal completes it
  }
  if (!captureOk(c, o)) throw new UserError("not_paid", 402);
  const done = await issue(env, o, c.id);
  return { code: done.code, email: done.email };
}

async function issue(env, o, captureId) {
  const order = JSON.parse((await env.KV.get("order:" + o)) || "null");
  if (!order) return null;
  if (order.code) return order;
  const code = newCode();
  const lic = { code, email: order.email, order: o, payment: String(captureId || ""), devices: [], revoked: false, created: Date.now() };
  await env.KV.put("lic:" + code, JSON.stringify(lic));
  const ek = "em:" + order.email, prev = JSON.parse((await env.KV.get(ek)) || "[]");
  prev.push(code); await env.KV.put(ek, JSON.stringify(prev));
  if (captureId) await env.KV.put("ppcap:" + captureId, o);
  order.code = code; order.paid = Date.now(); order.payment = String(captureId || "");
  await env.KV.put("order:" + o, JSON.stringify(order));
  await hqSale(env, o, order, "paid");
  await licStats(env);
  return order;
}
async function claim(env, body) {
  const o = String(body.o || "");
  if (!ORDER_RE.test(o)) throw new UserError("bad_order");
  const order = JSON.parse((await env.KV.get("order:" + o)) || "null");
  if (!order) throw new UserError("unknown_order", 404);
  if (!order.code) throw new UserError("not_paid", 402);
  return { code: order.code, email: order.email };
}

// ---------- webhook (signature verified by PayPal) ----------
async function webhook(req, env) {
  const raw = await req.text();
  if (raw.length > 60000) return json({ error: "too_large" }, 413);
  let ev; try { ev = JSON.parse(raw); } catch { return json({ error: "bad_json" }, 400); }
  const h = (n) => req.headers.get(n) || "";
  if (!env.PAYPAL_WEBHOOK_ID) return json({ error: "forbidden" }, 403);
  const v = await pp(env, "POST", "/v1/notifications/verify-webhook-signature", {
    auth_algo: h("paypal-auth-algo"), cert_url: h("paypal-cert-url"), transmission_id: h("paypal-transmission-id"),
    transmission_sig: h("paypal-transmission-sig"), transmission_time: h("paypal-transmission-time"),
    webhook_id: env.PAYPAL_WEBHOOK_ID, webhook_event: ev,
  });
  if (!v.ok || v.d.verification_status !== "SUCCESS") return json({ error: "forbidden" }, 403);
  const res = ev.resource || {};
  if (ev.event_type === "PAYMENT.CAPTURE.COMPLETED") {
    const o = res.custom_id && ORDER_RE.test(res.custom_id) ? res.custom_id : await env.KV.get("ppcap:" + res.id);
    if (o && captureOk(res, o)) await issue(env, o, res.id);
  } else if (["PAYMENT.CAPTURE.REFUNDED", "PAYMENT.CAPTURE.REVERSED"].includes(ev.event_type)) {
    // REVERSED carries the capture itself; REFUNDED carries the refund, linked to its capture with rel "up".
    let capId = ev.event_type === "PAYMENT.CAPTURE.REVERSED" ? res.id : null;
    if (!capId) { const up = (res.links || []).find(l => l.rel === "up"); if (up) capId = String(up.href).split("/").pop(); }
    const o = res.custom_id && ORDER_RE.test(res.custom_id) ? res.custom_id : capId ? await env.KV.get("ppcap:" + capId) : null;
    if (o) await revokeOrder(env, o, ev.event_type);
  }
  return json({ ok: true });
}
async function revokeOrder(env, o, why) {
  const order = JSON.parse((await env.KV.get("order:" + o)) || "null");
  if (!order || !order.code) return false;
  const lic = JSON.parse((await env.KV.get("lic:" + order.code)) || "null");
  if (!lic) return false;
  lic.revoked = true; lic.revokedWhy = why; lic.revokedAt = Date.now();
  await env.KV.put("lic:" + order.code, JSON.stringify(lic));
  await hqSale(env, o, order, why === "PAYMENT.CAPTURE.REVERSED" ? "reversed" : "refunded");
  await licStats(env);
  return true;
}

// ---------- Moe HQ: report each sale/refund (no email or personal data) ----------
// HQ_SALES_URL (secret) = https://<hq>/functions/v1/sale-webhook?project=gta-guide&key=...
const USD_TO_SAR = 3.75;
async function hqSale(env, o, order, status) {
  if (!env.HQ_SALES_URL) return;
  try {
    await fetch(env.HQ_SALES_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({
      id: order.payment || o, source: "paypal", status, currency: "SAR",
      amount: Math.round(Number(PRICE) * USD_TO_SAR * 100) / 100,
      label: "Platinum Pass · " + PRICE + "$" + (env.PAYPAL_ENV === "live" ? "" : " (sandbox)"),
    }) });
  } catch (e) { console.log("hq", e && e.message); }
}

// ---------- activation ----------
async function activate(env, body) {
  const code = String(body.code || "").trim().toUpperCase();
  const device = String(body.device || "");
  if (!CODE_RE.test(code)) throw new UserError("bad_code");
  if (!DEV_RE.test(device)) throw new UserError("bad_device");
  const lic = JSON.parse((await env.KV.get("lic:" + code)) || "null");
  if (!lic || lic.revoked) throw new UserError("invalid_code", 403);
  if (!lic.devices.includes(device)) {
    if (lic.devices.length >= MAX_DEVICES) throw new UserError("device_limit", 403);
    lic.devices.push(device);
    await env.KV.put("lic:" + code, JSON.stringify(lic));
  }
  const payload = b64uText(JSON.stringify({ c: code, d: device, t: Date.now() }));
  return { token: payload + "." + (await hmac(env.SIGNING_KEY, payload)), devices: lic.devices.length, max: MAX_DEVICES };
}
async function check(env, body) {
  const tok = String(body.token || "");
  const [payload, sig] = tok.split(".");
  if (!payload || !sig || !safeEq(sig, await hmac(env.SIGNING_KEY, payload))) return { ok: false };
  let p; try { p = JSON.parse(unb64uText(payload)); } catch { return { ok: false }; }
  const lic = JSON.parse((await env.KV.get("lic:" + p.c)) || "null");
  return { ok: !!lic && !lic.revoked && lic.devices.includes(p.d), code: lic ? p.c : undefined };
}

// ---------- Pass usage counts (no personal data): per day, distinct paid codes that opened the tools, and fake/tampered attempts.
// Reported to Moe HQ (site_visits pages pass_active / pass_fake) so they can be matched against sales.
async function passStat(env, c, body) {
  try {
    const day = new Date().toISOString().slice(0, 10);
    if (!(await env.KV.get("codes2:" + day))) { await env.KV.put("codes2:" + day, "1", { expirationTtl: 60 * 60 * 24 * 3 }); await licStats(env); }
    if (c.ok && c.code) {
      const seen = "seen:" + day + ":" + c.code;
      if (await env.KV.get(seen)) return;
      await env.KV.put(seen, "1", { expirationTtl: 60 * 60 * 24 * 3 });
    } else if (!String(body.token || "")) return;
    const k = "stat:" + day + ":" + (c.ok ? "active" : "fake");
    const n = parseInt((await env.KV.get(k)) || "0", 10) + 1;
    await env.KV.put(k, String(n), { expirationTtl: 60 * 60 * 24 * 400 });
    if (env.HQ_SALES_URL) await fetch(env.HQ_SALES_URL, { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ kind: "pass_stats", day, page: c.ok ? "pass_active" : "pass_fake", n }) });
  } catch (e) { console.log("stat", e && e.message); }
}

// ---------- licence counts right now (no codes or emails leave the Worker): valid (not revoked) codes, and how many of
// them came from a PayPal payment. Sent to Moe HQ after every issue / refund / admin change and once a day, so the
// number of valid codes can be matched against the number of sales.
// Codes issued before real (live) payments opened on 2026-12-30 07:17 Riyadh are test codes (sandbox / Moyasar tests / Moe's own).
const LIVE_FROM = Date.parse("2026-12-30T04:17:40Z");
async function licStats(env) {
  try {
    if (!env.HQ_SALES_URL) return;
    let cursor, active = 0, paid = 0, devices = 0;
    do {
      const l = await env.KV.list({ prefix: "lic:", cursor });
      for (const k of l.keys) {
        const lic = JSON.parse((await env.KV.get(k.name)) || "null");
        if (!lic || lic.revoked) continue;
        active++; if (lic.payment && (lic.created || 0) >= LIVE_FROM) paid++; devices += (lic.devices || []).length;
      }
      cursor = l.list_complete ? null : l.cursor;
    } while (cursor);
    await fetch(env.HQ_SALES_URL, { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ kind: "pass_codes", day: new Date().toISOString().slice(0, 10), active, paid, devices }) });
  } catch (e) { console.log("licstats", e && e.message); }
}

// ---------- admin (Moe only): look up / revoke / reset devices ----------
async function admin(req, env, path) {
  const auth = req.headers.get("Authorization") || "";
  if (!env.ADMIN_TOKEN || !safeEq(auth, "Bearer " + env.ADMIN_TOKEN)) return json({ error: "forbidden" }, 403);
  const body = await readJson(req);
  if (path === "/api/admin/by-email") return json({ codes: JSON.parse((await env.KV.get("em:" + String(body.email || "").trim().toLowerCase())) || "[]") });
  const code = String(body.code || "").toUpperCase();
  const lic = JSON.parse((await env.KV.get("lic:" + code)) || "null");
  if (!lic) return json({ error: "not_found" }, 404);
  if (path === "/api/admin/lookup") return json(lic);
  if (path === "/api/admin/revoke") { lic.revoked = true; lic.revokedWhy = "admin"; lic.revokedAt = Date.now(); }
  else if (path === "/api/admin/reset-devices") lic.devices = [];
  else return json({ error: "not_found" }, 404);
  await env.KV.put("lic:" + code, JSON.stringify(lic));
  await licStats(env);
  return json({ ok: true, lic });
}

export { captureOk, newCode, licStats as licStatsForTest };
