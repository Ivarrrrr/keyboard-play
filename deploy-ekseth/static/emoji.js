/*
 * Emoji reactions for Kids Letter Computer (web version)
 * =========================================================
 * Direct port of emoji.py - see that file's docstring for the full design
 * rationale. Short version: fully offline, hand-drawn "emoji" reactions
 * (plain Canvas 2D shapes - circles, polygons, arcs - no emoji font or
 * downloaded images) that pop up when the child types a recognized
 * Norwegian word. Two animation styles chosen at random: "zoom" (grows from
 * where the word was typed) and "rise" (a cluster drifts up from the
 * bottom, like a chat reaction burst).
 *
 * All color/coordinate values below are copied exactly from emoji.py's
 * draw_* functions so every emoji looks the same as the Pi version.
 *
 * IMPORTANT - angle convention: pygame.draw.arc sweeps angles so that
 * increasing angle moves counterclockwise *as a human looking at the
 * screen would see it* (i.e. it internally flips the y term to compensate
 * for screen y increasing downward: point(theta) = (cx + rx*cos(theta),
 * cy - ry*sin(theta))). Canvas's ctx.ellipse() does NOT do this flip
 * (point(phi) = (cx + rx*cos(phi), cy + ry*sin(phi))). Substituting
 * phi = -theta makes the two formulas produce identical points, so
 * pygameArc() below negates both angles and swaps the sweep direction
 * (anticlockwise=true) to reproduce pygame's arcs exactly - this was
 * verified by hand against draw_smiley (must render as a smile, "valley"
 * shape bulging down at the dip) and draw_sad (must render as a frown,
 * "dome" shape bulging up) before trusting it for the rest of the file.
 */

// --------------------------------------------------------------------------
// Drawing primitive helpers
// --------------------------------------------------------------------------

/** Fraction-of-canvas (fx, fy) -> pixel coordinates. */
function _pt(px, fx, fy) {
  return [px * fx, px * fy];
}

/** Fraction-of-canvas length -> pixel length (min 1). */
function _len(px, f) {
  return Math.max(1, px * f);
}

function _fillCircle(ctx, color, cx, cy, r) {
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, 2 * Math.PI);
  ctx.fillStyle = `rgb(${color[0]},${color[1]},${color[2]})`;
  ctx.fill();
}

/** Faithful port of pygame.draw.arc's angle convention - see module docstring. */
function _strokeArc(ctx, color, cx, cy, rx, ry, theta0, theta1, width) {
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx, ry, 0, -theta0, -theta1, true);
  ctx.strokeStyle = `rgb(${color[0]},${color[1]},${color[2]})`;
  ctx.lineWidth = width;
  ctx.lineCap = "round";
  ctx.stroke();
}

function _fillEllipse(ctx, color, cx, cy, rx, ry) {
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx, ry, 0, 0, 2 * Math.PI);
  ctx.fillStyle = `rgb(${color[0]},${color[1]},${color[2]})`;
  ctx.fill();
}

function _fillPolygon(ctx, color, points) {
  ctx.beginPath();
  ctx.moveTo(points[0][0], points[0][1]);
  for (let i = 1; i < points.length; i++) ctx.lineTo(points[i][0], points[i][1]);
  ctx.closePath();
  ctx.fillStyle = `rgb(${color[0]},${color[1]},${color[2]})`;
  ctx.fill();
}

function _strokeLine(ctx, color, p1, p2, width) {
  ctx.beginPath();
  ctx.moveTo(p1[0], p1[1]);
  ctx.lineTo(p2[0], p2[1]);
  ctx.strokeStyle = `rgb(${color[0]},${color[1]},${color[2]})`;
  ctx.lineWidth = Math.max(1, width);
  ctx.lineCap = "round";
  ctx.stroke();
}

function _fillRect(ctx, color, x, y, w, h, radius) {
  ctx.beginPath();
  if (radius) {
    ctx.roundRect(x, y, w, h, radius);
  } else {
    ctx.rect(x, y, w, h);
  }
  ctx.fillStyle = `rgb(${color[0]},${color[1]},${color[2]})`;
  ctx.fill();
}

function _face(ctx, px, skinColor) {
  const [cx, cy] = _pt(px, 0.5, 0.5);
  _fillCircle(ctx, skinColor, cx, cy, _len(px, 0.46));
}

// --------------------------------------------------------------------------
// Hand-drawn emoji shapes
// --------------------------------------------------------------------------
// Each drawer takes (ctx, px) and draws into a `px` x `px` transparent
// square using plain shapes - a direct translation of the matching
// draw_*(surface, px) function in emoji.py.

function drawLaughing(ctx, px) {
  /* lol / haha / morsom / gøy */
  _face(ctx, px, [255, 209, 92]);
  const eyeColor = [60, 40, 20];
  for (const cx of [0.33, 0.67]) {
    const [x, y] = _pt(px, cx, 0.42);
    _strokeArc(ctx, eyeColor, x, y, _len(px, 0.08), _len(px, 0.06), 3.6, 5.8, Math.max(2, px / 30));
  }
  const [mx, my] = _pt(px, 0.5, 0.62);
  _fillEllipse(ctx, [120, 30, 30], mx, my, _len(px, 0.21), _len(px, 0.16));
  const [tx, ty] = _pt(px, 0.5, 0.74);
  _fillEllipse(ctx, [230, 100, 120], tx, ty, _len(px, 0.11), _len(px, 0.07));
}

