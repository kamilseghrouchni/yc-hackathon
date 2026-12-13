"use client";

import { DatasetTable } from "./DatasetTable";

interface ExpressionLookupProps {
  data: {
    perturbation?: string;
    datasets?: Record<string, unknown>[];
    total_datasets?: number;
    cell_sample?: Record<string, unknown>[] | null;
    note?: string;
  };
}

/**
 * Detail card for the analyzeGeneExpression step: the datasets matched for a
 * perturbation and, when a dataset was chosen, the sample of real cells pulled
 * from it. No differential expression is computed at this step.
 */
export function ExpressionLookup({ data }: ExpressionLookupProps) {
  const datasets = data?.datasets ?? [];
  const cells = data?.cell_sample ?? null;
  const sampledFrom = cells && cells.length > 0 ? String(cells[0]?.dataset_uid ?? "") : "";

  return (
    <div className="space-y-2">
      <div className="text-xs font-semibold text-[var(--color-muted)] uppercase tracking-wider">
        {datasets.length} dataset{datasets.length === 1 ? "" : "s"} matched
        {data?.perturbation ? ` for "${data.perturbation}"` : ""}
      </div>
      {datasets.length > 0 && <DatasetTable datasets={datasets} />}
      {cells && (
        <div className="neo-border bg-[var(--color-secondary)] rounded-sm px-3 py-2 text-xs">
          <span className="font-semibold">{cells.length} real cells sampled</span>
          {sampledFrom && (
            <span className="text-[var(--color-muted)] font-mono ml-1">from {sampledFrom}</span>
          )}
          {cells.length > 0 && (
            <div className="text-[var(--color-muted)] mt-1 truncate">
              Fields: {Object.keys(cells[0]).join(", ")}
            </div>
          )}
        </div>
      )}
      {data?.note && <p className="text-xs text-[var(--color-muted)] italic">{data.note}</p>}
    </div>
  );
}
