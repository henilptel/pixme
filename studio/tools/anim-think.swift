import Cocoa
// anim-think: the "thinking" loop for the 61 x 61 pixel-me sprite (anim/idle/frame-00.png). Spec: anim/SPEC.md.
// Writes only anim/thinking/ (old frames deleted first). Every colour is copied from the base sprite (raw bytes);
// no accent colour is used.
//  Face: eyes glance up and to the viewer's right (iris 1 px aside, its lower ring hidden, white below it),
//        the right brow lifts 1 px, the mouth shortens into a "hmm" line pushed to the right.
//  Head: lifts and cocks 1 px up-right with the crown (rows 0...8) a frame late, like anim-head.swift.
//  Thought trail: three bubbles rise from the right temple, small → medium → cloud, then "..." fills the cloud
//        one dot at a time; it drifts away from the bottom up while the eyes come back.
// Usage: swift tools/anim-think.swift [outdir]   (outdir defaults to anim/thinking; a scratch dir for trials)
let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent().path
let N = 61
typealias Img = [[UInt32]]   // 0xRRGGBBAA, 0 = transparent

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
let skin = col(30, 33, 0xF0E6DD), skinHi = col(21, 27, 0xF3EAE4), lidShade = col(29, 25, 0xE1D3CD)
let lash = col(20, 24, 0x030304), lash2 = col(21, 24, 0x0B0B0B)
let white25 = col(21, 25, 0xD1D2D1), white26 = col(20, 26, 0xF5F8F8), whiteHi = col(22, 25, 0xFBFCFD)
let lip = col(29, 35, 0x988174), lipLight = col(28, 35, 0x9E8679)

// ---- face edits (on a copy of the base, before layering) ------------------------------------------------------
// Eye: white x w0...w1 on rows 25-26, lash row 24, iris 4 x 3 at x iris..iris+3, rows 25...27 (row 27 sits on the lower lid).
struct Eye { let x0: Int, x1: Int, w0: Int, w1: Int, iris: Int }
let eyes = [Eye(x0: 19, x1: 27, w0: 20, w1: 27, iris: 22), Eye(x0: 34, x1: 42, w0: 34, w1: 41, iris: 36)]
enum Lids { case open, half, closed }

// dx: iris sideways. up: the iris rises 1 row; its lower ring (row 27) slides under the upper lid's shadow and a
// bright white row shows under it, so the eye reads "looking up" without changing its size.
func eyesEdit(_ f: inout Img, dx: Int, up: Bool, _ lids: Lids) {
    for e in eyes {
        if dx != 0 || up {
            for x in e.iris..<(e.iris + 4) { f[25][x] = white25; f[26][x] = white26; f[27][x] = base[27][e.iris - 1] }
            for i in 0..<4 {
                let x = e.iris + i + dx
                if up {   // top row keeps its catch-light and lid shadow; middle row moves up to 26; white below
                    f[25][x] = base[25][e.iris + i]; f[26][x] = base[26][e.iris + i]; f[27][x] = white26
                } else { for y in 25...27 { f[y][x] = base[y][e.iris + i] } }
            }
        }
        // The raised-brow eye (viewer's right): its upper lid lifts 1 px with the gaze. Lash to row 23, the shaded
        // white to row 24, the iris top (catch-light) and middle on rows 24-25, bright white below on row 26, lid on 27.
        // The other eye keeps its lid: it reads as the narrowed side of a "hmm" face.
        if up && e.x0 == 34 && lids == .open {
            for x in e.w0...e.w1 { f[23][x] = base[24][x]; f[24][x] = white25; f[25][x] = white26; f[26][x] = white26; f[27][x] = base[27][x] }
            f[24][42] = base[25][42]                                       // outer corner follows the lid up
            for x in e.iris..<(e.iris + 4) { f[27][x] = base[27][e.iris - 1] }
            for i in 0..<4 { let x = e.iris + i + dx; f[24][x] = base[25][e.iris + i]; f[25][x] = base[26][e.iris + i] }
        }
        switch lids {
        case .open: break
        case .half:    // upper lid down 1 row: the lash line to row 25 (covers the iris top and catch-light)
            for x in e.w0...e.w1 { f[25][x] = base[24][x]; f[24][x] = skin }
        case .closed:  // lids shut: skin, the lash line curved down onto the lower lid, a lid shade above its middle
            for y in 24...27 { for x in e.x0...e.x1 { f[y][x] = skin } }
            let m = (e.x0 + e.x1) / 2
            for x in (m - 2)...(m + 2) { f[27][x] = lash; f[26][x] = lidShade }
            for x in [m - 3, m + 3, m - 4, m + 4] { f[26][x] = lash2 }
        }
    }
}

