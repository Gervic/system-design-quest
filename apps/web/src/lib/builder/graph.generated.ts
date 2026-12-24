/* eslint-disable */
/**
 * GENERATED FILE - do not edit by hand.
 * Source: packages/contracts/architecture.schema.json (generated from the backend's Pydantic models).
 * Regenerate with `npm run generate:types`; CI fails if this file is out of date.
 */

export interface ArchitectureGraph {
  /**
   * @maxItems 300
   */
  edges: Edge[];
  /**
   * @maxItems 100
   */
  nodes: Node[];
  schema_version: '1.0';
}
/**
 * This interface was referenced by `ArchitectureGraph`'s JSON-Schema
 * via the `definition` "Edge".
 */
export interface Edge {
  id: string;
  source: string;
  target: string;
}
/**
 * This interface was referenced by `ArchitectureGraph`'s JSON-Schema
 * via the `definition` "Node".
 */
export interface Node {
  config?: {
    [k: string]: boolean | number | string;
  };
  id: string;
  position: Position;
  type:
    | 'api_server'
    | 'background_worker'
    | 'browser'
    | 'cache'
    | 'dns'
    | 'internet'
    | 'load_balancer'
    | 'message_queue'
    | 'mobile_app'
    | 'server'
    | 'sql_database';
}
/**
 * This interface was referenced by `ArchitectureGraph`'s JSON-Schema
 * via the `definition` "Position".
 */
export interface Position {
  x: number;
  y: number;
}
