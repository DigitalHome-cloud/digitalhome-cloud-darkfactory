#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (C) 2026 D-LAB-5
/**
 * The documentation, previewed on this computer before it is published:
 * built exactly as docs.dlab5.net builds it, under the same path, rebuilt
 * and reloaded when a document changes. A bar at the bottom of each page
 * says whether `npm run docs:check` passes.
 *
 *   npm run docs [-- --port 8793]
 *
 * It listens on 127.0.0.1 only.
 */
import { execFile } from "node:child_process";
import { existsSync, readFileSync, statSync, watch } from "node:fs";
import { createServer } from "node:http";
import { extname, join, resolve, sep } from "node:path";
import { CONTENT, REPO, config } from "./config.mjs";

const at = process.argv.indexOf("--port");
const PORT = at > 0 ? Number(process.argv[at + 1]) : 8793;
const BASE = `/${config().domain}/${config().slug}/`;
const OUT = join(REPO, "_site");
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml",
  ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".ico": "image/x-icon", ".ttl": "text/turtle; charset=utf-8", ".txt": "text/plain" };
const esc = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
const node = (args) => new Promise((done) => execFile(process.execPath, args, { cwd: REPO }, (e, out, err) => done({ ok: !e, text: (err || out).trim() })));

const open = new Set();          // pages waiting for a reload
let state = { ok: true, text: "" };
let running = false, again = false;

async function build() {
  if (running) { again = true; return; }
  running = true;
  const check = await node(["scripts/check.mjs"]);                          // builds too, with base "/"
  const site = await node(["scripts/site.mjs", "--base", BASE]);
  state = site.ok ? check : site;
  console.log(`${new Date().toLocaleTimeString()}  ${state.text}`);
  for (const res of open) res.write("data: reload\n\n");
  running = false;
  if (again) { again = false; build(); }
}

const bar = () => `<div style="position:fixed;bottom:0;left:0;right:0;padding:6px 12px;font:13px sans-serif;color:#fff;background:${state.ok ? "#1f6b3a" : "#9b2226"};white-space:pre-wrap;z-index:99">Local preview · ${esc(state.text)}</div>
<script>new EventSource("/__reload").onmessage=()=>location.reload()</script>`;

createServer((req, res) => {
  if (!/^(127\.0\.0\.1|localhost)(:\d+)?$/.test(req.headers.host || "")) { res.writeHead(403).end(); return; }
  let path;
  try { path = decodeURIComponent(req.url.split("?")[0]); } catch { res.writeHead(400).end(); return; }
  if (path === "/__reload") {
    res.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-store" });
    open.add(res); req.on("close", () => open.delete(res)); return;
  }
  if (!path.startsWith(BASE)) { res.writeHead(302, { Location: BASE }).end(); return; }
  let file = resolve(OUT, path.slice(BASE.length) || ".");
  if (file !== OUT && !file.startsWith(OUT + sep)) { res.writeHead(403).end(); return; }
  if (existsSync(file) && statSync(file).isDirectory()) {
    if (!path.endsWith("/")) { res.writeHead(302, { Location: `${path}/` }).end(); return; }
    file = join(file, "index.html");
  }
  const found = existsSync(file);
  if (!found) file = join(OUT, "404.html");
  if (!existsSync(file)) { res.writeHead(503, { "Content-Type": "text/html; charset=utf-8" }).end(`<!doctype html><p>Not built yet.</p>${bar()}`); return; }
  const html = extname(file) === ".html";
  const body = readFileSync(file);
  res.writeHead(found ? 200 : 404, { "Content-Type": TYPES[extname(file)] || "application/octet-stream", "Cache-Control": "no-store" });
  res.end(html ? body.toString("utf8").replace(/<\/body>(?![\s\S]*<\/body>)/, () => `${bar()}</body>`) : body);
}).on("error", (e) => {
  console.error(e.code === "EADDRINUSE" ? `Port ${PORT} is in use: npm run docs -- --port ${PORT + 1}` : e.message);
  process.exit(1);
}).listen(PORT, "127.0.0.1", () => {
  console.log(`http://127.0.0.1:${PORT}${BASE}  (Ctrl+C stops it)`);
  let timer;
  const soon = () => { clearTimeout(timer); timer = setTimeout(build, 300); };
  watch(CONTENT, { recursive: true }, soon);
  watch(join(REPO, "shared.json"), soon);
  build();
});
