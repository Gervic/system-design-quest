// Generates the TypeScript types of the HTTP API from the published OpenAPI document
// (packages/contracts/openapi.json, generated from the FastAPI app: `python scripts/export_openapi.py` in apps/api).
// Usage: node scripts/generate-api-types.mjs          -> rewrites src/lib/api/schema.generated.ts
//        node scripts/generate-api-types.mjs --check  -> fails if the committed file is out of date
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import openapiTS, { astToString } from 'openapi-typescript';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const specPath = resolve(root, '../../packages/contracts/openapi.json');
const outPath = resolve(root, 'src/lib/api/schema.generated.ts');

const spec = JSON.parse(readFileSync(specPath, 'utf8'));
const ast = await openapiTS(spec, { alphabetize: true });
const banner = `/* eslint-disable */
/**
 * GENERATED FILE - do not edit by hand.
 * Source: packages/contracts/openapi.json (generated from the FastAPI app).
 * Regenerate with \`npm run generate:types\`; CI fails if this file is out of date.
 */

`;
const generated = banner + astToString(ast);

if (process.argv.includes('--check')) {
  let current = '';
  try {
    current = readFileSync(outPath, 'utf8');
  } catch {}
  if (current !== generated) {
    console.error('src/lib/api/schema.generated.ts is out of date. Run `npm run generate:types` and commit it.');
    process.exit(1);
  }
  console.log('api types are up to date');
} else {
  writeFileSync(outPath, generated);
  console.log('wrote', outPath);
}
