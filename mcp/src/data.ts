/**
 * Data access and pure logic for the satsforbots-directory MCP server.
 *
 * Pure functions (parsing, joining, search, filters) never touch the network and
 * are unit-tested directly with fixtures. Network access is isolated in
 * `fetchCachedText`, `loadDirectory` and `fetchToolPageMarkdown`, all of which
 * use the Workers Cache API with a 1 hour TTL keyed by source URL.
 *
 * This file must stay compatible with Node's type stripping (used by the test
 * script): no enums, no namespaces, no parameter properties.
 */

export const SITE_URL = "https://satsforbots.com/";
export const LISTINGS_URL = "https://satsforbots.com/listings.json";
export const VERDICTS_URL = "https://satsforbots.com/verdicts.md";
export const CACHE_TTL_SECONDS = 3600;

export const TOOL_PAGE_URL = (slug: string): string => `https://satsforbots.com/tool/${slug}/`;
export const TOOL_MD_URL = (slug: string): string => `https://satsforbots.com/tool/${slug}.md`;
export const CATEGORY_PAGE_URL = (cslug: string): string => `https://satsforbots.com/category/${cslug}/`;

export const RAILS = ["L402", "NWC", "Cashu", "Lightning"];
export const STATUSES = ["Working", "Thin docs", "Stale", "Down"];

export const DATA_UNAVAILABLE =
  "The satsforbots.com data is temporarily unavailable. Please try again later.";

export const unknownSlugMessage = (slug: string): string =>
  `Tool slug "${slug}" was not found in the satsforbots.com directory. Use search_tools to find available tools.`;

export interface Listing {
  name: string;
  url: string;
  category: string;
  description: string;
  slug: string;
  cslug: string;
  logo: string;
}

export interface VerdictRow {
  category: string;
  verdict: string;
  evidence: string;
}

export interface Tool {
  name: string;
  slug: string;
  url: string;
  category: string;
  cslug: string;
  description: string;
  verdict: string | null;
  evidence: string | null;
  page: string;
}

export interface ToolSummary {
  name: string;
  slug: string;
  url: string;
  category: string;
  description: string;
  verdict: string | null;
  page: string;
}

export interface ToolDetail extends ToolSummary {
  verdict_date: string | null;
  evidence: string | null;
}

export interface CategorySummary {
  category: string;
  cslug: string;
  count: number;
  page: string;
}

export interface SearchOptions {
  query?: string;
  category?: string;
  rail?: string;
  limit?: number;
}

const MONTHS: Record<string, string> = {
  Jan: "01", Feb: "02", Mar: "03", Apr: "04", May: "05", Jun: "06",
  Jul: "07", Aug: "08", Sep: "09", Oct: "10", Nov: "11", Dec: "12",
};

/** Parse listings.json into Listing objects. Throws when it is unusable. */
export function parseListings(text: string): Listing[] {
  const parsed: unknown = JSON.parse(text);
  if (!Array.isArray(parsed)) {
    throw new Error("listings.json is not an array");
  }
  const out: Listing[] = [];
  for (const item of parsed) {
    if (typeof item !== "object" || item === null) continue;
    const rec = item as Record<string, unknown>;
    if (
      typeof rec.name === "string" &&
      typeof rec.slug === "string" &&
      typeof rec.url === "string" &&
      typeof rec.category === "string" &&
      typeof rec.description === "string"
    ) {
      out.push({
        name: rec.name,
        url: rec.url,
        category: rec.category,
        description: rec.description,
        slug: rec.slug,
        cslug: typeof rec.cslug === "string" ? rec.cslug : "",
        logo: typeof rec.logo === "string" ? rec.logo : "",
      });
    }
  }
  if (out.length === 0) {
    throw new Error("listings.json contained no usable entries");
  }
  return out;
}

/**
 * Parse verdicts.md. Returns the row map (keyed by slug) and the default
 * verdict date from the intro line ("We re-checked every tool on
 * satsforbots.com on Dec 25, 2026.").
 *
 * Rows live under "## All tools" and look like:
 *   ` | [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) | MCP Servers | Working | Repo up; ...`
 * Evidence may itself contain " | ", so each row is split into at most 4 parts:
 * link, category, verdict, evidence (everything after the third separator).
 */
