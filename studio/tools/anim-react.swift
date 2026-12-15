import Cocoa
// anim-react: reaction animations for the pixel-me sprite (anim/idle/frame-00.png, 61 x 61): approved, shrug, poke (one shot)
// and listen (loop). Rules: anim/SPEC.md. Whole pixels only; every colour is copied from the base sprite's stored bytes,
// plus at most one accent per action (approved: GitHub green, poke: the deeper blush E5B6B0).
//  - Head layer = rows 0...39, the jaw (row 40, x 26...36) and the chin line (row 41, x 28...33); body = the rest.
//    The neck (row 42) is repeated behind the head (rows 38...41), so a moved head never leaves a hole.
//  - Hair follow-through: the crown (rows 0...8) sits where the head was one frame earlier (max 1 px off). A gap is
//    filled by repeating row 8 (stretch); an overlap covers (squash). A pose can set the crown by hand.
//  - Tilt: the left half of the head (x <= 30) drops 1 px and the crown moves 1 px left: a small counter-clockwise turn.
//  - Brows are the dark lower edge of the bangs (row 22). A raised brow is an arc: its middle moves up to row 21 and
//    skin shows under it, short and curved, never a straight light stripe.
// Usage: swift tools/anim-react.swift        (writes anim/<action>/frame-NN.png + anim.json)
let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent().path
let N = 61
typealias Img = [[UInt32]]   // 0xRRGGBBAA, 0 = transparent