function drawSmiley(ctx, px) {
  /* glad / kul */
  _face(ctx, px, [255, 209, 92]);
  const eyeColor = [60, 40, 20];
  for (const cx of [0.34, 0.66]) {
    const [x, y] = _pt(px, cx, 0.42);
    _fillCircle(ctx, eyeColor, x, y, _len(px, 0.045));
  }
  const [mx, my] = _pt(px, 0.5, 0.52);
  _strokeArc(ctx, [150, 40, 30], mx, my, _len(px, 0.2), _len(px, 0.15), 3.5, 6.0, Math.max(2, px / 22));
}

function drawHeart(ctx, px) {
  /* hjerte / elsker / kjærlighet */
  const color = [235, 50, 85];
  const r = _len(px, 0.24);
  const [c1x, c1y] = _pt(px, 0.33, 0.4);
  const [c2x, c2y] = _pt(px, 0.67, 0.4);
  _fillCircle(ctx, color, c1x, c1y, r);
  _fillCircle(ctx, color, c2x, c2y, r);
  _fillPolygon(ctx, color, [_pt(px, 0.12, 0.45), _pt(px, 0.5, 0.92), _pt(px, 0.88, 0.45)]);
}

function drawSun(ctx, px) {
  /* sol */
  const color = [255, 186, 8];
  const center = _pt(px, 0.5, 0.5);
  for (let i = 0; i < 8; i++) {
    const angle = i * (Math.PI / 4);
    const inner = [
      center[0] + _len(px, 0.3) * Math.cos(angle),
      center[1] + _len(px, 0.3) * Math.sin(angle),
    ];
    const outer = [
      center[0] + _len(px, 0.47) * Math.cos(angle),
      center[1] + _len(px, 0.47) * Math.sin(angle),
    ];
    _strokeLine(ctx, color, inner, outer, Math.max(3, px / 16));
  }
  _fillCircle(ctx, color, center[0], center[1], _len(px, 0.26));
}

function drawStar(ctx, px) {
  /* stjerne / wow */
  const color = [255, 209, 48];
  const cx = 0.5,
    cy = 0.5;
  const points = [];
  for (let i = 0; i < 10; i++) {
    const angle = -Math.PI / 2 + i * (Math.PI / 5);
    const radius = i % 2 === 0 ? 0.46 : 0.2;
    points.push(_pt(px, cx + radius * Math.cos(angle), cy + radius * Math.sin(angle)));
  }
  _fillPolygon(ctx, color, points);
}

function drawSad(ctx, px) {
  /* trist / lei */
  _face(ctx, px, [138, 180, 248]);
  const eyeColor = [30, 30, 60];
  for (const cx of [0.34, 0.66]) {
    const [x, y] = _pt(px, cx, 0.42);
    _fillCircle(ctx, eyeColor, x, y, _len(px, 0.045));
  }
  const [mx, my] = _pt(px, 0.5, 0.78);
  _strokeArc(ctx, [40, 40, 90], mx, my, _len(px, 0.2), _len(px, 0.15), 0.3, 2.8, Math.max(2, px / 22));
  // A single tear.
  const [tx, ty] = _pt(px, 0.28, 0.48);
  _fillEllipse(ctx, [80, 160, 235], tx + _len(px, 0.03), ty + _len(px, 0.06), _len(px, 0.03), _len(px, 0.06));
}

function drawParty(ctx, px) {
  /* hurra / bursdag */
  const colors = [
    [255, 99, 97],
    [255, 209, 102],
    [6, 214, 160],
    [58, 134, 255],
    [131, 56, 236],
  ];
  // random.Random(1).shuffle(colors) in the Python version is a *fixed*
  // seed (always the same shuffle) - reproduced here as a literal fixed
  // order so the confetti pattern looks identical every time, exactly
  // like the original.
  const shuffled = [colors[2], colors[0], colors[4], colors[1], colors[3]];
  const dots = [
    [0.2, 0.2],
    [0.75, 0.18],
    [0.1, 0.55],
    [0.85, 0.5],
    [0.3, 0.85],
    [0.65, 0.8],
    [0.5, 0.15],
    [0.9, 0.85],
    [0.12, 0.85],
    [0.55, 0.45],
  ];
  dots.forEach(([fx, fy], i) => {
    const [x, y] = _pt(px, fx, fy);
    _fillCircle(ctx, shuffled[i % shuffled.length], x, y, _len(px, 0.045));
  });
  _fillPolygon(ctx, [255, 159, 28], [_pt(px, 0.5, 0.15), _pt(px, 0.3, 0.85), _pt(px, 0.7, 0.85)]);
}

