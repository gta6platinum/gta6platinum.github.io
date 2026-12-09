// Platinum Pass payment Worker (Cloudflare Workers + KV).
// Secrets live only in Cloudflare (wrangler secret put): MOYASAR_SECRET_KEY, WEBHOOK_SECRET, SIGNING_KEY, ADMIN_TOKEN.
// Nothing secret is in this file.
//
// Flow: site -> POST /api/checkout -> new order + settings for the Moyasar payment form (publishable key only)
//       buyer pays in the Moyasar form on our page -> callback_url /premium/done/?o=<order>&id=<payment>
//       Moyasar -> POST /api/webhook (payment_paid, signed with WEBHOOK_SECRET) -> Worker checks amount/currency/mode -> licence
//       site -> POST /api/claim {o} -> licence code once the webhook has arrived (polls until then)
//       Moyasar -> POST /api/webhook (payment_refunded / payment_voided) -> revoke
// No secret-key calls to Moyasar are needed for payments, so no fixed outbound IP is needed.
//       site -> POST /api/activate {code, device} -> signed token (max 3 devices)
//       site -> POST /api/check {token} -> still valid?

const PRICE_HALALAS = 500;            // 5 SAR
const CURRENCY = "SAR";
const MAX_DEVICES = 3;
const SITE = "https://gta6platinum.com";
const ALLOWED_ORIGINS = [SITE, "https://www.gta6platinum.com"];
const BLOCKED_COUNTRIES = new Set(["IR", "KP", "SY", "CU"]); // comprehensive sanctions
const MOYASAR = "https://api.moyasar.com/v1";

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const origin = req.headers.get("Origin") || "";
    const cors = corsHeaders(origin);
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    try {
      if (req.method !== "POST") return json({ error: "method" }, 405, cors);
      const path = url.pathname;
      if (path === "/api/webhook") return await webhook(req, env);
      if (path.startsWith("/api/admin/")) return await admin(req, env, path);
      if (!ALLOWED_ORIGINS.includes(origin)) return json({ error: "origin" }, 403, cors);
      const ip = req.headers.get("CF-Connecting-IP") || "0";
      if (!(await rateOk(env, ip, path))) return json({ error: "rate" }, 429, cors);
      const body = await readJson(req);
      if (path === "/api/checkout") return json(await checkout(req, env, body), 200, cors);
      if (path === "/api/claim") return json(await claim(env, body), 200, cors);
      if (path === "/api/activate") return json(await activate(env, body), 200, cors);
      if (path === "/api/check") return json(await check(env, body), 200, cors);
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
  if (t.length > 4000) throw new UserError("too_large", 413);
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

async function moyasar(env, method, path, body) {
  const r = await fetch(MOYASAR + path, {
    method,
    headers: { "Authorization": "Basic " + btoa(env.MOYASAR_SECRET_KEY + ":"), "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const t = await r.text();
  let d; try { d = JSON.parse(t); } catch { d = { raw: t.slice(0, 200) }; }
  if (!r.ok) { console.log("moyasar", r.status, JSON.stringify(d).slice(0, 300)); throw new Error("moyasar_" + r.status); }
  return d;
}

// ---------- checkout: create an order, the page then shows the Moyasar form ----------
async function checkout(req, env, body) {
  const country = (req.cf && req.cf.country) || req.headers.get("CF-IPCountry") || "";
  if (BLOCKED_COUNTRIES.has(country)) throw new UserError("country_blocked", 451);
  const email = String(body.email || "").trim().toLowerCase();
  if (!EMAIL_RE.test(email)) throw new UserError("bad_email");
  if (body.accept !== true) throw new UserError("must_accept_terms");
  const lang = ["ar", "es"].includes(body.lang) ? body.lang : "en";
  const o = newId();
  const pre = lang === "en" ? "" : "/" + lang;
  const order = { o, email, lang, created: Date.now(), code: null };
  await env.KV.put("order:" + o, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 400 });
  return {
    o, amount: PRICE_HALALAS, currency: CURRENCY,
    description: "Platinum Pass - GTA Guide to Platinum (gta6platinum.com)",
    callback_url: SITE + pre + "/premium/done/?o=" + o,
    metadata: { order: o },
  };
}

// ---------- issue a licence from a verified, paid payment ----------
function paymentOk(env, pay, live) {
  if (!pay || pay.status !== "paid") return false;
  if (pay.amount !== PRICE_HALALAS || String(pay.currency || "").toUpperCase() !== CURRENCY) return false;
  if (env.PAY_LIVE === "true" && live !== true) return false;   // test-mode payments never unlock in production
  return true;
}
async function issueFromPayment(env, o, pay) {
  const order = JSON.parse((await env.KV.get("order:" + o)) || "null");
  if (!order) return null;
  if (order.code) return order;
  const code = newCode();
  const lic = { code, email: order.email, order: o, payment: String(pay.id || ""), devices: [], revoked: false, created: Date.now() };
  await env.KV.put("lic:" + code, JSON.stringify(lic));
  const ek = "em:" + order.email, prev = JSON.parse((await env.KV.get(ek)) || "[]");
  prev.push(code); await env.KV.put(ek, JSON.stringify(prev));
  if (pay.id) await env.KV.put("pay:" + pay.id, o);
  order.code = code; order.paid = Date.now(); order.payment = String(pay.id || "");
  await env.KV.put("order:" + o, JSON.stringify(order));
  return order;
}
async function claim(env, body) {
  const o = String(body.o || "");
  if (!/^[0-9a-f]{32}$/.test(o)) throw new UserError("bad_order");
  const order = JSON.parse((await env.KV.get("order:" + o)) || "null");
  if (!order) throw new UserError("unknown_order", 404);
  if (!order.code) throw new UserError("not_paid", 402);
  return { code: order.code, email: order.email };
}

// ---------- webhook ----------
async function webhook(req, env) {
  const body = await readJson(req);
  if (!env.WEBHOOK_SECRET || !safeEq(body.secret_token, env.WEBHOOK_SECRET)) return json({ error: "forbidden" }, 403);
  const p = body.data || {};
  if (body.type === "webhook_verification") {
    // Moyasar sends a one-time code to prove we own this URL; confirm it straight away.
    const id = String(p.webhook_id || ""), code = String(p.verification_code || "");
    if (!/^[A-Za-z0-9-]{8,64}$/.test(id) || !/^\d{6}$/.test(code)) return json({ error: "bad_verification" }, 400);
    let ok = false;
    try { await moyasar(env, "POST", "/webhooks/" + id + "/verify", { code }); ok = true; } catch (e) { ok = false; }
    await env.KV.put("whverify", JSON.stringify({ id, ok, at: Date.now() }), { expirationTtl: 86400 });
    return json({ ok: true, verified: ok });
  }
  let o = p.metadata && typeof p.metadata.order === "string" && /^[0-9a-f]{32}$/.test(p.metadata.order) ? p.metadata.order : null;
  if (!o && p.id) o = await env.KV.get("pay:" + p.id);
  if (!o) return json({ ok: true, ignored: "no_order" });
  if (body.type === "payment_paid") {
    if (!paymentOk(env, p, body.live)) return json({ ok: true, ignored: "not_acceptable" });
    await issueFromPayment(env, o, p);
  } else if (body.type === "payment_refunded" || body.type === "payment_voided") {
    await revokeOrder(env, o, body.type);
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
  return true;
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
  return { ok: !!lic && !lic.revoked && lic.devices.includes(p.d) };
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
  return json({ ok: true, lic });
}

export { paymentOk, newCode };
