// Generates the TypeScript types of the architecture document from the canonical JSON Schema
// (packages/contracts/architecture.schema.json, itself generated from the backend's Pydantic models).
// Usage: node scripts/generate-graph-types.mjs          -> rewrites src/lib/builder/graph.generated.ts
//        node scripts/generate-graph-types.mjs --check  -> fails if the committed file is out of date
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { compile } from 'json-schema-to-typescript';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const schemaPath = resolve(root, '../../packages/contracts/architecture.schema.json');
const outPath = resolve(root, 'src/lib/builder/graph.generated.ts');

// Pydantic adds a `title` to every property, which makes the generator emit throwaway aliases (Id1, Type, Nodes...).
// Keep titles only on the root and on the named definitions so the output reads as plain inline types.
function stripPropertyTitles(node, isDefinition = false) {
  if (Array.isArray(node)) return node.map((n) => stripPropertyTitles(n));
  if (node === null || typeof node !== 'object') return node;
  const out = {};
  for (const [key, value] of Object.entries(node)) {
    if (key === 'title' && !isDefinition) continue;
    if (key === '$defs') {
      out[key] = Object.fromEntries(Object.entries(value).map(([name, def]) => [name, stripPropertyTitles(def, true)]));
    } else if (key === 'properties') {
      out[key] = Object.fromEntries(Object.entries(value).map(([name, prop]) => [name, stripPropertyTitles(prop)]));
    } else {
      out[key] = stripPropertyTitles(value);
    }
  }
  return out;
}

const schema = stripPropertyTitles(JSON.parse(readFileSync(schemaPath, 'utf8')), true);
const banner = `/* eslint-disable */
/**
 * GENERATED FILE - do not edit by hand.
 * Source: packages/contracts/architecture.schema.json (generated from the backend's Pydantic models).
 * Regenerate with \`npm run generate:types\`; CI fails if this file is out of date.
 */`;
const generated = await compile(schema, 'ArchitectureGraph', {
  bannerComment: banner,
  additionalProperties: false,
  unreachableDefinitions: true,
  style: { singleQuote: true, semi: true, printWidth: 120 },
});

if (process.argv.includes('--check')) {
  let current = '';
  try {
    current = readFileSync(outPath, 'utf8');
  } catch {}
  if (current !== generated) {
    console.error('src/lib/builder/graph.generated.ts is out of date. Run `npm run generate:types` and commit it.');
    process.exit(1);
  }
  console.log('graph types are up to date');
} else {
  writeFileSync(outPath, generated);
  console.log('wrote', outPath);
}
