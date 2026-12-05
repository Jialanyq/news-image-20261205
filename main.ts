import { copyFile, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const source = path.join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = path.join(outDir, "entry.png");

await mkdir(outDir, { recursive: true });
await copyFile(source, target);
console.log(`wrote ${target}`);
