import Cocoa
// Gaze and task animations for the 61 x 61 pixel-me sprite (anim/idle/frame-00.png): glance-left, glance-right,
// searching, sending. Rules: anim/SPEC.md. Whole pixels only; every colour except one accent per action is
// copied as stored bytes from the base sprite.
//  - Layers as in anim-head.swift: head = rows 0...39 + jaw (row 40, x 26...36) + chin (row 41, x 28...33),
//    body = the rest, the neck repeated behind the head. The crown (rows 0...8) moves to the head's offset of
//    the previous frame, so the hair settles a frame late.
//  - Eyes: iris = the 4 x 3 block at x 22...25 (left) / 36...39 (right), rows 25...27. It moves sideways up to
//    2 px; "down" lowers the lid 1 row, "up" opens white under the iris and lifts the brows.
//  - Props (magnifier, paper plane) get a 1 px dark outline and are clipped to the Touch Bar crop x 6...53, y 0...47.
// Usage: swift tools/anim-gaze.swift        (writes anim/<action>/frame-NN.png + anim.json for its 4 actions only)
let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent().path
let N = 61
typealias Img = [[UInt32]]   // RGBA, 0 = transparent

func load(_ p: String) -> Img {
    let r = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: p)))!
    precondition(r.pixelsWide == N && r.pixelsHigh == N)
    var o = Img(repeating: [UInt32](repeating: 0, count: N), count: N), q = [Int](repeating: 0, count: 4)
    for y in 0..<N { for x in 0..<N { r.getPixel(&q, atX: x, y: y)
        o[y][x] = q[3] == 0 ? 0 : UInt32(q[0]) << 24 | UInt32(q[1]) << 16 | UInt32(q[2]) << 8 | UInt32(q[3]) } }
    return o
}
func save(_ img: Img, _ p: String) {
    let r = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                             isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: N * 4, bitsPerPixel: 32)!
    let d = r.bitmapData!
    for y in 0..<N { for x in 0..<N { let c = img[y][x], i = (y * N + x) * 4
        d[i] = UInt8(c >> 24 & 255); d[i + 1] = UInt8(c >> 16 & 255); d[i + 2] = UInt8(c >> 8 & 255); d[i + 3] = UInt8(c & 255) } }
    try! r.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: p))
}

let base = load(root + "/anim/idle/frame-00.png")
func col(_ x: Int, _ y: Int, _ hex: UInt32) -> UInt32 {   // a colour from the sprite, checked so a moved source fails loudly
    let c = base[y][x]; precondition(c == hex << 8 | 255, "colour at \(x),\(y) is \(String(c, radix: 16))"); return c }
let skin = col(30, 33, 0xF0E6DD), white25 = col(21, 25, 0xD1D2D1), white26 = col(20, 26, 0xF5F8F8)
let outline = col(20, 24, 0x030304)
let hiWhite = col(22, 25, 0xFBFCFD), silver = col(33, 56, 0xC2C2C2), steel = col(11, 56, 0x727272)
let wood = col(29, 32, 0xC7AB9D), woodDark = col(22, 26, 0x83664D)   // light handle: it must read on black
let lensBlue: UInt32 = 0x7CC8F5FF   // the one accent of "searching": lens glass (the same blue as the alert sweat drop)

// ---- face edits (on a copy of the base) --------------------------------------------------------------------
enum Lids { case open, half, closed }
struct Eye { let w0: Int, w1: Int, iris: Int, outer: Int }            // white span, iris start, outer corner column
let eyes = [Eye(w0: 20, w1: 27, iris: 22, outer: 19), Eye(w0: 34, w1: 41, iris: 36, outer: 42)]

