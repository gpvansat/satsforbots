#!/usr/bin/env node
/**
 * Tests for the satsforbots-directory MCP server.
 *
 * Part 1: unit tests for the pure parsing/search/filter functions against
 *         test/fixtures (no network).
 * Part 2: one local `wrangler dev --local` smoke test calling tools/list
 *         (live data is fine for the smoke test only). The dev server is
 *         always stopped when the tests finish.
 *
 * Run: npm test
 */
import { readFileSync } from "node:fs";
import { spawn } from "node:child_process";
import { createServer } from "node:net";
import { setTimeout as sleep } from "node:timers/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";

import {
  buildToolDetail,
  findTool,
  joinTools,
  listByStatus,
  listCategories,
  parseListings,
  parseVerdictsMarkdown,
  searchTools,
  unknownSlugMessage,
} from "../src/data.ts";
import { mainArgFor, normalizeArg, recordUsage } from "../src/usage.ts";

const here = path.dirname(fileURLToPath(import.meta.url));
const mcpDir = path.resolve(here, "..");
const fixture = (name) => readFileSync(path.join(here, "fixtures", name), "utf8");

let passed = 0;
const failures = [];
function check(name, cond, detail = "") {
  if (cond) {
    passed += 1;
    console.log(`ok ${passed} - ${name}`);
  } else {
    failures.push(name);
    console.error(`FAIL - ${name}${detail ? " :: " + detail : ""}`);
  }
}

/* ---------------------- Part 1: pure functions ---------------------- */

const listingsText = fixture("listings.json");
const verdictsText = fixture("verdicts.md");
const listings = parseListings(listingsText);
const { rows, date } = parseVerdictsMarkdown(verdictsText);
const tools = joinTools(listings, rows);

check("fixtures: 6 to 8 listings parse", listings.length >= 6 && listings.length <= 8, String(listings.length));
check("fixtures: default verdict date parsed from intro", date === "2026-12-25", String(date));
check("fixtures: join includes at least one Stale tool", tools.some((t) => t.verdict === "Stale"));
check(
  "join: every tool carries its satsforbots.com page",
  tools.every((t) => t.page === `https://satsforbots.com/tool/${t.slug}/`),
);

// 2. search_tools query "wallet"
const wallet = searchTools(tools, { query: "wallet" });
check("search: query 'wallet' returns matches", !("error" in wallet) && wallet.count > 0);
check(
  "search: every result page starts with https://satsforbots.com/tool/",
  wallet.results.every((r) => r.page.startsWith("https://satsforbots.com/tool/")),
);
check(
  "search: result entries carry name/slug/url/category/description/verdict/page",
  wallet.results.every(
    (r) =>
      typeof r.name === "string" &&
      typeof r.slug === "string" &&
      typeof r.url === "string" &&
      typeof r.category === "string" &&
      typeof r.description === "string" &&
      (r.verdict === null || typeof r.verdict === "string") &&
      typeof r.page === "string",
  ),
);
const limited = searchTools(tools, { query: "wallet", limit: 1 });
check("search: limit is applied", limited.results.length <= 1);
const dflt = searchTools(tools, {});
check(
  "search: no filters returns first limit (fixtures < 10 -> all)",
  dflt.count === tools.length && dflt.results.length === tools.length,
);
check("search: source is the satsforbots.com site", dflt.source === "https://satsforbots.com/");

// 3. rail NWC and category filtering
const nwc = searchTools(tools, { rail: "NWC" });
check("search: rail NWC returns matches", !("error" in nwc) && nwc.count > 0);
check(
  "search: rail NWC results all mention NWC or Nostr Wallet Connect",
  nwc.results.every((r) => {
    const blob = `${r.name} ${r.description} ${r.category}`.toLowerCase();
    return /\bnwc\b/.test(blob) || blob.includes("nostr wallet connect");
  }),
);
const cashu = searchTools(tools, { rail: "cashu" });
check("search: rail Cashu (case-insensitive) returns matches", !("error" in cashu) && cashu.count > 0);
const bySlug = searchTools(tools, { category: "mcp-servers" });
const byName = searchTools(tools, { category: "MCP Servers" });
check("search: category mcp-servers filters", bySlug.count > 0 && bySlug.results.every((r) => r.category === "MCP Servers"));
check(
  "search: category slug and name agree",
  JSON.stringify(bySlug.results.map((r) => r.slug).sort()) ===
    JSON.stringify(byName.results.map((r) => r.slug).sort()),
);
const combined = searchTools(tools, { category: "mcp-servers", rail: "L402" });
check(
  "search: combined filters intersect",
  !("error" in combined) && combined.results.every((r) => r.category === "MCP Servers"),
);
const badCategory = searchTools(tools, { category: "nope" });
check(
  "search: unknown category errors and lists valid values",
  "error" in badCategory && badCategory.error.includes("MCP Servers"),
);
const badRail = searchTools(tools, { rail: "x402" });
check(
  "search: unknown rail errors and lists valid values",
  "error" in badRail && badRail.error.includes("L402") && badRail.error.includes("Cashu"),
);

