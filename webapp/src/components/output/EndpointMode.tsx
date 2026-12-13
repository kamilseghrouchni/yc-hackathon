"use client";

import { useState } from "react";

interface EndpointModeProps {
  endpoint: {
    function_name: string;
    description: string;
    arguments: {
      name: string;
      type: string;
      default?: string;
      description: string;
    }[];
    example_response: string;
  };
  datasetName: string;
  datasetUid: string;
}

export function EndpointMode({ endpoint, datasetName, datasetUid }: EndpointModeProps) {
  const [showExample, setShowExample] = useState(false);
  const [liveResult, setLiveResult] = useState<string | null>(null);
  const [fetching, setFetching] = useState(false);
  const [fetchError, setFetchError] = useState<string | null>(null);
  const [copiedCurl, setCopiedCurl] = useState(false);

  const baseUrl = `/api/datasets/${endpoint.function_name}`;

  const defaultParams = endpoint.arguments
    .filter((a) => a.name !== "limit" && a.default !== undefined)
    .map((a) => `${a.name}=${encodeURIComponent(a.default!)}`)
    .join("&");
  const exampleUrl = defaultParams ? `${baseUrl}?${defaultParams}&limit=10` : `${baseUrl}?limit=10`;

  const curlCommand = `curl "${exampleUrl}"`;

  const handleCopyCurl = () => {
    navigator.clipboard.writeText(curlCommand);
    setCopiedCurl(true);
    setTimeout(() => setCopiedCurl(false), 2000);
  };

  const handleTryIt = async () => {
    setFetching(true);
    setFetchError(null);
    setLiveResult(null);
    setShowExample(false);
    try {
      const res = await fetch(exampleUrl);
      const json = await res.json();
      setLiveResult(JSON.stringify(json, null, 2));
    } catch (e) {
      setFetchError(String(e));
    } finally {
      setFetching(false);
    }
  };

  let formattedExample = endpoint.example_response;
  try {
    formattedExample = JSON.stringify(JSON.parse(endpoint.example_response), null, 2);
  } catch {
    // keep as-is
  }

  return (
    <div className="neo-border rounded-sm overflow-hidden">
      {/* Dark header */}
      <div className="bg-[#0d1117] px-4 py-3 flex items-center gap-3 flex-wrap">
        <span className="font-mono text-sm text-[#58a6ff] bg-[#161b22] px-2.5 py-1 rounded-md border border-[#30363d]">
          {endpoint.function_name}
        </span>
        <span className="text-xs text-[#8b949e]">{datasetName}</span>
        <a
          href={baseUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="ml-auto font-mono text-xs text-[#8b949e] hover:text-[#58a6ff] transition-colors"
        >
          GET {baseUrl} ↗
        </a>
      </div>

      {/* Description */}
      <div className="bg-[#0d1117] px-4 pb-3 border-b border-[#30363d]">
        <p className="text-sm text-[#c9d1d9]">{endpoint.description}</p>
      </div>

      {/* Arguments table */}
      {endpoint.arguments.length > 0 && (
        <div className="bg-[#0d1117]">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[#30363d] text-[#8b949e] text-xs uppercase tracking-wider">
                <th className="text-left px-4 py-2 font-semibold">Name</th>
                <th className="text-left px-4 py-2 font-semibold">Type</th>
                <th className="text-left px-4 py-2 font-semibold">Default</th>
                <th className="text-left px-4 py-2 font-semibold">Description</th>
              </tr>
            </thead>
            <tbody>
              {endpoint.arguments.map((arg) => (
                <tr key={arg.name} className="border-b border-[#21262d]">
                  <td className="px-4 py-2 font-mono text-[#58a6ff] text-xs">{arg.name}</td>
                  <td className="px-4 py-2 text-[#8b949e] text-xs">{arg.type}</td>
                  <td className="px-4 py-2 text-[#8b949e] text-xs font-mono">{arg.default || "—"}</td>
                  <td className="px-4 py-2 text-[#c9d1d9] text-xs">{arg.description}</td>
                </tr>
              ))}
              {/* limit is always supported */}
              <tr className="border-b border-[#21262d]">
                <td className="px-4 py-2 font-mono text-[#58a6ff] text-xs">limit</td>
                <td className="px-4 py-2 text-[#8b949e] text-xs">number</td>
                <td className="px-4 py-2 text-[#8b949e] text-xs font-mono">50</td>
                <td className="px-4 py-2 text-[#c9d1d9] text-xs">Max rows to return (capped at 500)</td>
              </tr>
            </tbody>
          </table>
        </div>
      )}

      {/* Example URL */}
      <div className="bg-[#161b22] border-t border-[#30363d] px-4 py-3">
        <p className="text-xs text-[#8b949e] mb-1 font-semibold uppercase tracking-wider">Example request</p>
        <code className="text-xs text-[#c9d1d9] font-mono break-all">{curlCommand}</code>
      </div>

      {/* Live result or static example */}
      {(liveResult || showExample || fetchError) && (
        <div className="bg-[#161b22] border-t border-[#30363d]">
          {fetchError && (
            <p className="px-4 py-3 text-xs text-red-400 font-mono">{fetchError}</p>
          )}
          {liveResult && (
            <pre className="px-4 py-3 text-xs text-[#c9d1d9] overflow-x-auto whitespace-pre-wrap font-mono max-h-64">
              {liveResult}
            </pre>
          )}
          {showExample && !liveResult && (
            <pre className="px-4 py-3 text-xs text-[#c9d1d9] overflow-x-auto whitespace-pre-wrap font-mono max-h-64">
              {formattedExample || "No example available."}
            </pre>
          )}
        </div>
      )}

      {/* Action bar */}
      <div className="bg-[#0d1117] px-4 py-3 flex items-center gap-3 border-t border-[#30363d]">
        <button
          onClick={handleTryIt}
          disabled={fetching}
          className="px-3 py-1.5 bg-[#238636] text-white text-xs font-semibold rounded-md border border-[#2ea043] hover:bg-[#2ea043] transition-colors disabled:opacity-50"
        >
          {fetching ? "Loading…" : "Try it live"}
        </button>
        <button
          onClick={() => { setShowExample(!showExample); setLiveResult(null); }}
          className="px-3 py-1.5 bg-[#21262d] text-[#c9d1d9] text-xs font-semibold rounded-md border border-[#30363d] hover:bg-[#30363d] transition-colors"
        >
          {showExample ? "Hide Example" : "Show Example"}
        </button>
        <button
          onClick={handleCopyCurl}
          className="px-3 py-1.5 bg-[#21262d] text-[#c9d1d9] text-xs font-semibold rounded-md border border-[#30363d] hover:bg-[#30363d] transition-colors"
        >
          {copiedCurl ? "Copied!" : "Copy cURL"}
        </button>
        <span className="ml-auto text-xs text-[#8b949e] font-mono">
          dataset: {datasetUid.slice(0, 8)}…
        </span>
      </div>
    </div>
  );
}
