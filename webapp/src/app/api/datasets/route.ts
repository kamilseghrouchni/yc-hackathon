import { NextResponse } from "next/server";
import { listEndpoints } from "@/lib/endpoint-registry";

export async function GET() {
  const endpoints = listEndpoints();
  return NextResponse.json({
    endpoints,
    total: endpoints.length,
    note: "In-memory registry — entries are lost on server restart.",
  });
}