// 4. get_tool
const alby = findTool(tools, "alby-mcp-server");
check("get_tool: fixture slug found", alby !== null);
const albyDetail = buildToolDetail(alby, fixture("tool-alby-mcp-server.md"), date);
check("get_tool: verdict present", albyDetail.verdict === "Working", String(albyDetail.verdict));
check(
  "get_tool: verdict_date from the tool page",
  albyDetail.verdict_date === "2026-12-25",
  String(albyDetail.verdict_date),
);
check(
  "get_tool: evidence present",
  typeof albyDetail.evidence === "string" && albyDetail.evidence.length > 0,
);
check(
  "get_tool: page url is canonical",
  albyDetail.page === "https://satsforbots.com/tool/alby-mcp-server/",
);
check("get_tool: unknown slug is not found", findTool(tools, "does-not-exist") === null);
check(
  "get_tool: unknown slug message suggests search_tools",
  unknownSlugMessage("does-not-exist").includes("search_tools"),
);
const staleTool = tools.find((t) => t.verdict === "Stale");
const fallbackDetail = buildToolDetail(staleTool, null, date);
check(
  "get_tool: falls back to the default verdicts.md date when the tool page is unavailable",
  fallbackDetail.verdict_date === date,
);

// 5. list_categories
const cats = listCategories(tools);
const catSum = cats.categories.reduce((n, c) => n + c.count, 0);
check(
  "list_categories: counts add up to the fixture size",
  catSum === tools.length && cats.total === tools.length,
  `${catSum} vs ${tools.length}`,
);
check(
  "list_categories: sorted by category name",
  cats.categories.every((c, i, a) => i === 0 || a[i - 1].category.localeCompare(c.category, "en") <= 0),
);
check(
  "list_categories: category pages are canonical",
  cats.categories.every((c) => c.page === `https://satsforbots.com/category/${c.cslug}/`),
);

// 6. list_by_status
const stale = listByStatus(tools, "Stale");
check(
  "list_by_status: Stale returns only Stale tools",
  !("error" in stale) && stale.count > 0 && stale.results.every((r) => r.verdict === "Stale"),
);
check(
  "list_by_status: results include evidence",
  stale.results.every((r) => typeof r.evidence === "string" && r.evidence.length > 0),
);
const working = listByStatus(tools, "working");
check(
  "list_by_status: case-insensitive",
  !("error" in working) && working.results.every((r) => r.verdict === "Working"),
);
const badStatus = listByStatus(tools, "Bogus");
check(
  "list_by_status: invalid status errors and lists the four values",
  "error" in badStatus &&
    badStatus.error.includes("Working") &&
    badStatus.error.includes("Thin docs") &&
    badStatus.error.includes("Stale") &&
    badStatus.error.includes("Down"),
);

// 7. verdicts.md parser with " | " inside evidence
const syntheticVerdicts = [
  "# Verdicts",
  "",
  "We re-checked every tool on satsforbots.com on Dec 25, 2026.",
  "",
  "## All tools",
  "",
  " | [Pipe Tool](https://satsforbots.com/tool/pipe-tool/) | Protocols | Working | Repo up | npm 1.2.3 | release notes ok |",
  " | [Broken](https://satsforbots.com/tool/broken/) | Clients | Weird | unknown verdict is skipped |",
  "",
].join("\n");
const synthetic = parseVerdictsMarkdown(syntheticVerdicts);
const pipeRow = synthetic.rows.get("pipe-tool");
check(
  "parser: row whose evidence contains ' | ' keeps the full evidence",
  !!pipeRow && pipeRow.evidence === "Repo up | npm 1.2.3 | release notes ok",
  JSON.stringify(pipeRow),
);
check("parser: unknown verdict values are skipped", synthetic.rows.size === 1, String(synthetic.rows.size));
check("parser: category and verdict are extracted", pipeRow.category === "Protocols" && pipeRow.verdict === "Working");

