import { NextRequest, NextResponse } from "next/server";
import { getEndpoint, listEndpoints } from "@/lib/endpoint-registry";
import { queryLanceDB, MAX_CELL_ROWS } from "@/lib/lancedb/client";

const NUMERIC_TYPES = new Set(["number", "float", "double", "integer", "int"]);
const BOOLEAN_TYPES = new Set(["boolean", "bool"]);
const EMPTY_VALUES = new Set(["", "null", "none", "undefined"]);

/** Turn a query string value into a filter value, or undefined to skip it. */
function coerce(raw: string, type: string): string | number | boolean | undefined {
  const value = raw.trim();
  if (EMPTY_VALUES.has(value.toLowerCase())) return undefined;
  const kind = type.toLowerCase();
  if (NUMERIC_TYPES.has(kind)) {
    const n = Number(value);
    return Number.isFinite(n) ? n : undefined;
  }
  if (BOOLEAN_TYPES.has(kind)) return value === "true" || value === "1";
  return value;
}

export async function GET(
  req: NextRequest,
  { params }: { params: Promise<{ functionName: string }> }
) {
  const { functionName } = await params;
  const entry = getEndpoint(functionName);

  if (!entry) {
    return NextResponse.json(
      {
        error: `No endpoint registered for "${functionName}". Endpoints are registered when the routeOutput tool fires. Re-run a query to register one.`,
        registered: listEndpoints().map((e) => e.function_name),
      },
      { status: 404 }
    );
  }

  const searchParams = req.nextUrl.searchParams;
  const rawLimit = parseInt(searchParams.get("limit") ?? "", 10);
  const limit = Math.min(Number.isFinite(rawLimit) && rawLimit > 0 ? rawLimit : 50, MAX_CELL_ROWS);

  // The dataset filter is always applied; the other arguments were written by
  // the model, so they are applied only if the cells table accepts them.
  const baseFilters: Record<string, unknown> = { dataset_uid: entry.dataset_uid };
  const extraFilters: Record<string, unknown> = {};
  for (const arg of entry.arguments) {
    if (arg.name === "limit" || arg.name === "dataset_uid") continue;
    const raw = searchParams.get(arg.name) ?? arg.default;
    if (raw === undefined || raw === null) continue;
    const value = coerce(String(raw), arg.type);
    if (value !== undefined) extraFilters[arg.name] = value;
  }

  let data = await queryLanceDB({
    table: "cells",
    operation: "filter",
    filters: { ...baseFilters, ...extraFilters },
    limit,
  });

  let ignoredFilters: string[] = [];
  if (data.error && Object.keys(extraFilters).length > 0) {
    // Most likely a column that does not exist: retry on the dataset alone.
    ignoredFilters = Object.keys(extraFilters);
    data = await queryLanceDB({ table: "cells", operation: "filter", filters: baseFilters, limit });
  }

  if (data.error) {
    return NextResponse.json({ error: data.error }, { status: 500 });
  }

  return NextResponse.json({
    endpoint: functionName,
    dataset_uid: entry.dataset_uid,
    dataset_name: entry.dataset_name,
    limit,
    ...(ignoredFilters.length > 0 && {
      ignored_filters: ignoredFilters,
      warning: "These filters failed against the cells table and were not applied.",
    }),
    results: data.results,
    total: data.total,
  });
}