func load(_ p: String) -> Img {
    let r = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: p)))!
    precondition(r.pixelsWide == N && r.pixelsHigh == N)
    var o = Img(repeating: [UInt32](repeating: 0, count: N), count: N), q = [Int](repeating: 0, count: 4)
    for y in 0..<N { for x in 0..<N { r.getPixel(&q, atX: x, y: y)   // raw stored bytes, no colour conversion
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
    precondition(load(p) == img, "\(p) did not round-trip byte for byte")
}

let base = load(root + "/anim/idle/frame-00.png")
func col(_ x: Int, _ y: Int, _ hex: UInt32) -> UInt32 {   // a colour from the sprite, checked so a changed base fails loudly
    let c = base[y][x]; precondition(c == hex << 8 | 255, "colour at \(x),\(y) is \(String(c, radix: 16))"); return c }
let skin = col(30, 33, 0xF0E6DD), skinLight = col(21, 27, 0xF3EAE4), lidShade = col(29, 25, 0xE1D3CD)
let lash = col(20, 24, 0x030304)
let white25 = col(21, 25, 0xD1D2D1), white26 = col(20, 26, 0xF5F8F8)
let lip = col(30, 35, 0x988174), lipLight = col(28, 35, 0x9E8679), mouthIn = col(23, 27, 0x472D29)
let blush = col(20, 30, 0xEECECA)
let green: UInt32 = 0x3FB950FF   // accent (approved): GitHub's green
let blush2: UInt32 = 0xE5B6B0FF  // accent (poke): the spec's stronger blush

// ---- face edits (on a copy of the base, before layering) ------------------------------------------------------
// Eyes: whites w0...w1, outer corner o (outline on row 25, lash tail on row 26), 4 x 3 iris from column `iris`, rows 25...27.
struct Eye { let o: Int, w0: Int, w1: Int, iris: Int }
let eyes = [Eye(o: 19, w0: 20, w1: 27, iris: 22), Eye(o: 42, w0: 34, w1: 41, iris: 36)]
func mirror(_ x: Int, _ e: Eye) -> Int { e.o < 30 ? x : 61 - x }   // shapes are drawn for the left eye; right = mirror

enum Lids { case open, up, half, closed, happy, squint, squeeze }
func drawEyes(_ f: inout Img, _ lids: Lids, dx: Int) {
    for e in eyes {
        let iris = (0..<3).map { r in (0..<4).map { base[25 + r][e.iris + $0] } }
        func clear(_ rows: ClosedRange<Int>, outer: Bool) {
            for y in rows { for x in e.w0...e.w1 { f[y][x] = skin } }
            if outer { for y in rows where y >= 24 { f[y][e.o] = skin } }
        }
        switch lids {
        case .open:        // iris moved dx
            guard dx != 0 else { break }
            for x in e.iris..<(e.iris + 4) { f[25][x] = white25; f[26][x] = white26 }
            for x in e.w0...e.w1 { f[27][x] = skin }
            let at = e.iris + dx
            for r in 0..<3 { for i in 0..<4 { f[25 + r][at + i] = iris[r][i] } }
            for x in [at - 1, at + 4] where (e.w0...e.w1).contains(x) { f[27][x] = skinLight }   // lower-lid light beside the iris
        case .up:          // looking up: the upper lid lifts 1 px over the iris (an arch) and the iris rises with it
            for x in (e.iris - 1)...(e.iris + 4) { f[23][x] = base[24][x]; f[24][x] = white25 }
            for r in 0..<3 { for i in 0..<4 { f[24 + r][e.iris + i] = iris[r][i] } }
            for i in 0..<4 { f[27][e.iris + i] = white26 }
            for x in [e.iris - 1, e.iris + 4] { f[27][x] = skin }
        case .half:        // upper lid down 1 px: the lash line on row 25
            for x in e.w0...e.w1 { f[25][x] = base[24][x]; f[24][x] = skin }
        case .closed:      // blink: lash line on row 26, the outer corner tick stays on row 25
            clear(24...27, outer: false); f[26][e.o] = skin
            for x in e.w0...e.w1 { f[26][x] = base[24][x] }
        case .happy:       // closed happy arc "^"
            clear(24...27, outer: true)
            for i in 0...7 { let x = mirror(20 + i, e); let y = [26, 25, 24, 24, 24, 24, 25, 26][i]; f[y][x] = lash }
        case .squint:      // smiling eyes: the cheek pushes the lower lid up 1 px over the iris bottom
            for x in e.w0...e.w1 { f[27][x] = skin }
            for i in 1...6 { f[27][mirror(20 + i, e)] = lidShade }
        case .squeeze:     // squeezed shut: ">" for the left eye, "<" for the right, in lash colour
            clear(24...27, outer: true)
            for (y, xs) in [(24, [21, 22]), (25, [23, 24]), (26, [25, 26]), (27, [23, 24]), (28, [21, 22])] {
                for x in xs { f[y][mirror(x, e)] = lash } }
        }
    }
}

// Brows (row 22, left x 20...27 outer to inner, right mirrored x 41...34). mask[i] == "1": that pixel moves up to row 21
// and the skin of row 23 shows under it.
func drawBrows(_ f: inout Img, _ left: String, _ right: String) {
    for (mask, side) in [(left, 0), (right, 1)] { for (i, ch) in mask.enumerated() where ch == "1" {
        let x = side == 0 ? 20 + i : 41 - i
        f[21][x] = base[22][x]; f[22][x] = base[23][x] } }
}

// Mouth: rows 34...36, x 27...34. '.' skin  'S' lip  'R' light lip  'd' open mouth
let mouths: [String: [String]] = [
    "smile":  ["R......S", ".RSSSSS.", "........"],   // the base line with both corners up 1 px
    "grin":   ["R......S", ".R....S.", "..SSSS.."],   // deeper closed smile, a curve
    "wavy":   ["........", ".RSS..S.", "...SS..."],   // unsure: a small wave
    "flat":   ["........", ".RSSSSS.", "........"],
    "o":      ["..SddS..", "..SddS..", "...SS..."],   // small surprised o (row 33 adds its top)
    "laugh":  [".RSSSSS.", "..dddd..", "...dd..."],   // open giggle
    "laugh2": ["..RSSS..", "...dd...", "........"],   // smaller giggle
]
func drawMouth(_ f: inout Img, _ m: String) {
    if m == "o" { f[33][30] = lip; f[33][31] = lip }
    for (r, row) in mouths[m]!.enumerated() { for (i, ch) in row.enumerated() { let x = 27 + i, y = 34 + r
        f[y][x] = ch == "S" ? lip : ch == "R" ? lipLight : ch == "d" ? mouthIn : skin } }
}

// ---- layers --------------------------------------------------------------------------------------------------
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (26...36).contains(x)) || (y == 41 && (28...33).contains(x)) }
var body = base
for y in 0...41 { for x in 0..<N where isHead(x, y) { body[y][x] = 0 } }
for y in 38...41 { for x in 25...36 where body[y][x] == 0 { body[y][x] = base[42][x] } }   // neck behind the head

struct Pose {
    var ms: Int, hx = 0, hy = 0, by = 0, tilt = false, crown: (Int, Int)? = nil
    var lids = Lids.open, dx = 0, brow = ("", ""), mouth = "", blush = 0
    var fx: [(Int, Int, UInt32)] = []
}

// Tilt seam: left of it the head drops 1 px. It runs between the eyes (x 30) above the nose and left of the nose and
// mouth (x 27) below, so it crosses only flat skin and hair: the eyes and the outline step, the features stay whole.
func tiltDown(_ x: Int, _ y: Int) -> Bool { x <= (y <= 28 ? 30 : 27) }

