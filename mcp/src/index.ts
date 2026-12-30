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
    async ({ query, category, rail, limit }) => {
      let directory;
      try {
        directory = await loadDirectory();
      } catch {
        return errorResult(DATA_UNAVAILABLE);
      }
      const result = searchTools(directory.tools, { query, category, rail, limit });
      if ("error" in result) {
        return errorResult(result.error);
      }
      return jsonResult(result as unknown as Record<string, unknown>);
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
    async ({ slug }) => {
      let directory;
      try {
        directory = await loadDirectory();
      } catch {
        return errorResult(DATA_UNAVAILABLE);
      }
      const tool = findTool(directory.tools, slug);
      if (!tool) {
        return errorResult(unknownSlugMessage(slug.trim()));
      }
      const toolPageMarkdown = await fetchToolPageMarkdown(tool.slug);
      return jsonResult(
        buildToolDetail(tool, toolPageMarkdown, directory.date) as unknown as Record<string, unknown>,
      );
    },
  );

  server.registerTool(
    "list_categories",
    {
      description: "List the satsforbots.com directory categories with tool counts.",
      inputSchema: z.object({}),
      annotations: READ_ONLY_ANNOTATIONS,
    },
    async () => {
      let directory;
      try {
        directory = await loadDirectory();
      } catch {
        return errorResult(DATA_UNAVAILABLE);
      }
      return jsonResult(listCategories(directory.tools) as unknown as Record<string, unknown>);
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
    async ({ status }) => {
      let directory;
      try {
        directory = await loadDirectory();
      } catch {
        return errorResult(DATA_UNAVAILABLE);
      }
      const result = listByStatus(directory.tools, status);
      if ("error" in result) {
        return errorResult(result.error);
      }
      return jsonResult(result as unknown as Record<string, unknown>);
    },
  );

  return server;
}

const handler = createMcpHandler(createServer);

const ROOT_NOTE = `${SERVER_NAME}\nMCP endpoint: /mcp\nData: ${SITE_URL}\n`;

interface Env {
  [key: string]: unknown;
}

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/") {
      return new Response(ROOT_NOTE, {
        headers: { "content-type": "text/plain; charset=utf-8" },
      });
    }
    return handler(request, env, ctx);
  },
} satisfies ExportedHandler<Env>;
