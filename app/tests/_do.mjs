// The Worker's Durable Object on an in-memory SQLite (node:sqlite behind the two calls the class uses), and the binding
// the way Cloudflare presents it (idFromName/get -> stub.fetch). Shared by the Worker tests; not a test file itself.
import { DatabaseSync } from "node:sqlite";

export function sqlStorage() {
  const db = new DatabaseSync(":memory:");
  return { db, sql: { exec(q, ...a) { const rows = db.prepare(q).all(...a); return { toArray: () => rows.map((r) => ({ ...r })) }; } } };
}
export function learnedBinding(mod, storage = sqlStorage()) {
  const obj = new mod.Learned({ storage }, {});
  let requests = 0;
  return { obj, storage, requests: () => requests, binding: { idFromName: (n) => n, get: () => ({ fetch: (r) => { requests += 1; return obj.fetch(r); } }) } };
}
