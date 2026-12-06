// Lays the town out as a web page, in site/: what a web server needs and nothing else.
//   node tools/site.mjs        (after node backdrop-scene/build.mjs scene; then serve site/)
//
//   site/index.html, poster.avif, favicon.svg   the page (web/): the whole town, to drag about and zoom into
//   site/left/, site/right/                     one half each: the kit's preview page and the scene's package
//
// The page runs each half in a frame of its own, and the kit's preview loads every picture its manifest
// lists before the scene starts. So each half gets a package that lists only its own pictures: half the
// download, half the memory. Its scene.js is the built one, minified.
import { cp, mkdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const root = new URL("../", import.meta.url), site = new URL("site/", root);
const { transform } = createRequire(new URL("backdrop-scene/", root))("esbuild");      // the kit's own copy

const manifest = JSON.parse(await readFile(new URL("scene/package/manifest.json", root), "utf8"));
const scene = (await transform(await readFile(new URL("scene/package/scene.js", root), "utf8"), { minify: true, format: "esm" })).code;

await rm(site, { recursive: true, force: true });
await mkdir(site);
for (const file of ["index.html", "poster.avif", "favicon.svg"]) await cp(new URL(`web/${file}`, root), new URL(file, site));
let bytes = 0;
for (const [side, letter] of [["left", "l"], ["right", "r"]]) {
  const dir = new URL(`${side}/`, site), pack = new URL("package/", dir);
  await mkdir(new URL("assets/", pack), { recursive: true });
  await cp(new URL("scene/preview.html", root), new URL("preview.html", dir));
  // a picture of one half ends _l or _r; the rest belong to both
  const assets = manifest.assets.filter((name) => !/_[lr]\.\w+$/.test(name) || name.includes(`_${letter}.`));
  await writeFile(new URL("manifest.json", pack), JSON.stringify({ ...manifest, assets }, null, 1));
  await writeFile(new URL("scene.js", pack), scene);
  for (const name of assets) {
    await cp(new URL(`scene/package/${name}`, root), new URL(name, pack));
    bytes += (await stat(new URL(name, pack))).size;
  }
  bytes += scene.length;
  console.log(`${side}: ${assets.length} pictures`);
}
console.log(`site/: ${(bytes / 1e6).toFixed(1)} MB, scene.js ${(scene.length / 1e6).toFixed(2)} MB minified`);
