import type { ComponentResult } from './types';

/** Human labels for graph nodes: the localized type name, numbered when a type appears more than once. */
export function componentLabels(components: ComponentResult[], typeName: (type: string) => string): Map<string, string> {
  const totals = new Map<string, number>();
  components.forEach((c) => totals.set(c.type, (totals.get(c.type) ?? 0) + 1));
  const seen = new Map<string, number>();
  const labels = new Map<string, string>();
  components.forEach((c) => {
    const n = (seen.get(c.type) ?? 0) + 1;
    seen.set(c.type, n);
    labels.set(c.id, (totals.get(c.type) ?? 1) > 1 ? `${typeName(c.type)} ${n}` : typeName(c.type));
  });
  return labels;
}
