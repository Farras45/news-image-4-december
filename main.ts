// News-image entry runner (Node 22, standard library only).
//
// The picture itself is entry.png, drawn ahead of time by render.py.
// This program only carries it into the output directory the grader
// provides, after checking it against the gate's limits so a bad file
// is reported here instead of failing silently there.
//
// Local run:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const JPEG_MAGIC = Buffer.from([0xff, 0xd8, 0xff]);

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

const data = readFileSync(source);
const problems: string[] = [];

if (data.length > MAX_BYTES) {
  problems.push(`entry.png is ${data.length} bytes, over the ${MAX_BYTES} cap`);
}
const isPng = data.subarray(0, 8).equals(PNG_MAGIC);
const isJpeg = data.subarray(0, 3).equals(JPEG_MAGIC);
if (!isPng && !isJpeg) {
  problems.push('entry.png is neither a PNG nor a JPEG (first bytes do not match)');
}
if (isPng && data.length >= 24) {
  const width = data.readUInt32BE(16);
  const height = data.readUInt32BE(20);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    problems.push(`entry.png is ${width}x${height}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  }
}

if (problems.length > 0) {
  for (const p of problems) console.error(`main.ts: ${p}`);
  process.exit(1);
}

// The output directory is a mount in the grader: create it when it is
// missing, but never remove it or anything inside it.
if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
console.log(`main.ts: wrote ${target} (${data.length} bytes)`);
