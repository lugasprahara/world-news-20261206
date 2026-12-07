// news-image-20261206 entry (Node 22, standard library only).
// The image is the entry.png beside this file; the program copies it,
// byte for byte, to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, openSync, closeSync, fstatSync, readSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, 'entry.png'));

// Warn on stderr when the picture is past the gate's limits (1 MiB,
// 1024x1024). The gate refuses such a picture; this program copies it
// either way, so a local run shows the problem before submission.
const fd = openSync(src, 'r');
try {
  const bytes = fstatSync(fd).size;
  const head = Buffer.alloc(Math.min(bytes, 32));
  readSync(fd, head, 0, head.length, 0);
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = pngSig.every((v, i) => head[i] === v) &&
    head.subarray(12, 16).toString('latin1') === 'IHDR';
  const problems: string[] = [];
  if (bytes > 1048576) problems.push(`entry.png is ${bytes.toLocaleString('en-US')} bytes (max 1,048,576)`);
  if (!isPng) {
    problems.push('entry.png is not a PNG whose size can be read');
  } else {
    const width = head.readUInt32BE(16);
    const height = head.readUInt32BE(20);
    if (width > 1024 || height > 1024) {
      problems.push(`entry.png is ${width}x${height} pixels (max 1024x1024)`);
    }
  }
  for (const p of problems) console.error(`main.ts: warning: ${p}`);
} finally {
  closeSync(fd);
}