export function parseVerdictsMarkdown(text: string): { rows: Map<string, VerdictRow>; date: string | null } {
  const rows = new Map<string, VerdictRow>();
  let date: string | null = null;

  const dateMatch = text.match(
    /We re-checked every tool on satsforbots\.com on ([A-Z][a-z]{2}) (\d{1,2}), (\d{4})/,
  );
  if (dateMatch) {
    const mm = MONTHS[dateMatch[1]];
    if (mm) {
      date = `${dateMatch[3]}-${mm}-${dateMatch[2].padStart(2, "0")}`;
    }
  }

  let inAllTools = false;
  for (const rawLine of text.split("\n")) {
    const line = rawLine.trim();
    if (/^##\s+All tools\s*$/.test(line)) {
      inAllTools = true;
      continue;
    }
    if (inAllTools && /^##\s+/.test(line)) {
      inAllTools = false;
      continue;
    }
    if (!inAllTools || !line.startsWith("|")) continue;

    const parts = (line.endsWith("|") ? line.slice(0, -1).trimEnd() : line).split("|");
    if (parts.length < 4) continue;
    const linkPart = parts[1];
    const slugMatch = linkPart.match(/\/tool\/([^/)\s]+)\//);
    if (!slugMatch) continue;
    const category = parts[2].trim();
    const verdict = parts[3].trim();
    const evidence = parts.slice(4).join("|").trim();
    if (!STATUSES.includes(verdict)) continue;
    rows.set(slugMatch[1], { category, verdict, evidence });
  }

  return { rows, date };
}

/** Parse the ` | Last verified | YYYY-MM-DD` line from a tool page markdown. */
export function parseToolPageDate(text: string): string | null {
  const m = text.match(/\|\s*Last verified\s*\|\s*(\d{4}-\d{2}-\d{2})/);
  return m ? m[1] : null;
}

/** Join listings with verdict rows by slug. Missing verdicts become null. */
export function joinTools(listings: Listing[], verdicts: Map<string, VerdictRow>): Tool[] {
  return listings.map((l) => {
    const v = verdicts.get(l.slug) ?? null;
    return {
      name: l.name,
      slug: l.slug,
      url: l.url,
      category: l.category,
      cslug: l.cslug,
      description: l.description,
      verdict: v ? v.verdict : null,
      evidence: v ? v.evidence : null,
      page: TOOL_PAGE_URL(l.slug),
    };
  });
}

export function summarizeTool(t: Tool): ToolSummary {
  return {
    name: t.name,
    slug: t.slug,
    url: t.url,
    category: t.category,
    description: t.description,
    verdict: t.verdict,
    page: t.page,
  };
}

/** Normalize a slug for lookup ("/alby-mcp-server/" -> "alby-mcp-server"). */
export function normalizeSlug(input: string): string {
  return input.trim().replace(/^\/+|\/+$/g, "");
}

export function findTool(tools: Tool[], slugInput: string): Tool | null {
  const slug = normalizeSlug(slugInput);
  return tools.find((t) => t.slug === slug) ?? null;
}

export function categoryMatches(t: Tool, categoryInput: string): boolean {
  const input = categoryInput.trim().toLowerCase();
  const name = t.category.trim().toLowerCase();
  return input === name || input === name.replace(/\s+/g, "-") || input === t.cslug.trim().toLowerCase();
}

export function railMatches(t: Tool, railInput: string): boolean {
  const blob = `${t.name} ${t.description} ${t.category}`.toLowerCase();
  switch (railInput.trim().toLowerCase()) {
    case "l402":
      return blob.includes("l402");
    case "nwc":
      return /\bnwc\b/.test(blob) || blob.includes("nostr wallet connect");
    case "cashu":
      return blob.includes("cashu");
    case "lightning":
      return (
        blob.includes("lightning") ||
        /\bsats?\b/.test(blob) ||
        blob.includes("bolt11") ||
        blob.includes("bolt 11") ||
        /\bln\b/.test(blob)
      );
    default:
      return false;
  }
}

export function clampLimit(limit: number | undefined): number {
  if (typeof limit !== "number" || !Number.isFinite(limit)) return 10;
  const n = Math.floor(limit);
  if (n < 1) return 1;
  if (n > 50) return 50;
  return n;
}

export function listCategories(tools: Tool[]): { categories: CategorySummary[]; total: number } {
  const byName = new Map<string, CategorySummary>();
  for (const t of tools) {
    const existing = byName.get(t.category);
    if (existing) {
      existing.count += 1;
    } else {
      byName.set(t.category, {
        category: t.category,
        cslug: t.cslug,
        count: 1,
        page: CATEGORY_PAGE_URL(t.cslug),
      });
    }
  }
  const categories = [...byName.values()].sort((a, b) => a.category.localeCompare(b.category, "en"));
  return { categories, total: tools.length };
}