func render(_ p: Pose, crown: (Int, Int)) -> Img {
    var o = Img(repeating: [UInt32](repeating: 0, count: N), count: N)
    for y in 0..<N { let sy = min(N - 1, y - p.by); if sy >= 0 { o[y] = body[sy] } }   // body; the bottom row repeats
    var f = base
    drawBrows(&f, p.brow.0, p.brow.1); drawEyes(&f, p.lids, dx: p.dx)
    if p.mouth != "" { drawMouth(&f, p.mouth) }
    if p.blush > 0 { for x in [20, 21, 22, 39, 40, 41] { f[29][x] = blush; if p.blush > 1 { f[30][x] = blush2 } } }
    var h = Img(repeating: [UInt32](repeating: 0, count: N), count: N)   // head layer, tilted by pulling each pixel
    for y in 0..<N { for x in 0..<N {
        let sx = x + (p.tilt && y <= 8 ? 1 : 0), sy = y - (p.tilt && tiltDown(x, y) ? 1 : 0)
        if sy >= 0, sy < N, sx < N, isHead(sx, sy) { h[y][x] = f[sy][sx] } } }
    func put(_ sy: Int, _ dx: Int, _ dy: Int, to ty: Int? = nil) {
        for x in 0..<N where h[sy][x] != 0 {
            let tx = x + dx, t = ty ?? sy + dy
            if tx >= 0, tx < N, t >= 0, t < N { o[t][tx] = h[sy][x] } }
    }
    for sy in 9..<N { put(sy, p.hx, p.hy) }                        // head
    for sy in 0...8 { put(sy, crown.0, crown.1) }                  // crown
    if crown.1 < p.hy { for t in (9 + crown.1)..<(9 + p.hy) { put(8, crown.0, 0, to: t) } }   // stretch gap
    for (x, y, c) in p.fx {
        precondition((6...53).contains(x) && (0...47).contains(y), "effect pixel \(x),\(y) outside the Touch Bar crop")
        o[y][x] = c }
    return o
}

func write(_ name: String, loop: Bool, _ poses: [Pose], _ notes: String) {
    let dir = root + "/anim/" + name
    try? FileManager.default.removeItem(atPath: dir)
    try! FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
    var prev = loop ? (poses.last!.hx, poses.last!.hy) : (0, 0), files: [Img] = [], frames: [String] = [], imgs: [Img] = []
    for p in poses {
        let crown = p.crown ?? (max(p.hx - 1, min(p.hx + 1, prev.0)), max(p.hy - 1, min(p.hy + 1, prev.1)))
        let img = render(p, crown: crown); prev = (p.hx, p.hy); imgs.append(img)
        var i = files.firstIndex(of: img) ?? -1   // identical frames share one file
        if i < 0 { i = files.count; files.append(img); save(img, dir + String(format: "/frame-%02d.png", i)) }
        frames.append(String(format: "    {\"file\": \"frame-%02d.png\", \"ms\": %d}", i, p.ms))
    }
    if !loop { precondition(imgs.first! == base && imgs.last! == base, "\(name) must start and end on the base pose") }
    let json = "{\n  \"action\": \"\(name)\",\n  \"loop\": \(loop),\n  \"frames\": [\n\(frames.joined(separator: ",\n"))\n  ],\n  \"notes\": \"\(notes)\"\n}\n"
    try! json.write(toFile: dir + "/anim.json", atomically: true, encoding: .utf8)
    print(name, poses.count, "frames", files.count, "files", poses.map(\.ms).reduce(0, +), "ms")
}

// ---- effects -------------------------------------------------------------------------------------------------
// Check mark, 7 x 5, 2 px strokes, top-right of the head (clear of the hair by 2+ px).
let checkShape = [(5, 0), (6, 0), (4, 1), (5, 1), (0, 2), (1, 2), (3, 2), (4, 2), (1, 3), (2, 3), (3, 3), (2, 4)]
func check(_ x: Int, _ y: Int, keep: (Int, Int) -> Bool = { _, _ in true }) -> [(Int, Int, UInt32)] {
    checkShape.filter { keep($0.0, $0.1) }.map { (x + $0.0, y + $0.1, green) } }
let spark: [(Int, Int, UInt32)] = [(49, 3), (48, 4), (49, 4), (50, 4), (49, 5)].map { ($0.0, $0.1, green) }
// pop: three white dots (the sprite's eye white) fly out from the check, near then far
func pop(far: Bool) -> [(Int, Int, UInt32)] {
    (far ? [(43, 2), (50, 9), (53, 7)] : [(44, 3), (49, 7), (53, 4)]).map { ($0.0, $0.1, white26) } }
