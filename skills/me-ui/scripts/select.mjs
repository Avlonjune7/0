import { readFileSync } from 'node:fs';
import { rank } from './rank.mjs';
const catalog = JSON.parse(readFileSync(new URL('../selection.json', import.meta.url), 'utf8'));
const result = rank(catalog, process.argv.slice(2).join(' '));
console.log(
  JSON.stringify(
    {
      constraints: result.constraints,
      message: result.message,
      candidates: result.candidates.map(({ row, reasons, caution, layout }) => ({
        name: row.name,
        path: row.path,
        reasons,
        caution,
        effort: row.effort,
        optionalLayout: layout?.path,
      })),
    },
    null,
    2,
  ),
);
