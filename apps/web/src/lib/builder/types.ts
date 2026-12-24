import type {
  ArchitectureGraph as GeneratedGraph,
  Edge as GeneratedEdge,
  Node as GeneratedNode,
} from './graph.generated';

/** Architecture document (contract schema_version "1.0"). Independent of React Flow.
 *  The shape comes from the backend contract: `graph.generated.ts` is generated from
 *  packages/contracts/architecture.schema.json (`npm run generate:types`); do not redefine it by hand. */
export type { Position as GraphPosition } from './graph.generated';
export type NodeType = GeneratedNode['type'];
export type ConfigValue = string | number | boolean;
export type GraphEdge = GeneratedEdge;
// The schema marks `config` optional because it has a default; the backend always returns it filled in.
export type GraphNode = GeneratedNode & { config: Record<string, ConfigValue> };
export type ArchitectureGraph = Omit<GeneratedGraph, 'nodes'> & { nodes: GraphNode[] };

export type ConfigFieldSpec = {
  name: string;
  kind: 'int' | 'float' | 'enum';
  unit: string | null;
  default: ConfigValue;
  minimum: number | null;
  maximum: number | null;
  choices: string[];
};
export type CatalogComponent = {
  type: NodeType; // the catalog lists exactly the contract's component types (checked by a backend test)
  category: string;
  simulated: boolean;
  connects_to: string[];
  config: ConfigFieldSpec[];
};

export type Issue = {
  code: string;
  severity: 'error' | 'warning';
  node_id: string | null;
  edge_id: string | null;
  params: Record<string, unknown>;
};
export type MissionCheck = { rule: string; met: boolean };
export type ValidationResult = { valid: boolean; issues: Issue[]; mission_checks: MissionCheck[] };

export type Project = {
  id: string;
  title: string;
  description: string | null;
  mission_id: string | null;
  version_number: number;
  updated_at: string;
  created_at?: string;
};
export type ProjectDetail = Project & { architecture: ArchitectureGraph; issues: Issue[]; mission_checks: MissionCheck[] };
