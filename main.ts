import { copyFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

// Entry for make.fun news-image-20261127: the image is drawn by gen_image.py
// and stored in this repository as entry.png. This program copies it to the
// output directory the harness provides. Standard library only, no network.
const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
console.log("wrote " + join(outDir, "entry.png"));