function drawCat(ctx, px) {
  /* katt */
  const color = [247, 165, 104];
  _face(ctx, px, color);
  _fillPolygon(ctx, color, [_pt(px, 0.14, 0.22), _pt(px, 0.3, 0.05), _pt(px, 0.36, 0.3)]);
  _fillPolygon(ctx, color, [_pt(px, 0.86, 0.22), _pt(px, 0.7, 0.05), _pt(px, 0.64, 0.3)]);
  const eyeColor = [40, 30, 20];
  for (const cx of [0.35, 0.65]) {
    const [x, y] = _pt(px, cx, 0.45);
    _fillCircle(ctx, eyeColor, x, y, _len(px, 0.05));
  }
  _fillPolygon(ctx, [235, 110, 110], [_pt(px, 0.47, 0.58), _pt(px, 0.53, 0.58), _pt(px, 0.5, 0.63)]);
  for (const side of [-1, 1]) {
    for (const dy of [-0.03, 0.0, 0.03]) {
      _strokeLine(
        ctx,
        [90, 70, 50],
        _pt(px, 0.5, 0.62 + dy),
        _pt(px, 0.5 + side * 0.3, 0.6 + dy),
        Math.max(1, px / 80)
      );
    }
  }
}

function drawDog(ctx, px) {
  /* hund */
  const color = [196, 148, 96];
  _face(ctx, px, color);
  const [e1x, e1y] = _pt(px, 0.18, 0.46);
  const [e2x, e2y] = _pt(px, 0.82, 0.46);
  _fillEllipse(ctx, [140, 100, 65], e1x, e1y, _len(px, 0.1), _len(px, 0.16));
  _fillEllipse(ctx, [140, 100, 65], e2x, e2y, _len(px, 0.1), _len(px, 0.16));
  const eyeColor = [40, 25, 15];
  for (const cx of [0.36, 0.64]) {
    const [x, y] = _pt(px, cx, 0.42);
    _fillCircle(ctx, eyeColor, x, y, _len(px, 0.045));
  }
  const [sx, sy] = _pt(px, 0.5, 0.65);
  _fillEllipse(ctx, [230, 210, 180], sx, sy, _len(px, 0.15), _len(px, 0.1));
  const [nx, ny] = _pt(px, 0.5, 0.6);
  _fillCircle(ctx, [40, 25, 15], nx, ny, _len(px, 0.035));
}

function drawCake(ctx, px) {
  /* kake */
  const [bx, by] = _pt(px, 0.2, 0.55);
  _fillRect(ctx, [235, 180, 200], bx, by, _len(px, 0.6), _len(px, 0.3), _len(px, 0.04));
  const [ix, iy] = _pt(px, 0.5, 0.56);
  _fillEllipse(ctx, [255, 240, 245], ix, iy, _len(px, 0.3), _len(px, 0.06));
  for (const fx of [0.3, 0.5, 0.7]) {
    _strokeLine(ctx, [255, 215, 60], _pt(px, fx, 0.5), _pt(px, fx, 0.36), Math.max(2, px / 40));
    const [flx, fly] = _pt(px, fx, 0.32);
    _fillCircle(ctx, [255, 140, 40], flx, fly, _len(px, 0.025));
  }
}

function drawMoon(ctx, px) {
  /* måne */
  const color = [255, 243, 176];
  const [cx, cy] = _pt(px, 0.47, 0.5);
  _fillCircle(ctx, color, cx, cy, _len(px, 0.4));
  // Offset shadow-shade circle suggests the crescent edge - see emoji.py
  // comment for why true subtractive blending isn't used here either.
  const [sx, sy] = _pt(px, 0.58, 0.44);
  _fillCircle(ctx, [235, 225, 150], sx, sy, _len(px, 0.33));
}

function drawRainbow(ctx, px) {
  /* regnbue */
  const colors = [
    [239, 71, 111],
    [255, 159, 28],
    [255, 209, 102],
    [6, 214, 160],
    [17, 138, 178],
    [131, 56, 236],
  ];
  const [bcx, bcy] = _pt(px, 0.5, 0.95);
  const baseR = _len(px, 0.45);
  const widthStep = _len(px, 0.06);
  colors.forEach((color, i) => {
    const r = baseR - i * widthStep;
    if (r <= 0) return;
    _strokeArc(ctx, color, bcx, bcy, r, r, Math.PI, 2 * Math.PI, widthStep);
  });
}

function drawFlower(ctx, px) {
  /* blomst */
  const petalColor = [255, 128, 191];
  const center = [0.5, 0.45];
  const offsets = [
    [-0.18, 0],
    [0.18, 0],
    [0, -0.18],
    [0, 0.18],
    [-0.13, -0.13],
    [0.13, 0.13],
    [-0.13, 0.13],
    [0.13, -0.13],
  ];
  for (const [dx, dy] of offsets) {
    const [x, y] = _pt(px, center[0] + dx, center[1] + dy);
    _fillCircle(ctx, petalColor, x, y, _len(px, 0.15));
  }
  const [ccx, ccy] = _pt(px, center[0], center[1]);
  _fillCircle(ctx, [255, 209, 48], ccx, ccy, _len(px, 0.14));
  _strokeLine(ctx, [76, 175, 80], _pt(px, 0.5, 0.58), _pt(px, 0.5, 0.95), Math.max(3, px / 20));
}

function drawFish(ctx, px) {
  /* fisk */
  const color = [72, 167, 255];
  const [bx, by] = _pt(px, 0.45, 0.5);
  _fillEllipse(ctx, color, bx, by, _len(px, 0.275), _len(px, 0.18));
  _fillPolygon(ctx, color, [_pt(px, 0.72, 0.5), _pt(px, 0.92, 0.32), _pt(px, 0.92, 0.68)]);
  const [ex, ey] = _pt(px, 0.3, 0.46);
  _fillCircle(ctx, [20, 30, 40], ex, ey, _len(px, 0.035));
}