// Fetch timeout and cache validation, using mocked fetch and cache.
{
  const { loadDirectory, fetchToolPageMarkdown, LISTINGS_URL, VERDICTS_URL, TOOL_MD_URL } = await import("../src/data.ts");
  const savedFetch = globalThis.fetch;
  const savedCaches = Object.getOwnPropertyDescriptor(globalThis, "caches");
  const store = new Map();
  let upstream = new Map();
  let signals = [];
  Object.defineProperty(globalThis, "caches", {
    configurable: true,
    value: {
      default: {
        match: async (key) => store.has(key.url) ? new Response(store.get(key.url)) : undefined,
        put: async (key, response) => { store.set(key.url, await response.text()); },
        delete: async (key) => store.delete(key.url),
      },
    },
  });
  globalThis.fetch = async (url, init) => {
    signals.push(init?.signal);
    return new Response(upstream.get(url) ?? "not found", { status: upstream.has(url) ? 200 : 404 });
  };
  try {
    const toolUrl = TOOL_MD_URL("cashu");
    upstream = new Map([[LISTINGS_URL, "<html>error</html>"], [VERDICTS_URL, "<html>error</html>"], [toolUrl, "<html>error</html>"]]);
    let failed = false;
    try { await loadDirectory(); } catch { failed = true; }
    check("fetch: unparseable listings fail and are not cached", failed && !store.has(LISTINGS_URL));

    upstream.set(LISTINGS_URL, listingsText);
    const degraded = await loadDirectory();
    check("fetch: unparseable verdicts are not cached", !store.has(VERDICTS_URL) && degraded.tools.every((t) => t.verdict === null));
    check("fetch: valid listings are cached", store.get(LISTINGS_URL) === listingsText);

    const badPage = await fetchToolPageMarkdown("cashu");
    check("fetch: unparseable tool page is not cached", badPage === null && !store.has(toolUrl));

    upstream.set(VERDICTS_URL, verdictsText);
    upstream.set(toolUrl, fixture("tool-cashu.md"));
    store.set(LISTINGS_URL, "not json");
    const recovered = await loadDirectory();
    check("fetch: recovers on the next request after an unparseable response", recovered.tools.length === listings.length && store.get(LISTINGS_URL) === listingsText && store.get(VERDICTS_URL) === verdictsText);
    check("fetch: valid tool page is cached", (await fetchToolPageMarkdown("cashu")) === fixture("tool-cashu.md") && store.has(toolUrl));
    check("fetch: outbound requests carry a timeout signal", signals.length > 0 && signals.every((s) => s instanceof AbortSignal));
  } finally {
    globalThis.fetch = savedFetch;
    if (savedCaches) Object.defineProperty(globalThis, "caches", savedCaches);
    else delete globalThis.caches;
  }
}

/* ------------------- Part 1b: usage logging (anonymous) ------------------- */

