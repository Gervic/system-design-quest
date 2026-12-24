/** Architecture document (contract schema_version "1.0"). Independent of React Flow. */
export type ConfigValue = string | number | boolean;
export type GraphNode = { id: string; type: string; position: { x: number; y: number }; config: Record<string, ConfigValue> };
export type GraphEdge = { id: string; source: string; target: string };
export type ArchitectureGraph = { schema_version: '1.0'; nodes: GraphNode[]; edges: GraphEdge[] };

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
  type: string;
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