function drawMusic(ctx, px) {
  /* musikk */
  const color = [131, 56, 236];
  const [n1x, n1y] = _pt(px, 0.33, 0.72);
  const [n2x, n2y] = _pt(px, 0.68, 0.62);
  _fillCircle(ctx, color, n1x, n1y, _len(px, 0.1));
  _fillCircle(ctx, color, n2x, n2y, _len(px, 0.1));
  _strokeLine(ctx, color, _pt(px, 0.41, 0.72), _pt(px, 0.41, 0.2), Math.max(3, px / 22));
  _strokeLine(ctx, color, _pt(px, 0.76, 0.62), _pt(px, 0.76, 0.14), Math.max(3, px / 22));
  _strokeLine(ctx, color, _pt(px, 0.41, 0.2), _pt(px, 0.76, 0.14), Math.max(3, px / 22));
  _strokeLine(ctx, color, _pt(px, 0.41, 0.3), _pt(px, 0.76, 0.24), Math.max(3, px / 22));
}

function drawFire(ctx, px) {
  /* ild / brann */
  const outer = [
    _pt(px, 0.5, 0.08),
    _pt(px, 0.72, 0.4),
    _pt(px, 0.66, 0.4),
    _pt(px, 0.82, 0.65),
    _pt(px, 0.5, 0.95),
    _pt(px, 0.18, 0.65),
    _pt(px, 0.34, 0.4),
    _pt(px, 0.28, 0.4),
  ];
  _fillPolygon(ctx, [255, 110, 40], outer);
  const inner = [_pt(px, 0.5, 0.35), _pt(px, 0.62, 0.55), _pt(px, 0.5, 0.82), _pt(px, 0.38, 0.55)];
  _fillPolygon(ctx, [255, 209, 48], inner);
}

function drawThumbsup(ctx, px) {
  /* bra / supert / flink / topp */
  const skin = [255, 205, 148];
  const [fx, fy] = _pt(px, 0.54, 0.7);
  _fillRect(ctx, skin, fx - _len(px, 0.19), fy - _len(px, 0.17), _len(px, 0.38), _len(px, 0.34), _len(px, 0.08));
  const [tx, ty] = _pt(px, 0.4, 0.38);
  _fillRect(ctx, skin, tx - _len(px, 0.08), ty - _len(px, 0.2), _len(px, 0.16), _len(px, 0.4), _len(px, 0.08));
  for (const fyy of [0.6, 0.7, 0.8]) {
    _strokeLine(ctx, [210, 160, 110], _pt(px, 0.42, fyy), _pt(px, 0.7, fyy), Math.max(1, px / 60));
  }
}

function drawBalloon(ctx, px) {
  /* ballong */
  const color = [255, 99, 132];
  const [bx, by] = _pt(px, 0.5, 0.4);
  _fillEllipse(ctx, color, bx, by, _len(px, 0.25), _len(px, 0.31));
  _fillPolygon(ctx, color, [_pt(px, 0.46, 0.68), _pt(px, 0.54, 0.68), _pt(px, 0.5, 0.76)]);
  _strokeLine(ctx, [120, 120, 120], _pt(px, 0.5, 0.76), _pt(px, 0.5, 0.98), Math.max(2, px / 60));
}

function drawGift(ctx, px) {
  /* gave / pakke */
  const boxColor = [229, 57, 53];
  const ribbonColor = [255, 235, 59];
  const [boxX, boxY] = _pt(px, 0.22, 0.42);
  _fillRect(ctx, boxColor, boxX, boxY, _len(px, 0.56), _len(px, 0.46), _len(px, 0.03));
  const [rx, ry] = _pt(px, 0.46, 0.42);
  _fillRect(ctx, ribbonColor, rx, ry, _len(px, 0.08), _len(px, 0.46), 0);
  const [lx, ly] = _pt(px, 0.18, 0.34);
  _fillRect(ctx, boxColor, lx, ly, _len(px, 0.64), _len(px, 0.12), _len(px, 0.03));
  const [rlx, rly] = _pt(px, 0.46, 0.34);
  _fillRect(ctx, ribbonColor, rlx, rly, _len(px, 0.08), _len(px, 0.12), 0);
  const [b1x, b1y] = _pt(px, 0.42, 0.3);
  const [b2x, b2y] = _pt(px, 0.58, 0.3);
  _fillCircle(ctx, ribbonColor, b1x, b1y, _len(px, 0.07));
  _fillCircle(ctx, ribbonColor, b2x, b2y, _len(px, 0.07));
}

function drawRocket(ctx, px) {
  /* rakett */
  const bodyColor = [224, 224, 224];
  const nose = [_pt(px, 0.5, 0.08), _pt(px, 0.36, 0.45), _pt(px, 0.64, 0.45)];
  _fillPolygon(ctx, [229, 57, 53], nose);
  const [bx, by] = _pt(px, 0.36, 0.42);
  _fillRect(ctx, bodyColor, bx, by, _len(px, 0.28), _len(px, 0.36), _len(px, 0.06));
  const [wx, wy] = _pt(px, 0.5, 0.56);
  _fillCircle(ctx, [33, 150, 243], wx, wy, _len(px, 0.07));
  const finL = [_pt(px, 0.36, 0.72), _pt(px, 0.22, 0.9), _pt(px, 0.36, 0.82)];
  const finR = [_pt(px, 0.64, 0.72), _pt(px, 0.78, 0.9), _pt(px, 0.64, 0.82)];
  _fillPolygon(ctx, [229, 57, 53], finL);
  _fillPolygon(ctx, [229, 57, 53], finR);
  const flame = [_pt(px, 0.44, 0.8), _pt(px, 0.56, 0.8), _pt(px, 0.5, 0.98)];
  _fillPolygon(ctx, [255, 152, 0], flame);
}

