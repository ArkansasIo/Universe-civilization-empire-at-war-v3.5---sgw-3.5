// Rebuilds src/utils/contentImages.ts from the files in public/images/content/<collection>/.
// Usage: node scripts/art-gen/gen-content-index.mjs
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const dir = join(root, 'public', 'images', 'content');
const target = join(root, 'src', 'utils', 'contentImages.ts');

const byNatural = (a, b) => a.localeCompare(b, 'en', { numeric: true });
const lines = readdirSync(dir, { withFileTypes: true })
  .filter((d) => d.isDirectory())
  .map((d) => d.name)
  .sort()
  .map((c) => {
    const ids = readdirSync(join(dir, c)).filter((f) => f.endsWith('.webp')).map((f) => f.slice(0, -5)).sort(byNatural);
    return `  ${c}: [${ids.map((i) => `'${i}'`).join(', ')}],`;
  });

const src = readFileSync(target, 'utf8');
const out = src.replace(/const AVAILABLE: Record<string, readonly string\[\]> = \{[\s\S]*?\n\};/, `const AVAILABLE: Record<string, readonly string[]> = {\n${lines.join('\n')}\n};`);
writeFileSync(target, out);
console.log(`contentImages.ts: ${lines.length} collections`);