// ---- approved: chin up, one firm nod down 2 px with happy eyes and a closed smile; a green check pops top right
let attentive = ("00111100", "00111100"), shrugBrows = ("00111100", "01111110")   // brows: left, right
write("approved", loop: false, [
    Pose(ms: 60),
    Pose(ms: 110, hy: -1, mouth: "smile"),                                           // anticipation: chin up, smile starts
    Pose(ms: 50, lids: .squint, mouth: "smile", fx: spark),                          // spark appears as the nod starts
    Pose(ms: 50, hy: 1, lids: .happy, mouth: "grin", fx: check(46, 1) + pop(far: false)),   // check pops, overshoots up
    Pose(ms: 240, hy: 2, lids: .happy, mouth: "grin", fx: check(46, 2) + pop(far: true)),     // nod bottom: hold
    Pose(ms: 80, hy: 1, lids: .happy, mouth: "grin", fx: check(46, 2)),
    Pose(ms: 100, lids: .happy, mouth: "smile", fx: check(46, 2)),                   // back up, crown lands a frame late
    Pose(ms: 220, lids: .squint, mouth: "smile", fx: check(46, 2)),
    Pose(ms: 90, mouth: "smile", fx: check(46, 1) { ($0 + $1) % 2 == 0 }),            // check dissolves and drifts up
    Pose(ms: 90, mouth: "smile", fx: check(46, 1) { ($0 + $1) % 4 == 0 }),
    Pose(ms: 140, mouth: "smile"),
    Pose(ms: 160),
], "Chin up, one firm 2 px nod with happy eyes and a closed smile; a green check pops at the top right, overshoots, dissolves; back to idle.")

// ---- shrug: shoulders dip then rise 2 px, the head sinks 1 px into them with a small tilt, brows up, eyes aside
write("shrug", loop: false, [
    Pose(ms: 60),
    Pose(ms: 100, by: 1, dx: 1),                                                     // anticipation: shoulders dip, eyes start aside
    Pose(ms: 60, by: -1, dx: 2, brow: shrugBrows, mouth: "flat"),
    Pose(ms: 90, hy: 1, by: -2, tilt: true, dx: 2, brow: shrugBrows, mouth: "wavy"),          // key pose; crown lags
    Pose(ms: 480, hy: 1, by: -2, tilt: true, dx: 2, brow: shrugBrows, mouth: "wavy"),
    Pose(ms: 90, hy: 1, by: -1, tilt: true, dx: 1, brow: shrugBrows, mouth: "wavy"),
    Pose(ms: 100, by: 0, dx: 1, brow: attentive, mouth: "flat"),                     // settle, crown follows
    Pose(ms: 70, lids: .half),
    Pose(ms: 200),
], "Shoulders dip then rise 2 px, the head sinks into them with a small tilt, brows arch, eyes look aside, wavy mouth; settles to idle.")

// ---- poke: squash (crown pressed 1 px) with eyes squeezed ><, a small o, then a giggle with a 1 px bounce and blush
write("poke", loop: false, [
    Pose(ms: 40),
    Pose(ms: 60, crown: (0, 1), lids: .squeeze, mouth: "o", blush: 1),              // impact: squash
    Pose(ms: 90, hy: 1, crown: (0, 1), lids: .squeeze, mouth: "o", blush: 2),
    Pose(ms: 70, hy: -1, crown: (0, 0), lids: .squeeze, mouth: "laugh", blush: 2),  // rebound, hair drags
    Pose(ms: 80, crown: (0, -1), lids: .squeeze, mouth: "laugh", blush: 2),         // hair overshoots up
    Pose(ms: 90, lids: .squeeze, mouth: "laugh2", blush: 2),                        // giggle
    Pose(ms: 80, hy: 1, lids: .squeeze, mouth: "laugh", blush: 2),
    Pose(ms: 90, lids: .squeeze, mouth: "laugh2", blush: 2),
    Pose(ms: 140, lids: .happy, mouth: "smile", blush: 1),
    Pose(ms: 120, mouth: "smile"),
    Pose(ms: 150),
], "Poked: the head squashes 1 px, eyes squeeze shut >< with a small o, then a giggle with a 1 px bounce, hair follow-through and blush; back to idle.")

// ---- listen (loop): head tilted, eyes up toward the user, brows lift, one slow blink, one breath
write("listen", loop: true, [
    Pose(ms: 500, hx: -1, tilt: true, lids: .up),
    Pose(ms: 600, hx: -1, tilt: true, lids: .up, brow: attentive),
    Pose(ms: 80, hx: -1, tilt: true, lids: .half, brow: attentive),
    Pose(ms: 180, hx: -1, tilt: true, lids: .closed, brow: attentive),                     // slow blink
    Pose(ms: 100, hx: -1, tilt: true, lids: .half, brow: attentive),
    Pose(ms: 500, hx: -1, by: -1, tilt: true, lids: .up, brow: attentive),                 // breath in
    Pose(ms: 600, hx: -1, tilt: true, lids: .up),
], "Listening: head tilted and leaned 1 px, eyes up toward the user, brows lift, one slow blink and one breath per loop.")