function drawCrown(ctx, px) {
  /* konge / dronning / prinsesse */
  const color = [255, 209, 48];
  const points = [
    _pt(px, 0.15, 0.7),
    _pt(px, 0.25, 0.35),
    _pt(px, 0.4, 0.55),
    _pt(px, 0.5, 0.28),
    _pt(px, 0.6, 0.55),
    _pt(px, 0.75, 0.35),
    _pt(px, 0.85, 0.7),
  ];
  _fillPolygon(ctx, color, points);
  const [baseX, baseY] = _pt(px, 0.15, 0.68);
  _fillRect(ctx, color, baseX, baseY, _len(px, 0.7), _len(px, 0.12), 0);
  for (const fx of [0.25, 0.5, 0.75]) {
    const [x, y] = _pt(px, fx, 0.4);
    _fillCircle(ctx, [235, 50, 85], x, y, _len(px, 0.04));
  }
}

function drawButterfly(ctx, px) {
  /* sommerfugl */
  const wingColor = [131, 56, 236];
  const bodyColor = [58, 134, 255];
  const [w1x, w1y] = _pt(px, 0.27, 0.34);
  const [w2x, w2y] = _pt(px, 0.73, 0.34);
  _fillEllipse(ctx, wingColor, w1x, w1y, _len(px, 0.19), _len(px, 0.16));
  _fillEllipse(ctx, wingColor, w2x, w2y, _len(px, 0.19), _len(px, 0.16));
  const [w3x, w3y] = _pt(px, 0.27, 0.65);
  const [w4x, w4y] = _pt(px, 0.73, 0.65);
  _fillEllipse(ctx, bodyColor, w3x, w3y, _len(px, 0.15), _len(px, 0.15));
  _fillEllipse(ctx, bodyColor, w4x, w4y, _len(px, 0.15), _len(px, 0.15));
  _strokeLine(ctx, [50, 40, 30], _pt(px, 0.5, 0.25), _pt(px, 0.5, 0.75), Math.max(2, px / 30));
}

const EMOJI_DRAWERS = {
  laughing: drawLaughing,
  smiley: drawSmiley,
  heart: drawHeart,
  sun: drawSun,
  star: drawStar,
  sad: drawSad,
  party: drawParty,
  cat: drawCat,
  dog: drawDog,
  cake: drawCake,
  moon: drawMoon,
  rainbow: drawRainbow,
  flower: drawFlower,
  fish: drawFish,
  music: drawMusic,
  fire: drawFire,
  thumbsup: drawThumbsup,
  balloon: drawBalloon,
  gift: drawGift,
  rocket: drawRocket,
  crown: drawCrown,
  butterfly: drawButterfly,
};

// Used for the generic "name or ordinary word" reaction (see matchTrigger
// below) - every emoji except CONFIG.GENERIC_EXCLUDE_KEYS, which wouldn't
// make sense as a surprise reaction to someone's own name or an unrelated
// everyday word.
const GENERIC_KEYS = Object.keys(EMOJI_DRAWERS).filter(
  (key) => !CONFIG.GENERIC_EXCLUDE_KEYS.includes(key)
);

// --------------------------------------------------------------------------
// Image emoji (Noto Emoji PNGs, ~860 of them) + Norwegian word map
// --------------------------------------------------------------------------
// Besides the 22 hand-drawn emoji above, a large set of real emoji images
// lives in static/emoji/<codepoint>.png, with static/emoji_words.json mapping
// Norwegian words (from Unicode CLDR) to them. Both are generated by
// tools/build_emoji.py. Image emoji use keys of the form "e:<codepoint>".
// Images are fetched lazily the first time they are needed and cached; if
// the json or an image is missing, everything silently falls back to the
// hand-drawn set.
const IMAGE_EMOJI = {
  emojis: [], // index -> codepoint hex string
  words: {}, // norwegian word -> [index, ...]
  generic: [], // indices friendly enough for random reactions
  images: new Map(), // key -> HTMLImageElement (loaded) | Promise
  IMAGE_CHANCE: 0.7, // share of random generic reactions that use image emoji
};

async function loadEmojiWords() {
  try {
    const res = await fetch("static/emoji_words.json", { cache: "force-cache" });
    if (!res.ok) return;
    const data = await res.json();
    IMAGE_EMOJI.emojis = data.emojis || [];
    IMAGE_EMOJI.words = data.words || {};
    IMAGE_EMOJI.generic = data.generic || [];
  } catch (err) {
    console.warn("kids-letter-computer: could not load emoji_words.json", err);
  }
}

function _isImageKey(key) {
  return typeof key === "string" && key.startsWith("e:");
}

