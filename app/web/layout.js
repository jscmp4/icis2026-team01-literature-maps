/* Layout for the Scholar finder map. No library: aspect hubs on a ring, people at the
   fit-weighted average of their hubs with overlaps spread apart, and packed co-author circles.
   Everything is deterministic (no Math.random), so a run always draws the same way. */
'use strict';
window.Layout = (() => {
  // Stable pseudo-random number in [0,1) from a string, for small starting offsets.
  function hash(s) {
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
    return (h >>> 0) / 4294967296;
  }

  // Aspect hubs on an ellipse, first hub upper left, clamped inside the box.
  function hubs(ids, W, H) {
    const n = ids.length, r = n <= 5 ? 58 : 50;
    const cx = W / 2, cy = H / 2, RX = W * 0.475, RY = H * 0.46;
    return ids.map((id, k) => {
      const t = -Math.PI / 2 - (n > 1 ? Math.PI / n : 0) + (2 * Math.PI * k) / Math.max(n, 1);
      let x = cx + RX * Math.cos(t), y = cy + RY * Math.sin(t);
      if (n === 1) { x = cx; y = cy; }
      x = Math.min(Math.max(x, r + 12), W - r - 12);
      y = Math.min(Math.max(y, r + 12), H - r - 30);
      return { id, x, y, r };
    });
  }

  // Spread circles apart while pulling each toward its target.
  // nodes: [{id, x, y, tx, ty, r}], fixed: [{x, y, r}] obstacles that never move.
  function relax(nodes, fixed, W, H, opt = {}) {
    const iters = opt.iters || 320, pad = opt.pad ?? 3, pull = opt.pull ?? 0.045;
    for (let it = 0; it < iters; it++) {
      const k = pull * (1 - it / iters) + 0.004;
      for (const n of nodes) { n.x += (n.tx - n.x) * k; n.y += (n.ty - n.y) * k; }
      for (let i = 0; i < nodes.length; i++) {
        const a = nodes[i];
        for (let j = i + 1; j < nodes.length; j++) {
          const b = nodes[j];
          let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
          const min = a.r + b.r + pad;
          if (d >= min) continue;
          if (d < 0.01) { const t = hash(a.id + b.id) * 2 * Math.PI; dx = Math.cos(t); dy = Math.sin(t); d = 1; }
          const over = min - d, wa = (b.r * b.r) / (a.r * a.r + b.r * b.r), wb = 1 - wa;
          const ux = dx / d, uy = dy / d;
          a.x -= ux * over * wa; a.y -= uy * over * wa;
          b.x += ux * over * wb; b.y += uy * over * wb;
        }
        for (const f of fixed) {
          let dx = a.x - f.x, dy = a.y - f.y, d = Math.hypot(dx, dy);
          const min = f.r + a.r + pad + 2;
          if (d >= min) continue;
          if (d < 0.01) { dx = 0; dy = 1; d = 1; }
          a.x = f.x + (dx / d) * min; a.y = f.y + (dy / d) * min;
        }
      }
      for (const n of nodes) {
        n.x = Math.min(Math.max(n.x, n.r + 4), W - n.r - 4);
        n.y = Math.min(Math.max(n.y, n.r + 4), H - n.r - 4);
      }
    }
    return nodes;
  }

  // Arrange circles of radii rs compactly around (0,0): sunflower start, then relax.
  // Returns local points and the radius R of a bubble that holds them all.
  function arrange(rs, keys, pad = 6) {
    const k = rs.length;
    if (!k) return { pts: [], R: 24 };
    if (k === 1) return { pts: [{ x: 0, y: 0 }], R: rs[0] + pad + 8 };
    const avg = rs.reduce((a, b) => a + b, 0) / k, c = (2 * avg + pad) * 0.62, O = 5e5;
    const nodes = rs.map((r, i) => {
      const t = i * 2.39996, d = c * Math.sqrt(i + 0.5);
      return { id: keys[i], x: O + d * Math.cos(t), y: O + d * Math.sin(t), tx: O, ty: O, r };
    });
    relax(nodes, [], 2 * O, 2 * O, { iters: 200, pad, pull: 0.05 });
    // relax() clamps to a box: we worked in the middle of a huge one, so re-centre on the centroid.
    const mx = nodes.reduce((s, n) => s + n.x, 0) / k, my = nodes.reduce((s, n) => s + n.y, 0) / k;
    const pts = nodes.map(n => ({ x: n.x - mx, y: n.y - my }));
    const R = Math.max(...pts.map((p, i) => Math.hypot(p.x, p.y) + rs[i])) + pad + 8;
    return { pts, R };
  }

  // Greedy circle packing. bubbles: [{R, first?}] (R includes any outside caption room).
  // Places the first-flagged bubble at the centre, then the rest by size, each touching a
  // placed bubble at the spot closest to the centre (squashed to suit a wide box).
  function pack(bubbles, wide = 1.5, gap = 12) {
    const order = bubbles.slice().sort((a, b) => (b.first ? 1 : 0) - (a.first ? 1 : 0) || b.R - a.R);
    const placed = [];
    for (const b of order) {
      if (!placed.length) { b.x = 0; b.y = 0; placed.push(b); continue; }
      let best = null, bestS = Infinity;
      for (const p of placed) {
        const d = p.R + b.R + gap;
        for (let t = 0; t < 36; t++) {
          const a = (t / 36) * 2 * Math.PI, x = p.x + d * Math.cos(a), y = p.y + d * Math.sin(a);
          let ok = true;
          for (const q of placed) if (Math.hypot(q.x - x, q.y - y) < q.R + b.R + gap - 0.5) { ok = false; break; }
          if (!ok) continue;
          const s = (x / wide) ** 2 + y ** 2;
          if (s < bestS) { bestS = s; best = { x, y }; }
        }
      }
      b.x = best ? best.x : 0; b.y = best ? best.y : 0;
      placed.push(b);
    }
    return bubbles;
  }

  return { hash, hubs, relax, arrange, pack };
})();
