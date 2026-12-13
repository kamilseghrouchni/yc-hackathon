/**
 * In-memory endpoint registry.
 *
 * Maps function_name → EndpointEntry for the lifetime of the server process.
 * Entries are lost on server restart or hot reload in development.
 */

export interface EndpointArg {
  name: string;
  type: string;
  default?: string;
  description: string;
}

export interface EndpointEntry {
  function_name: string;
  dataset_uid: string;
  dataset_name: string;
  description: string;
  arguments: EndpointArg[];
  registered_at: string;
}

const registry = new Map<string, EndpointEntry>();

export function registerEndpoint(entry: Omit<EndpointEntry, "registered_at">): void {
  registry.set(entry.function_name, {
    ...entry,
    registered_at: new Date().toISOString(),
  });
}

export function getEndpoint(functionName: string): EndpointEntry | undefined {
  return registry.get(functionName);
}

export function listEndpoints(): EndpointEntry[] {
  return Array.from(registry.values());
}