func drawEyes(_ f: inout Img, dx: Int, v: Int, lids: Lids) {
    for e in eyes {
        if lids == .closed {   // as anim-face "closed": lash line on row 26, outer end kept up; rows 24, 25, 27 skin
            for x in e.w0...e.w1 { f[24][x] = skin; f[25][x] = skin; f[26][x] = base[24][x]; f[27][x] = skin }
            continue
        }
        // iris rows 25, 26 move dx inside the white; row 27 (iris bottom and its light flank) moves with them
        for x in e.iris..<(e.iris + 4) { f[25][x] = white25; f[26][x] = white26 }
        for x in (e.iris - 1)...(e.iris + 4) { f[27][x] = skin }
        for i in 0..<4 { f[25][e.iris + i + dx] = base[25][e.iris + i]; f[26][e.iris + i + dx] = base[26][e.iris + i] }
        for x in (e.iris - 1)...(e.iris + 4) { f[27][x + dx] = base[27][x] }
        if v < 0 {             // looking up: white under the iris (row 27), the iris bottom row hidden
            for x in (e.w0 + 1)...(e.w1 - 1) { f[27][x] = white26 }
        }
        if v > 0 || lids == .half {   // looking down / half blink: lid down 1 row, iris top hidden
            for x in e.w0...e.w1 { f[25][x] = base[24][x]; f[24][x] = skin }
        }
    }
    if v < 0 && lids == .open {   // brows up 1 row with an upward look (as anim-face "up")
        for x in Array(20...27) + Array(33...40) { f[21][x] = base[22][x]; f[22][x] = skin }
    }
}
// head turn: nose and mouth move 1 px further than the head outline (3/4-turn parallax)
func turn(_ f: inout Img, _ d: Int) {
    guard d != 0 else { return }
    let nose = [29, 31, 32].map { ($0, f[$0][29]) }, mouth = (27...34).map { f[35][$0] }
    for (y, _) in nose { f[y][29] = skin }
    for (y, c) in nose { f[y][29 + d] = c }
    for x in 27...34 { f[35][x] = skin }
    for (i, c) in mouth.enumerated() where c != skin { f[35][27 + i + d] = c }
}

// ---- layers ------------------------------------------------------------------------------------------------
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (26...36).contains(x)) || (y == 41 && (28...33).contains(x)) }
var body = base
for y in 0...41 { for x in 0..<N where isHead(x, y) { body[y][x] = 0 } }
for y in 38...41 { for x in 25...36 where body[y][x] == 0 { body[y][x] = base[42][x] } }   // neck behind the head