/** Resolves to the loaded <img> for an image key, or null if it fails. */
function _loadEmojiImage(key) {
  const have = IMAGE_EMOJI.images.get(key);
  if (have) return have instanceof Promise ? have : Promise.resolve(have);
  const promise = new Promise((resolve) => {
    const img = new Image();
    img.onload = () => {
      IMAGE_EMOJI.images.set(key, img);
      resolve(img);
    };
    img.onerror = () => {
      IMAGE_EMOJI.images.delete(key);
      resolve(null);
    };
    img.src = "static/emoji/" + key.slice(2) + ".png";
  });
  IMAGE_EMOJI.images.set(key, promise);
  return promise;
}

function _randomImageKey(ids) {
  const list = ids || null;
  if (list) return "e:" + IMAGE_EMOJI.emojis[list[Math.floor(Math.random() * list.length)]];
  if (!IMAGE_EMOJI.emojis.length) return null;
  return "e:" + IMAGE_EMOJI.emojis[Math.floor(Math.random() * IMAGE_EMOJI.emojis.length)];
}

/** A random "generic" reaction: mostly a random image emoji when the set
 * is available, otherwise one of the hand-drawn generic ones. */
function _randomGenericKey() {
  if (IMAGE_EMOJI.generic.length && Math.random() < IMAGE_EMOJI.IMAGE_CHANCE) {
    return _randomImageKey(IMAGE_EMOJI.generic);
  }
  return GENERIC_KEYS[Math.floor(Math.random() * GENERIC_KEYS.length)];
}

// --------------------------------------------------------------------------
// Norwegian word -> emoji key
// --------------------------------------------------------------------------
// To add more words later: pick (or add) an emoji key above, then add a new
// "word": "key" entry below. Matching is case-insensitive and only fires
// when the word stands alone (see module docstring).
const TRIGGER_WORDS = {
  lol: "laughing",
  haha: "laughing",
  hihi: "laughing",
  hehe: "laughing",
  morsom: "laughing",
  gøy: "laughing",
  artig: "laughing",
  vits: "laughing",
  tøysete: "laughing",
  glad: "smiley",
  kul: "smiley",
  fornøyd: "smiley",
  blid: "smiley",
  happy: "smiley",
  hjerte: "heart",
  elsker: "heart",
  kjærlighet: "heart",
  kyss: "heart",
  klem: "heart",
  glipp: "heart",
  sol: "sun",
  solskinn: "sun",
  stjerne: "star",
  wow: "star",
  kjempebra: "star",
  flott: "star",
  supert: "star",
  fantastisk: "star",
  awesome: "star",
  trist: "sad",
  lei: "sad",
  sur: "sad",
  hurra: "party",
  bursdag: "party",
  fest: "party",
  yes: "party",
  juhu: "party",
  jippi: "party",
  feiring: "party",
  katt: "cat",
  kattepus: "cat",
  kissemis: "cat",
  hund: "dog",
  bikkje: "dog",
  vovvov: "dog",
  kake: "cake",
  bløtkake: "cake",
  sjokoladekake: "cake",
  måne: "moon",
  natt: "moon",
  regnbue: "rainbow",
  blomst: "flower",
  rose: "flower",
  tulipan: "flower",
  fisk: "fish",
  gullfisk: "fish",
  musikk: "music",
  sang: "music",
  synge: "music",
  dans: "music",
  danse: "music",
  ild: "fire",
  brann: "fire",
  bra: "thumbsup",
  flink: "thumbsup",
  kjempeflink: "thumbsup",
  topp: "thumbsup",
  perfekt: "thumbsup",
  ballong: "balloon",
  gave: "gift",
  julegave: "gift",
  bursdagsgave: "gift",
  pakke: "gift",
  rakett: "rocket",
  astronaut: "rocket",
  verdensrommet: "rocket",
  konge: "crown",
  dronning: "crown",
  prinsesse: "crown",
  prins: "crown",
  sommerfugl: "butterfly",
};

const _WORD_CHARS = "abcdefghijklmnopqrstuvwxyzæøå";
const _TRAILING_WORD_RE = new RegExp("[" + _WORD_CHARS + "]+$");

/**
 * Return the standalone word at the very end of `text` (the run of letters
 * bounded by the start of the string or a non-letter character), lowercased
 * - or null if the text doesn't end in a letter at all. Used both for
 * emoji/name/word triggers here and for app.js's color-word detection, so
 * "finished typing a whole word" is defined identically everywhere.
 */
function trailingWord(text) {
  const m = _TRAILING_WORD_RE.exec(text.toLowerCase());
  return m ? m[0] : null;
}

/**
 * If `text` ends with a standalone word (see trailingWord()), decide what
 * emoji reaction (if any) that word should fire:
 *
 *   - A specific, hand-picked TRIGGER_WORDS entry always fires.
 *   - A recognized name (NAMES, from words.js) fires a random generic
 *     emoji most of the time (CONFIG.NAME_FIRE_CHANCE).
 *   - A recognized everyday word (WORDS, from words.js) also fires a
 *     random generic emoji, but somewhat less often (CONFIG.WORD_FIRE_CHANCE).
 *   - Anything else -> null.
 *
 * Returns an emoji key, or null.
 */
