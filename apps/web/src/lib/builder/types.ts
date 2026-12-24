import type { components } from '../api/schema.generated';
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

type S = components['schemas'];

export type ConfigFieldSpec = Omit<S['ConfigFieldOut'], 'default'> & { default: ConfigValue }; // `default` is `Any` in the API
// The catalog lists exactly the contract's component types (checked by a backend test).
export type CatalogComponent = Omit<S['ComponentOut'], 'type' | 'config'> & { type: NodeType; config: ConfigFieldSpec[] };

export type Issue = S['IssueOut'];
export type MissionCheck = S['MissionCheckOut'];
export type ValidationResult = S['ValidationOut'];

export type Project = S['ProjectSummary'] & { created_at?: string };
// The API returns the document as `ArchitectureGraph-Output` (config optional in the schema, always present).
export type ProjectDetail = Omit<S['ProjectOut'], 'architecture'> & { architecture: ArchitectureGraph };
