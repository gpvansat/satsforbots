/**
 * satsforbots-directory: remote MCP server (Streamable HTTP, endpoint /mcp).
 *
 * Read-only. No authentication, no payments, no user data, no writes, no
 * cookies, no caller logging. It only reads public satsforbots.com data.
 */
import { McpServer } from "@modelcontextprotocol/server";
import { createMcpHandler } from "agents/mcp/server";
import { z } from "zod";
import {
  buildToolDetail,
  DATA_UNAVAILABLE,
  fetchToolPageMarkdown,
  findTool,
  listByStatus,
  listCategories,
  loadDirectory,
  searchTools,
  unknownSlugMessage,
} from "./data";
import { mainArgFor, recordUsage, type UsageOutcome } from "./usage";

const SERVER_NAME = "satsforbots-directory";
const SERVER_VERSION = "0.1.0";
const SITE_URL = "https://satsforbots.com/";

const READ_ONLY_ANNOTATIONS = {
  readOnlyHint: true,
  destructiveHint: false,
  idempotentHint: true,
  openWorldHint: false,
};

function jsonResult(payload: Record<string, unknown>) {
  return {
    content: [{ type: "text" as const, text: JSON.stringify(payload, null, 2) }],
    structuredContent: payload,
  };
}

function errorResult(message: string) {
  return {
    content: [{ type: "text" as const, text: message }],
    isError: true,
  };
}