export function searchTools(
  tools: Tool[],
  opts: SearchOptions,
): { count: number; results: ToolSummary[]; source: string } | { error: string } {
  const railInput = (opts.rail ?? "").trim();
  if (railInput) {
    const validRail = RAILS.find((r) => r.toLowerCase() === railInput.toLowerCase());
    if (!validRail) {
      return { error: `Unknown rail "${railInput}". Valid rails: ${RAILS.join(", ")}.` };
    }
  }

  const categoryInput = (opts.category ?? "").trim();
  if (categoryInput) {
    const known = listCategories(tools).categories;
    const hit = known.find(
      (c) =>
        c.category.toLowerCase() === categoryInput.toLowerCase() ||
        c.cslug.toLowerCase() === categoryInput.toLowerCase() ||
        c.category.toLowerCase().replace(/\s+/g, "-") === categoryInput.toLowerCase(),
    );
    if (!hit) {
      const valid = known.map((c) => `${c.category} (${c.cslug})`).join(", ");
      return { error: `Unknown category "${categoryInput}". Valid categories: ${valid}.` };
    }
  }

  const words = (opts.query ?? "").toLowerCase().split(/\s+/).filter(Boolean);
  const matches = tools.filter((t) => {
    const blob = `${t.name} ${t.description} ${t.category} ${t.url}`.toLowerCase();
    if (!words.every((w) => blob.includes(w))) return false;
    if (categoryInput && !categoryMatches(t, categoryInput)) return false;
    if (railInput && !railMatches(t, railInput)) return false;
    return true;
  });

  const limit = clampLimit(opts.limit);
  return {
    count: matches.length,
    results: matches.slice(0, limit).map(summarizeTool),
    source: SITE_URL,
  };
}

export function listByStatus(
  tools: Tool[],
  statusInput: string,
):
  | { status: string; count: number; results: (ToolSummary & { evidence: string | null })[] }
  | { error: string } {
  const wanted = (statusInput ?? "").trim().toLowerCase();
  const valid = STATUSES.find((s) => s.toLowerCase() === wanted);
  if (!valid) {
    return { error: `Unknown status "${statusInput}". Valid values: ${STATUSES.join(", ")}.` };
  }
  const matches = tools.filter((t) => (t.verdict ?? "").toLowerCase() === wanted);
  return {
    status: valid,
    count: matches.length,
    results: matches.map((t) => ({ ...summarizeTool(t), evidence: t.evidence })),
  };
}

export function buildToolDetail(
  tool: Tool,
  toolPageMarkdown: string | null,
  fallbackDate: string | null,
): ToolDetail {
  const fromPage = toolPageMarkdown ? parseToolPageDate(toolPageMarkdown) : null;
  const verdictDate = tool.verdict ? (fromPage ?? fallbackDate) : null;
  return {
    ...summarizeTool(tool),
    verdict_date: verdictDate,
    evidence: tool.evidence,
  };
}

/* ------------------------------------------------------------------ */
/* Network layer (Workers cache and fetch).                          */
/* ------------------------------------------------------------------ */

async function fetchCachedText<T>(url: string, parse: (text: string) => T): Promise<T> {
  const cache = caches.default;
  const key = new Request(url, { method: "GET" });
  const hit = await cache.match(key);
  if (hit) {
    const cached = await hit.text();
    try {
      return parse(cached);
    } catch {
      await cache.delete(key);
    }
  }
  const res = await fetch(url, {
    headers: { accept: "text/markdown, text/plain, application/json, */*" },
    signal: AbortSignal.timeout(10000),
  });
  if (!res.ok) {
    throw new Error(`upstream ${res.status} for ${url}`);
  }
  const text = await res.text();
  // Validate before caching so an unparseable response cannot persist for an hour.
  const parsed = parse(text);
  const toCache = new Response(text, {
    headers: {
      "content-type": "text/plain; charset=utf-8",
      "cache-control": `max-age=${CACHE_TTL_SECONDS}`,
    },
  });
  await cache.put(key, toCache);
  return parsed;
}

/** Load listings + verdicts. Throws only when listings are unavailable. */
export async function loadDirectory(): Promise<{ tools: Tool[]; date: string | null }> {
  const listings = await fetchCachedText(LISTINGS_URL, parseListings);

  let rows = new Map<string, VerdictRow>();
  let date: string | null = null;
  try {
    const parsed = await fetchCachedText(VERDICTS_URL, (text) => {
      const verdicts = parseVerdictsMarkdown(text);
      if (verdicts.rows.size === 0) {
        throw new Error("verdicts.md contained no usable entries");
      }
      return verdicts;
    });
    rows = parsed.rows;
    date = parsed.date;
  } catch {
    // Verdict data unavailable: still serve tools, with verdict fields null.
  }

  return { tools: joinTools(listings, rows), date };
}

/** Tool page markdown for get_tool; null when it cannot be fetched. */
export async function fetchToolPageMarkdown(slug: string): Promise<string | null> {
  try {
    if (!/^[A-Za-z0-9_-]+$/.test(slug)) return null;
    return await fetchCachedText(TOOL_MD_URL(slug), (text) => {
      if (parseToolPageDate(text) === null) {
        throw new Error("tool page markdown contained no verification date");
      }
      return text;
    });
  } catch {
    return null;
  }
}
