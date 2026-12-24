import type { components } from '../api/schema.generated';

type S = components['schemas'];

export type Scenario = S['ScenarioOut'];
export type ComponentStatus = S['ComponentResult']['status'];
export type Outcome = S['SimulationResult']['outcome'];
export type ComponentResult = S['ComponentResult'];
export type Bottleneck = S['Bottleneck'];
export type Recommendation = S['Recommendation'];
export type Metrics = S['Metrics'];
export type SimulationResult = S['SimulationResult'];
export type RunSummary = S['RunSummary'];
export type Run = S['RunOut'];
