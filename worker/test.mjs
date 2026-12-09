// Local test with a fake Moyasar API and in-memory KV.  Run: node worker/test.mjs
import worker from "./src/index.js";
import assert from "node:assert/strict";

const store = new Map();
const KV = { async get(k) { return store.has(k) ? store.get(k) : null; }, async put(k, v) { store.set(k, v); } };
const env = { KV, MOYASAR_SECRET_KEY: "sk_test_x", WEBHOOK_SECRET: "whsec", SIGNING_KEY: "signkey", ADMIN_TOKEN: "adm", WEBHOOK_URL: "https://pay.example/api/webhook" };

globalThis.fetch = async () => new Response("{}", { status: 404 });  // payments make no outbound calls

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

// happy path: order + form settings, nothing paid yet
let r = await call("/api/checkout", { email: "Buyer@Mail.com", accept: true, lang: "ar" });
assert.equal(r.status, 200); assert.equal(r.body.amount, 500); assert.equal(r.body.currency, "SAR");
const o = r.body.o; assert.match(o, /^[0-9a-f]{32}$/); assert.equal(r.body.metadata.order, o);
assert.match(r.body.callback_url, /^https:\/\/gta6platinum\.com\/ar\/premium\/done\/\?o=/);
assert.ok(!JSON.stringify(r.body).includes("sk_"), "no secret in response");
assert.equal((await call("/api/claim", { o })).status, 402);
const hook = (type, data, extra = {}) => call("/api/webhook", { secret_token: "whsec", type, live: false, data, ...extra }, { origin: "" });
// wrong amount / currency / status are ignored
await hook("payment_paid", { id: "pay_bad1", status: "paid", amount: 100, currency: "SAR", metadata: { order: o } });
await hook("payment_paid", { id: "pay_bad2", status: "paid", amount: 500, currency: "USD", metadata: { order: o } });
await hook("payment_paid", { id: "pay_bad3", status: "failed", amount: 500, currency: "SAR", metadata: { order: o } });
assert.equal((await call("/api/claim", { o })).status, 402, "bad payments never issue");
// forged webhook without the secret
assert.equal((await call("/api/webhook", { secret_token: "nope", type: "payment_paid", data: { id: "x", status: "paid", amount: 500, currency: "SAR", metadata: { order: o } } }, { origin: "" })).status, 403);
assert.equal((await call("/api/claim", { o })).status, 402);
// real payment
await hook("payment_paid", { id: "pay_1", status: "paid", amount: 500, currency: "SAR", metadata: { order: o } });
r = await call("/api/claim", { o });
assert.equal(r.status, 200); const code = r.body.code; assert.match(code, /^PLAT-/); assert.equal(r.body.email, "buyer@mail.com");
await hook("payment_paid", { id: "pay_1", status: "paid", amount: 500, currency: "SAR", metadata: { order: o } });
assert.equal((await call("/api/claim", { o })).body.code, code, "idempotent / retried webhook");
// production mode refuses test-mode payments
env.PAY_LIVE = "true";
r = await call("/api/checkout", { email: "t@t.co", accept: true });
await hook("payment_paid", { id: "pay_t", status: "paid", amount: 500, currency: "SAR", metadata: { order: r.body.o } });
assert.equal((await call("/api/claim", { o: r.body.o })).status, 402, "test payment ignored when live");
await hook("payment_paid", { id: "pay_l", status: "paid", amount: 500, currency: "SAR", metadata: { order: r.body.o } }, { live: true });
assert.equal((await call("/api/claim", { o: r.body.o })).status, 200, "live payment accepted when live");
delete env.PAY_LIVE;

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

// refund revokes (found by payment id, even without metadata)
r = await hook("payment_refunded", { id: "pay_1", status: "refunded", amount: 500, currency: "SAR" });
assert.equal(r.status, 200);
assert.equal((await call("/api/check", { token: toks[0] })).body.ok, false, "revoked after refund");
assert.equal((await call("/api/activate", { code, device: "devAAAAAAAA1" })).body.error, "invalid_code");

// webhook verification is answered (verify call fails in tests -> stored, still 200)
r = await hook("webhook_verification", { webhook_id: "4c136ba7-1ae5-43d9-9b1e-ba7e8be43c81", verification_code: "123456" });
assert.equal(r.status, 200);

const o3 = (await call("/api/checkout", { email: "w@h.co", accept: true })).body.o;
await hook("payment_paid", { id: "pay_3", status: "paid", amount: 500, currency: "SAR", metadata: { order: o3 } });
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
