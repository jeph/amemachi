// A cute isometric cyberpunk canal town in the rain, always at night: for two displays side by side, or for one.
//
// The town itself is a Cycles bake (blender/city.py, tools/post.py): one 32:9 picture cut into a
// left and a right half. A display shows a window on it (framing.js): of two side by side each has a half, and one
// alone has whatever part of the town its user frames. Only what is in the window is loaded, worked out and drawn.
// Each display brings its window to life with the bake's own
// camera: the canals ripple and carry the neon with them, and mirror the boats and whoever waits
// on the landing; the neon buzzes, rain falls into the
// streets and splashes where it lands, a little mist drifts low, people walk the quays under
// umbrellas, stand about, stroll off and come back, and dance round the drum tower over which two
// koi of light swim; lanterns sway on their strings, fireflies and falling petals keep the shrine
// garden company, cabs run down the avenue, lantern boats go by, steam rises, screens scroll.
// The bake's depth puts all of it behind the right buildings; the bake's light colours it.
// Whatever crosses from one display to the other runs on backdrop.time.world, so the two agree.
import { runScene, shaderClock } from "@backdrop/kit/run.js";
import { uploadOnce } from "@backdrop/kit/texture.js";
import {
  abs, attribute, cos, dot, exp, float, floor, fract, hash, instanceIndex, length, max, min, mix, normalLocal, normalize, positionLocal, positionWorld,
  select, sin, smoothstep, sRGBTransferOETF, step, texture, uint, uniform, uniformArray, uv, varying, vec2, vec3, vec4,
} from "three/tsl";
import world from "./world.json";
import { seat, windowOn } from "./framing.js";

const PPM = world.ppm, WM = world.width / PPM, HM = world.height / PPM, W2 = WM / 2;
const RIGHT = world.right, UP = world.up, DIR = world.dir, CAM_D = world.cam_d;
const SIN_E = -DIR[2], COS_E = Math.hypot(DIR[0], DIR[1]);      // the camera looks down at this angle
const LOOP = 1024;                       // seconds; everything on the shared clock repeats in this
const LONG = 4 * LOOP;                   // or, the walkers on their long ways, in this: where the shared clock wraps
const TAU = Math.PI * 2;
const uGain = uniform(1);                // the Lock Screen's dimming, over everything drawn
const MOON = [-0.62, -0.22, 0.75].map((v) => v / Math.hypot(0.62, 0.22, 0.75));   // toward the bake's moon

const vR = vec3(...RIGHT), vU = vec3(...UP), vD = vec3(...DIR);
// The bake's world (x, y on the ground, z up, in metres) to the camera's: x right, y up, z toward the eye.
const viewOf = (w) => vec3(dot(w, vR), dot(w, vU), dot(w, vD).negate());
const viewOfJS = (p) => [
  p[0] * RIGHT[0] + p[1] * RIGHT[1] + p[2] * RIGHT[2],
  p[0] * UP[0] + p[1] * UP[1] + p[2] * UP[2],
  -(p[0] * DIR[0] + p[1] * DIR[1] + p[2] * DIR[2]),
];
// Where on the screen (the camera's x and y) things in the world may show: the box [left, bottom, right, top] round
// these points, `pad` metres more each way. And round a block of the world, from one corner to the other.
const reach = (points, pad = 0) => {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of points) {
    const [x, y] = viewOfJS(p);
    x0 = Math.min(x0, x), y0 = Math.min(y0, y), x1 = Math.max(x1, x), y1 = Math.max(y1, y);
  }
  return [x0 - pad, y0 - pad, x1 + pad, y1 + pad];
};
const reachBlock = (xa, ya, xb, yb, za, zb, pad = 0) => reach([xa, xb].flatMap((x) => [ya, yb].flatMap((y) => [[x, y, za], [x, y, zb]])), pad);
const rnd = (() => { let s = 0x2f6e2b1; return () => ((s = Math.imul(s ^ (s >>> 15), 0x2c1b3c6d) ^ (s << 7)) >>> 0) / 4294967296; })();   // the same town on every display
const pick = (list) => list[Math.floor(rnd() * list.length)];
const turns = (n) => TAU * n / LOOP;     // an angular rate that comes round whole in a LOOP, so the shared clock wraps unseen