// Right brow (the bang's dark lower edge, row 22, x 33...41) up 1 px: its hair colours move to row 21, skin under.
func browUp(_ f: inout Img) { for x in 33...41 { f[21][x] = base[22][x]; f[22][x] = skin } }

// Mouth, rows 34...36, x 27...35.  '.' keep  's' skin  'S' lip  'l' light lip.
let mouths: [String: [String]] = [
    "flat": ["", "", ""],
    "hmm1": ["", ".slSSSS..", ""],   // in-between: lips press in from the left
    "hmm":  ["", ".sslSSSl.", ""],   // short line pushed right, one px past the old right corner
]
func mouthEdit(_ f: inout Img, _ m: String) {
    for (r, row) in mouths[m]!.enumerated() { for (i, ch) in row.enumerated() { let x = 27 + i, y = 34 + r
        switch ch { case "s": f[y][x] = skin; case "S": f[y][x] = lip; case "l": f[y][x] = lipLight; default: break } } }
}

// ---- layers (same split as anim-head.swift) --------------------------------------------------------------------
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (26...36).contains(x)) || (y == 41 && (28...33).contains(x)) }
var body = base
for y in 0...41 { for x in 0..<N where isHead(x, y) { body[y][x] = 0 } }
for y in 38...41 { for x in 25...36 where body[y][x] == 0 { body[y][x] = base[42][x] } }   // neck behind the head

// ---- thought bubbles (screen space; must stay inside the Touch Bar crop x 6...53, y 0...47) -------------------
// 'o' outline (lash black, separates the bubble from the hair), 'w' white, 's' shaded white (bottom right,
// light from the top left), 'd' a "..." dot inside the cloud (only drawn when that dot is on).
let small = [".oo.", "owwo", "owso", ".oo."]
let medium = [".ooo.", "owwwo", "owwso", "owsso", ".ooo."]
let cloud = ["..ooooo..",
             ".owwwwwo.",
             "owwwwwwwo",
             "owAwBwCwo",
             "owwwwwwso",
             ".owwwssso",
             "..ooooo.."]
let bubbles = [(small, 50, 12), (medium, 48, 7), (cloud, 44, 0)]   // (shape, x, y), bottom → top
// fade: 0 = full, 1 = cooling (white → shaded white, the first step of vanishing).
func drawBubble(_ o: inout Img, _ i: Int, dots: Int = 0, fade: Int = 0) {
    let (shape, bx, by) = bubbles[i]
    for (j, row) in shape.enumerated() { for (k, ch) in row.enumerated() {
        let x = bx + k, y = by + j
        var c: UInt32
        switch ch {
        case "o": c = lash2
        case "w": c = fade > 0 ? white25 : whiteHi
        case "s": c = white25
        case "A", "B", "C": c = Int(ch.asciiValue! - 65) < dots ? lash : (fade > 0 ? white25 : whiteHi)
        default: continue
        }
        precondition((6...53).contains(x) && (0...47).contains(y), "bubble pixel \(x),\(y) outside the Touch Bar crop")
        o[y][x] = c
    } }
}

// ---- a frame ---------------------------------------------------------------------------------------------------
struct Pose {
    var ms: Int, hx = 0, hy = 0, dx = 0, up = false, lids = Lids.open, brow = false, mouth = "flat"
    var shown = 0, dots = 0, faded = 0   // bubbles on (bottom first), dots in the cloud, bubbles faded/gone from the bottom
}
func render(_ p: Pose, hair: (Int, Int)) -> Img {
    var o = Img(repeating: [UInt32](repeating: 0, count: N), count: N)
    for y in 0..<N { o[y] = body[y] }
    var f = base
    if p.brow { browUp(&f) }
    eyesEdit(&f, dx: p.dx, up: p.up, p.lids)
    mouthEdit(&f, p.mouth)
    func put(_ sy: Int, _ dx: Int, _ dy: Int, to ty: Int? = nil) {
        for x in 0..<N where isHead(x, sy) && f[sy][x] != 0 {
            let tx = x + dx, t = ty ?? sy + dy; if tx >= 0, tx < N, t >= 0, t < N { o[t][tx] = f[sy][x] } }
    }
    for sy in 9...41 { put(sy, p.hx, p.hy) }                                               // head
    for sy in 0...8 { put(sy, hair.0, hair.1) }                                            // crown, a frame late
    if hair.1 < p.hy { for t in (9 + hair.1)..<(9 + p.hy) { put(8, hair.0, 0, to: t) } }   // stretch gap
    // bubbles: index i is drawn while shown > i; faded counts from the bottom: the lowest `faded` are gone,
    // the next one is cooling for one frame (handled by the pose list through `faded` steps of 2).
    for i in 0..<3 where i < p.shown {
        let step = p.faded - 2 * i            // 0 → full; 1 → cooling; ≥ 2 → gone
        if step >= 2 { continue }
        drawBubble(&o, i, dots: i == 2 ? p.dots : 0, fade: max(0, step))
    }
    return o
}

