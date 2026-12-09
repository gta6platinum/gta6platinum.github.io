// Local test with a fake Moyasar API and in-memory KV.  Run: node worker/test.mjs
import worker from "./src/index.js";
import assert from "node:assert/strict";

const store = new Map();
const KV = { async get(k) { return store.has(k) ? store.get(k) : null; }, async put(k, v) { store.set(k, v); } };
const env = { KV, MOYASAR_SECRET_KEY: "sk_test_x", WEBHOOK_SECRET: "whsec", SIGNING_KEY: "signkey", ADMIN_TOKEN: "adm", WEBHOOK_URL: "https://pay.example/api/webhook" };

const invoices = new Map();
let lastAuth = "";
globalThis.fetch = async (url, init = {}) => {
  lastAuth = init.headers.Authorization;
  const u = new URL(url);
  if (init.method === "POST" && u.pathname === "/v1/invoices") {
    const b = JSON.parse(init.body);
    const id = "inv_" + (invoices.size + 1);
    invoices.set(id, { id, status: "initiated", amount: b.amount, currency: b.currency, url: "https://checkout.moyasar.com/invoices/" + id, payments: [], success_url: b.success_url });
    return new Response(JSON.stringify(invoices.get(id)), { status: 201 });
  }
  const m = u.pathname.match(/^\/v1\/invoices\/(.+)$/);
  if (init.method === "GET" && m) { const i = invoices.get(m[1]); return new Response(JSON.stringify(i || {}), { status: i ? 200 : 404 }); }
  return new Response("{}", { status: 404 });
};

const O = "https://gta6platinum.com";
let ipN = 0;
async function call(path, body, { origin = O, ip, headers = {}, cf } = {}) {
  const req = new Request("https://pay.example" + path, { method: "POST", headers: { Origin: origin, "CF-Connecting-IP": ip || "1.1.1." + (ipN++ % 250), ...headers }, body: JSON.stringify(body) });
  if (cf) Object.defineProperty(req, "cf", { value: cf });
  const r = await worker.fetch(req, env, {});
  return { status: r.status, body: await r.json() };
}

// checkout validation
assert.equal((await call("/api/checkout", { email: "bad", accept: true })).body.error, "bad_email");
assert.equal((await call("/api/checkout", { email: "a@b.co" })).body.error, "must_accept_terms");
assert.equal((await call("/api/checkout", { email: "a@b.co", accept: true }, { origin: "https://evil.com" })).status, 403);
assert.equal((await call("/api/checkout", { email: "a@b.co", accept: true }, { cf: { country: "IR" } })).status, 451);

// happy path
let r = await call("/api/checkout", { email: "Buyer@Mail.com", accept: true, lang: "ar" });
assert.equal(r.status, 200); assert.match(r.body.url, /checkout\.moyasar/);
assert.equal(lastAuth, "Basic " + btoa("sk_test_x:"));
const inv = [...invoices.values()][0];
assert.equal(inv.amount, 500); assert.equal(inv.currency, "SAR");
const o = new URL(inv.success_url).searchParams.get("o");
assert.match(inv.success_url, /^https:\/\/gta6platinum\.com\/ar\/premium\/done\/\?o=/);

// not paid yet
assert.equal((await call("/api/claim", { o })).status, 402);
// paid
inv.status = "paid";
r = await call("/api/claim", { o });
assert.equal(r.status, 200); const code = r.body.code; assert.match(code, /^PLAT-/); assert.equal(r.body.email, "buyer@mail.com");
assert.equal((await call("/api/claim", { o })).body.code, code, "idempotent");

// wrong amount is never accepted
r = await call("/api/checkout", { email: "x@y.co", accept: true });
const inv2 = [...invoices.values()][1]; inv2.status = "paid"; inv2.amount = 100;
assert.equal((await call("/api/claim", { o: new URL(inv2.success_url).searchParams.get("o") })).status, 402);

// activation, 3 devices max
const toks = [];
for (const d of ["devAAAAAAAA1", "devAAAAAAAA2", "devAAAAAAAA3"]) { r = await call("/api/activate", { code, device: d }); assert.equal(r.status, 200); toks.push(r.body.token); }
assert.equal((await call("/api/activate", { code, device: "devAAAAAAAA1" })).status, 200, "same device again ok");
assert.equal((await call("/api/activate", { code, device: "devAAAAAAAA4" })).body.error, "device_limit");
assert.equal((await call("/api/check", { token: toks[0] })).body.ok, true);
// tampered token
const [p, s] = toks[0].split(".");
assert.equal((await call("/api/check", { token: p + "x." + s })).body.ok, false);
assert.equal((await call("/api/check", { token: "abc" })).body.ok, false);

// webhook: bad secret rejected, refund revokes
assert.equal((await call("/api/webhook", { secret_token: "nope", type: "payment_refunded", data: { invoice_id: inv.id } }, { origin: "" })).status, 403);
r = await call("/api/webhook", { secret_token: "whsec", type: "payment_refunded", data: { invoice_id: inv.id } }, { origin: "" });
assert.equal(r.status, 200);
assert.equal((await call("/api/check", { token: toks[0] })).body.ok, false, "revoked after refund");
assert.equal((await call("/api/activate", { code, device: "devAAAAAAAA1" })).body.error, "invalid_code");

// webhook payment_paid issues licence without the buyer returning
r = await call("/api/checkout", { email: "w@h.co", accept: true });
const inv3 = [...invoices.values()][2]; inv3.status = "paid";
r = await call("/api/webhook", { secret_token: "whsec", type: "payment_paid", data: { invoice_id: inv3.id, status: "paid" } }, { origin: "" });
const o3 = new URL(inv3.success_url).searchParams.get("o");
assert.ok(JSON.parse(store.get("order:" + o3)).code, "issued by webhook");

// admin
assert.equal((await call("/api/admin/lookup", { code }, { origin: "" })).status, 403);
r = await call("/api/admin/reset-devices", { code: JSON.parse(store.get("order:" + o3)).code }, { origin: "", headers: { Authorization: "Bearer adm" } });
assert.equal(r.body.ok, true);

// rate limit
let last;
for (let i = 0; i < 22; i++) last = await call("/api/check", { token: "x" }, { ip: "9.9.9.9" });
assert.equal(last.status, 429);

// no secrets in source
const src = await (await import("node:fs/promises")).readFile(new URL("./src/index.js", import.meta.url), "utf8");
assert.ok(!/sk_(live|test)_[A-Za-z0-9]/.test(src));
console.log("all worker tests passed");
const be = await call("/api/admin/by-email", { email: "buyer@mail.com" }, { origin: "", headers: { Authorization: "Bearer adm" } });
assert.equal(be.body.codes.length, 1);
console.log("by-email ok");
