#!/usr/bin/env -S npx tsx
/**
 * Usage report for the satsforbots-directory MCP server.
 *
 * Queries the Cloudflare Workers Analytics Engine SQL API for the
 * `satsforbots_mcp_usage` dataset (written by src/usage.ts) and prints:
 *   1. calls per tool per day
 *   2. top 25 search queries (with counts)
 *   3. top 25 searches that returned nothing (outcome "empty") — the scouting list
 *   4. top get_tool slugs
 *   5. MCP clients by name
 *
 * Run:
 *   CLOUDFLARE_ACCOUNT_ID=*** CLOUDFLARE_API_TOKEN=*** npx tsx scripts/usage-report.ts --days 7
 *
 * Both credentials are read from the environment ONLY and are never printed,
 * logged or committed. Counts use _sample_interval weighting
 * (SUM(_sample_interval)) because Analytics Engine samples data points.
 */

const DATASET = "satsforbots_mcp_usage";
const API_BASE = "https://api.cloudflare.com/client/v4/accounts";

interface SqlRow {
  [column: string]: string | number | null;
}

function fail(message: string): never {
  console.error(`usage-report: ${message}`);
  process.exit(1);
}

function parseDays(argv: string[]): number {
  const i = argv.indexOf("--days");
  if (i === -1) return 7;
  const raw = argv[i + 1];
  if (raw === undefined || !/^\d{1,3}$/.test(raw)) {
    fail(`--days needs an integer between 1 and 365 (got "${raw ?? ""}")`);
  }
  const n = Number(raw);
  if (n < 1 || n > 365) fail(`--days must be between 1 and 365 (got ${n})`);
  return n;
}

async function runSql(sql: string, accountId: string, token: string): Promise<SqlRow[]> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}/${accountId}/analytics_engine/sql`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${token}`,
        "content-type": "text/plain; charset=utf-8",
      },
      body: `${sql} FORMAT JSON`,
    });
  } catch {
    throw new Error("could not reach the Analytics Engine SQL API (network error)");
  }
  if (!res.ok) {
    // Surface only the API's own error messages; never echo the URL (it
    // contains the account id) or any credential material.
    let detail = "";
    try {
      const body = (await res.json()) as { errors?: { message?: string }[] };
      detail = (body.errors ?? [])
        .map((e) => e.message ?? "")
        .filter(Boolean)
        .join("; ");
    } catch {
      /* non-JSON error body: status only */
    }
    throw new Error(`Analytics Engine SQL API returned HTTP ${res.status}${detail ? `: ${detail}` : ""}`);
  }
  const json = (await res.json()) as { data?: unknown };
  if (!Array.isArray(json.data)) {
    throw new Error("unexpected response shape from the Analytics Engine SQL API");
  }
  return json.data as SqlRow[];
}

function fmt(value: string | number | null | undefined): string {
  if (value === null || value === undefined) return "-";
  if (typeof value === "number") return Number.isInteger(value) ? String(value) : value.toFixed(2);
  return String(value);
}

function printTable(title: string, rows: SqlRow[], columns: string[]): void {
  console.log(`\n== ${title} ==`);
  if (rows.length === 0) {
    console.log("(no rows)");
    return;
  }
  const widths = columns.map((c) =>
    Math.max(c.length, ...rows.map((r) => fmt(r[c]).length)),
  );
  console.log(columns.map((c, i) => c.padEnd(widths[i])).join("  "));
  for (const row of rows) {
    console.log(columns.map((c, i) => fmt(row[c]).padEnd(widths[i])).join("  "));
  }
}

async function main(): Promise<void> {
  const days = parseDays(process.argv.slice(2));
  const accountId = process.env.CLOUDFLARE_ACCOUNT_ID?.trim() ?? "";
  const token = process.env.CLOUDFLARE_API_TOKEN?.trim() ?? "";
  if (!accountId || !token) {
    fail("set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN in the environment (they are never printed)");
  }

  console.log(`satsforbots MCP usage — dataset ${DATASET}, last ${days} day(s)`);
  console.log("Counts are _sample_interval-weighted (SUM(_sample_interval)).");

  const interval = `NOW() - INTERVAL '${days}' DAY`;

  const perDay = await runSql(
    `SELECT formatDateTime(timestamp, '%Y-%m-%d') AS day, index1 AS tool, ` +
      `SUM(_sample_interval) AS calls ` +
      `FROM ${DATASET} WHERE timestamp > ${interval} ` +
      `GROUP BY day, tool ORDER BY day ASC, calls DESC`,
    accountId,
    token,
  );
  printTable("Calls per tool per day", perDay, ["day", "tool", "calls"]);

  const topQueries = await runSql(
    `SELECT blob2 AS query, SUM(_sample_interval) AS calls ` +
      `FROM ${DATASET} WHERE index1 = 'search_tools' AND blob2 != '' ` +
      `GROUP BY query ORDER BY calls DESC LIMIT 25`,
    accountId,
    token,
  );
  printTable("Top 25 search queries", topQueries, ["query", "calls"]);

  const emptyQueries = await runSql(
    `SELECT blob2 AS query, SUM(_sample_interval) AS calls ` +
      `FROM ${DATASET} WHERE index1 = 'search_tools' AND blob3 = 'empty' AND blob2 != '' ` +
      `GROUP BY query ORDER BY calls DESC LIMIT 25`,
    accountId,
    token,
  );
  printTable("Top 25 searches with no results (outcome=empty) — scouting list", emptyQueries, [
    "query",
    "calls",
  ]);

  const topSlugs = await runSql(
    `SELECT blob2 AS slug, SUM(_sample_interval) AS calls ` +
      `FROM ${DATASET} WHERE index1 = 'get_tool' AND blob2 != '' ` +
      `GROUP BY slug ORDER BY calls DESC LIMIT 25`,
    accountId,
    token,
  );
  printTable("Top get_tool slugs", topSlugs, ["slug", "calls"]);

  const clients = await runSql(
    `SELECT blob4 AS client, SUM(_sample_interval) AS calls ` +
      `FROM ${DATASET} GROUP BY client ORDER BY calls DESC LIMIT 50`,
    accountId,
    token,
  );
  printTable("Clients by name", clients, ["client", "calls"]);
}

main().catch((err: unknown) => {
  fail(err instanceof Error ? err.message : String(err));
});