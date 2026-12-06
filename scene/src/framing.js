// Which part of the town a display shows: a window on it, from `l` across by `w` and from `b` up by `h`, in the
// camera's metres, the town's middle at (0, 0). The window has the display's own shape and never reaches past an
// edge of the town: so whatever the display's shape, and however its user frames the town, the town fills it.

// Where this display sits among those in use, counted from the left, and the shapes (width over height) of them
// all in that order: from what Backdrop says of the displays (SPEC.md §4), which every display's copy of the scene
// is told alike. Null for a display alone, or one Backdrop says nothing of (the browser).
export function seat(display) {
  const own = display?.frame, all = display?.arrangement?.displays;
  if (!own || !all || all.length < 2) return null;
  const middle = (d) => d.frame[0] + d.frame[2] / 2;
  const row = all.map((d, i) => ({ d, i })).sort((p, q) => middle(p.d) - middle(q.d) || p.d.frame[1] - q.d.frame[1] || p.i - q.i);
  const mine = (d) => (display.id !== undefined && d.id !== undefined ? d.id === display.id : d.frame.every((v, k) => v === own[k]));
  const at = row.findIndex(({ d }) => mine(d));
  return at < 0 ? null : { at, shapes: row.map(({ d }) => d.frame[2] / d.frame[3]) };
}

// The window of a display of this `shape` on a town WM by HM metres.
//   screen "Automatic": with neighbours (`among`, from `seat`) the displays share the town between them, left to
//     right; a display alone is framed as "Custom".
//   screen "Custom": as its user frames it. `zoom` 1 is as much of the town as fills the display, and more than 1
//     closer; `panX` and `panY`, each 0 to 1, slide the window over whatever of the town is left to either side
//     of it and above and below.
//   screen "Left" or "Right": that half of the town.
export function windowOn({ WM, HM }, shape, { screen, zoom, panX, panY }, among) {
  const W2 = WM / 2;
  const level = (l, w) => ({ l, b: -w / shape / 2, w, h: w / shape });      // as high as it is wide for its shape, about the town's middle
  const sharing = screen === "Automatic" && among;
  if (screen === "Left" || screen === "Right" || (sharing && among.shapes.length === 2)) {
    // Two displays have a half each, and each as much of its half as fills it, from the edge the halves share: so
    // the town runs on from one to the other. A half alone sits in the middle of its display.
    const right = sharing ? among.at === 1 : screen === "Right", w = Math.min(W2, HM * shape);
    return level(among ? (right ? 0 : -w) : (right ? 0 : -W2) + (W2 - w) / 2, w);
  }
  if (sharing) {
    // Three or more: each as much of the town's height as the rest, side by side about the town's middle, and all
    // of them closer in if that is wider than the town.
    const wide = among.shapes.map((s, i) => HM * (i === among.at ? shape : s)), all = wide.reduce((a, b) => a + b, 0), k = Math.min(1, WM / all);
    return level(k * (wide.slice(0, among.at).reduce((a, b) => a + b, 0) - all / 2), k * wide[among.at]);
  }
  const w = Math.min(WM, HM * shape) / zoom, h = w / shape;
  return { l: -W2 + (WM - w) * panX, b: -HM / 2 + (HM - h) * panY, w, h };
}