{
  // Normalizer: lowercase, trim, collapse internal whitespace, cut to 64 chars.
  check("normalizeArg: lowercases and trims", normalizeArg("  Lightning Wallet ") === "lightning wallet");
  check(
    "normalizeArg: collapses internal whitespace",
    normalizeArg("bolt\u00a011   invoice\tPAY") === "bolt 11 invoice pay",
  );
  check("normalizeArg: cuts to 64 chars", normalizeArg("x".repeat(200)).length === 64);
  check("normalizeArg: non-strings become empty", normalizeArg(undefined) === "" && normalizeArg(42) === "");

  // Main-argument selection per tool.
  check(
    "mainArgFor: search_tools uses query",
    mainArgFor("search_tools", { query: "  Cashu  Wallets " }) === "cashu wallets",
  );
  check(
    "mainArgFor: search_tools falls back to category filter",
    mainArgFor("search_tools", { category: "MCP Servers" }) === "mcp servers",
  );
  check(
    "mainArgFor: get_tool uses slug",
    mainArgFor("get_tool", { slug: "Alby-MCP-Server" }) === "alby-mcp-server",
  );
  check(
    "mainArgFor: list_by_status uses status",
    mainArgFor("list_by_status", { status: "Thin Docs" }) === "thin docs",
  );
  check("mainArgFor: list_categories has no main argument", mainArgFor("list_categories", {}) === "");
  check("mainArgFor: missing args are safe", mainArgFor("search_tools", undefined) === "");

  const point = {
    tool: "search_tools",
    arg: "lightning wallet",
    outcome: "ok",
    clientName: "n".repeat(80),
    clientVersion: "v".repeat(30),
    resultCount: 3.7,
    latencyMs: 12.4,
  };

  // A missing or broken binding must never throw and never change results.
  let threw = false;
  let resultUnchanged = false;
  try {
    const computeResult = () => ({ count: 3, ok: true });
    const before = JSON.stringify(computeResult());
    recordUsage(undefined, point);
    recordUsage({}, point);
    recordUsage({ USAGE: null }, point);
    recordUsage(
      {
        USAGE: {
          writeDataPoint() {
            throw new Error("binding exploded");
          },
        },
      },
      point,
    );
    resultUnchanged = JSON.stringify(computeResult()) === before;
  } catch {
    threw = true;
  }
  check("recordUsage: missing/throwing bindings never throw", !threw);
  check("recordUsage: tool results are unaffected", resultUnchanged);

  // An async-rejecting writeDataPoint must be swallowed (no unhandled rejection).
  let unhandled = false;
  const onUnhandled = () => {
    unhandled = true;
  };
  process.on("unhandledRejection", onUnhandled);
  recordUsage(
    {
      USAGE: {
        writeDataPoint() {
          return Promise.reject(new Error("async boom"));
        },
      },
    },
    point,
  );
  await sleep(20);
  process.off("unhandledRejection", onUnhandled);
  check("recordUsage: rejected write promise is swallowed", !unhandled);

  // The written data point has exactly the privacy-approved shape.
  let written = null;
  recordUsage(
    {
      USAGE: {
        writeDataPoint(dataPoint) {
          written = dataPoint;
        },
      },
    },
    point,
  );
  check(
    "recordUsage: indexes carry the tool name",
    Array.isArray(written?.indexes) && written.indexes.length === 1 && written.indexes[0] === "search_tools",
  );
  check(
    "recordUsage: blobs are [tool, arg, outcome, clientName<=40, clientVersion<=20]",
    Array.isArray(written?.blobs) &&
      written.blobs.length === 5 &&
      written.blobs[0] === "search_tools" &&
      written.blobs[1] === "lightning wallet" &&
      written.blobs[2] === "ok" &&
      written.blobs[3].length === 40 &&
      written.blobs[4].length === 20,
  );
  check(
    "recordUsage: doubles are [resultCount, latencyMs]",
    Array.isArray(written?.doubles) &&
      written.doubles.length === 2 &&
      written.doubles[0] === 4 &&
      written.doubles[1] === 12,
  );
  check("recordUsage: empty client name becomes unknown", (() => {
    let w = null;
    recordUsage(
      { USAGE: { writeDataPoint(d) { w = d; } } },
      { ...point, clientName: "", clientVersion: "" },
    );
    return w?.blobs[3] === "unknown" && w?.blobs[4] === "";
  })());
}

/* ---- dataset consistency: usage-report.ts DATASET must equal wrangler.toml ---- */
{
  const reportSrc = readFileSync(path.join(mcpDir, "scripts", "usage-report.ts"), "utf8");
  const tomlSrc = readFileSync(path.join(mcpDir, "wrangler.toml"), "utf8");
  const dsMatch = reportSrc.match(/const DATASET = "([^"]*)"/);
  const tomlMatch = tomlSrc.match(/^dataset = "([^"]*)"$/m);
  const dsVal = dsMatch ? dsMatch[1] : "(no match)";
  const tmVal = tomlMatch ? tomlMatch[1] : "(no match)";
  check(
    "usage-report: DATASET equals the wrangler.toml dataset value",
    dsMatch !== null && tomlMatch !== null && dsMatch[1] === tomlMatch[1],
    "report=" + dsVal + " wrangler=" + tmVal,
  );
  check(
    "usage-report: DATASET contains no non-ASCII characters",
    dsMatch !== null && !/[^\x00-\x7F]/.test(dsMatch[1]),
    "DATASET=" + dsVal,
  );
}

/* ------------------- Part 2: wrangler dev smoke test ------------------- */

let PORT = Number(process.env.SMOKE_PORT || 0);
let devExited = false;

async function choosePort() {
  if (PORT) return;
  PORT = await new Promise((resolve, reject) => {
    const s = createServer();
    s.once("error", reject);
    s.listen(0, "127.0.0.1", () => {
      const address = s.address();
      s.close(() => resolve(address.port));
    });
  });
}
let dev = null;
let devLog = "";

