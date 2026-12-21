import { readFileSync } from 'node:fs';
import { rank } from './rank.mjs';
const catalog = JSON.parse(readFileSync(new URL('../selection.json', import.meta.url), 'utf8'));
const details = process.argv[2] === '--details';
const { constraints, message, candidates } = rank(catalog, process.argv.slice(details ? 3 : 2).join(' '));
const entries = candidates.map(({ row, reasons, caution, layout }) => {
  const entry = { name: row.name, path: row.path };
  if (!details) return entry;
  return { ...entry, reasons, caution, effort: row.effort, optionalLayout: layout?.path };
});
console.log(JSON.stringify({ constraints, message, candidates: entries }));