runScene(async ({ THREE, renderer, inputs }) => {
  const backdrop = globalThis.backdrop;
  const scene = new THREE.Scene();
  scene.matrixWorldAutoUpdate = false;      // nothing in it is ever moved as an object (the shaders move what moves): no placing of it all again every frame
  const camera = new THREE.OrthographicCamera(-W2, 0, HM / 2, -HM / 2, 1, 4000);
  camera.position.z = CAM_D;

  // --- where the display looks ----------------------------------------------------------------------
  // `view` is the window on the town that the display shows, in the camera's metres: its left and bottom edges, its
  // width and height. `goal` is the window it is to show (framing.js), which `view` eases to when its user moves it.
  const EDGE = 1e-3;                     // metres: a window that only touches a half of the town has none of it
  let width = innerWidth || 16, height = innerHeight || 9;
  const framed = () => windowOn({ WM, HM }, width / height, {
    screen: inputs.setting("screen"), zoom: inputs.setting("zoom"), panX: inputs.setting("panX"), panY: inputs.setting("panY"),
  }, seat(backdrop.display));
  const goal = framed(), view = { ...goal };
  // all that is in sight on the way from `view` to `goal`, as a box [left, bottom, right, top]; and the halves of the town in such a box
  const sight = () => [
    Math.min(view.l, goal.l) + EDGE, Math.min(view.b, goal.b),
    Math.max(view.l + view.w, goal.l + goal.w) - EDGE, Math.max(view.b + view.h, goal.b + goal.h),
  ];
  const halvesIn = ([left, , right]) => (left < 0 ? "l" : "") + (right > 0 ? "r" : "");

  // --- the bake -----------------------------------------------------------------------------
  const decode = (name) => backdrop.decodeImage(new URL(`./assets/${name}`, import.meta.url));
  const make = ({ data, width, height }, { srgb = false, smooth = true, mips = false, tile = false } = {}) => {
    const t = new THREE.DataTexture(data, width, height);
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.flipY = true;
    t.magFilter = smooth ? THREE.LinearFilter : THREE.NearestFilter;
    t.minFilter = mips ? THREE.LinearMipmapLinearFilter : t.magFilter;
    t.generateMipmaps = mips;
    if (tile) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.needsUpdate = true;
    return uploadOnce(t);
  };
  // file type and how to sample it. What must be read texel by texel (depth, a window's own numbers) and what must
  // be read smoothly (the wet mask, a window's share of its pixel's light) are in pictures of their own, each loaded once.
  const LAMPS = 0.4;      // of the windows the bake lets go dark and come on, the share that do
  const KINDS = {
    base: ["jpg", { srgb: true, mips: true }], signs: ["jpg", { srgb: true }], share: ["png", {}],
    screen: ["jpg", { srgb: true, mips: true }], depth: ["png", { smooth: false }], lamps: ["png", { smooth: false }], masks: ["png", {}],
  };
  // The bake's pictures are a file to each half of the town. A display has those of the halves in its sight and no
  // others (`load`): one half's, or both halves' side by side as one picture, so that nothing shows where they join.
  const pictureOf = (k, halves) => {
    const [a, b] = [...halves].map((half) => decode(`${k}_${half}.${KINDS[k][0]}`));
    if (!b) return { data: a.data, width: a.width, height: a.height };
    const width = a.width + b.width, data = new Uint8Array(4 * width * a.height);
    for (let y = 0; y < a.height; y++) {
      data.set(a.data.subarray(4 * a.width * y, 4 * a.width * (y + 1)), 4 * width * y);
      data.set(b.data.subarray(4 * b.width * y, 4 * b.width * (y + 1)), 4 * (width * y + a.width));
    }
    return { data, width, height: a.height };
  };
  let loaded = halvesIn(sight());
  const tex = {};
  for (const k in KINDS) tex[k] = make(pictureOf(k, loaded), KINDS[k][1]);
  const glyphs = make(decode("glyphs.png")), waves = make(decode("waves.png"), { tile: true });

  const uT = uniform(0);                 // the scene's own clock: rain, steam, screens
  const uTW = uniform(0);                // the clock the displays share: water, people, traffic, boats, the neon
  const uX0 = uniform(loaded === "r" ? 0 : -W2);       // where the bake's pictures that are loaded start, in the camera's metres,
  const uSpan = uniform(loaded.length * W2);           // and how far across they run: a half of the town, or both
  const uTraffic = uniform(inputs.setting("traffic"));
  // Increase Contrast and Reduce Transparency thin the mist, which is a veil over the town
  const mistNow = () => (inputs.increaseContrast || inputs.reduceTransparency ? 0.4 : 1);
  const uMist = uniform(mistNow());
  const uStill = uniform(inputs.reducedMotion ? 1 : 0);   // Reduce Motion: the rain stops falling, the rest crawls
  const uBreath = uniform(new THREE.Vector4());
  const buzz = [0, 1, 2].map(() => ({ at: uniform(new THREE.Vector4()), who: uniform(new THREE.Vector4()) }));

  const bakeUV = (sx, sy) => vec2(sx.sub(uX0).div(uSpan), sy.div(HM).add(0.5));
  // the bake's distance from the camera plane; and `level`: 1 on ground and roofs, 0 down a wall. (`size`: which
  // size of the picture to read. A vertex shader must say, and says the whole one, 0.)
  const depthAt = (sx, sy, size = null) => {
    const s = texture(tex.depth, bakeUV(sx, sy), size);
    return { d: s.r.mul(65280 / 65535).add(s.g.mul(255 / 65535)).mul(world.z1 - world.z0).add(world.z0), level: s.b };
  };
  // the light the bake has around a point: the picture, blurred over a few metres
  const lightAt = (sx, sy) => texture(tex.base, bakeUV(sx, sy), float(5)).rgb;
  // 1 where a live thing at this fragment is in front of the bake
  const shown = (bias = 0.4) => step(float(CAM_D).sub(positionWorld.z), depthAt(positionWorld.x, positionWorld.y).d.add(bias));
  const luma = (c) => dot(c, vec3(0.2126, 0.7152, 0.0722));
  // A little mist lies in the town: thickest on the water and in the streets, gone by the rooftops, a touch more
  // of it the farther back one looks. It drifts in slow banks, and has no colour but the town's lights in it.
  // `sx, sy` where on the screen, `low` how much of it there is at that height in the town (lowMist; of the bake's
  // own picture, the bake has that worked out: `masks`), `glow` the light about (lightAt).
  const lowMist = (z) => exp(z.max(0).div(-7));
  const misted = (c, sx, sy, low, glow) => {
    const bank = sin(sx.mul(0.045).add(sy.mul(0.02)).add(uTW.mul(turns(13)))).mul(sin(sy.mul(0.06).sub(sx.mul(0.015)).add(uTW.mul(turns(8))).add(1.3)))
      .add(sin(sx.mul(0.11).sub(sy.mul(0.07)).add(uTW.mul(turns(21)))).mul(0.4)).mul(0.36).add(0.5);
    const back = sy.div(HM).mul(0.3).add(1);
    return mix(c, glow.mul(1.15).add(vec3(0.02, 0.026, 0.04)), low.mul(back).mul(bank.mul(0.5).add(0.5)).mul(uMist.mul(0.21)));
  };

  // What a big screen shows: a board of lamps, one every 30 cm, scrolling characters. `at` runs 0..1 over the
  // board. Seen in the water the single lamps are lost, so `lamps: false` gives the picture without them.
  const SCREEN_MEAN = world.screen;      // a board's colour on average, lamps and gaps and all (tools/post.py has the number: it puts that much of the screens' light in the picture)
  const board = (at, size, which, lamps = true) => {
    const count = size.div(0.3);
    const cell = at.mul(count), q = floor(cell).add(0.5).div(count);
    const tall = step(size.x, size.y);                             // tall boards scroll up, wide ones along
    const run = mix(q.x.mul(size.x.div(size.y)).add(uT.mul(0.11)), q.y.mul(size.y.div(size.x)).sub(uT.mul(0.09)), tall).add(which.mul(3.7)).add(4000);
    const across = mix(q.y, q.x, tall);
    const n = floor(run), f = fract(run);
    const sign = floor(hash(n.add(which.mul(17))).mul(63.99));
    const gu = mix(f, across, tall), gv = mix(across, f, tall);
    const ink = texture(glyphs, vec2(sign.mod(8).add(gu), float(7).sub(floor(sign.div(8))).add(gv)).div(8)).r;
    const hue = hash(n.mul(1.7).add(which.mul(5)).add(40));
    const tint = mix(mix(vec3(1, 0.25, 0.6), vec3(0.2, 0.9, 1), step(0.33, hue)), vec3(1, 0.8, 0.25), step(0.66, hue));
    const lit = tint.mul(mix(0.1, 1.15, ink)).mul(sin(at.y.mul(9).sub(uT.mul(0.9))).mul(0.08).add(0.92));
    if (!lamps) return lit.mul(0.6);
    return mix(vec3(0.012, 0.014, 0.03), lit, float(1).sub(smoothstep(0.25, 0.5, length(fract(cell).sub(0.5)))));
  };

  // The canals are baked as a flat mirror; rippled, they become water. The ripples lie long across the view and
  // short up it, two sheets of them sliding over each other. A ripple tips the mirror, and a tipped mirror
  // shows something from further up or down the screen: so every light on the bank is drawn out into a
  // column of slivers that shiver, which is how a town lies in a canal at night. For the spot of water at
  // (wx, wy), which is at `quv` in the bake and `water` of it canal: the two sheets there, the ripple, and `cuv`,
  // where in the bake the tipped mirror looks instead.
  const rippled = (wx, wy, quv, water) => {
    const across = wx.sub(wy).mul(Math.SQRT1_2), away = wx.add(wy).mul(Math.SQRT1_2);
    const drift = (n) => uTW.mul(n / LOOP);                // slowly: water that shivers fast hides what floats on it
    const r1 = texture(waves, vec2(across.div(34).add(drift(3)), away.div(5.6).add(drift(22)))).rgb;
    const r2 = texture(waves, vec2(across.div(21).sub(drift(5)), away.div(3.4).sub(drift(17)))).gbr;
    const ripple = r1.sub(0.5).mul(1.2).add(r2.sub(0.5).mul(0.8));
    const slide = ripple.xy.mul(vec2(float(0.0012 * W2).div(uSpan), 0.03)).mul(water);      // of the bake's pictures, which are a half of the town across, or both
    return { r1, r2, ripple, cuv: quv.add(slide.mul(smoothstep(0.7, 0.9, texture(tex.masks, quv.add(slide)).b))) };     // never reach past the bank
  };
  // and the spot of water that lies there, at `cuv`: the one the mirror is seen from, in place of (wx, wy)
  const mirrorSpot = (wx, wy, quv, cuv) => {
    const moved = cuv.sub(quv).mul(vec2(uSpan, HM)), back = moved.y.div(SIN_E);
    return vec2(wx.add(moved.x.add(back).mul(Math.SQRT1_2)), wy.add(back.sub(moved.x).mul(Math.SQRT1_2)));
  };

  // The picture, which is nearly all of what a frame costs: it is worked out for every pixel of the display. So it is
  // drawn in tiles of five kinds (tools/post.py sorts them), and a tile's shader leaves out what its kind has none of:
  // 4 has canal in it and is worked out in full; the rest add 1 for a window that goes dark and 2 for wet ground, so
  // 0 has neither: no lamps, no rain rings, no water. What is left out would have come to nothing there, so the
  // picture is the same. `puddles`: whether rain rings show on wet ground (not in Low Power).
  const pictures = new Map();
  const picture = (kind, puddles) => {
    const key = `${kind}${+puddles}`;
    if (pictures.has(key)) return pictures.get(key);
    const watery = kind === 4, lamped = watery || kind & 1, damp = watery || kind & 2;
    const sx = positionWorld.x, sy = positionWorld.y, quv = bakeUV(sx, sy);
    const here = depthAt(sx, sy);
    const dd = here.d.sub(CAM_D);
    const wx = sx.mul(RIGHT[0]).add(sy.mul(UP[0])).add(dd.mul(DIR[0]));
    const wy = sx.mul(RIGHT[1]).add(sy.mul(UP[1])).add(dd.mul(DIR[1]));
    const masks = texture(tex.masks, quv), wet = masks.b;
    const water = watery ? smoothstep(0.7, 0.9, wet) : float(0);            // the canals; puddles are wet too, but less

    // the canals become water (rippled)
    let cuv = quv, soften = float(0), ripple, r1, r2;
    if (watery) {
      ({ r1, r2, ripple, cuv } = rippled(wx, wy, quv, water));
      soften = water.mul(1.3);                             // water this rough mirrors a little softly
    }
    // (the signs' light is a picture of half the size: all it is for is to take a little of it away again, below)
    const baked = texture(tex.base, cuv, soften).rgb, glow = texture(tex.signs, cuv).rgb, s3 = texture(tex.share, cuv).rgb;

    // Somebody is home: now and then a lit window goes dark, and one that was dark comes on. The bake marks the
    // windows that may (`lamps`: how much of the pixel's light is one's, read smoothly, and two numbers of its own, read
    // exactly), and of those LAMPS in 1 do. Each has its hour in the LOOP to go dark and a while to stay so; it
    // fades over half a second, as a lamp does. Dark, it is the glass of an empty room: a little of what it was
    // and the night's own colour. Few enough that the eye catches one only now and again.
    let lit = baked;
    if (lamped) {
      const who = texture(tex.lamps, quv), part = watery ? masks.r.mul(float(1).sub(water)) : masks.r;
      const n1 = who.g.mul(255), n2 = who.b;
      const mine = step(fract(n2.mul(61.7).add(n1.mul(0.317))), LAMPS);
      const since = fract(uTW.div(LOOP).sub(n1.add(n2).div(250))), gone = n2.mul(0.35).add(0.2), fade = 0.5 / LOOP;
      const dimmed = smoothstep(0, fade, since).sub(smoothstep(gone, gone.add(fade), since));
      lit = mix(baked, baked.mul(0.03).add(vec3(0.006, 0.007, 0.011)), part.mul(mine).mul(dimmed));
    }

    // neon: each of four circuits breathes a little, and now and then one buzzes somewhere
    const s4 = vec4(s3, float(1).sub(s3.r).sub(s3.g).sub(s3.b).max(0));
    let dim = dot(s4, uBreath);
    for (const b of buzz) {
      const near = float(1).sub(smoothstep(b.at.z.mul(0.5), b.at.z, length(vec2(sx, sy).sub(b.at.xy))));
      dim = dim.add(near.mul(b.at.w).mul(dot(s4, b.who)));
    }
    let col = lit.sub(glow.mul(dim.clamp(0, 1)));

    // The screens are dark in the bake; `screen` is what they add when they are plain white: their glow in
    // the air, on the paving, in the water. The bake's picture has that already, in a board's average colour
    // (tools/post.py), which is all there is to say of it on dry land. On the water it is a mirror's picture of a
    // screen: there it takes the colour the live screen has at the place the rippled mirror shows, in place of the average.
    let seen = vec3(...SCREEN_MEAN);
    if (watery) {
      const spot = mirrorSpot(wx, wy, quv, cuv), mx = spot.x, my = spot.y;
      let at = vec2(0), size = vec2(1), which = float(0), hit = float(0);     // the one screen this water mirrors, if any
      world.screens.forEach((sc, i) => {
        const facing = DIR[0] * sc.n[0] + DIR[1] * sc.n[1];          // the mirrored ray climbs away from the camera
        if (facing > -0.05) return;                                  // this screen faces the wrong way to be mirrored
        const px = sc.p[0] + sc.n[0] * 0.16, py = sc.p[1] + sc.n[1] * 0.16;
        const t = float(px).sub(mx).mul(sc.n[0]).add(float(py).sub(my).mul(sc.n[1])).div(facing);
        const u = mx.add(t.mul(DIR[0])).sub(px).mul(-sc.n[1]).add(my.add(t.mul(DIR[1])).sub(py).mul(sc.n[0])).div(sc.w).add(0.5);
        const v = t.mul(-DIR[2]).add(world.water_z - sc.p[2]).div(sc.h).add(0.5);
        const inside = step(0, t).mul(step(0, u)).mul(step(u, 1)).mul(step(0, v)).mul(step(v, 1)).mul(step(0.5, water));
        at = mix(at, vec2(u, v), inside), size = mix(size, vec2(sc.w, sc.h), inside), which = mix(which, float(i), inside), hit = hit.max(inside);
      });
      seen = mix(seen, board(at, size, which, false), hit);
    }
    if (watery) col = col.add(texture(tex.screen, cuv).rgb.mul(seen.sub(vec3(...SCREEN_MEAN))).div(0.85)).max(0);

    // The water's own face: it gives back a little less than it is shown and keeps a colour of its own in the
    // dark; where two ripples cross, a glint of whatever light is about.
    // (The light about is the picture, blurred. On the water that is without the screens' share of it, which the
    // mirror has above in their own colours: `screen` is half the picture's size, so one size less of it is as blurred.)
    let around = texture(tex.base, quv, float(5)).rgb;
    if (watery) around = around.sub(texture(tex.screen, quv, float(4)).rgb.mul(vec3(...SCREEN_MEAN)).div(0.85)).max(0);
    if (watery) {
      const glint = smoothstep(0.34, 0.46, r1.b.mul(r2.r)).mul(water);
      col = mix(col, col.mul(vec3(0.82, 0.9, 0.97)).add(vec3(0.002, 0.005, 0.009).mul(ripple.z.mul(2).add(1).clamp(0, 2))), water)
        .add(around.mul(1.4).add(0.004).mul(glint));
    }

    // rain rings on the water and in the puddles, laid out on the ground so they lie flat
    if (damp && (watery || puddles)) {
      const soak = wet.mul(1.6).min(1).mul(0.15);
      let rings = float(0);
      for (const [size, rate, shift] of [[0.9, 0.83, 0], [1.4, 0.61, 37.5]]) {
        const cell = vec2(wx, wy).div(size).add(2000 + shift);
        const id = floor(cell);
        const h = hash(id.x.add(id.y.mul(57)));
        const age = fract(uT.mul(rate).add(h.mul(7.31)));
        const live = step(0.45, hash(id.x.mul(3.1).add(id.y.mul(91)).add(floor(uT.mul(rate).add(h.mul(7.31))))));
        const r = length(fract(cell).sub(0.5));
        rings = rings.add(float(1).sub(smoothstep(0, 0.07, abs(r.sub(age.mul(0.42))))).mul(float(1).sub(age).pow(2)).mul(live));
      }
      col = col.add(vec3(0.75, 0.85, 1).mul(rings.mul(soak).mul(luma(around).mul(1.2).add(0.03))));
    }
    col = misted(col, sx, sy, masks.g, around);

    const m = new THREE.MeshBasicNodeMaterial();
    m.colorNode = col;
    pictures.set(key, m);
    return m;
  };
  // The tiles: for each half of the town a sheet of each kind, a run of like tiles in a row drawn as one strip. A half
  // that is out of sight is not drawn. `puddly` are the live things that Low Power does without, with the rings.
  const sheets = [], puddly = [];
  for (const s of [0, 1]) {
    const kinds = world.tiles["lr"[s]], nx = world.tiles.w, ny = world.tiles.h, x0 = s ? 0 : -W2;
    const P = [[], [], [], [], []];
    for (let j = 0; j < ny; j++) for (let i = 0, k; i < nx; i = k) {
      const kind = +kinds[j * nx + i];
      for (k = i + 1; k < nx && +kinds[j * nx + k] === kind; k++);
      const u0 = i / nx, u1 = k / nx, v0 = 1 - (j + 1) / ny, v1 = 1 - j / ny;
      for (const [u, v] of [[u0, v0], [u1, v0], [u1, v1], [u0, v0], [u1, v1], [u0, v1]]) P[kind].push(x0 + u * W2, (v - 0.5) * HM, -2400);
    }
    P.forEach((p, kind) => {
      if (!p.length) return;
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
      const mesh = new THREE.Mesh(g);
      mesh.frustumCulled = false;
      mesh.userData.within = [x0, -HM / 2, x0 + W2, HM / 2];
      scene.add(mesh);
      sheets.push({ mesh, kind });
    });
  }

  // --- the rain ---------------------------------------------------------------------------------
  // A light rain, and always the same one. Each drop is a card of its own. It picks a spot of the picture. If that
  // is level, ground or a roof (the bake marks which), the drop lands there: it comes down the line above the spot
  // as a streak and ends in a splash. If it is a wall, the drop comes down past it, just in front, and is lost at
  // the wall's foot. Either way it is hidden where the bake has something nearer than its line. Then it picks
  // another spot. The drops have no light of their own: they show what the town lights near them.
  // Two sheets of them, the second sparser, longer and fainter. For each: how wide a splash, how long a drop's
  // streak, how fast it falls, how far it is seen to fall, how bright, and how many are falling at once on a half of the town.
  const showers = [[0.26, 1.6, 9, 32.5, 1, 3170], [0.36, 2.1, 8, 43.8, 0.85, 1880]].map(([wide, long, fast, high, weight, count], sheet) => {
    // A drop is a streak and a splash. The streak is one long triangle, as wide as the drop at its head and running
    // to a point past where the tail has faded: fewer pixels than a card, and thin cards are dear for what they show.
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute([-0.5, 0, 0, 0.5, 0, 0, 0, 1.3, 0, -0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0], 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 1.3, 0, 0, 1, 0, 1, 1, 0, 1], 2));
    g.setAttribute("part", new THREE.Float32BufferAttribute([0, 0, 0, 1, 1, 1, 1], 1));
    g.setIndex([0, 1, 2, 3, 4, 5, 3, 5, 6]);
    // The town is ruled into squares with a drop to each, of a size that gives a half of the town its `count`: the
    // half, and under its lower edge as far as a drop is seen to fall, so that the rain is no thinner at the bottom
    // of the screen (down there the ground is taken to run on as it left the picture). Only the squares in sight
    // have their drop worked out, `cells`: the first of them across and up, and how many there are across (`look`).
    // So the rain is the town's, wherever the display's window on it is, and none of it falls out of sight.
    const under0 = high * COS_E, CELL = Math.sqrt(W2 * (HM + under0) / count), cells = uniform(new THREE.Vector3());
    const nth = instanceIndex.toFloat(), row = floor(nth.add(0.5).div(cells.z));
    const square = vec2(cells.x.add(nth.sub(row.mul(cells.z))), cells.y.add(row));
    const id = square.x.add(256).add(square.y.add(256).mul(1024)).toUint().add(uint(sheet * 1048576));     // the square's number: never below nothing, which `hash` cannot take
    const t = uT.mul(fast / (high + long)).add(hash(id)), fall = fract(t);
    const seed = id.mul(uint(9781)).add(floor(t).toUint().mul(uint(6271)));                         // a new one every fall
    // the spot: anywhere in its square
    const sxL = square.x.add(hash(seed)).mul(CELL), syL = square.y.add(hash(seed.add(uint(17)))).mul(CELL);
    const syIn = syL.max(-HM / 2 + 0.05);
    const farOf = (d, sy) => d.sub(CAM_D).mul(COS_E).add(sy.mul(SIN_E));                            // how deep into the picture a point is
    const spot = depthAt(sxL, syIn, float(0)), level = step(0.5, spot.level);
    const line = farOf(spot.d, syIn).sub(syIn.sub(syL).div(SIN_E)).sub(float(1).sub(level).mul(0.3));      // how deep the drop's line stands
    // its lower end, above the spot: under it at the last, while the tail runs in. Past a wall, half its fall is below the spot.
    const head = float(high).sub(fall.mul(high + long)).sub(float(1).sub(level).mul(high / 2));
    const part = attribute("part", "float");
    const open = mix(float(1), step(head, 0).mul(level), part);      // the splash's card is shut till the drop is down
    const up = mix(head.add(positionLocal.y.mul(long)).mul(COS_E), positionLocal.y.mul(0.22).sub(0.02), part);
    const at = vec3(sxL.add(up.mul(0.05).add(positionLocal.x.mul(mix(float(0.14), float(wide), part))).mul(open)), syL.add(up.mul(open)), -2399);
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    m.positionNode = at;
    // whether the bake has anything nearer than the line: asked at each end of the card, and faded between
    const clear = varying(step(-0.2, farOf(depthAt(at.x, at.y, float(0)).d, at.y).sub(line)));

    const px = positionWorld.x, py = positionWorld.y;
    const off = uv().x.sub(0.5).abs(), along = uv().y, h = varying(head), lands = varying(level), height = h.add(along.mul(long));
    const seen = mix(smoothstep(-high / 2, -high * 0.35, height).mul(float(1).sub(smoothstep(high * 0.2, high / 2, height))),
      step(0, height).mul(float(1).sub(smoothstep(high * 0.7, high, height))), lands);                  // it comes into sight, and goes: into the ground, or out of sight
    const streak = smoothstep(0, 0.1, along).mul(float(1).sub(smoothstep(0.25, 0.95, along))).mul(float(1).sub(smoothstep(0.02, 0.07, off.mul(0.14))))
      .mul(seen).mul(clear).mul(0.5);
    const rise = along.mul(0.22).sub(0.02);               // on the splash's card: metres up the screen from the spot
    const splash = float(1).sub(smoothstep(0.05, 0.5, h.negate().div(long))).mul(step(h, 0)).mul(float(1).sub(smoothstep(0.06, 0.26, off.mul(wide))))
      .mul(float(1).sub(smoothstep(0, 0.3, rise.div(SIN_E)))).mul(step(0, rise)).mul(2.2);
    const wetLight = varying(lightAt(at.x, at.y)).mul(0.9).add(vec3(0.016, 0.02, 0.03));
    const rain = wetLight.mul(mix(streak, splash, varying(part))).mul(weight).mul(float(1).sub(uStill));
    // The rain is light added to the picture, and so it was when the picture's own shader added it. A card can only
    // add to what is already on the screen, which is not the light but the light as the display wants it written
    // (brighter in the dark, to the eye's measure). So the card writes the difference the rain makes, written that
    // way: itself, as `fragmentNode`, which the kit's own writing-out (canvasOutput) leaves alone.
    const under = texture(tex.base, bakeUV(px, py), float(0)).rgb;
    const written = (c) => sRGBTransferOETF(c.mul(uGain));
    m.fragmentNode = vec4(written(under.add(rain)).sub(written(under)).max(0), 1);
    const mesh = new THREE.Mesh(g, m);
    mesh.frustumCulled = false;
    mesh.renderOrder = 0.5;      // over the picture, under everything that lives in it
    // for `look`: the squares; and how far a drop shows to the right of its spot (it comes down on a slant), to
    // the left of it (its own width), above it, and (past a wall) below it
    mesh.userData.rain = { cells, CELL, right: 0.05 * high * COS_E + wide, left: wide, above: under0, below: (high / 2 + long) * COS_E };
    scene.add(mesh);
    return mesh;
  });

  // A thing is drawn while it is in sight (`furnish`) and has not been done without (`dress`).
  const show = (mesh) => { mesh.visible = mesh.userData.seen !== false && mesh.userData.worn !== false; };
  // `sheetsOfRain`: 2; 1 in Low Power; 0 once Reduce Motion has stopped it
  let dressed = "";
  const dress = (sheetsOfRain, puddles) => {
    const next = `${sheetsOfRain}${+puddles}`;
    if (next === dressed) return;
    dressed = next;
    for (const sh of sheets) sh.mesh.material = picture(sh.kind, puddles);
    for (const mesh of puddly) mesh.userData.worn = puddles, show(mesh);
    showers.forEach((mesh, i) => { mesh.visible = i < sheetsOfRain; });
  };

  // --- small solid things: boxes and cones with a colour, a light of their own, and a flag for how to paint them --
  const boxes = (parts) => {
    const P = [], N = [], C = [], E = [];
    for (const { c, s, r, h, col = [0, 0, 0], emi = [0, 0, 0], tint = 0, taper = [1, 1], lean = [0, 0] } of parts) {      // lean: how far its top stands off its foot
      if (r) {      // a shallow cone, point up: an umbrella
        for (let i = 0; i < 8; i++) {
          const a0 = TAU * i / 8, a1 = TAU * (i + 1) / 8, am = (a0 + a1) / 2, k = Math.hypot(h, r);
          P.push(c[0], c[1], c[2] + h, c[0] + Math.cos(a0) * r, c[1] + Math.sin(a0) * r, c[2], c[0] + Math.cos(a1) * r, c[1] + Math.sin(a1) * r, c[2]);
          for (let j = 0; j < 3; j++) N.push(Math.cos(am) * h / k, Math.sin(am) * h / k, r / k), C.push(...col, tint), E.push(...emi);
        }
        continue;
      }
      const v = [];
      for (const [z, k, off] of [[c[2], [1, 1], [0, 0]], [c[2] + s[2], taper, lean]])
        for (const [ax, ay] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) v.push([c[0] + off[0] + ax * s[0] / 2 * k[0], c[1] + off[1] + ay * s[1] / 2 * k[1], z]);
      for (const [a, b, e, d, n] of [[0, 1, 5, 4, [0, -1, 0]], [1, 2, 6, 5, [1, 0, 0]], [2, 3, 7, 6, [0, 1, 0]], [3, 0, 4, 7, [-1, 0, 0]], [4, 5, 6, 7, [0, 0, 1]], [3, 2, 1, 0, [0, 0, -1]]])
        for (const i of [a, b, e, a, e, d]) P.push(...v[i]), N.push(...n), C.push(...col, tint), E.push(...emi);
    }
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3));
    g.setAttribute("col", new THREE.Float32BufferAttribute(C, 4));        // colour, and which paint covers it: 1 the first, 2 the second
    g.setAttribute("emi", new THREE.Float32BufferAttribute(E, 3));
    return g;
  };
  // `within`: for each of them, the box on the screen [left, bottom, right, top] that it is never seen out of
  // (`reach`); or one box for them all. Those with nothing in sight are not worked out or drawn (`sift`).
  const instanced = (g, count, attrs, within = null) => {
    g.instanceCount = count;
    const live = attrs.map(([name, size, data]) => {
      const a = new THREE.InstancedBufferAttribute(new Float32Array(data), size);
      g.setAttribute(name, a);
      return a;
    });
    if (within) g.userData.sift = { live, all: live.map((a) => a.array.slice()), within: Array.isArray(within[0]) ? within : Array(count).fill(within), kept: Int32Array.from({ length: count }, (v, i) => i), n: count };
    return g;
  };
  // Of a thing's instances, those with anything of them in the box `see`: they are moved up to the front of its
  // lists, still in the order they were made in, and only they are drawn. How many they are.
  const sift = (g, see) => {
    const s = g.userData.sift;
    let n = 0, same = true;
    for (let i = 0; i < s.within.length; i++) {
      const box = s.within[i];
      if (box[0] >= see[2] || box[2] <= see[0] || box[1] >= see[3] || box[3] <= see[1]) continue;
      if (s.kept[n] !== i) same = false, s.kept[n] = i;
      n++;
    }
    if (same && n === s.n) return n;
    s.n = g.instanceCount = n;
    s.live.forEach((a, k) => {
      const size = a.itemSize, all = s.all[k], some = a.array;
      for (let j = 0; j < n; j++) for (let c = 0, from = s.kept[j] * size, to = j * size; c < size; c++) some[to + c] = all[from + c];
      a.needsUpdate = true;
    });
    return n;
  };
  const add = (g, m, order, within = null) => {
    const mesh = new THREE.Mesh(g, m);
    mesh.frustumCulled = false;
    mesh.renderOrder = order;
    if (within) mesh.userData.within = within;
    scene.add(mesh);
    return mesh;
  };
  // turn a thing built facing +y to face `ahead`, a unit vector on the ground
  const turned = (v, ahead) => vec3(ahead.y.mul(v.x).add(ahead.x.mul(v.y)), ahead.y.mul(v.y).sub(ahead.x.mul(v.x)), v.z);
  // Lit like the bake around it: a little moon and sky, and mostly whatever the town is throwing there.
  // `bend` reshapes the thing as it was built, before it is turned and put in its place: a lean, a roll.
  // `light` is what falls on it, given the bake's light about it; by default just that.
  // `canopy`: this is the canopy of an umbrella. It is two metres across, so those of people standing together ran
  // through one another, and a lamp post that its holder walked by came up through the middle of it. Two things
  // stop that. A canopy is drawn after everything else that stands in the town, itself hiding nothing that comes
  // after: so of canopies that meet, the one drawn later lies wholly over the other, and that never changes, for
  // they are drawn in the order they were made in. (People it covers as it always did, by where it is: whoever
  // stands under its edge has their head out of sight.) And what the baked town hides of it is judged as if it were a
  // card standing upright on its holder's spot, facing the eye: a post or a wall is wholly before it or wholly
  // behind it, as that thing is before or behind the holder. Except under beams that are barely over it (world.low,
  // the tunnel of gates at the shrine), where a card would come through the beam overhead: there, by where it is.
  const solid = (where, ahead, paint, alpha, { second = paint, lamp = float(0), bias = 0.4, bend = (v) => v, light = (glow) => glow.mul(2.6), canopy = false } = {}) => {
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, alphaTest: 0.05, depthWrite: !canopy });
    const at = where.add(turned(bend(positionLocal), ahead));
    const seen = viewOf(at);
    m.positionNode = seen;
    let clear = shown(bias);
    if (canopy) {
      const foot = viewOf(where);
      const under = world.low.reduce((any, [x0, y0, x1, y1]) => any.max(step(x0, where.x).mul(step(where.x, x1)).mul(step(y0, where.y)).mul(step(where.y, y1))), float(0));
      const depth = mix(foot.z.sub(seen.y.sub(foot.y).mul(DIR[2] / UP[2])), seen.z, under);
      clear = step(varying(float(CAM_D).sub(depth)), depthAt(positionWorld.x, positionWorld.y).d.add(bias));
    }
    const n = turned(normalLocal, ahead);
    const own = attribute("col", "vec4"), two = step(1.5, own.a);
    const albedo = mix(mix(own.rgb, paint, own.a.min(1)), second, two);
    const facing = vec3(0.5, 0.5, 0.6).add(vec3(0.3, 0.34, 0.5).mul(max(dot(n, vec3(...MOON)), 0))).add(vec3(0.5).mul(max(n.z, 0)));
    const shaded = varying(albedo.mul(facing)), own_ = varying(attribute("emi", "vec3").add(albedo.mul(two).mul(lamp)));
    const glow = lightAt(positionWorld.x, positionWorld.y);
    m.colorNode = misted(shaded.mul(light(glow).add(vec3(0.07, 0.075, 0.11))).add(own_), positionWorld.x, positionWorld.y, varying(lowMist(at.z)), glow);
    m.opacityNode = varying(alpha).mul(clear);
    return m;
  };
  const soft = (alpha) => float(1).sub(smoothstep(0, 1, length(uv().sub(0.5)).mul(2))).pow(2).mul(typeof alpha === "number" ? alpha : varying(alpha));
  // A soft round light facing the eye, added to the picture. `core`: a second, closer one at its middle, [how many
  // times smaller, its tint], on the same card. The card stops 0.86 of the way out: past that, what even the brightest
  // of them adds is under one step of the display's 255. And it writes its light as the display wants it written
  // (see the rain), which it works out once a card and not for every pixel of it.
  const glowing = (where, size, tintNode, alpha, bias = 1.5, core = null) => {
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    m.positionNode = viewOf(where).add(vec3(positionLocal.xy.mul(size).mul(0.86), 0.5));
    const written = (tint) => varying(sRGBTransferOETF(tint.mul(uGain)));
    const out = length(uv().sub(0.5)).mul(2 * 0.86), fall = (r) => float(1).sub(smoothstep(0, 1, r)).pow(2);
    let light = written(tintNode).mul(fall(out));
    if (core) light = light.add(written(core[1]).mul(fall(out.mul(core[0]))));
    m.fragmentNode = vec4(light.mul(typeof alpha === "number" ? alpha : varying(alpha)).mul(shown(bias)), 1);
    return m;
  };
  const pool = (where, ahead, size, tintNode, alpha) => {              // and one lying on the road or the water
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    m.positionNode = viewOf(where.add(turned(vec3(positionLocal.xy.mul(size), 0), ahead)));
    m.colorNode = tintNode;
    m.opacityNode = soft(alpha).mul(shown(0.3));
    return m;
  };
  const card = () => { const g = new THREE.InstancedBufferGeometry(); g.copy(new THREE.PlaneGeometry(1, 1)); return g; };

  // --- what floats on the canals or stands at the water, mirrored in it --------------------------------------------
  // The bake's mirror has the town in it and nothing of what lives there. So over the place in the water where the
  // mirror image of a boat falls, or that of somebody down on the boat landing, lies a card, and each pixel of the
  // card works out what the water shows there: the spot of water, tipped by the very ripple that tips the baked
  // mirror (rippled, mirrorSpot); from that spot the mirrored line of sight, which climbs away from the eye; and
  // whether that strikes the thing, which for this is a few plain boxes standing square (`shape.struck`). So the
  // image is drawn out into the same slivers as the lights about it. Those on the landing are mirrored as far as the
  // line of sight clears its edge. (Nobody else is: up on a quay or a bridge it is the top of an umbrella at most, and
  // was hardly seen.) The cards are drawn under the rain, and Low Power does without them.
  // a line from `o` along `d`, and a box: how far along the box is, whether it is struck, and whether from below
  const slab = (o, d, lo, hi) => {
    const a = vec3(...lo).sub(o).div(d), b = vec3(...hi).sub(o).div(d);
    const tn = min(a, b), tf = max(a, b);
    const near = max(max(tn.x, tn.y), tn.z), far = min(min(tf.x, tf.y), tf.z);
    return { t: near, hit: step(near, far).mul(step(0, near)), under: step(max(tn.x, tn.y), tn.z) };
  };
  const facing = (part) => mix(vec3(0.62, 0.64, 0.78), vec3(0.5, 0.5, 0.6), part.under);      // as `solid` lights a side, and an underside
  // of a thing's parts (each: t, hit, and its albedo and emi unless the bake has its colours), the one struck first
  const nearest = (parts) => parts.reduce((best, { t, hit, albedo = vec3(0), emi = vec3(0) }) => {
    const nearer = hit.mul(step(t, best.t));
    return { t: mix(best.t, t, nearer), hit: best.hit.max(hit), albedo: mix(best.albedo, albedo, nearer), emi: mix(best.emi, emi, nearer) };
  }, { t: float(1e6), hit: float(0), albedo: vec3(0), emi: vec3(0) });
  const REACH = 1.3;      // metres up or down the screen that a ripple shows a thing from: more, 2 times in 100
  // the box on the screen that the mirror image of a thing of this size is in, for as long as the thing is among these places
  const imageOf = (places, [wide, tall, high], pad = 0) =>
    reach(places.map(([x, y, z]) => [x, y, 2 * world.water_z - z - high / 2]), Math.max(wide, tall + 2 * REACH) / 2 + pad);
  // `shape`: size, how wide and tall the mirror image is on the screen and how high the thing stands; struck(o, d),
  // what a line from `o` (measured from the thing's foot) along `d` strikes of it; and clear(x, y), for what stands
  // on something: 1 where a line of sight that comes up past the level of its foot there is clear of what it stands on.
  // `within`: as `instanced` takes it, for the images.
  const mirrored = (count, attrs, within, where, alpha, shape, light = (glow) => glow.mul(2.6)) => {
    const wz = world.water_z;
    const [wide, tall, high] = shape.size;
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, depthTest: false });
    const mid = viewOf(vec3(where.xy, where.z.add(high / 2).negate().add(2 * wz)));
    m.positionNode = vec3(mid.xy.add(positionLocal.xy.mul(vec2(wide, tall + 2 * REACH)).mul(step(0.01, alpha))), mid.z);
    const sx = positionWorld.x, sy = positionWorld.y, quv = bakeUV(sx, sy);
    const far = sy.mul(-UP[2]).add(wz).div(DIR[2]);                 // along the line of sight, to the water
    const wx = sx.mul(RIGHT[0]).add(sy.mul(UP[0])).add(far.mul(DIR[0])), wy = sx.mul(RIGHT[1]).add(sy.mul(UP[1])).add(far.mul(DIR[1]));
    const water = smoothstep(0.7, 0.9, texture(tex.masks, quv).b);
    const foot = varying(where);
    const o = vec3(mirrorSpot(wx, wy, quv, rippled(wx, wy, quv, water).cuv), wz).sub(foot), d = vec3(DIR[0], DIR[1], -DIR[2]);
    const got = shape.struck(o, d);
    let clear = float(1);
    if (shape.clear) {
      const p = o.add(d.mul(got.t)), edge = p.xy.sub(d.xy.mul(p.z.div(d.z))).add(foot.xy);
      clear = shape.clear(edge.x, edge.y);
    }
    const base = viewOf(where), glow = varying(lightAt(base.x, base.y));
    // Lit as `solid` lights it. Or, of what is in the bake, the bake's own picture of the place struck: the water is shown
    // the same sides of a thing as the eye is. And the water gives back a little less than it is shown (picture).
    const there = viewOf(foot.add(o).add(d.mul(got.t)));
    const lit = shape.baked ? texture(tex.base, bakeUV(there.x, there.y), float(1.3)).rgb : got.albedo.mul(light(glow).add(vec3(0.07, 0.075, 0.11))).add(got.emi);
    m.colorNode = lit.mul(vec3(0.82, 0.9, 0.97));
    m.opacityNode = got.hit.mul(water).mul(clear).mul(varying(alpha)).mul(0.9);
    puddly.push(add(instanced(card(), count, attrs, within), m, 0.45));
  };
  const PERSON = [2.2, 2.1, 2.3];      // of somebody's mirror image, the `size`
  // somebody, as `body` and `canopy` build them, but for the turn of their head and their sway: of an umbrella, its underside
  const mirroredPerson = (brolly, paint, second, lamp, clear) => ({
    size: PERSON,
    clear,
    struck: (o, d) => {
      const coat = varying(paint), over = varying(second);
      const body = slab(o, d, [-0.29, -0.25, 0], [0.29, 0.25, 1.05]), head = slab(o, d, [-0.27, -0.27, 1.05], [0.27, 0.27, 1.55]), hat = slab(o, d, [-0.3, -0.3, 1.42], [0.3, 0.3, 1.6]);
      const parts = [
        { ...body, albedo: coat.mul(facing(body)), emi: vec3(0) },
        { ...head, albedo: vec3(0.55, 0.38, 0.28).mul(facing(head)), emi: vec3(0) },
        { ...hat, albedo: (brolly ? vec3(0.01, 0.01, 0.015) : over).mul(facing(hat)), emi: vec3(0) },
      ];
      if (brolly) {
        const t = float(1.8).sub(o.z).div(d.z), p = o.xy.add(d.xy.mul(t));
        parts.push({ t, hit: step(length(p), 1.0).mul(step(0, t)), albedo: over.mul(vec3(0.5, 0.5, 0.6)), emi: over.mul(varying(lamp)) });
      }
      return nearest(parts);
    },
  });
  // a boat: boxes in its own frame, bow to +y. `parts(box, at)` lists them (as `nearest` takes them): box(lo, hi) is
  // one of them met by the line of sight, at(t) the place t along that line. `baked`: it is in the bake (mirrored).
  const mirroredBoat = (ahead, size, parts, baked = false) => ({
    size,
    baked,
    struck: (o, d) => {
      const a = varying(ahead);
      const own = (v) => vec3(a.y.mul(v.x).sub(a.x.mul(v.y)), a.x.mul(v.x).add(a.y.mul(v.y)), v.z);      // `turned`, undone
      const lo = own(o), ld = own(d).add(vec3(1e-4, 1e-4, 0));      // never dead along the boat or across it: a box has no answer for such a line
      return nearest(parts((from, to) => slab(lo, ld, from, to), (t) => lo.add(ld.mul(t))));
    },
  });

  // --- the boats moored along the canal walls: they are in the bake, and here are only their mirror images --------
  // The bake's mirror has them, but as dimly as a mirror has anything that is not a light, and the ripples smear that
  // little away: beside the lantern boats' images they seemed to have none. So theirs are drawn the same way, over
  // the bake's: hull, cabin, roof and lantern (blender/city.py, boat), each box a little within the real one, so that
  // the place struck is on the boat in the bake's picture. Not for a boat under a near wall: its image falls behind
  // that quay.
  {
    const C = world.canal[1], h = world.canal_w / 2;
    const inCanal = (x, y) => (Math.abs(y - C[1]) < h && x < C[0] + h) || (Math.abs(x - C[0]) < h && y < C[1] + h);
    // a thing's image lies as far toward the eye as the thing is high: the roof's, 2.4 m in x and in y, from a metre off the middle
    const SIZE = [6.8, 6.0, 2.55], lying = world.moored.filter(([x, y]) => inCanal(x - 3.4, y - 3.4)), mp = lying.flat();
    const p = attribute("mp", "vec4");
    mirrored(mp.length / 4, [["mp", 4, mp]], lying.map(([x, y]) => imageOf([[x, y, world.water_z - 0.15]], SIZE)), vec3(p.xy, world.water_z - 0.15), float(1), mirroredBoat(p.zw, SIZE, (box) => [
      box([-0.9, -3.3, 0], [0.9, 3.3, 0.9]), box([-0.93, -1.88, 0.9], [0.93, 1.08, 2.25]), box([-1.1, -2.1, 2.25], [1.1, 1.3, 2.5]), box([-0.2, 2.5, 1.85], [0.2, 2.9, 2.35]),
    ], true));
  }

  // --- people: walking the quays, the lane and the avenue; standing about; dancing round the drum tower --
  {
    // under an umbrella, or in nothing but a hat: the second colour is the umbrella's, or else the hat's. The canopy
    // of the umbrella is a mesh of its own, drawn after the people (see `solid`).
    const body = (brolly = true) => boxes([
      { c: [0, 0, 0], s: [0.62, 0.46, 1.05], taper: [0.85, 0.85], tint: 1 },
      { c: [0, 0, 1.05], s: [0.54, 0.54, 0.5], col: [0.55, 0.38, 0.28] },
      ...(brolly ? [
        { c: [0, 0, 1.42], s: [0.6, 0.6, 0.18], col: [0.01, 0.01, 0.015] },
        { c: [0, 0, 1.5], s: [0.06, 0.06, 0.3], col: [0.012, 0.012, 0.015] },      // the stick, up to the canopy's rim and no higher: or it shows through a neighbour's canopy laid over its own
      ] : [{ c: [0, 0, 1.42], s: [0.6, 0.6, 0.18], tint: 2 }]),
    ]);
    // Held low, close over the head: from where the eye is its near edge then hides the holder's head, and it is an
    // umbrella somebody is under. A quarter of a metre higher the head showed beneath it, and it was a hat.
    const canopy = () => boxes([{ c: [0, 0, 1.8], r: 1.0, h: 0.34, tint: 2 }]);
    const folk = (count, attrs, within, where, ahead, alpha, opts, brolly = true) => {
      add(instanced(body(brolly), count, attrs, within), solid(where, ahead, coat, alpha, opts), 2);
      if (brolly) add(instanced(canopy(), count, attrs, within), solid(where, ahead, coat, alpha, { ...opts, canopy: true }), 2.5);
    };
    const COATS = [[0.02, 0.02, 0.03], [0.05, 0.05, 0.08], [0.3, 0.05, 0.08], [0.05, 0.12, 0.3], [0.4, 0.3, 0.06], [0.35, 0.33, 0.3]];
    const UMBRELLAS = [[0.6, 0.62, 0.66], [0.6, 0.62, 0.66], [0.55, 0.03, 0.05], [0.6, 0.45, 0.04], [0.04, 0.3, 0.55], [0.5, 0.1, 0.35], [0.02, 0.02, 0.03], [0.05, 0.4, 0.3]];
    const coat = attribute("coat", "vec3"), brolly = attribute("brolly", "vec3");

    // The wet answers a foot as it does a wheel (see the cabs), only quietly: where somebody walking sets a foot down
    // in a puddle a ring opens from it, and is gone before the next step. No spray. Each ring is a card a metre and a
    // half square, lying where the foot fell; and it is there only while it has something to show. Off the puddles,
    // or with its walker standing or gone, the card is shut to nothing where its corners are worked out, and not a
    // pixel is drawn for it: there are hundreds walking, and most of the ground is not puddle.
    const STEP = Math.PI / 4.2;                                     // metres to a step: a walker bobs as |sin(4.2 × metres walked)|
    const tread = (phase, way) => {                                 // phase: 4.2 × metres walked; way: +1 while that grows, -1 while it falls
      const k = phase.div(Math.PI), f = fract(k);
      return { age: mix(float(1).sub(f), f, step(0, way)), side: fract(floor(k).mul(0.5)).mul(4).sub(1).mul(0.13) };      // a step old; left foot, right foot
    };
    const rings = (count, attrs, within, at, ahead, { age, side }, on) => {
      if (!count) return;
      const foot = vec3(at.xy.sub(ahead.mul(age.mul(STEP))).add(vec2(ahead.y, ahead.x.negate()).mul(side)), at.z);
      const mid = viewOf(foot);
      const wetAt = (dx, dy) => texture(tex.masks, bakeUV(mid.x.add(dx), mid.y.add(dy)), float(0)).b;
      const near = wetAt(0, 0).max(wetAt(0.55, 0)).max(wetAt(-0.55, 0)).max(wetAt(0, 0.32)).max(wetAt(0, -0.32));
      const open = step(0.1, near).mul(step(0.01, on)).mul(step(uStill, 0.5));
      const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
      m.positionNode = viewOf(foot.add(vec3(positionLocal.xy.mul(open.mul(1.6)), 0)));
      const old = varying(age), out = length(uv().sub(0.5)).mul(1.6);                        // metres out from the footfall
      const ring = float(1).sub(smoothstep(0, 0.12, abs(out.sub(old.mul(0.6).add(0.1)))));
      const dying = float(1).sub(old).mul(smoothstep(0, 0.1, old));
      const puddle = smoothstep(0.1, 0.4, texture(tex.masks, bakeUV(positionWorld.x, positionWorld.y)).b);
      const light = varying(luma(lightAt(mid.x, mid.y)));
      m.colorNode = texture(tex.base, bakeUV(positionWorld.x, positionWorld.y)).rgb.mul(1.2).add(vec3(0.75, 0.85, 1).mul(light.mul(1.5).add(0.07)));
      m.opacityNode = ring.mul(dying).mul(puddle).mul(varying(on)).mul(0.5).mul(shown(0.3));      // a wheel's ripples are at 0.75, and there are more of them
      puddly.push(add(instanced(card(), count, attrs, within), m, 1));
    };

    // People have dice of their own. Once they threw the town's, 2027 times; the town's are moved on as far, so that
    // whatever is thrown after them (the dance, the cabs, the boats) comes out as it did.
    for (let i = 0; i < 2027; i++) rnd();
    let dice = 0x51ed27;
    const lot = () => ((dice = Math.imul(dice ^ (dice >>> 15), 0x2c1b3c6d) ^ (dice << 7)) >>> 0) / 4294967296;

    // Those who walk. A way (blender/city.py, way) is a line of points on the ground, and a walker goes along one,
    // there and back, at a pace of their own, keeping left. Nobody appears or vanishes: every way ends out of sight
    // (but the one to the shrine), and at an end they stand a while before they turn. All the ways' points are in one
    // list. Of each: where it is, how far to either side of the line people keep from there on, and how high the
    // bridge deck from there to the next point rises (0 on the ground).
    const wa = [], wp = [], wc = [], wu = [], ww = [], points = [];      // ww: where on the screen a walker is ever seen (`reach`)
    const TURN = 3;                                                 // metres over which a corner is turned
    let most = 2;
    for (const w of world.walks) {
      const first = points.length;
      let len = 0;
      w.pts.forEach((q, k) => { points.push(new THREE.Vector4(...q)), len += k ? Math.hypot(q[0] - w.pts[k - 1][0], q[1] - w.pts[k - 1][1]) : 0; });
      most = Math.max(most, w.pts.length);
      // nobody on this way is ever seen out of this box on the screen: the way, as far to its sides as they keep, up over its bridges
      const beside = Math.max(...w.pts.map((q) => q[2])), rise = Math.max(...w.pts.map((q) => q[3]));
      const walked = reach(w.pts.flatMap(([x, y]) => [[x, y, 0], [x, y, rise + 2.5]]), beside + 2.5);
      for (let i = 0; i < w.n; i++) {
        const at = (i + lot()) / w.n, pace = 1.0 + 0.5 * lot(), side = 0.15 + 0.85 * lot(), own = lot();
        wa.push(first, w.pts.length, len);                          // the way: its first point, how many, how long
        // where in the way there and back, how many of those in a LONG (a pace, and 8 to 16 s stood at each end), how far to the side, and a number of one's own
        wp.push(at, Math.max(1, Math.round(LONG / (2 * (len / pace + 8 + 8 * ((own * 31.7) % 1))))) / LONG, side, own);
        wc.push(...COATS[Math.floor(lot() * COATS.length)]), wu.push(...UMBRELLAS[Math.floor(lot() * UMBRELLAS.length)]), ww.push(walked);
      }
    }
    {
      const a = attribute("wa", "vec3"), p = attribute("wp", "vec4"), way = uniformArray(points, "vec4");
      const lap = fract(p.x.add(uTW.mul(p.y)));
      const out = step(lap, 0.5).mul(2).sub(1);                     // out, then back
      const part = float(1).sub(abs(lap.mul(2).sub(1)));
      const wait = p.y.mul(fract(p.w.mul(31.7)).mul(8).add(8));     // of a way out or back, the share stood at each of its ends: half the stop
      const gone = part.sub(wait).div(float(1).sub(wait.mul(2))).clamp(0, 1);
      const short = fract(p.w.mul(7.3)).mul(2), span = a.z.sub(short.mul(2));      // they stop a step or two short of the end, and not all on one spot
      const far = gone.mul(span), moving = smoothstep(0, 0.8, far).mul(float(1).sub(smoothstep(span.sub(0.8), span, far)));
      const s = short.add(far).add(sin(uTW.mul(turns(61)).add(p.w.mul(TAU))).mul(0.4).add(sin(uTW.mul(turns(97)).add(p.w.mul(17))).mul(0.3)).mul(moving));   // nobody keeps a steady pace
      // keeping left; and while they stand at an end they cross to the other side of the way, to go back on its left
      const keep = out.mul(smoothstep(0, 1, part.div(wait))).mul(smoothstep(0, 1, float(1).sub(part).div(wait)));
      const point = (k) => way.element(a.x.add(a.y.sub(1).min(k)).add(0.5).toInt());      // past a way's last point: the last again, and a stretch of no length
      let from = point(0), xy = from.xy, done = float(0), fwd = vec2(0), wide = float(0), lift = float(0);
      for (let k = 1; k < most; k++) {
        const to = point(k), run = to.xy.sub(from.xy), len = length(run), dir = run.div(len.max(1e-4)), along = s.sub(done);
        xy = xy.add(dir.mul(along.clamp(0, len)));
        // which stretch they are on. For a few steps at a corner that is shared between two, so that they turn it and do not snap round
        const share = along.div(TURN).add(0.5).clamp(0, 1).sub(along.sub(len).div(TURN).add(0.5).clamp(0, 1));
        fwd = fwd.add(dir.mul(share)), wide = wide.add(from.z.mul(share));
        // over a bridge they climb its deck: a step up onto it, and the bow of it (blender/city.py, arch_bridge: zt)
        const bow = along.div(len.max(1e-4)).mul(2).sub(1);
        lift = lift.add(step(0, along).mul(step(along, len)).mul(step(0.01, from.w)).mul(float(1).sub(bow.mul(bow)).mul(from.w).add(0.14)));
        done = done.add(len), from = to;
      }
      const ahead = fwd.add(vec2(1e-5, 0)).normalize();
      const at = xy.add(vec2(ahead.y, ahead.x.negate()).mul(wide.mul(p.z).mul(keep)));
      const where = vec3(at, abs(sin(s.mul(4.2).add(p.w.mul(9)))).mul(0.045).mul(moving).add(0.16).add(lift));
      const alpha = step(p.w, uTraffic.mul(0.6).add(0.4));
      const walking = [["wa", 3, wa], ["wp", 4, wp]];
      folk(wp.length / 4, [...walking, ["coat", 3, wc], ["brolly", 3, wu]], ww, where, ahead.mul(out), alpha, { second: brolly, lamp: step(0.9, p.w).mul(0.5) });
      rings(wp.length / 4, walking, ww, vec3(at, 0.17), ahead.mul(out), tread(s.mul(4.2).add(p.w.mul(9)), out), alpha.mul(moving).mul(step(lift, 0.01)));      // no puddle up on a deck
    }

    // Those who are going nowhere, standing where the town was built with them (blender/city.py, person). Each
    // keeps a slow time of their own: they sway, shift their feet and look about, and some stroll off a little
    // way, wait there, and come back.
    for (const under of [1, 0]) {                                   // those under an umbrella, then those without
      const ia = [], ib = [], ic = [], io = [], sa = [], sb = [];   // sa, sb: those of them who stroll, for the rings their feet make
      const la = [], lb = [], lc = [], lo = [];                     // and those down on the boat landing, for the water to mirror
      const iw = [], sw = [], lw = [];                              // and where on the screen each of those is ever seen (`reach`, `imageOf`)
      for (const [x, y, z, yaw, cr, cg, cb, ur, ug, ub, held, lit, dx, dy, seen] of world.idle) {
        if (held !== under) continue;
        const far = Math.hypot(dx, dy);
        // the stroll, how many times there and back in a second, and a number of one's own
        const mine = [dx, dy, far ? Math.max(1, Math.round(LOOP * 0.7 * (0.8 + 0.4 * lot()) / (2 * far))) / LOOP : 0, lot()];
        if (!seen) continue;      // behind the town wherever they stand or stroll (tools/post.py): never drawn, though the dice are thrown for them as for anybody
        const about = reach([[x, y, z], [x, y, z + 2.2], [x + dx, y + dy, z], [x + dx, y + dy, z + 2.2]], 2);
        ia.push(x, y, z, yaw), iw.push(about);
        ib.push(...mine);
        if (far) sa.push(x, y, z, yaw), sb.push(...mine), sw.push(about);
        if (z < 0) la.push(x, y, z, yaw), lb.push(...mine), lc.push(cr, cg, cb), lo.push(ur, ug, ub, lit), lw.push(imageOf([[x, y, z], [x + dx, y + dy, z]], PERSON, 0.5));      // only the landing's foot is below the quays
        ic.push(cr, cg, cb), io.push(ur, ug, ub, lit);
      }
      const a = attribute("ia", "vec4"), b = attribute("ib", "vec4"), over = attribute("io", "vec4");
      const own = b.w.mul(40);
      const slow = uTW.mul(floor(b.w.mul(80).add(60)).mul(TAU / LOOP)).add(own);        // once round in 7 to 17 s
      const lap = fract(b.w.add(uTW.mul(b.z))), tri = float(1).sub(abs(lap.mul(2).sub(1)));
      const far = length(b.xy), gone = smoothstep(0.15, 0.85, tri);                      // with a wait at either end
      const going = smoothstep(0.15, 0.22, tri).mul(float(1).sub(smoothstep(0.78, 0.85, tri))).mul(step(0.01, far));
      const shuffle = vec2(sin(slow), sin(slow.mul(2).add(own))).mul(0.1).mul(step(0.4, fract(b.w.mul(13.7))));
      const look = a.w.add(sin(slow.mul(2).add(own.mul(3))).mul(0.5));
      const ahead = mix(vec2(cos(look), sin(look)), b.xy.div(far.max(0.01)).mul(step(lap, 0.5).mul(2).sub(1)), going).add(vec2(1e-4, 0)).normalize();
      const where = vec3(a.xy.add(b.xy.mul(gone)).add(shuffle), a.z.add(abs(sin(gone.mul(far).mul(4.2))).mul(0.045).mul(going)));
      const sway = vec2(sin(slow.mul(3).add(own.mul(5))).mul(0.04), sin(slow.mul(2).add(own.mul(2))).mul(0.02));
      const standing = [["ia", 4, ia], ["ib", 4, ib], ["coat", 3, ic], ["io", 4, io]];
      folk(ia.length / 4, standing, iw, where, ahead, float(1), { second: over.rgb, lamp: over.a, bend: (v) => v.add(vec3(sway.mul(v.z), 0)) }, !!under);
      if (la.length) {
        const [lx, ly, reach] = world.landing;
        mirrored(la.length / 4, [["ia", 4, la], ["ib", 4, lb], ["coat", 3, lc], ["io", 4, lo]], lw, where, float(1),
          mirroredPerson(!!under, coat, over.rgb, over.a, (x, y) => step(reach, float(lx + ly).sub(x).sub(y))));      // out past the landing's edge
      }
      rings(sa.length / 4, [["ia", 4, sa], ["ib", 4, sb]], sw, vec3(where.xy, a.z.add(0.01)), ahead, tread(gone.mul(far).mul(4.2), step(lap, 0.5).mul(2).sub(1)), going);
    }

    // The dance round the drum tower: two rings, one going each way. A step runs round each ring like a wave,
    // and as it comes by everybody turns in to the tower, leans to it, and turns out again.
    const da = [], dc = [], du = [];
    for (const [r, n] of world.dance.rings) {
      const way = da.length ? -1 : 1;
      const laps = Math.max(1, Math.round(LOOP * 0.7 / (TAU * r)));
      for (let i = 0; i < n; i++) {
        da.push(r, (i + 0.4 * rnd()) / n, way * laps / LOOP, rnd());
        dc.push(...pick([[0.05, 0.12, 0.4], [0.45, 0.05, 0.06], [0.35, 0.33, 0.3]])), du.push(...pick([[0.55, 0.03, 0.05], [0.7, 0.66, 0.6]]));
      }
    }
    {
      const p = attribute("da", "vec4");
      const [cx, cy] = world.dance.c, round = Math.max(...world.dance.rings.map(([r]) => r));
      const angle = p.y.add(uTW.mul(p.z)).mul(TAU);
      const wave = uTW.mul(turns(128)).add(p.y.mul(TAU * 3));       // by once in 8 s, three of them to a ring
      const where = vec3(vec2(cos(angle), sin(angle)).mul(p.x).add(vec2(...world.dance.c)), abs(sin(wave.mul(2))).mul(0.07).add(0.16));
      const face = angle.add(p.z.sign().mul(Math.PI / 2)).add(sin(wave).mul(0.9));
      folk(da.length / 4, [["da", 4, da], ["coat", 3, dc], ["brolly", 3, du]], reachBlock(cx - round, cy - round, cx + round, cy + round, 0, 2.5, 2), where, vec2(cos(face), sin(face)), float(1),
        { second: brolly, bend: (v) => v.add(vec3(sin(wave).mul(0.05).mul(v.z), 0, 0)) });
    }
  }

  // --- the boxes on the cranes' hooks ---------------------------------------------------------
  // In the bake for their shadows, hung here to swing: a slow pendulum on its ropes, mostly the way the trolley runs,
  // a hand's breadth or two at the box and no more. Each is built hanging down from its trolley at z = 0, so that a
  // swing is a lean that grows with the drop, and the ropes stay straight from the trolley to the spreader.
  world.loads.forEach(({ p, zb, way, frame, box }, i) => {
    const drop = zb - p[2], rope = [0.012, 0.012, 0.015];
    const hung = boxes([
      ...[[-2.6, -1], [2.6, -1], [2.6, 1], [-2.6, 1]].map(([ax, ay]) => ({ c: [ax, ay, drop + 2.86], s: [0.08, 0.08, -drop - 2.86], lean: [-ax / 2, 0], col: rope })),
      { c: [0, 0, drop + 2.56], s: [6.2, 2.6, 0.3], col: frame },
      { c: [0, 0, drop], s: [6.06, 2.44, 2.56], col: box },
    ]);
    const beat = uTW.mul(turns(Math.round(LOOP / (TAU * Math.sqrt(-drop / 9.8))))).add(i * 2.4);      // the time a rope that long takes
    const along = sin(beat).mul(0.02).add(sin(beat.mul(2).add(1.3)).mul(0.005)), across = sin(uTW.mul(turns(113 + 12 * i)).add(i)).mul(0.006);
    const swing = vec3(along.mul(way[0]).sub(across.mul(way[1])), along.mul(way[1]).add(across.mul(way[0])), 0);
    // corrugated, as the boxes stacked in the bake are (look.py, M_attr): ribs down its sides
    const on = varying(attribute("position", "vec3")), side = varying(step(abs(attribute("normal", "vec3").z), 0.5));      // as built: positionLocal is by now where it is seen
    const ribs = float(1).sub(step(fract(on.x.add(on.y).add(p[0] + p[1]).div(0.32)), 0.5).mul(step(on.z, drop + 2.55)).mul(side).mul(0.3));
    const dim = vec3(0.07, 0.075, 0.11);
    add(instanced(hung, 1, [], reach([p, [p[0], p[1], zb]], 5)), solid(vec3(...p), vec2(0, 1), vec3(0), float(1),
      { bend: (v) => v.sub(swing.mul(v.z)), light: (glow) => glow.mul(2.6).add(dim).mul(ribs).sub(dim) }), 2);
  });

  // --- cabs on the avenue's road ------------------------------------------------------------
  {
    const PAINTS = [[0.75, 0.55, 0.05], [0.75, 0.55, 0.05], [0.06, 0.06, 0.08], [0.6, 0.6, 0.64], [0.55, 0.06, 0.08], [0.06, 0.25, 0.6], [0.05, 0.45, 0.4], [0.6, 0.2, 0.5]];
    const la = [], lb = [], lp = [], lc = [];      // lp: where along its lane a cab starts, its laps a second, and how busy the road must be for it to be out
    const lw = [];                                 // and where on the screen it is ever seen: its lane, with its lamps on the road ahead and its ripples behind
    for (const lane of world.lanes) {
      const len = Math.hypot(...lane.b.map((v, i) => v - lane.a[i]));
      const loops = Math.max(1, Math.round(LOOP * lane.speed / len));
      const road = reach([lane.a, lane.b, [lane.a[0], lane.a[1], 2], [lane.b[0], lane.b[1], 2]], 14);
      for (let i = 0; i < lane.n; i++) {
        la.push(...lane.a), lb.push(...lane.b);
        lp.push((i + 0.15 + 0.7 * rnd()) / lane.n, loops / LOOP, rnd());
        lc.push(...pick(PAINTS)), lw.push(road);
      }
    }
    const N = lp.length / 3, moving = [["la", 3, la], ["lb", 3, lb], ["lp", 3, lp]];
    const a = attribute("la", "vec3"), b = attribute("lb", "vec3"), p = attribute("lp", "vec3"), paint = attribute("lc", "vec3");
    const along = fract(p.x.add(uTW.mul(p.y)));
    const ahead = b.sub(a).xy.normalize();
    const alpha = smoothstep(0, 0.03, along).mul(float(1).sub(smoothstep(0.97, 1, along))).mul(step(p.z, uTraffic));
    const DARK = [0.012, 0.012, 0.015], GLASS = [0.02, 0.03, 0.06];

    // on the road, on four wheels: built as the parked ones in the bake are (blender/city.py, car)
    const wheels = [-1, 1].flatMap((sx) => [-1.35, 1.35].flatMap((y) => [
      { c: [sx * 0.98, y, 0], s: [0.3, 0.72, 0.7], col: DARK },
      { c: [sx * 1.14, y, 0.17], s: [0.04, 0.36, 0.36], col: [0.35, 0.36, 0.4] },
    ]));
    const onRoad = mix(a, b, along);
    add(instanced(boxes([
      ...wheels,
      { c: [0, 0, 0.34], s: [2.0, 4.4, 0.6], taper: [0.92, 0.94], tint: 1 },
      { c: [0, -0.3, 0.94], s: [1.7, 2.3, 0.55], taper: [0.8, 0.75], col: GLASS },
      { c: [0, 2.2, 0.55], s: [1.6, 0.08, 0.16], emi: [1.2, 1.1, 0.9] },
      { c: [0, -2.2, 0.6], s: [1.6, 0.08, 0.14], emi: [1.0, 0.06, 0.04] },
    ]), N, [...moving, ["lc", 3, lc]], lw), solid(onRoad, ahead, paint, alpha), 2);
    // headlamps on the wet road ahead
    add(instanced(card(), N, moving, lw), pool(vec3(onRoad.xy.add(ahead.mul(5.2)), a.z.add(0.03)), ahead, vec2(3.2, 7), vec3(1, 0.88, 0.7), alpha.mul(0.3)), 1);
    // And the wet road answers. Where a cab has just crossed a puddle the puddle shivers, ripples opening out from its
    // wheels and dying away behind it; and off the puddle it is crossing a little spray hangs at its tail. On dry
    // stone, nothing.
    {
      const puddle = smoothstep(0.1, 0.4, texture(tex.masks, bakeUV(positionWorld.x, positionWorld.y)).b);
      const light = luma(lightAt(positionWorld.x, positionWorld.y));
      const lying = () => new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
      const m = lying();
      m.positionNode = viewOf(vec3(onRoad.xy, a.z.add(0.03)).add(turned(vec3(positionLocal.x.mul(5), positionLocal.y.mul(12).sub(7.8), 0), ahead)));
      const behind = float(1).sub(uv().y).mul(12), side = uv().x.sub(0.5).mul(2).abs();      // metres astern of its tail; 0 down its track to 1 at the edge
      const wobble = texture(waves, positionWorld.xy.div(7)).r.mul(5);                         // no ripple runs straight
      const ripple = smoothstep(0.1, 1, sin(side.mul(7).sub(behind.mul(1.3)).add(wobble).sub(uTW.mul(turns(640))))).pow(2);
      const dying = float(1).sub(behind.div(12)).pow(2).mul(smoothstep(0, 1, behind)).mul(float(1).sub(smoothstep(0.55, 1, side)));
      // a ripple shows by what the puddle has in it: the lights it mirrors, and a little of the sky's grey
      m.colorNode = texture(tex.base, bakeUV(positionWorld.x, positionWorld.y)).rgb.mul(1.2).add(vec3(0.75, 0.85, 1).mul(light.mul(1.5).add(0.07)));
      m.opacityNode = ripple.mul(dying).mul(puddle).mul(varying(alpha)).mul(0.75).mul(shown(0.3));
      puddly.push(add(instanced(card(), N, moving, lw), m, 1));
      const s = lying();
      s.positionNode = viewOf(vec3(onRoad.xy.sub(ahead.mul(3.6)), a.z.add(0.5))).add(vec3(positionLocal.xy.mul(vec2(5, 2.4)), 0.5));
      s.colorNode = vec3(0.8, 0.88, 1).mul(light.mul(2.5).add(0.3));
      s.opacityNode = soft(alpha.mul(0.48)).mul(puddle).mul(shown(1));
      puddly.push(add(instanced(card(), N, moving, lw), s, 3));
    }
  }

  // --- lantern boats: down the Lantern Canal, round the bend, down the Grand Canal ---------------
  {
    const [A, C, E] = world.canal, R = 20;
    const S1 = C[0] - R - A[0], SA = Math.PI / 2 * R, S2 = C[1] - R - E[1], LEN = S1 + SA + S2;
    const N = 10, bp = [], bc = [];
    // where on the screen they are ever seen, boat and lamp and wake and mirror image: about the canals they sail
    const afloat = reach([A, C, E].flatMap(([x, y]) => [[x, y, world.water_z - 2], [x, y, world.water_z + 1.5]]), 12);
    const LANE = 3.4, HALF = 0.97;      // each keeps this far to its right of the middle of the canal; half a boat's beam
    const loops = Math.max(1, Math.round(LOOP * 2.3 / LEN));
    for (let i = 0; i < N; i++) {
      const back = i % 2;
      // where along the way, how far off the middle of the canal, which way, and a number of its own
      bp.push((Math.floor(i / 2) + 0.2 + 0.6 * rnd()) / (N / 2), back ? LANE : -LANE, back ? -1 : 1, rnd());
      bc.push(...[[0.5, 0.2, 0.08], [0.12, 0.35, 0.42], [0.5, 0.1, 0.1], [0.45, 0.36, 0.12], [0.3, 0.16, 0.4]][i % 5]);
    }
    const p = attribute("bp", "vec4");
    const t = fract(p.x.add(uTW.mul(loops / LOOP)));
    const s = mix(float(1).sub(t), t, p.z.mul(0.5).add(0.5)).mul(LEN);
    // A barge lies loading under the crane, across the east half of the Grand Canal, right where the boats bound up
    // the canal would go. So past it both lines of boats bear away to the west: the up-bound to clear the barge by
    // ROOM, the down-bound as far again beyond them, and back to their own side after, over EASE metres from either
    // end of the barge. That leaves every boat straight on its own side again a length short of the avenue's
    // bridge, whose piers stand in the middle of the canal with a boat's way either side.
    const [bargeW, bargeS, , bargeN] = world.barge, ROOM = 1.6, EASE = 15;
    const upAt = bargeW - ROOM - HALF - C[0], downAt = upAt - 2 * HALF - 2.3;      // off the middle of the canal, beside the barge
    const lean = select(p.y.greaterThan(0), float(upAt - LANE), float(downAt + LANE));
    const veer = (y) => smoothstep(-(bargeN + EASE), -bargeN, y.negate()).mul(float(1).sub(smoothstep(-bargeS, -(bargeS - EASE), y.negate())));
    const south = (along) => float(C[1] - R + S1 + SA).sub(along);      // how far down the Grand Canal, as a y
    // the way down the canals: the place `along` metres from the start and `off` metres to the side of the middle
    const way = (along, off) => {
      const phi = along.sub(S1).div(R).clamp(0, Math.PI / 2);
      return select(along.lessThan(S1), vec2(along.add(A[0]), off.add(C[1])),
        select(along.lessThan(S1 + SA), vec2(sin(phi), cos(phi)).mul(off.add(R)).add(vec2(C[0] - R, C[1] - R)), vec2(off.add(C[0]).add(lean.mul(veer(south(along)))), south(along))));
    };
    const xy = way(s, p.y);
    // the bow comes round a little before the boat does and straightens a little after, as a boat's does: round the
    // bend, and bearing away past the barge (there it points down the way two metres on)
    const bow = smoothstep(S1 - 7, S1 + SA + 7, s).mul(Math.PI / 2);
    const on = south(s).sub(p.z.mul(2)), bearing = veer(on.add(1)).sub(veer(on.sub(1))).div(2).mul(lean);
    const ahead = normalize(vec2(cos(bow).sub(bearing), sin(bow).negate())).mul(p.z);
    const where = vec3(xy, sin(uTW.mul(turns(400)).add(p.w.mul(TAU))).mul(0.05).add(world.water_z - 0.15));
    // and the water rocks it a little, side to side and end to end
    const roll = sin(uTW.mul(turns(300)).add(p.w.mul(TAU))).mul(0.06), pitch = sin(uTW.mul(turns(230)).add(p.w.mul(29))).mul(0.025);
    const rocked = (v) => v.add(vec3(v.z.mul(roll).negate(), v.z.mul(pitch).negate(), v.x.mul(roll).add(v.y.mul(pitch))));
    const alpha = smoothstep(0, 0.02, t).mul(float(1).sub(smoothstep(0.98, 1, t)));
    // Low in the water: nothing stands more than 1.45 m off it, so the whole boat clears the flat
    // avenue bridge, whose deck hangs 1.5 m over the canal, and the bake's depth hides it under there.
    const WINDOW = [1.0, 0.62, 0.25];
    const g = instanced(boxes([
      { c: [0, 0, 0], s: [1.7, 6.4, 0.7], taper: [1.3, 1.12], tint: 1 },
      { c: [0, -0.4, 0.7], s: [1.8, 3.0, 0.55], col: [0.3, 0.22, 0.16] },
      { c: [0.91, -0.4, 0.8], s: [0.05, 2.3, 0.35], emi: WINDOW },
      { c: [-0.91, -0.4, 0.8], s: [0.05, 2.3, 0.35], emi: WINDOW },
      { c: [0, -1.92, 0.8], s: [1.3, 0.05, 0.35], emi: WINDOW },
      { c: [0, -0.4, 1.25], s: [2.2, 3.4, 0.16], taper: [0.75, 0.92], col: [0.5, 0.12, 0.1] },
      { c: [0, 2.7, 0.7], s: [0.08, 0.08, 0.35], col: [0.03, 0.03, 0.04] },
      { c: [0, 2.7, 1.05], s: [0.4, 0.4, 0.36], emi: [1.3, 0.5, 0.12] },
    ]), N, [["bp", 4, bp], ["bc", 3, bc]], afloat);
    // lit mostly by its own lamp and windows: what lies in the water about it is the town's reflection, not light falling on it
    const lamplit = (glow) => mix(vec3(luma(glow)), glow, 0.25).mul(0.9).add(vec3(0.3, 0.2, 0.1));
    add(g, solid(where, ahead, attribute("bc", "vec3"), alpha, { bias: 0.15, bend: rocked, light: lamplit }), 2);
    // and in the water its image: hull, cabin with its lit windows, roof and lamp, as above but for the rocking
    mirrored(N, [["bp", 4, bp], ["bc", 3, bc]], afloat, where, alpha, mirroredBoat(ahead, [6.6, 5.0, 1.4], (box, at) => {
      const hull = box([-0.97, -3.4, 0], [0.97, 3.4, 0.7]), cabin = box([-0.9, -1.9, 0.7], [0.9, 1.1, 1.25]);
      const roof = box([-1.0, -2.05, 1.25], [1.0, 1.25, 1.41]), lamp = box([-0.2, 2.5, 1.05], [0.2, 2.9, 1.41]);
      const p = at(cabin.t);
      const pane = step(0.8, p.z).mul(step(p.z, 1.15)).mul(step(0.89, abs(p.x)).mul(step(-1.55, p.y)).mul(step(p.y, 0.75)).max(step(p.y, -1.89).mul(step(abs(p.x), 0.65))));
      return [
        { ...hull, albedo: varying(attribute("bc", "vec3")).mul(facing(hull)), emi: vec3(0) },
        { ...cabin, albedo: vec3(0.3, 0.22, 0.16).mul(facing(cabin)), emi: vec3(...WINDOW).mul(pane) },
        { ...roof, albedo: vec3(0.5, 0.12, 0.1).mul(facing(roof)), emi: vec3(0) },
        { ...lamp, albedo: vec3(0), emi: vec3(1.3, 0.5, 0.12) },
      ];
    }), lamplit);
    const boats = () => instanced(card(), N, [["bp", 4, bp]], afloat);
    add(boats(), glowing(where.add(vec3(ahead.mul(2.7), 1.2)), 4.2, vec3(1, 0.5, 0.15), alpha.mul(0.5), 0.2), 3);
    // and its light lying on the water around the boat
    add(boats(), pool(where.add(vec3(ahead.mul(1.4), 0.25)), ahead, vec2(8, 12), vec3(1, 0.5, 0.15), alpha.mul(0.28)), 1);
    // and under it the dark of its own hull in the water, which is what lets a boat be seen on a canal full of lights
    {
      const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false });
      m.positionNode = viewOf(vec3(where.xy.sub(0.6), world.water_z + 0.02).add(turned(vec3(positionLocal.xy.mul(vec2(6, 12)), 0), ahead)));
      m.colorNode = vec3(0.004, 0.006, 0.012);
      m.opacityNode = soft(alpha.mul(0.75)).mul(shown(0.3));
      add(boats(), m, 0.4);
    }
    // And the wake it leaves: two lines opening out behind the stern and the churned water between them. It lies
    // on the water where the boat has been, so round the bend it curves away behind, along the way the boat came.
    {
      const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
      const behind = float(15).sub(positionLocal.y.mul(24));          // metres astern, 3 to 27
      m.positionNode = viewOf(vec3(way(s.sub(p.z.mul(behind)), p.y.add(positionLocal.x.mul(8))), world.water_z + 0.03));
      const back = float(1).sub(uv().y), off = abs(uv().x.sub(0.5)), arm = back.mul(0.36).add(0.1);
      const lines = float(1).sub(smoothstep(0.02, 0.085, abs(off.sub(arm)))).mul(sin(back.mul(60).sub(uT.mul(2.2))).mul(0.25).add(0.75));
      const churn = float(1).sub(smoothstep(0, arm.mul(0.8), off)).mul(texture(waves, positionWorld.xy.div(6)).r.mul(1.3).sub(0.2).clamp(0, 1)).mul(0.8);
      m.colorNode = lightAt(positionWorld.x, positionWorld.y).mul(3).add(vec3(0.045, 0.06, 0.08));
      m.opacityNode = lines.add(churn).mul(float(1).sub(back).pow(1.2)).mul(smoothstep(0, 0.05, back)).mul(varying(alpha)).mul(0.8).mul(shown(0.3));
      const strip = new THREE.InstancedBufferGeometry();
      strip.copy(new THREE.PlaneGeometry(1, 1, 1, 16));               // in pieces, to bend
      add(instanced(strip, N, [["bp", 4, bp]], afloat), m, 1);
    }
  }

  // --- the koi of light over the festival: two holograms swimming round above the drum tower ---
  {
    const K = world.koi, FAR = Math.max(...K.parts.map((q) => -q[1]));
    // where they are ever seen: round the ring they swim, and down to the square their light falls on
    const aloft = reachBlock(K.c[0] - K.r - 3, K.c[1] - K.r - 3, K.c[0] + K.r + 3, K.c[1] + K.r + 3, 0, K.z + 3, 6);
    // The fish comes laid out straight (blender/city.py, holo_koi): out from the ring, back from the nose, up.
    // Here it is bent round the ring, nose first, once round in 32 s, and a wave runs down it to the tail.
    const place = (v, nose) => {
      const t = v.y.negate().div(FAR), beat = uTW.mul(turns(640));
      const r = v.x.add(sin(t.mul(7).sub(beat)).mul(0.55).mul(t)).add(K.r), a = nose.add(v.y.div(K.r));
      return vec3(cos(a).mul(r).add(K.c[0]), sin(a).mul(r).add(K.c[1]), v.z.add(K.z).add(sin(t.mul(4).sub(beat.mul(0.5))).mul(0.4)));
    };
    const round = uTW.mul(turns(32));
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, alphaTest: 0.05 });
    m.positionNode = viewOf(place(positionLocal, attribute("ka", "float").add(round)));
    const what = attribute("col", "vec4").r;                        // body 0, patch 1, eye 2
    const light = mix(attribute("kb", "vec3"), attribute("kp", "vec3").mul(1.3), step(0.5, what)).mul(normalLocal.z.mul(0.12).add(0.88));
    const lines = sin(positionWorld.y.mul(14).sub(uT.mul(2.5))).mul(0.09).add(0.91);     // the projectors' lines climbing through it
    m.colorNode = mix(varying(light).mul(lines), vec3(0.01, 0.012, 0.02), step(1.5, varying(what)));
    m.opacityNode = shown(1).mul(0.92);
    add(instanced(boxes(K.parts.map(([x, y, z, sx, sy, sz, kind]) => ({ c: [x, y, z], s: [sx, sy, sz], col: [kind, 0, 0] }))), K.fish.length,
      [["ka", 1, K.fish.map((f) => f.a)], ["kb", 3, K.fish.flatMap((f) => f.body)], ["kp", 3, K.fish.flatMap((f) => f.patch)]], aloft), m, 2);

    // its glow in the wet air, and its light on the square below, each at three places down its length
    const spots = K.fish.flatMap((f) => [0.12, 0.45, 0.8].map((t) => [f.a, -t * FAR, ...f.body]));
    const marks = () => instanced(card(), spots.length, [["ks", 2, spots.flatMap((q) => q.slice(0, 2))], ["kc", 3, spots.flatMap((q) => q.slice(2))]], aloft);
    const spot = attribute("ks", "vec2"), tint = attribute("kc", "vec3");
    const at = place(vec3(0, spot.y, 0), spot.x.add(round));
    add(marks(), glowing(at, 9, tint.mul(0.45), 0.5), 3);
    add(marks(), pool(vec3(at.xy, 0.12), vec2(1, 0), vec2(11, 11), tint.mul(0.5), 0.3), 1);
  }

  // --- the lanterns on their strings: across the Lantern Canal and the market lane, and out from the drum tower ---
  // The bake has their light on the town and in the water, but not the sight of them (blender/final.py). These
  // hang in their place and sway: a string swings on its two ends, a ripple runs along it, and each lantern
  // swings a little further than its string does.
  {
    const la = [], lb = [], lq = [], lc = [], wa = [], wb = [], wq = [];
    const lw = [], ww = [];      // and for each lantern and each length of string, where on the screen it is ever seen (`reach`)
    for (const [ax, ay, az, bx, by, bz, sag, n, r, g, b, size] of world.strings) {
      const own = rnd() * TAU;
      const hangs = reach([[ax, ay, az], [bx, by, bz], [ax, ay, az - sag - 2 * size], [bx, by, bz - sag - 2 * size]], sag + 7 * size);      // as far as it swings, and its lanterns glow
      for (let i = 0; i < n; i++) {
        wa.push(ax, ay, az), wb.push(bx, by, bz), wq.push(i / n, (i + 1) / n, sag, own), ww.push(hangs);                       // a length of the string
        if (i) la.push(ax, ay, az), lb.push(bx, by, bz), lq.push(i / n, sag, size, own), lc.push(r, g, b), lw.push(hangs);     // and the lantern at its start
      }
    }
    // where the point `f` of the way along a string is just now, and how far the string has swung
    const hang = (a, b, f, sag, own) => {
      const along = b.sub(a), side = vec2(along.y, along.x.negate()).normalize();
      const time = uTW.mul(floor(own.mul(13).add(200)).mul(TAU / LOOP));                  // each string to its own 4 or 5 s
      // through 7 degrees or so each way, and a short string through more, as a short pendulum does: the lane's
      // hang only 0.7 m, and at the angle of the canal's 2 m they did not seem to move at all
      const wide = float(0.158).div(sag.pow(0.3));
      const swing = sin(time.add(own)).add(sin(time.mul(2).add(own.mul(1.7)).add(f.mul(5))).mul(0.4)).mul(wide);
      const droop = float(1).sub(f.mul(2).sub(1).mul(f.mul(2).sub(1))).mul(sag);
      return { at: mix(a, b, f).add(vec3(side.mul(sin(swing)), cos(swing).negate()).mul(droop)), swing, side };
    };

    // the string: a ribbon that keeps its width to the eye
    {
      const a = attribute("wa", "vec3"), b = attribute("wb", "vec3"), q = attribute("wq", "vec4");
      const v0 = viewOf(hang(a, b, q.x, q.z, q.w).at), v1 = viewOf(hang(a, b, q.y, q.z, q.w).at);
      const run = v1.xy.sub(v0.xy).normalize();
      const m = new THREE.MeshBasicNodeMaterial({ transparent: true, alphaTest: 0.05, side: THREE.DoubleSide });
      m.positionNode = mix(v0, v1, positionLocal.y.add(0.5)).add(vec3(vec2(run.y.negate(), run.x).mul(positionLocal.x.mul(0.07)), 0));
      m.colorNode = vec3(0.012, 0.012, 0.015);
      m.opacityNode = shown(0.5);
      add(instanced(card(), wq.length / 4, [["wa", 3, wa], ["wb", 3, wb], ["wq", 4, wq]], ww), m, 2);
    }

    // the lanterns: paper round a light, turned on a lathe as the bake's are (blender/look.py, LANTERN), hung from the top
    const SHAPE = [[0.3, 0], [0.8, 0.3], [1, 0.9], [0.8, 1.5], [0.3, 1.8]], P = [];
    const ring = (r, z, i) => [Math.cos(TAU * i / 8) * r, Math.sin(TAU * i / 8) * r, z - 1.8];
    for (let i = 0; i < 8; i++) {
      for (let j = 0; j + 1 < SHAPE.length; j++) {
        const [r0, z0] = SHAPE[j], [r1, z1] = SHAPE[j + 1];
        for (const v of [ring(r0, z0, i), ring(r0, z0, i + 1), ring(r1, z1, i + 1), ring(r0, z0, i), ring(r1, z1, i + 1), ring(r1, z1, i)]) P.push(...v);
      }
      for (const [r, z] of [SHAPE[0], SHAPE[SHAPE.length - 1]]) P.push(0, 0, z - 1.8, ...ring(r, z, i), ...ring(r, z, i + 1));     // closed below and above
    }
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
    const a = attribute("la", "vec3"), b = attribute("lb", "vec3"), q = attribute("lq", "vec4");
    const paper = attribute("lc", "vec3").pow(0.7);        // lit from inside, the paper's colour pales a little
    const hung = hang(a, b, q.x, q.y, q.w);
    const further = (below) => vec3(hung.side.mul(below.negate().mul(q.z)).mul(hung.swing.mul(1.2)), 0);      // a lantern's own swing, most at its foot
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, alphaTest: 0.05, side: THREE.DoubleSide });
    m.positionNode = viewOf(hung.at.add(positionLocal.mul(q.z)).add(further(positionLocal.z)));
    const belly = varying(sin(positionLocal.z.div(-1.8).mul(Math.PI)));                                     // brightest round the middle, where the light is
    m.colorNode = paper.mul(belly.mul(0.5).add(0.8));
    m.opacityNode = shown(0.5);
    add(instanced(g, lq.length / 4, [["la", 3, la], ["lb", 3, lb], ["lq", 4, lq], ["lc", 3, lc]], lw), m, 2);
    // And its glow in the wet air, as through a diffusion filter: a wide faint one, and a close bright one at its
    // middle. Less of it than the neon has (the bake gives the signs theirs), for a paper lantern is the dimmer light.
    const middle = hung.at.add(vec3(0, 0, q.z.mul(-0.9))).add(further(float(-0.9)));
    add(instanced(card(), lq.length / 4, [["la", 3, la], ["lb", 3, lb], ["lq", 4, lq], ["lc", 3, lc]], lw), glowing(middle, q.z.mul(15), paper.mul(0.13), 0.6, 1, [15 / 6, paper.mul(0.42)]), 3);
  }

  // --- the shrine garden: fireflies over the gravel and the pond, and petals coming down off the blossom ---
  {
    const [x0, y0, x1, y1] = world.garden.r, FLIES = 70;
    const fa = [], fb = [], pa = [], pb = [], pw = [];
    for (let i = 0; i < FLIES; i++) fa.push(x0 + 3 + (x1 - x0 - 6) * rnd(), y0 + 3 + (y1 - y0 - 6) * rnd(), 0.5 + 2.2 * rnd()), fb.push(rnd(), rnd(), rnd());
    for (const [x, y, s] of world.garden.blossoms) {
      const falls = reachBlock(x - 1.5 * s, y - 1.5 * s - 0.9, x + 1.5 * s + 1.6, y + 1.5 * s, 0, 4 * s, 1);      // as far as its petals come down the wind
      for (let i = 0; i < 6; i++) pa.push(x + (rnd() - 0.5) * 3 * s, y + (rnd() - 0.5) * 3 * s, (2.6 + 1.4 * rnd()) * s), pb.push(rnd(), rnd(), rnd()), pw.push(falls);
    }
    {
      // each wanders about its own spot, once round in 10 to 25 s, and glows and goes dark every 3 to 5
      const home = attribute("fa", "vec3"), own = attribute("fb", "vec3");
      const slow = uTW.mul(floor(own.x.mul(60).add(40)).mul(TAU / LOOP));
      const at = home.add(vec3(sin(slow.add(own.y.mul(40))).mul(2.2), sin(slow.mul(2).add(own.z.mul(40))).mul(1.6), sin(slow.mul(3).add(own.x.mul(40))).mul(0.5)));
      const lit = sin(uTW.mul(floor(own.y.mul(100).add(200)).mul(TAU / LOOP)).add(own.z.mul(40))).mul(0.5).add(0.5).pow(4);
      add(instanced(card(), FLIES, [["fa", 3, fa], ["fb", 3, fb]], reachBlock(x0, y0, x1, y1, 0, 3.5, 3)), glowing(at, 0.7, vec3(0.75, 1, 0.3), lit.mul(0.9), 0.6), 3);
    }
    {
      // a petal lets go, comes down in 9 to 15 s, a little down the wind and fluttering, and another lets go
      const from = attribute("pa", "vec3"), own = attribute("pb", "vec3");
      const fall = fract(own.x.add(uTW.mul(floor(own.y.mul(40).add(70)).div(LOOP))));
      const flutter = sin(fall.mul(31).add(own.z.mul(40)));
      const at = vec3(from.xy.add(vec2(1.6, -0.9).mul(fall)).add(vec2(flutter, flutter.mul(0.6)).mul(0.25)), from.z.mul(float(1).sub(fall)).add(0.12));
      const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false });
      m.positionNode = viewOf(at).add(vec3(positionLocal.xy.mul(vec2(0.2, 0.13)), 0.3));
      m.colorNode = vec3(0.95, 0.62, 0.72).mul(lightAt(positionWorld.x, positionWorld.y).mul(2.4).add(0.2));
      m.opacityNode = varying(smoothstep(0, 0.08, fall).mul(float(1).sub(smoothstep(0.9, 1, fall))).mul(0.9)).mul(shown(0.5));
      add(instanced(card(), pb.length / 3, [["pa", 3, pa], ["pb", 3, pb]], pw), m, 3);
    }
  }

  // --- beacons on the masts and towers, steam off the roofs and the stalls -------------------
  {
    const at = [], ph = [];
    for (const b of world.beacons) at.push(...b), ph.push(rnd());
    const pulse = sin(uT.mul(2.1).add(attribute("ph", "float").mul(TAU))).mul(0.5).add(0.5).pow(3).mul(0.75).add(0.25);
    add(instanced(card(), ph.length, [["at", 3, at], ["ph", 1, ph]], world.beacons.map((b) => reach([b], 2))), glowing(attribute("at", "vec3"), 3.4, vec3(1, 0.12, 0.08), pulse), 3);

    const from = [], seed = [];
    for (const v of world.vents) for (let k = 0; k < 3; k++) from.push(...v), seed.push(rnd(), k / 3);
    const sd = attribute("seed", "vec2");
    const age = fract(uT.mul(0.17).add(sd.x).add(sd.y));
    const drift = sin(sd.x.mul(40).add(age.mul(5))).mul(age).mul(0.8);
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false });
    m.positionNode = viewOf(attribute("vent", "vec3").add(vec3(0, 0, age.mul(7.5)))).add(vec3(positionLocal.xy.mul(age.mul(4).add(1.2)), 1)).add(vec3(drift, 0, 0));
    m.colorNode = vec3(0.72, 0.7, 0.86).mul(lightAt(positionWorld.x, positionWorld.y).mul(2.2).add(0.22));     // steam shows by the light under it
    m.opacityNode = float(1).sub(smoothstep(0, 1, length(uv().sub(0.5)).mul(2))).mul(varying(smoothstep(0, 0.15, age).mul(float(1).sub(age).pow(2)).mul(0.3))).mul(shown(1.2));
    // (not "from": the shader language keeps that word, and a shader that uses it is thrown out whole)
    add(instanced(card(), seed.length / 2, [["vent", 3, from], ["seed", 2, seed]], world.vents.flatMap((v) => Array(3).fill(reach([v, [v[0], v[1], v[2] + 7.5]], 4)))), m, 4);

    // And the air conditioners that are running tonight, about one in three, breathe out. Warm air into the wet makes
    // a wisp: thinner than a vent's steam, leaning down the wind, and soon gone.
    const out = [], own = [];
    for (const v of world.aircons) for (let k = 0; k < 2; k++) out.push(...v), own.push(rnd(), k / 2);
    const od = attribute("own", "vec2");
    const breath = fract(uT.mul(0.3).add(od.x).add(od.y));
    const sway = sin(od.x.mul(40).add(breath.mul(6))).mul(breath).mul(0.25);
    const w = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false });
    w.positionNode = viewOf(attribute("out", "vec3").add(vec3(breath.mul(1.1), breath.mul(-0.6), breath.mul(3)))).add(vec3(positionLocal.xy.mul(breath.mul(2.4).add(0.9)), 1)).add(vec3(sway, 0, 0));
    w.colorNode = vec3(0.78, 0.8, 0.92).mul(lightAt(positionWorld.x, positionWorld.y).mul(2.6).add(0.5));
    w.opacityNode = float(1).sub(smoothstep(0, 1, length(uv().sub(0.5)).mul(2))).mul(varying(smoothstep(0, 0.2, breath).mul(float(1).sub(breath).pow(2)).mul(0.6))).mul(shown(1.2));
    add(instanced(card(), own.length / 2, [["out", 3, out], ["own", 2, own]], world.aircons.flatMap((v) => Array(2).fill(reach([v, [v[0] + 1.1, v[1] - 0.6, v[2] + 3]], 2.5)))), w, 4);
  }

  // --- the big screens: boards of lamps that scroll characters -------------------------------
  {
    const P = [], T = [], S = [], I = [];
    world.screens.forEach((sc, i) => {
      const along = [-sc.n[1], sc.n[0], 0], hw = sc.w / 2, hh = sc.h / 2;
      const corner = (u, v) => viewOfJS([sc.p[0] + sc.n[0] * 0.16 + along[0] * u * hw, sc.p[1] + sc.n[1] * 0.16 + along[1] * u * hw, sc.p[2] + v * hh]);
      for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) P.push(...corner(u, v)), T.push((u + 1) / 2, (v + 1) / 2), S.push(sc.w, sc.h), I.push(i);
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(T, 2));
    g.setAttribute("size", new THREE.Float32BufferAttribute(S, 2));
    g.setAttribute("which", new THREE.Float32BufferAttribute(I, 1));
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, alphaTest: 0.05 });
    m.colorNode = board(uv(), attribute("size", "vec2"), attribute("which", "float"));
    m.opacityNode = shown(0.6);
    const xs = P.filter((v, i) => i % 3 === 0), ys = P.filter((v, i) => i % 3 === 1);
    add(g, m, 2, [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]);
  }

  // --- the clocks ------------------------------------------------------------------------------
  const clock = shaderClock();
  const worldNow = () => { const w = backdrop.time?.world; return (typeof w === "number" ? w : performance.now() / 1000) % LONG; };
  const wrap = (t, loop = LOOP) => ((t % loop) + loop) % loop;
  const noise = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const dip = (f, at, wide) => { const x = (f - at) / wide; return Math.abs(x) < 1 ? Math.cos(x * Math.PI / 2) ** 2 : 0; };
  const BREATH = [181, 233, 149, 127];   // whole turns in LOOP seconds
  const SLOT = 1.6;                      // one buzz may start in each; 640 of them make a LOOP
  let ts = 0, tw = worldNow(), locked = inputs.locked ? 1 : 0;
  let then = null, napping = false, settled = false;

  // --- the window on the town ----------------------------------------------------------------------
  // the bake's pictures of these halves of the town, in place of those there were (which may be of another size)
  const load = (halves) => {
    for (const k in KINDS) {
      const t = tex[k];
      t.dispose();
      t.image = pictureOf(k, halves);
      t.onUpdate = null;
      uploadOnce(t).needsUpdate = true;
    }
    loaded = halves, uX0.value = halves === "r" ? 0 : -W2, uSpan.value = halves.length * W2;
  };
  // Have what is in sight and nothing else: of the bake the halves of the town that are, and of what lives in the
  // town the things that show. A half that has gone out of sight is kept `spare` seconds more, for the window may
  // be on its way back.
  const EDGES = ["l", "b", "w", "h"];
  let panning = false, spare = 0;
  const furnish = () => {
    const see = sight(), halves = halvesIn(see);
    if ([...halves].some((half) => !loaded.includes(half))) load(halves);
    spare = loaded === halves ? 0 : 3;
    for (const mesh of scene.children) {
      const u = mesh.userData, within = u.within;
      if (mesh.geometry.userData.sift) u.seen = sift(mesh.geometry, see) > 0;
      else if (within) u.seen = within[0] < see[2] && within[2] > see[0] && within[1] < see[3] && within[3] > see[1];
      else continue;
      show(mesh);
    }
  };
  // the camera on the window, and the rain over it: the squares of the town that have a drop in sight
  const look = () => {
    camera.left = view.l, camera.right = view.l + view.w, camera.bottom = view.b, camera.top = view.b + view.h;
    camera.updateProjectionMatrix();
    for (const { geometry, userData: { rain } } of showers) {
      const c0 = Math.floor((view.l - rain.right) / rain.CELL), c1 = Math.floor((view.l + view.w + rain.left) / rain.CELL);
      const r0 = Math.floor((view.b - rain.above) / rain.CELL), r1 = Math.floor(Math.min(HM / 2, view.b + view.h + rain.below) / rain.CELL);
      rain.cells.value.set(c0, r0, c1 - c0 + 1);
      geometry.instanceCount = (c1 - c0 + 1) * (r1 - r0 + 1);
    }
  };
  // The window is to be elsewhere. It is there at once when the display is another (its size, its neighbours), and
  // eased there when its user moves it: but not under Reduce Motion, which has no camera moves.
  const aim = (atOnce) => {
    Object.assign(goal, framed());
    if (atOnce || inputs.reducedMotion) Object.assign(view, goal);
    panning = EDGES.some((k) => view[k] !== goal[k]);
    furnish(), look();
  };
  inputs.onChange((what) => { if (what === "settings") aim(false); });
  backdrop.addEventListener?.("displaychange", () => aim(true));
  aim(true);

  return {
    resize(w, h) {
      if (w < 1 || h < 1) return;
      width = w, height = h;
      aim(true);
    },
    frame(dt, time) {
      // after a rest the kit hands on the last drawn frame's dt, not the time gone by: the scene's clock has that
      if (napping && then !== null) dt = Math.min(0.2, Math.max(0, time - then));
      then = time;
      const ease = (k) => Math.min(1, dt * k);
      if (panning) {
        let off = 0;
        for (const k of EDGES) view[k] += (goal[k] - view[k]) * ease(8), off = Math.max(off, Math.abs(goal[k] - view[k]));
        if (off < 0.01) Object.assign(view, goal), panning = false, furnish();      // within a quarter of a pixel
        look();
      } else if (spare > 0 && (spare -= dt) <= 0) load(halvesIn(sight()));
      const calm = inputs.reducedMotion ? 0.1 : 1;
      ts += dt * calm;
      uT.value = clock(ts);
      if (calm < 1) tw += dt * calm;     // nearly still: let go of the shared clock rather than keep its pace
      else {
        const late = wrap(worldNow() - tw + LONG / 2, LONG) - LONG / 2;
        tw += Math.abs(late) > 2 ? late : dt + late * ease(2);
      }
      uTW.value = tw = wrap(tw, LONG);

      for (let i = 0; i < 4; i++) uBreath.value.setComponent(i, calm < 1 ? 0 : 0.05 * (0.5 + 0.5 * Math.sin(tw * turns(BREATH[i]) + i * 1.7)));
      buzz.forEach((b, v) => {
        const t = wrap(tw + v * 0.53) / SLOT, n = Math.floor(t), f = t - n;
        const loud = calm < 1 || noise(n * 7.3 + v * 13.1) > 0.72 ? 0 : 0.5 * Math.max(dip(f, 0.22, 0.1), 0.7 * dip(f, 0.47, 0.08));
        b.at.value.set((noise(n * 3.1 + v * 7.7) - 0.5) * WM, (noise(n * 5.3 + v * 3.3) - 0.5) * HM, 26 + 30 * noise(n * 1.9 + v), loud);
        const who = (n + v) % 4;
        b.who.value.set(who === 0 ? 1 : 0, who === 1 ? 1 : 0, who === 2 ? 1 : 0, who === 3 ? 1 : 0);
      });

      const traffic = inputs.setting("traffic"), lock = inputs.locked ? 1 : 0, mist = mistNow();
      uTraffic.value += (traffic - uTraffic.value) * ease(2);
      uMist.value += (mist - uMist.value) * ease(2);
      uStill.value += ((calm < 1 ? 1 : 0) - uStill.value) * ease(2);
      // the Lock Screen's clock and login are white: the town dims behind them
      locked += (lock - locked) * ease(2);
      uGain.value = 1 - locked * 0.3;
      // Low Power does without a sheet of the rain and whatever shows in the puddles. Reduce Motion, once it has
      // stopped the rain, does without drawing it, and when nothing else is changing either it rests (below).
      const low = !!inputs.lowPower, still = calm < 1 && uStill.value > 0.995, near = (a, b) => Math.abs(a - b) < 0.002;
      dress(still ? 0 : low ? 1 : 2, !low);
      settled = still && !panning && spare <= 0 && near(uTraffic.value, traffic) && near(uMist.value, mist) && near(locked, lock);
      renderer.render(scene, camera);
    },
    // Everything crawls at a tenth of its pace under Reduce Motion: one frame in three shows it as well as all three.
    // And a desktop wholly under windows shows it to nobody: two frames a second keep the town's place till it is seen.
    rest() {
      const unseen = !panning && spare <= 0 && inputs.presentation === "desktop" && (backdrop.desktop?.covered ?? 0) >= 0.99;
      return (napping = settled || unseen) ? (unseen ? 0.5 : 0.066) : 0;
    },
  };
}, { canvasOutput: (rgb) => rgb.mul(uGain) });
