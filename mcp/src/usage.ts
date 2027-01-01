/**
 * Anonymous usage logging for the satsforbots-directory MCP server.
 *
 * One data point per tool call (success or error) goes to the Cloudflare
 * Workers Analytics Engine dataset bound as `USAGE` in wrangler.toml.
 *
 * Privacy rules (hard): record ONLY the fields below. Never record IP
 * addresses, CF-Connecting-IP, user-agent strings, headers, cookies,
 * geolocation, session ids or full request bodies.
 *
 * Logging must never break a tool call: a missing binding (local dev, tests)
 * or a throwing writeDataPoint is swallowed silently, and nothing extra is
 * awaited on the request path (the write is fire-and-forget).
 */

export const MAIN_ARG_MAX_CHARS = 64;
export const CLIENT_NAME_MAX_CHARS = 40;
export const CLIENT_VERSION_MAX_CHARS = 20;

export type UsageOutcome = "ok" | "empty" | "error";

export interface UsagePoint {
  /** Tool name: one of search_tools, get_tool, list_categories, list_by_status. */
  tool: string;
  /** Main argument, raw here; normalized and length-cut by recordUsage. */
  arg: string;
  /** ok, empty (zero results / unknown slug) or error. */
  outcome: UsageOutcome;
  /** MCP client name from initialize clientInfo.name if available; may be empty. */
  clientName: string;
  /** MCP client version from clientInfo.version if available; may be empty. */
  clientVersion: string;
  /** Number of items returned (0 for errors and unknown slugs). */
  resultCount: number;
  /** Wall-clock milliseconds the tool handler took. */
  latencyMs: number;
}

/**
 * Normalize a main argument: lowercase, trimmed, internal whitespace
 * collapsed, cut to MAIN_ARG_MAX_CHARS. Non-string input becomes "".
 */
export function normalizeArg(value: unknown): string {
  if (typeof value !== "string") return "";
  return value.toLowerCase().trim().replace(/\s+/g, " ").slice(0, MAIN_ARG_MAX_CHARS);
}

/** Cut a string to at most `max` characters ("" stays ""). */
function cut(value: string, max: number): string {
  return typeof value === "string" ? value.slice(0, max) : "";
}

/**
 * The main argument for a tool call, normalized:
 * - search_tools: `query`, falling back to the `category` filter if given, else ""
 * - get_tool: `slug`
 * - list_by_status: `status`
 * - list_categories (and anything unknown): ""
 */
export function mainArgFor(
  tool: string,
  args:
    | { query?: unknown; slug?: unknown; status?: unknown; category?: unknown }
    | undefined,
): string {
  switch (tool) {
    case "search_tools": {
      const query = normalizeArg(args?.query);
      return query || normalizeArg(args?.category);
    }
    case "get_tool":
      return normalizeArg(args?.slug);
    case "list_by_status":
      return normalizeArg(args?.status);
    default:
      return "";
  }
}

interface AnalyticsEngineDatasetLike {
  writeDataPoint(point: {
    indexes: string[];
    blobs: string[];
    doubles: number[];
  }): Promise<void> | void;
}

/**
 * Write one usage data point. Never throws, never blocks: a missing or
 * broken binding, or a writeDataPoint that throws (synchronously or via a
 * rejected promise), is swallowed. Returns undefined always.
 */
export function recordUsage(env: unknown, point: UsagePoint): void {
  try {
    if (!env || typeof env !== "object") return;
    const usage = (env as { USAGE?: unknown }).USAGE;
    if (!usage || typeof usage !== "object") return;
    const write = (usage as AnalyticsEngineDatasetLike).writeDataPoint;
    if (typeof write !== "function") return;

    const outcome: UsageOutcome =
      point.outcome === "ok" || point.outcome === "empty" || point.outcome === "error"
        ? point.outcome
        : "error";
    const clientName =
      typeof point.clientName === "string" && point.clientName.trim()
        ? cut(point.clientName.trim(), CLIENT_NAME_MAX_CHARS)
        : "unknown";
    const clientVersion =
      typeof point.clientVersion === "string"
        ? cut(point.clientVersion.trim(), CLIENT_VERSION_MAX_CHARS)
        : "";
    const resultCount =
      typeof point.resultCount === "number" && Number.isFinite(point.resultCount)
        ? Math.max(0, Math.round(point.resultCount))
        : 0;
    const latencyMs =
      typeof point.latencyMs === "number" && Number.isFinite(point.latencyMs)
        ? Math.max(0, Math.round(point.latencyMs))
        : 0;

    const result: unknown = write.call(usage as AnalyticsEngineDatasetLike, {
      indexes: [cut(String(point.tool ?? ""), 32)],
      blobs: [
        cut(String(point.tool ?? ""), 32), // blob1: tool name
        normalizeArg(point.arg), //          blob2: normalized main argument
        outcome, //                          blob3: outcome
        clientName, //                       blob4: MCP client name
        clientVersion, //                     blob5: MCP client version
      ],
      doubles: [resultCount, latencyMs],
    });
    // Fire-and-forget: swallow async rejections too, never await on the path.
    if (result && typeof (result as { catch?: unknown }).catch === "function") {
      (result as Promise<void>).catch(() => {});
    }
  } catch {
    // Logging must never break a tool call.
  }
}