// ---- props -------------------------------------------------------------------------------------------------
struct Sprite { let rows: [String], ax: Int, ay: Int }   // ax, ay: anchor cell
func inCrop(_ x: Int, _ y: Int) -> Bool { (6...53).contains(x) && (0...47).contains(y) }
func stamp(_ o: inout Img, _ s: Sprite, _ x: Int, _ y: Int, _ pal: [Character: UInt32]) {
    var cells: [(Int, Int, UInt32)] = [], solid = Set<Int>()
    for (j, row) in s.rows.enumerated() { for (i, ch) in row.enumerated() where ch != "." {
        let px = x + i - s.ax, py = y + j - s.ay; cells.append((px, py, pal[ch]!)); solid.insert(py * 100 + px) } }
    for (px, py, _) in cells { for (ox, oy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {   // 1 px dark outline, 4-neighbour
        let qx = px + ox, qy = py + oy
        if !solid.contains(qy * 100 + qx) && inCrop(qx, qy) { o[qy][qx] = outline } } }
    for (px, py, c) in cells where inCrop(px, py) { o[py][px] = c }
}
func line(_ o: inout Img, _ a: (Int, Int), _ b: (Int, Int), _ colAt: (Double) -> UInt32?) {   // t = 0 at a, 1 at b
    let n = max(abs(b.0 - a.0), abs(b.1 - a.1)); guard n > 0 else { return }
    for k in 0...n { let t = Double(k) / Double(n)
        let x = a.0 + Int((Double(b.0 - a.0) * t).rounded()), y = a.1 + Int((Double(b.1 - a.1) * t).rounded())
        if inCrop(x, y), let c = colAt(t) { o[y][x] = c } }
}

// Magnifier: 7 px ring lit from the top left (L light, S mid, D dark), lens glass B with a W glint, a short
// handle (H, h shadow) down-right toward the body, a silver ferrule. Anchor = lens centre.
let glass = Sprite(rows: [
    "..LLL....",
    ".LWBBS...",
    "LWBBBBD..",
    "LBBBBBD..",
    "LBBBBBD..",
    ".SBBBD...",
    "..DDDhS..",
    "......hH.",
    ".......hH",
], ax: 3, ay: 3)
let glassPal: [Character: UInt32] = ["L": white26, "S": silver, "D": steel, "B": lensBlue, "W": hiWhite, "H": wood, "h": woodDark]

// Paper plane seen from the side: white top wing (W) over a grey keel (G), the fold between them, lit from the
// top left. Anchor = nose; "back" = where the trail leaves the tail.
let planeFlat = Sprite(rows: [   // launch: nose right, slightly up
    "WW.........",
    ".WWWWW.....",
    "..WWWWWWWWW",
    "...GGGGGG..",
    "....GGG....",
], ax: 10, ay: 2)
let planeUp = Sprite(rows: [     // climbing at about 35 degrees
    "........WG",
    "....WWWWG.",
    ".WWWWWWGG.",
    "WWWWWWGG..",
    "..WWGGGG..",
    ".....GG...",
], ax: 8, ay: 0)
let planeSteep = Sprite(rows: [  // climbing at about 60 degrees
    "......W",
    ".....WG",
    "....WWG",
    "...WWGG",
    "..WWWG.",
    ".WWWGG.",
    "WWW.GG.",
    "W...G..",
], ax: 6, ay: 0)
let planePal: [Character: UInt32] = ["W": white26, "G": white25]

// ---- poses -------------------------------------------------------------------------------------------------
struct Pose {
    var ms: Int, hx = 0, hy = 0, dx = 0, v = 0, lids = Lids.open, turn = 0, hair: (Int, Int)? = nil   // hair: crown override
    var prop: ((inout Img) -> Void)? = nil
}
func render(_ p: Pose, hair: (Int, Int)) -> Img {
    var f = base
    drawEyes(&f, dx: p.dx, v: p.v, lids: p.lids); turn(&f, p.turn)
    var o = body
    func put(_ sy: Int, _ dx: Int, _ dy: Int, to ty: Int? = nil) {
        for x in 0..<N where isHead(x, sy) && f[sy][x] != 0 {
            let tx = x + dx, t = ty ?? sy + dy; if tx >= 0, tx < N, t >= 0, t < N { o[t][tx] = f[sy][x] } }
    }
    for sy in 9...41 { put(sy, p.hx, p.hy) }
    for sy in 0...8 { put(sy, hair.0, hair.1) }
    if hair.1 < p.hy { for t in (9 + hair.1)..<(9 + p.hy) { put(8, hair.0, 0, to: t) } }   // stretch gap
    p.prop?(&o)
    return o
}
func write(_ name: String, loop: Bool, _ poses: [Pose], _ notes: String) {
    let dir = root + "/anim/" + name
    try? FileManager.default.removeItem(atPath: dir)
    try! FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
    var prev = loop ? (poses.last!.hx, poses.last!.hy) : (0, 0), frames: [String] = [], last = base
    for (i, p) in poses.enumerated() {
        let hair = p.hair ?? (max(p.hx - 1, min(p.hx + 1, prev.0)), max(p.hy - 1, min(p.hy + 1, prev.1)))
        last = render(p, hair: hair); prev = (p.hx, p.hy)
        let file = String(format: "frame-%02d.png", i); save(last, dir + "/" + file)
        frames.append("    {\"file\": \"\(file)\", \"ms\": \(p.ms)}")
    }
    if !loop { precondition(last == base, "\(name) must end on the idle pose") }
    let json = "{\n  \"action\": \"\(name)\",\n  \"loop\": \(loop),\n  \"frames\": [\n\(frames.joined(separator: ",\n"))\n  ],\n  \"notes\": \"\(notes)\"\n}\n"
    try! json.write(toFile: dir + "/anim.json", atomically: true, encoding: .utf8)
    print(name, poses.count, "frames", poses.map(\.ms).reduce(0, +), "ms")
}

// ---- glance-left / glance-right (one shot) -------------------------------------------------------------------
// Eyes dart first (1 px, then 2 px), the head follows 1 px a frame later with the nose and mouth 1 px further
// (a small turn), the crown drags a frame, overshoots 1 px and settles; hold; eyes lead back, the head follows, the crown lands.
for (name, d) in [("glance-left", -1), ("glance-right", 1)] {
    write(name, loop: false, [
        Pose(ms: 50, dx: d),
        Pose(ms: 70, dx: 2 * d),
        Pose(ms: 90, hx: d, dx: 2 * d, turn: d),                    // head follows, crown drags behind
        Pose(ms: 70, hx: d, dx: 2 * d, turn: d, hair: (2 * d, 0)),  // crown overshoots 1 px
        Pose(ms: 420, hx: d, dx: 2 * d, turn: d, hair: (d, 0)),     // and settles; hold
        Pose(ms: 60, hx: d, dx: d, turn: d),                        // eyes lead back
        Pose(ms: 80, hx: d, turn: d),
        Pose(ms: 90),                                               // head back, crown drags
        Pose(ms: 180),                                              // crown lands: idle
    ], "Eyes dart 2 px toward the \(d < 0 ? "Approve PRs button (left)" : "Claude and Screenshot buttons (right)"), the head turns 1 px a frame later and the crown of the hair drags, overshoots 1 px and settles; short hold, then back to idle.")
}

// ---- searching (loop) --------------------------------------------------------------------------------------
// The magnifier swings on an arc along the left side of the head: shoulder (low) -> cheek -> temple (high) and
// back, easing in and out; the eyes track it (down-left, left, up-left), the head tips 1 px after the eyes and the
// crown a frame after that. The glint flares at the top, one blink per loop.
do {
    let low = (13.0, 38.0), mid = (10.0, 26.0), high = (12.0, 10.0)
    let ctrl = (2 * mid.0 - (low.0 + high.0) / 2, 2 * mid.1 - (low.1 + high.1) / 2)   // Bezier through mid at t = 0.5
    func at(_ t: Double) -> (Int, Int) {
        let a = (1 - t) * (1 - t), b = 2 * t * (1 - t), c = t * t
        return (Int((a * low.0 + b * ctrl.0 + c * high.0).rounded()), Int((a * low.1 + b * ctrl.1 + c * high.1).rounded()))
    }
    func gleam(_ o: inout Img, _ x: Int, _ y: Int) {   // 4-point twinkle off the ring's top-left, lit side
        for (gx, gy) in [(x - 4, y - 5), (x - 4, y - 4), (x - 4, y - 6), (x - 5, y - 5), (x - 3, y - 5)] where inCrop(gx, gy) { o[gy][gx] = hiWhite }
    }
    var poses: [Pose] = [], prevV = 1
    func add(_ t: Double, _ ms: Int, lids: Lids = .open, flare: Bool = false) {
        let (x, y) = at(t)
        let v = y >= 33 ? 1 : (y <= 19 ? -1 : 0), dx = -2   // the lens is always left of the eyes
        poses.append(Pose(ms: ms, hy: prevV, dx: dx, v: v, lids: lids, prop: { o in
            stamp(&o, glass, x, y, glassPal); if flare { gleam(&o, x, y) } }))
        prevV = v
    }
    add(0, 300)                                                   // low: eyes down-left
    for (t, ms) in [(0.06, 80), (0.22, 70), (0.45, 60), (0.68, 60), (0.86, 70), (0.96, 90)] { add(t, ms) }   // up
    add(1, 120); add(1, 140, flare: true); add(1, 160)             // high: the glint flares
    add(1, 50, lids: .half); add(1, 80, lids: .closed); add(1, 50, lids: .half); add(1, 140)   // blink
    for (t, ms) in [(0.94, 90), (0.82, 70), (0.6, 60), (0.38, 60), (0.17, 70), (0.05, 90)] { add(t, ms) }   // down
    add(0, 200)
    write("searching", loop: true, poses, "A magnifier with a blue lens swings on an arc along the left side of the head from the shoulder to the temple and back; the eyes and then the head track it, the glint flares at the top, one blink per loop.")
}

// ---- sending (loop: one plane per loop, starts and ends on the idle pose) -------------------------------------------
// A paper plane appears on the right chest, dips back 1 px (anticipation), launches, climbs past the right cheek and
// curls left over the hair on a C-shaped arc, out of the top of the frame, speeding up; a short trail follows
// it. The eyes look down at it, then track it right and up; the head follows 1 px a frame late; then back to idle
// with a blink.
do {
    let planeSteepL = Sprite(rows: planeSteep.rows.map { String($0.reversed()) }, ax: 0, ay: 0)   // heading up-left
    let sprites = [planeFlat, planeUp, planeSteep, planeSteepL]
    struct Fly { let x: Int, y: Int, pose: Int }   // pose: index into sprites
    func back(_ f: Fly) -> (Int, Int) { [(f.x - 9, f.y + 1), (f.x - 7, f.y + 4), (f.x - 4, f.y + 8), (f.x + 4, f.y + 8)][f.pose] }
    // trail: a 2 px swoosh along the last tail -> this tail (light next to the plane), the segment before it dim and
    // only its nearer half; with no plane (it has left) the last segment fades to the dim grey.
    func plane(_ f: Fly?, trail: [Fly]) -> (inout Img) -> Void {
        { o in
            let pts = trail.map(back) + (f.map { [back($0)] } ?? [])
            for k in stride(from: 1, to: pts.count, by: 1) {
                let (a, b) = (pts[k - 1], pts[k]), newest = k == pts.count - 1
                let side = abs(b.0 - a.0) > abs(b.1 - a.1) ? (0, 1) : (1, 0)   // thickness across the motion
                if newest {
                    let near: (Double) -> UInt32? = { t in f == nil ? steel : (t > 0.5 ? white25 : silver) }
                    line(&o, a, b, near); line(&o, (a.0 + side.0, a.1 + side.1), (b.0 + side.0, b.1 + side.1)) { t in t > 0.25 ? near(t) : nil }
                } else if f != nil {
                    line(&o, a, b) { t in t > 0.5 ? steel : nil }
                }
            }
            if let f { stamp(&o, sprites[f.pose], f.x, f.y, planePal) }
        }
    }
    let path: [Fly] = [Fly(x: 47, y: 41, pose: 0), Fly(x: 46, y: 42, pose: 0),          // rest, dip back
                       Fly(x: 50, y: 38, pose: 0), Fly(x: 53, y: 32, pose: 1), Fly(x: 53, y: 24, pose: 2),
                       Fly(x: 52, y: 16, pose: 2), Fly(x: 48, y: 8, pose: 3), Fly(x: 44, y: 0, pose: 3)]
    let eye: [(Int, Int)] = [(1, 1), (1, 1), (2, 1), (2, 0), (2, -1), (2, -1), (1, -1), (1, -1)]   // dx, v per path frame
    let ms = [220, 110, 70, 60, 50, 50, 60, 70]
    var p: [Pose] = [Pose(ms: 260)]
    for i in path.indices {
        let trail = i >= 3 ? Array(path[(i - 2)..<i]) : []   // the trail starts once it flies
        let (dx, v) = eye[i], pv = i > 0 ? eye[i - 1].1 : 0
        p.append(Pose(ms: ms[i], hx: i >= 3 ? 1 : 0, hy: pv, dx: dx, v: v, prop: plane(path[i], trail: trail)))
    }
    p.append(Pose(ms: 90, hx: 1, hy: -1, dx: 1, v: -1, prop: plane(nil, trail: [path[6], path[7]])))   // trail fades
    p.append(Pose(ms: 260, hx: 1, hy: -1, dx: 1, v: -1))          // watch it go
    p.append(Pose(ms: 80, hx: 1, hy: -1))                         // eyes lead back
    p.append(Pose(ms: 100))                                       // head back, crown lags
    p.append(Pose(ms: 120))                                       // crown lands
    p.append(Pose(ms: 50, lids: .half)); p.append(Pose(ms: 80, lids: .closed)); p.append(Pose(ms: 50, lids: .half))
    p.append(Pose(ms: 200))
    write("sending", loop: true, p, "One paper plane per loop: it appears on the right chest, dips back, launches and curls up past the right cheek and over the hair out of the top of the frame with a short trail; the eyes and head follow it, then return to idle with a blink.")
}