function matchTrigger(text) {
  const word = trailingWord(text);
  if (word === null) return null;

  const key = TRIGGER_WORDS[word];
  if (key !== undefined) return key;

  // A word with real emoji of its own (hest -> horse, pizza -> pizza ...).
  const ids = IMAGE_EMOJI.words[word];
  if (ids && ids.length) return _randomImageKey(ids);

  if (NAMES.has(word)) {
    return Math.random() < CONFIG.NAME_FIRE_CHANCE ? _randomGenericKey() : null;
  }

  if (WORDS.has(word)) {
    return Math.random() < CONFIG.WORD_FIRE_CHANCE ? _randomGenericKey() : null;
  }

  return null;
}

// --------------------------------------------------------------------------
// Effects
// --------------------------------------------------------------------------

class _EmojiFrameCache {
  /**
   * Pre-renders each emoji once per shape (onto an offscreen canvas), then
   * produces a handful of cheap pre-scaled copies per screen size so
   * effects never need to rescale a large image on every single frame.
   */
  constructor() {
    this._baseCanvases = new Map(); // key -> BASE_EMOJI_PX square canvas
    this._scaled = new Map(); // "key:w:h" -> [{size, canvas}, ...]
  }

  _base(key) {
    let canvas = this._baseCanvases.get(key);
    if (!canvas) {
      canvas = document.createElement("canvas");
      canvas.width = CONFIG.BASE_EMOJI_PX;
      canvas.height = CONFIG.BASE_EMOJI_PX;
      if (_isImageKey(key)) {
        const img = IMAGE_EMOJI.images.get(key);
        const ctx = canvas.getContext("2d");
        ctx.imageSmoothingEnabled = true;
        ctx.imageSmoothingQuality = "high";
        if (img && !(img instanceof Promise)) ctx.drawImage(img, 0, 0, CONFIG.BASE_EMOJI_PX, CONFIG.BASE_EMOJI_PX);
      } else {
        EMOJI_DRAWERS[key](canvas.getContext("2d"), CONFIG.BASE_EMOJI_PX);
      }
      this._baseCanvases.set(key, canvas);
    }
    return canvas;
  }

  /**
   * Return a canvas for `key` at (approximately) `sizePx`, reusing the
   * nearest pre-computed step for this screen size.
   */
  get(key, sizePx, screenW, screenH) {
    const cacheKey = `${key}:${screenW}:${screenH}`;
    let steps = this._scaled.get(cacheKey);
    if (!steps) {
      const maxDim = Math.max(
        CONFIG.ZOOM_MIN_SIZE_PX + 1,
        Math.floor(Math.min(screenW, screenH) * CONFIG.ZOOM_MAX_SIZE_FRACTION)
      );
      const base = this._base(key);
      steps = [];
      for (let i = 0; i < CONFIG.SCALE_STEPS; i++) {
        const size = Math.floor(
          CONFIG.ZOOM_MIN_SIZE_PX + (maxDim - CONFIG.ZOOM_MIN_SIZE_PX) * (i / (CONFIG.SCALE_STEPS - 1))
        );
        const scaledCanvas = document.createElement("canvas");
        scaledCanvas.width = size;
        scaledCanvas.height = size;
        const ctx = scaledCanvas.getContext("2d");
        ctx.imageSmoothingEnabled = true;
        ctx.imageSmoothingQuality = "high";
        ctx.drawImage(base, 0, 0, size, size);
        steps.push({ size, canvas: scaledCanvas });
      }
      this._scaled.set(cacheKey, steps);
    }

    let best = steps[0];
    let bestDiff = Math.abs(best.size - sizePx);
    for (const step of steps) {
      const diff = Math.abs(step.size - sizePx);
      if (diff < bestDiff) {
        best = step;
        bestDiff = diff;
      }
    }
    return best.canvas;
  }

  /** Call after the screen size changes - cached scaled frames are sized
   * for the old resolution and need regenerating. */
  clear() {
    this._scaled.clear();
  }
}

class _ZoomEffect {
  /** The emoji appears at `origin` and scales up until it (roughly) fills
   * the screen, fading out near the end. */
  constructor(key, origin, screenW, screenH) {
    this.key = key;
    this.origin = origin;
    this.screenW = screenW;
    this.screenH = screenH;
    this.age = 0.0;
    this.done = false;
  }

  update(dt) {
    this.age += dt;
    if (this.age >= CONFIG.ZOOM_DURATION_SECONDS) this.done = true;
  }

  draw(ctx, cache) {
    const progress = Math.min(1.0, this.age / CONFIG.ZOOM_DURATION_SECONDS);
    const maxDim = Math.floor(Math.min(this.screenW, this.screenH) * CONFIG.ZOOM_MAX_SIZE_FRACTION);
    const size = Math.floor(CONFIG.ZOOM_MIN_SIZE_PX + (maxDim - CONFIG.ZOOM_MIN_SIZE_PX) * progress);
    const canvas = cache.get(this.key, size, this.screenW, this.screenH);

    let alpha;
    if (progress >= CONFIG.ZOOM_FADE_START_FRACTION) {
      const fadeProgress = (progress - CONFIG.ZOOM_FADE_START_FRACTION) / (1 - CONFIG.ZOOM_FADE_START_FRACTION);
      alpha = Math.max(0, 1 - fadeProgress);
    } else {
      alpha = 1;
    }

    // Blend the effect's center from the word's position towards the
    // screen center as it grows, so it reads as "zooming out" rather than
    // just growing lopsidedly off one side of the screen.
    const cx = this.origin[0] + (this.screenW / 2 - this.origin[0]) * progress;
    const cy = this.origin[1] + (this.screenH / 2 - this.origin[1]) * progress;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.drawImage(canvas, cx - canvas.width / 2, cy - canvas.height / 2);
    ctx.restore();
  }
}

