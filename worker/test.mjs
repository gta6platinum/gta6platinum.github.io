// Local test with a fake PayPal API and in-memory KV.  Run: node worker/test.mjs
import worker from "./src/index.js";
import assert from "node:assert/strict";

const store = new Map();
const KV = { async get(k) { return store.has(k) ? store.get(k) : null; }, async put(k, v) { store.set(k, v); }, async list({ prefix }) { return { keys: [...store.keys()].filter(k => k.startsWith(prefix)).map(name => ({ name })), list_complete: true }; } };
const env = { KV, PAYPAL_CLIENT_ID: "cid", PAYPAL_SECRET: "psec", PAYPAL_ENV: "sandbox", PAYPAL_WEBHOOK_ID: "WH1", SIGNING_KEY: "signkey", ADMIN_TOKEN: "adm" };

// ---- fake PayPal ----
const ppOrders = new Map(); let nId = 0; const sent = [];
let captureMode = "ok";       // ok | pending | wrongamount | fail
let verifyOk = true;
globalThis.fetch = async (url, init = {}) => {
  url = String(url); sent.push({ url, init });
  assert.ok(url.startsWith("https://api-m.sandbox.paypal.com/"), "sandbox host only: " + url);
  const body = init.body && init.body !== "grant_type=client_credentials" ? JSON.parse(init.body) : null;
  const J = (d, s = 200) => new Response(JSON.stringify(d), { status: s });
  if (url.endsWith("/v1/oauth2/token")) {
    assert.equal(init.headers.Authorization, "Basic " + btoa("cid:psec"));
    return J({ access_token: "AT", expires_in: 32000 });
  }
  assert.equal(init.headers.Authorization, "Bearer AT");
  if (url.endsWith("/v2/checkout/orders") && init.method === "POST") {
    const id = "PPORDER" + String(++nId).padStart(6, "0");
    ppOrders.set(id, { body, captured: false });
    return J({ id, status: "CREATED" }, 201);
  }
  let m = url.match(/\/v2\/checkout\/orders\/([A-Z0-9]+)\/capture$/);
  if (m) {
    const po = ppOrders.get(m[1]); if (!po) return J({}, 404);
    if (captureMode === "fail") return J({ name: "UNPROCESSABLE_ENTITY" }, 400);
    if (po.captured) return J({ name: "ORDER_ALREADY_CAPTURED" }, 422);
    po.captured = true;
    const pu = po.body.purchase_units[0];
    const amount = captureMode === "wrongamount" ? { currency_code: "USD", value: "0.01" } : pu.amount;
    po.cap = { id: "CAP" + m[1], status: captureMode === "pending" ? "PENDING" : "COMPLETED", amount, custom_id: pu.custom_id };
    return J({ id: m[1], status: "COMPLETED", purchase_units: [{ custom_id: pu.custom_id, payments: { captures: [po.cap] } }] }, 201);
  }
  m = url.match(/\/v2\/checkout\/orders\/([A-Z0-9]+)$/);
  if (m) { const po = ppOrders.get(m[1]); return J({ id: m[1], status: "COMPLETED", purchase_units: [{ custom_id: po.body.purchase_units[0].custom_id, payments: { captures: [po.cap] } }] }); }
  if (url.endsWith("/v1/notifications/verify-webhook-signature")) {
    assert.equal(body.webhook_id, "WH1");
    return J({ verification_status: verifyOk ? "SUCCESS" : "FAILURE" });
  }
  return J({}, 404);
};

const O = "https://gta6platinum.com";
let ipN = 0;
async function call(path, body, { origin = O, ip, headers = {}, cf } = {}) {
  const req = new Request("https://pay.example" + path, { method: "POST", headers: { Origin: origin, "CF-Connecting-IP": ip || "1.1.1." + (ipN++ % 250), ...headers }, body: JSON.stringify(body) });
  if (cf) Object.defineProperty(req, "cf", { value: cf });
  const waits = []; const r = await worker.fetch(req, env, { waitUntil: (p) => waits.push(p) }); await Promise.all(waits);
  return { status: r.status, body: await r.json() };
}
const hook = (ev) => call("/api/pp-webhook", ev, { origin: "", headers: { "paypal-transmission-id": "t", "paypal-auth-algo": "SHA256withRSA" } });

// checkout validation
assert.equal((await call("/api/checkout", { email: "bad", accept: true })).body.error, "bad_email");
assert.equal((await call("/api/checkout", { email: "a@b.co" })).body.error, "must_accept_terms");
assert.equal((await call("/api/checkout", { email: "a@b.co", accept: true }, { origin: "https://evil.com" })).status, 403);
assert.equal((await call("/api/checkout", { email: "a@b.co", accept: true }, { cf: { country: "IR" } })).status, 451);

// happy path
let r = await call("/api/checkout", { email: "Buyer@Mail.com", accept: true, lang: "ar" });
assert.equal(r.status, 200); assert.equal(r.body.price, "1.99"); assert.equal(r.body.currency, "USD"); assert.equal(r.body.client_id, "cid");
const o = r.body.o, id = r.body.id; assert.match(o, /^[0-9a-f]{32}$/); assert.match(id, /^PPORDER/);
const created = ppOrders.get(id).body.purchase_units[0];
assert.equal(created.custom_id, o); assert.deepEqual(created.amount, { currency_code: "USD", value: "1.99" });
assert.ok(!JSON.stringify(r.body).includes("psec"), "no secret in response");
assert.equal((await call("/api/claim", { o })).status, 402);
// capture with a mismatched pair is refused
assert.equal((await call("/api/capture", { o, id: "PPORDER999999" })).status, 404);
r = await call("/api/capture", { o, id });
assert.equal(r.status, 200); const code = r.body.code; assert.match(code, /^PLAT-/); assert.equal(r.body.email, "buyer@mail.com");
assert.equal((await call("/api/claim", { o })).body.code, code);
assert.equal((await call("/api/capture", { o, id })).body.code, code, "idempotent capture");

