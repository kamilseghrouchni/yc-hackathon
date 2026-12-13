import { NextRequest, NextResponse } from "next/server";
import { getEndpoint } from "@/lib/endpoint-registry";
import { queryLanceDB } from "@/lib/lancedb/client";

function coerce(raw: string, type: string): string | number | boolean {
  if (type === "number") return Number(raw);
  if (type === "boolean") return raw === "true" || raw === "1";
  return raw;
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
        registered: (await import("@/lib/endpoint-registry")).listEndpoints().map((e) => e.function_name),
      },
      { status: 404 }
    );
  }

  const searchParams = req.nextUrl.searchParams;
  const rawLimit = searchParams.get("limit");
  const limit = Math.min(rawLimit ? parseInt(rawLimit, 10) || 50 : 50, 500);

  const filters: Record<string, unknown> = { dataset_uid: entry.dataset_uid };

  for (const arg of entry.arguments) {
    if (arg.name === "limit") continue;
    const raw = searchParams.get(arg.name);
    if (raw !== null) {
      filters[arg.name] = coerce(raw, arg.type);
    } else if (arg.default !== undefined) {
      filters[arg.name] = coerce(arg.default, arg.type);
    }
  }

  const data = await queryLanceDB({
    table: "cells",
    operation: "filter",
    filters,
    limit,
  });

  if (data.error) {
    return NextResponse.json({ error: data.error }, { status: 500 });
  }

  return NextResponse.json({
    endpoint: functionName,
    dataset_uid: entry.dataset_uid,
    dataset_name: entry.dataset_name,
    results: data.results,
    total: data.total,
  });
}