class _RiseBubble {
  constructor(x0, phase, speed, wobbleSeed) {
    this.x0 = x0;
    this.phase = phase; // 0..1, how far through its own trip it starts
    this.speed = speed; // relative speed multiplier
    this.wobbleSeed = wobbleSeed;
  }
}

class _RiseEffect {
  /** A cluster of small emoji drift upward from the bottom of the screen
   * and fade out near the top - like a chat reaction burst. */
  constructor(key, screenW, screenH) {
    this.key = key;
    this.screenW = screenW;
    this.screenH = screenH;
    this.age = 0.0;
    this.done = false;
    const margin = screenW * 0.1;
    this.bubbles = [];
    for (let i = 0; i < CONFIG.RISE_BUBBLE_COUNT; i++) {
      this.bubbles.push(
        new _RiseBubble(
          margin + Math.random() * (screenW - 2 * margin),
          Math.random() * 0.4,
          0.85 + Math.random() * 0.3,
          Math.random() * 6.28
        )
      );
    }
  }

  update(dt) {
    this.age += dt;
    if (this.age >= CONFIG.RISE_DURATION_SECONDS * 1.4) this.done = true;
  }

  draw(ctx, cache) {
    const size = Math.floor(Math.min(this.screenW, this.screenH) * CONFIG.RISE_BUBBLE_SIZE_FRACTION);
    const canvas = cache.get(this.key, size, this.screenW, this.screenH);

    for (const bubble of this.bubbles) {
      const t = (this.age * bubble.speed) / CONFIG.RISE_DURATION_SECONDS + bubble.phase;
      if (t < 0 || t > 1) continue;
      const y = this.screenH * (1 - t) - size * 0.5;
      const wobble = Math.sin(t * 6.0 + bubble.wobbleSeed) * CONFIG.RISE_HORIZONTAL_DRIFT_PX;
      const x = bubble.x0 + wobble;

      let alpha;
      if (t >= CONFIG.RISE_FADE_START_FRACTION) {
        const fadeProgress = (t - CONFIG.RISE_FADE_START_FRACTION) / (1 - CONFIG.RISE_FADE_START_FRACTION);
        alpha = Math.max(0, 1 - fadeProgress);
      } else {
        alpha = 1;
      }

      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.drawImage(canvas, x - canvas.width / 2, y - canvas.height / 2);
      ctx.restore();
    }
  }
}

class EmojiEffectManager {
  /**
   * Owns the frame cache and the list of currently-playing effects. Call
   * trigger() when a word is completed, update(dt) once per frame, and
   * draw(ctx) once per frame after the main text has been drawn.
   */
  constructor() {
    this._cache = new _EmojiFrameCache();
    this._effects = [];
  }

  trigger(key, origin, screenW, screenH) {
    if (_isImageKey(key)) {
      // Make sure the picture is loaded first; start the effect as soon as
      // it is (usually a few ms on a LAN). A failed load just means no effect.
      _loadEmojiImage(key).then((img) => {
        if (img) this._start(key, origin, screenW, screenH);
      });
      return;
    }
    if (!EMOJI_DRAWERS[key]) return;
    this._start(key, origin, screenW, screenH);
  }

  _start(key, origin, screenW, screenH) {
    if (this._effects.length >= CONFIG.MAX_ACTIVE_EFFECTS) return;
    if (Math.random() < 0.5) {
      this._effects.push(new _ZoomEffect(key, origin, screenW, screenH));
    } else {
      this._effects.push(new _RiseEffect(key, screenW, screenH));
    }
  }

  /**
   * A small in-progress "wow!" encouragement - a single star rising from
   * the bottom-center of the screen. Bypasses MAX_ACTIVE_EFFECTS (but only
   * adds one effect, so it stays modest) so it's never silently swallowed
   * by whatever word-reaction effects happen to be playing at the same
   * time.
   */
  triggerMilestone(screenW, screenH) {
    this._effects.push(new _RiseEffect("star", screenW, screenH));
  }

  /**
   * The big payoff for finishing the whole alphabet in order: several
   * rise-bursts of stars/hearts/confetti layered together, deliberately
   * bypassing MAX_ACTIVE_EFFECTS since this is a rare, special moment that
   * should feel bigger than an ordinary word reaction.
   */
  triggerCelebration(screenW, screenH) {
    for (const key of CONFIG.CELEBRATION_KEYS) {
      this._effects.push(new _RiseEffect(key, screenW, screenH));
    }
  }

  update(dt) {
    for (const effect of this._effects) effect.update(dt);
    this._effects = this._effects.filter((e) => !e.done);
  }

  draw(ctx) {
    for (const effect of this._effects) effect.draw(ctx, this._cache);
  }

  /** Call after the screen size changes - cached pre-scaled frames are
   * sized for the old resolution. */
  handleResize() {
    this._cache.clear();
  }
}