// wrong amount never issues
captureMode = "wrongamount";
r = await call("/api/checkout", { email: "w@w.co", accept: true });
assert.equal((await call("/api/capture", { o: r.body.o, id: r.body.id })).status, 402);
assert.equal((await call("/api/claim", { o: r.body.o })).status, 402);
// failed capture never issues
captureMode = "fail";
r = await call("/api/checkout", { email: "f@f.co", accept: true });
assert.equal((await call("/api/capture", { o: r.body.o, id: r.body.id })).status, 402);
// pending capture -> webhook completes it later
captureMode = "pending";
r = await call("/api/checkout", { email: "p@p.co", accept: true });
const po = r.body.o, pid = r.body.id;
assert.equal((await call("/api/capture", { o: po, id: pid })).status, 402);
verifyOk = false;
assert.equal((await hook({ event_type: "PAYMENT.CAPTURE.COMPLETED", resource: { id: "CAP" + pid, status: "COMPLETED", amount: { currency_code: "USD", value: "1.99" }, custom_id: po } })).status, 403, "forged webhook rejected");
assert.equal((await call("/api/claim", { o: po })).status, 402);
verifyOk = true;
await hook({ event_type: "PAYMENT.CAPTURE.COMPLETED", resource: { id: "CAP" + pid, status: "COMPLETED", amount: { currency_code: "USD", value: "1.99" }, custom_id: po } });
assert.equal((await call("/api/claim", { o: po })).status, 200, "late completion issues");
captureMode = "ok";

// activation, 3 devices max
const toks = [];
for (const d of ["devAAAAAAAA1", "devAAAAAAAA2", "devAAAAAAAA3"]) { r = await call("/api/activate", { code, device: d }); assert.equal(r.status, 200); toks.push(r.body.token); }
assert.equal((await call("/api/activate", { code, device: "devAAAAAAAA1" })).status, 200, "same device again ok");
assert.equal((await call("/api/activate", { code, device: "devAAAAAAAA4" })).body.error, "device_limit");
assert.equal((await call("/api/check", { token: toks[0] })).body.ok, true);
assert.equal((await call("/api/check", { token: toks[0].slice(0, -2) + "xx" })).body.ok, false, "tampered token");
// the Pass tools code is only handed to a valid token
r = await call("/api/bundle", { token: toks[0] });
assert.equal(r.body.ok, true); assert.ok(r.body.code.includes("window.__passView"), "bundle served");
for (const bad of ["", "x.y", toks[0].slice(0, -2) + "xx"]) { r = await call("/api/bundle", { token: bad }); assert.equal(r.body.ok, false); assert.equal(r.body.code, undefined, "no code without a valid token"); }
// usage counts: one "active" per paid code per day (however many loads), every fake attempt counted
await call("/api/bundle", { token: toks[1] }); await call("/api/bundle", { token: toks[2] });
const day = new Date().toISOString().slice(0, 10);
assert.equal(store.get("stat:" + day + ":active"), "1", "same code counted once a day");
assert.equal(store.get("stat:" + day + ":fake"), "2", "fake and tampered tokens counted, empty ignored");
assert.equal((await call("/api/check", { token: toks[0] })).body.code, undefined, "check does not echo the code");

// refund webhook (refund resource links up to the capture) revokes
await hook({ event_type: "PAYMENT.CAPTURE.REFUNDED", resource: { id: "REF1", links: [{ rel: "up", href: "https://api.paypal.com/v2/payments/captures/CAP" + id }] } });
assert.equal((await call("/api/check", { token: toks[0] })).body.ok, false, "refund revokes");
assert.equal((await call("/api/bundle", { token: toks[0] })).body.code, undefined, "refund stops the bundle");
assert.equal((await call("/api/activate", { code, device: "devAAAAAAAA1" })).body.error, "invalid_code");

// admin
assert.equal((await call("/api/admin/lookup", { code }, { origin: "" })).status, 403);
r = await call("/api/admin/by-email", { email: "buyer@mail.com" }, { origin: "", headers: { Authorization: "Bearer adm" } });
assert.deepEqual(r.body.codes, [code]);

// rate limit
let last; for (let i = 0; i < 22; i++) last = await call("/api/claim", { o }, { ip: "9.9.9.9" });
assert.equal(last.status, 429);

// licence counts sent to HQ (codes and emails never leave the Worker)
{ const realFetch = globalThis.fetch; const posted = []; globalThis.fetch = async (u, i) => { posted.push(JSON.parse(i.body)); return new Response("ok"); };
  env.HQ_SALES_URL = "https://hq.example/s"; const mod = await import("./src/index.js"); await mod.licStatsForTest(env);
  globalThis.fetch = realFetch; delete env.HQ_SALES_URL;
  const p = posted.find(x => x.kind === "pass_codes"); assert.ok(p, "counts posted");
  assert.ok(!JSON.stringify(posted).includes("PLAT-") && !JSON.stringify(posted).includes("@"), "no codes or emails sent");
  assert.equal(typeof p.active, "number"); }

// no secrets in source
const src = (await import("node:fs")).readFileSync(new URL("./src/index.js", import.meta.url), "utf8");
assert.ok(!/EJFa|psec|sk_live|sk_test/.test(src));
console.log("all worker tests passed");