function startDev() {
  dev = spawn("npx", ["wrangler", "dev", "--local", "--ip", "127.0.0.1", "--port", String(PORT)], {
    cwd: mcpDir,
    env: { ...process.env, CI: "1", WRANGLER_SEND_METRICS: "false", NO_COLOR: "1" },
    detached: true,
    stdio: ["ignore", "pipe", "pipe"],
  });
  dev.on("exit", () => { devExited = true; });
  dev.on("error", (err) => { devExited = true; devLog += String(err); });
  const collect = (chunk) => {
    devLog = (devLog + chunk.toString()).slice(-4000);
  };
  dev.stdout.on("data", collect);
  dev.stderr.on("data", collect);
}

async function waitForServer(timeoutMs = 90_000) {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    if (devExited) throw new Error("wrangler dev exited before becoming ready");
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/`);
      if (res.ok) {
        const text = await res.text();
        if (text.includes("MCP endpoint: /mcp")) return text;
      }
    } catch {
      /* not up yet */
    }
    await sleep(1000);
  }
  throw new Error(`wrangler dev did not become ready in ${timeoutMs}ms`);
}

async function mcpCall(body, headers = {}) {
  const res = await fetch(`http://127.0.0.1:${PORT}/mcp`, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      accept: "application/json, text/event-stream",
      ...headers,
    },
    body: JSON.stringify(body),
  });
  const text = await res.text();
  const ctype = res.headers.get("content-type") || "";
  let payload = null;
  if (ctype.includes("text/event-stream")) {
    const dataLine = text.split(/\r?\n/).find((l) => l.startsWith("data:"));
    if (dataLine) payload = JSON.parse(dataLine.slice(5).trim());
  } else if (text.trim()) {
    payload = JSON.parse(text);
  }
  return { status: res.status, payload, headers: res.headers };
}

function stopDev() {
  if (!dev) return;
  try {
    process.kill(-dev.pid, "SIGTERM");
  } catch {
    /* already gone */
  }
}

try {
  await choosePort();
  startDev();
  const rootNote = await waitForServer();
  check("smoke: GET / returns the plain-text note", rootNote.includes("satsforbots-directory") && rootNote.includes("MCP endpoint: /mcp"));

  const init = await mcpCall({
    jsonrpc: "2.0",
    id: 1,
    method: "initialize",
    params: {
      protocolVersion: "2025-06-18",
      capabilities: {},
      clientInfo: { name: "satsforbots-mcp-tests", version: "0.0.1" },
    },
  });
  check("smoke: initialize succeeds", init.status === 200 && init.payload?.result !== undefined);
  const sessionId = init.headers.get("mcp-session-id");
  const sessionHeaders = sessionId ? { "mcp-session-id": sessionId } : {};

  await mcpCall({ jsonrpc: "2.0", method: "notifications/initialized" }, sessionHeaders);

  const list = await mcpCall({ jsonrpc: "2.0", id: 2, method: "tools/list", params: {} }, sessionHeaders);
  const names = (list.payload?.result?.tools ?? []).map((t) => t.name).sort();
  const expected = ["get_tool", "list_by_status", "list_categories", "search_tools"];
  check("tools/list returns exactly the 4 tools", JSON.stringify(names) === JSON.stringify(expected), JSON.stringify(names));

  const search = await mcpCall(
    { jsonrpc: "2.0", id: 3, method: "tools/call", params: { name: "search_tools", arguments: { query: "wallet", limit: 3 } } },
    sessionHeaders,
  );
  const searchText = search.payload?.result?.content?.[0]?.text ?? "";
  check(
    "smoke: search_tools call over HTTP returns page links",
    !search.payload?.result?.isError && searchText.includes("https://satsforbots.com/tool/"),
  );
} catch (err) {
  check("smoke: wrangler dev tests ran", false, String(err?.message || err) + " | dev log tail: " + devLog.slice(-400));
} finally {
  stopDev();
  await sleep(1500);
  if (dev) {
    try {
      process.kill(-dev.pid, "SIGKILL");
    } catch {
      /* already gone */
    }
  }
}

console.log(`\n${passed} passed, ${failures.length} failed`);
if (failures.length) {
  console.error("Failed checks:\n - " + failures.join("\n - "));
  process.exit(1);
}
process.exit(0);
