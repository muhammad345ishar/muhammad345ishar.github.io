import { cp, mkdir, copyFile, readFile, writeFile } from 'node:fs/promises';

const root = new URL('../', import.meta.url);
await mkdir(new URL('dist/', root), { recursive: true });
// The source page predates the variable font. Preload just its active face.
const page = await readFile(new URL('index.html', root), 'utf8');
const html = page.replace('assets/fonts/ishar-qalam.woff2', 'assets/fonts/ishar-ink.woff2')
  .replace(/^[ \t]*<link rel="preload"[^>]+ishar-cut-regular\.woff2[^>]*>\n?/m, '');
await writeFile(new URL('dist/index.html', root), html);
for (const file of ['styles.css', 'app.js']) {
  await copyFile(new URL(file, root), new URL(`dist/${file}`, root));
}
await cp(new URL('assets/', root), new URL('dist/assets/', root), { recursive: true, filter: source => !source.endsWith('fonts-source.css') });
console.log('Built dist/ — ready for any static website host.');