function createServer() {
  const server = new McpServer(
    {
      name: SERVER_NAME,
      version: SERVER_VERSION,
      title: "satsforbots.com directory",
      websiteUrl: SITE_URL,
      description: "Read-only directory of Lightning tools for AI agents, from satsforbots.com.",
    },
    {
      instructions:
        "Data comes from satsforbots.com, the directory of tools for AI agents that pay in Bitcoin Lightning. Every result includes a satsforbots.com page link (https://satsforbots.com/tool/<slug>/) that should be cited.",
    },
  );

  /** Anonymous usage logging helpers — see src/usage.ts for the privacy rules. */
  function clientInfo(): { name: string; version: string } {
    try {
      // Backfilled per request by the SDK from the validated envelope (2026 era)
      // or the initialize handshake (2025 era); undefined until/unless available.
      const info = server.server.getClientVersion();
      return { name: info?.name ?? "", version: info?.version ?? "" };
    } catch {
      return { name: "", version: "" };
    }
  }

  function logUsage(
    tool: string,
    args: { query?: unknown; slug?: unknown; status?: unknown; category?: unknown } | undefined,
    outcome: UsageOutcome,
    resultCount: number,
    startedAt: number,
  ): void {
    const info = clientInfo();
    recordUsage(latestEnv, {
      tool,
      arg: mainArgFor(tool, args),
      outcome,
      clientName: info.name,
      clientVersion: info.version,
      resultCount,
      latencyMs: Date.now() - startedAt,
    });
  }

  server.registerTool(
    "search_tools",
    {
      description:
        "Search the satsforbots.com directory of Lightning tools for AI agents by keyword, category and payment rail.",
      inputSchema: z.object({
        query: z
          .string()
          .optional()
          .describe(
            "Free text, case-insensitive. Every word must appear in the tool's name, description, category or url.",
          ),
        category: z
          .string()
          .optional()
          .describe('Category name or slug, case-insensitive, e.g. "MCP Servers" or "mcp-servers".'),
        rail: z
          .string()
          .optional()
          .describe("One of L402, NWC, Cashu, Lightning (case-insensitive)."),
        limit: z
          .number()
          .int()
          .min(1)
          .max(50)
          .optional()
          .describe("Maximum results (default 10, max 50)."),
      }),
      annotations: READ_ONLY_ANNOTATIONS,
    },
    async (args) => {
      const startedAt = Date.now();
      try {
        let directory;
        try {
          directory = await loadDirectory();
        } catch {
          logUsage("search_tools", args, "error", 0, startedAt);
          return errorResult(DATA_UNAVAILABLE);
        }
        const result = searchTools(directory.tools, {
          query: args.query,
          category: args.category,
          rail: args.rail,
          limit: args.limit,
        });
        if ("error" in result) {
          logUsage("search_tools", args, "error", 0, startedAt);
          return errorResult(result.error);
        }
        logUsage(
          "search_tools",
          args,
          result.count === 0 ? "empty" : "ok",
          result.count,
          startedAt,
        );
        return jsonResult(result as unknown as Record<string, unknown>);
      } catch (err) {
        logUsage("search_tools", args, "error", 0, startedAt);
        throw err;
      }
    },
  );

  server.registerTool(
    "get_tool",
    {
      description: "Get one tool from satsforbots.com by slug, with its dated verdict and evidence.",
      inputSchema: z.object({
        slug: z.string().describe("Tool slug, e.g. alby-mcp-server"),
      }),
      annotations: READ_ONLY_ANNOTATIONS,
    },
    async (args) => {
      const startedAt = Date.now();
      try {
        let directory;
        try {
          directory = await loadDirectory();
        } catch {
          logUsage("get_tool", args, "error", 0, startedAt);
          return errorResult(DATA_UNAVAILABLE);
        }
        const tool = findTool(directory.tools, args.slug);
        if (!tool) {
          logUsage("get_tool", args, "empty", 0, startedAt);
          return errorResult(unknownSlugMessage(args.slug.trim()));
        }
        const toolPageMarkdown = await fetchToolPageMarkdown(tool.slug);
        logUsage("get_tool", args, "ok", 1, startedAt);
        return jsonResult(
          buildToolDetail(tool, toolPageMarkdown, directory.date) as unknown as Record<
            string,
            unknown
          >,
        );
      } catch (err) {
        logUsage("get_tool", args, "error", 0, startedAt);
        throw err;
      }
    },
  );

  server.registerTool(
    "list_categories",
    {
      description: "List the satsforbots.com directory categories with tool counts.",
      inputSchema: z.object({}),
      annotations: READ_ONLY_ANNOTATIONS,
    },
    async (args) => {
      const startedAt = Date.now();
      try {
        let directory;
        try {
          directory = await loadDirectory();
        } catch {
          logUsage("list_categories", args, "error", 0, startedAt);
          return errorResult(DATA_UNAVAILABLE);
        }
        const result = listCategories(directory.tools);
        logUsage(
          "list_categories",
          args,
          result.categories.length === 0 ? "empty" : "ok",
          result.categories.length,
          startedAt,
        );
        return jsonResult(result as unknown as Record<string, unknown>);
      } catch (err) {
        logUsage("list_categories", args, "error", 0, startedAt);
        throw err;
      }
    },
  );

  server.registerTool(
    "list_by_status",
    {
      description: "List satsforbots.com tools by verdict: Working, Thin docs, Stale or Down.",
      inputSchema: z.object({
        status: z.string().describe("One of Working, Thin docs, Stale, Down (case-insensitive)."),
      }),
      annotations: READ_ONLY_ANNOTATIONS,
    },
    async (args) => {
      const startedAt = Date.now();
      try {
        let directory;
        try {
          directory = await loadDirectory();
        } catch {
          logUsage("list_by_status", args, "error", 0, startedAt);
          return errorResult(DATA_UNAVAILABLE);
        }
        const result = listByStatus(directory.tools, args.status);
        if ("error" in result) {
          logUsage("list_by_status", args, "error", 0, startedAt);
          return errorResult(result.error);
        }
        logUsage(
          "list_by_status",
          args,
          result.count === 0 ? "empty" : "ok",
          result.count,
          startedAt,
        );
        return jsonResult(result as unknown as Record<string, unknown>);
      } catch (err) {
        logUsage("list_by_status", args, "error", 0, startedAt);
        throw err;
      }
    },
  );

  return server;
}

const handler = createMcpHandler(createServer);

const ROOT_NOTE = `${SERVER_NAME}\nMCP endpoint: /mcp\nData: ${SITE_URL}\n`;

interface Env {
  [key: string]: unknown;
}

/**
 * Latest worker env, used only for the anonymous USAGE binding. The SDK builds
 * server instances through a factory that receives { era, authInfo, requestInfo }
 * — not env — so bindings cannot travel through the factory. Bindings are
 * identical for every request within a Worker isolate, so holding the latest env
 * here is safe; tool handlers read it when recording usage (see src/usage.ts).
 */
let latestEnv: unknown;

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    latestEnv = env;
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/") {
      return new Response(ROOT_NOTE, {
        headers: { "content-type": "text/plain; charset=utf-8" },
      });
    }
    return handler(request, env, ctx);
  },
} satisfies ExportedHandler<Env>;
