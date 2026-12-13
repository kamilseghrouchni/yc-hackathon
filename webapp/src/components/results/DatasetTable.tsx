"use client";

// Rows come straight from LanceDB. Two atlas layouts exist: the hackathon one
// (dataset_uid, cell_count, feature_space) and the expanded one used for the
// demo video (uid, n_cells, cell_line). Read whichever field is present.
type DatasetRow = Record<string, unknown>;

function pick(row: DatasetRow, ...keys: string[]): unknown {
  for (const key of keys) {
    const value = row[key];
    if (value !== undefined && value !== null && value !== "") return value;
  }
  return undefined;
}

function show(value: unknown): string {
  if (value === undefined) return "n/a";
  if (typeof value === "number") return value.toLocaleString();
  return String(value);
}

interface DatasetTableProps {
  datasets: DatasetRow[];
}

export function DatasetTable({ datasets }: DatasetTableProps) {
  if (!datasets || datasets.length === 0) return null;

  return (
    <div className="neo-border neo-shadow rounded-sm overflow-hidden">
      <div className="px-4 py-2 bg-[var(--color-accent)] text-white">
        <span className="font-semibold text-sm">
          Datasets ({datasets.length})
        </span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr className="bg-[var(--color-secondary)] border-b-3 border-black">
              <th className="text-left px-3 py-2 font-semibold">Dataset</th>
              <th className="text-left px-3 py-2 font-semibold">Cells</th>
              <th className="text-left px-3 py-2 font-semibold">Model or technology</th>
              <th className="text-left px-3 py-2 font-semibold">Accession</th>
              <th className="text-left px-3 py-2 font-semibold">Description</th>
            </tr>
          </thead>
          <tbody>
            {datasets.map((ds, i) => {
              const id = show(pick(ds, "dataset_uid", "uid"));
              const accessionDb = pick(ds, "accession_database");
              return (
                <tr
                  key={`${id}-${i}`}
                  className="border-b border-black/10 hover:bg-[var(--color-secondary)]/50"
                >
                  <td className="px-3 py-2 font-mono font-bold">{id}</td>
                  <td className="px-3 py-2">{show(pick(ds, "cell_count", "n_cells"))}</td>
                  <td className="px-3 py-2">{show(pick(ds, "feature_space", "cell_line", "tissue"))}</td>
                  <td className="px-3 py-2">
                    <span className="font-mono text-[var(--color-primary)]">
                      {show(pick(ds, "accession_id"))}
                    </span>
                    {accessionDb !== undefined && (
                      <span className="text-[var(--color-muted)] ml-1">({String(accessionDb)})</span>
                    )}
                  </td>
                  <td className="px-3 py-2 max-w-[250px] truncate">
                    {show(pick(ds, "dataset_description"))}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