// ---- the loop --------------------------------------------------------------------------------------------------
// Key poses: rest (= idle) → glance (iris 1 px over, head starts) → THINK (up, head up-right, brow, hmm) held while
// the trail rises and the dots count in, one slow blink, then the trail drifts away and the face eases back.
let T = (hx: 1, hy: -1)
func think(_ ms: Int, shown: Int = 0, dots: Int = 0, faded: Int = 0, lids: Lids = .open) -> Pose {
    Pose(ms: ms, hx: T.hx, hy: T.hy, dx: 1, up: true, lids: lids, brow: true, mouth: "hmm", shown: shown, dots: dots, faded: faded)
}
let poses: [Pose] = [
    Pose(ms: 260),                                                        // 0 rest (idle face)
    Pose(ms: 110, dx: 1, mouth: "hmm1"),                                  // 1 ease out: eyes start to slide, lips press
    think(90),                                                            // 2 head up-right, crown still low
    think(150),                                                           // 3 crown settles (follow-through)
    think(260, shown: 1),                                                 // 4 small bubble
    think(240, shown: 2),                                                 // 5 medium
    think(220, shown: 3),                                                 // 6 cloud
    think(200, shown: 3, dots: 1),                                        // 7 .
    think(200, shown: 3, dots: 2),                                        // 8 ..
    think(380, shown: 3, dots: 3),                                        // 9 ... hold
    think(80, shown: 3, dots: 3, lids: .half),                            // 10 slow blink
    think(120, shown: 3, dots: 3, lids: .closed),
    think(80, shown: 3, dots: 3, lids: .half),
    think(320, shown: 3, dots: 3),                                        // 13 hold after the blink
    think(90, shown: 3, dots: 3, faded: 1),                               // 14 small bubble cools
    think(90, shown: 3, dots: 3, faded: 3),                               // 15 small gone, medium cools
    Pose(ms: 100, dx: 1, mouth: "hmm1", shown: 3, dots: 3, faded: 5),     // 16 head back, cloud cools, crown still up
    Pose(ms: 130),                                                        // 17 crown settles; loops to 0
]

let out = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : root + "/anim/thinking"
let fm = FileManager.default
try! fm.createDirectory(atPath: out, withIntermediateDirectories: true)
for f in (try? fm.contentsOfDirectory(atPath: out)) ?? [] where f.hasPrefix("frame-") { try! fm.removeItem(atPath: out + "/" + f) }
var prev = (poses.last!.hx, poses.last!.hy), list: [String] = []
for (i, p) in poses.enumerated() {
    let hair = (max(p.hx - 1, min(p.hx + 1, prev.0)), max(p.hy - 1, min(p.hy + 1, prev.1)))
    let img = render(p, hair: hair); prev = (p.hx, p.hy)
    if i == 0 { precondition(img == base, "frame 0 must be the idle pose so the loop starts from idle") }
    let file = String(format: "frame-%02d.png", i); save(img, out + "/" + file)
    list.append("    {\"file\": \"\(file)\", \"ms\": \(p.ms)}")
}
let notes = "Eyes glance up and to the right with one brow raised and a short hmm mouth, the head cocks 1 px up-right with the hair a frame late; a thought trail rises bubble by bubble, the cloud fills with three dots, one slow blink, then it drifts away and the face eases back."
let json = "{\n  \"action\": \"thinking\",\n  \"loop\": true,\n  \"frames\": [\n" + list.joined(separator: ",\n") + "\n  ],\n  \"notes\": \"\(notes)\"\n}\n"
try! json.write(toFile: out + "/anim.json", atomically: true, encoding: .utf8)
print("thinking", poses.count, "frames", poses.map { $0.ms }.reduce(0, +), "ms →", out)
