import Cocoa
// Head-motion animations for the 61 x 61 pixel-me sprite (anim/idle/frame-00.png): nod, look, sleep, wake.
// Rules: anim/SPEC.md. Whole pixels only, every colour is read from the base sprite.
//  - Head layer = rows 0...39 plus the jaw (row 40, x 26...36) and the chin line (row 41, x 28...33): in this file
//    the chin sits 2 rows lower than the spec's "row 39". Body = the rest. Behind the head, the neck (row 42) is
//    repeated up to row 38, so a lifted or shifted head never leaves a hole.
//  - Hair follow-through: the crown (rows 0...8) moves to the head's position of the previous frame (max 1 px off);
//    a 1 px gap is filled by repeating row 8 (stretch), an overlap simply covers (squash).
// Usage: swift tools/anim-head.swift        (writes anim/<action>/frame-NN.png + anim.json)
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
                             isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let c = img[y][x]
        var q = [Int(c >> 24 & 255), Int(c >> 16 & 255), Int(c >> 8 & 255), Int(c & 255)]; r.setPixel(&q, atX: x, y: y) } }
    try! r.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: p))
}

let base = load(root + "/anim/idle/frame-00.png")
func col(_ x: Int, _ y: Int, _ hex: UInt32) -> UInt32 {   // a colour from the sprite, checked so a moved source fails loudly
    let c = base[y][x]; precondition(c == hex << 8 | 255, "colour at \(x),\(y) is \(String(c, radix: 16))"); return c }
let skin = col(30, 33, 0xF0E6DD), lidShade = col(29, 25, 0xE1D3CD)
let lash = col(20, 24, 0x030304), lash2 = col(21, 24, 0x0B0B0B)
let white25 = col(21, 25, 0xD1D2D1), white26 = col(20, 26, 0xF5F8F8)
let zz = [col(20, 26, 0xF5F8F8), col(33, 56, 0xC2C2C2), col(11, 56, 0x727272)]   // z: bright, fading, almost gone

// ---- face edits (on a copy of the base, before layering) ------------------------------------------------------
struct Eye { let x0: Int, x1: Int, w0: Int, w1: Int, iris: Int }   // box, white span, iris start
let eyes = [Eye(x0: 19, x1: 27, w0: 20, w1: 27, iris: 22), Eye(x0: 34, x1: 42, w0: 34, w1: 41, iris: 36)]
enum Lids { case open, half, closed }

func face(iris dx: Int, _ lids: Lids) -> Img {
    var f = base
    for e in eyes {
        if dx != 0 {   // move the 4 x 3 iris block (rows 25...27); vacated cells become eye white or, on row 27, skin
            for y in 25...27 { for x in e.iris..<(e.iris + 4) { f[y][x] = y == 25 ? white25 : y == 26 ? white26 : skin } }
            for y in 25...27 { for i in 0..<4 { f[y][e.iris + i + dx] = base[y][e.iris + i] } }
        }
        switch lids {
        case .open: break
        case .half:    // upper lid down 1 px: lash line to row 25 (hides the iris top and its catch-light)
            for x in e.w0...e.w1 { f[25][x] = base[24][x]; f[24][x] = skin }
        case .closed:  // lids shut: skin, the lash line curved down onto the lower lid, a lid shade above its middle
            for y in 24...27 { for x in e.x0...e.x1 { f[y][x] = skin } }
            let m = (e.x0 + e.x1) / 2   // centre of the eye
            for x in (m - 2)...(m + 2) { f[27][x] = lash; f[26][x] = lidShade }
            for x in [m - 3, m + 3, m - 4, m + 4] { f[26][x] = lash2 }
        }
    }
    return f
}

// ---- layers --------------------------------------------------------------------------------------------------
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (26...36).contains(x)) || (y == 41 && (28...33).contains(x)) }
var body = base
for y in 0...41 { for x in 0..<N where isHead(x, y) { body[y][x] = 0 } }
for y in 38...41 { for x in 25...36 where body[y][x] == 0 { body[y][x] = base[42][x] } }   // neck behind the head

struct Pose { var ms: Int, hx = 0, hy = 0, by = 0, iris = 0, lids = Lids.open, z: (Int, Int, Int)? = nil }

func render(_ p: Pose, hair: (Int, Int)) -> Img {
    var o = Img(repeating: [UInt32](repeating: 0, count: N), count: N)
    for y in 0..<N { let sy = min(N - 1, y - p.by); if sy >= 0 { o[y] = body[sy] } }   // body; bottom row repeats
    let f = face(iris: p.iris, p.lids)
    func put(_ sy: Int, _ dx: Int, _ dy: Int, to ty: Int? = nil) {
        for x in 0..<N where isHead(x, sy) && f[sy][x] != 0 {
            let tx = x + dx, t = ty ?? sy + dy; if tx >= 0, tx < N, t >= 0, t < N { o[t][tx] = f[sy][x] } }
    }
    for sy in 9...41 { put(sy, p.hx, p.hy) }                       // head
    for sy in 0...8 { put(sy, hair.0, hair.1) }                    // crown, a frame late
    if hair.1 < p.hy { for t in (9 + hair.1)..<(9 + p.hy) { put(8, hair.0, 0, to: t) } }   // stretch gap
    if let (zx, zy, c) = p.z {                                     // 4 x 5 "z"
        for (j, row) in ["####", "...#", "..#.", ".#..", "####"].enumerated() { for (i, ch) in row.enumerated() where ch == "#" { o[zy + j][zx + i] = zz[c] } }
    }
    return o
}

func write(_ name: String, loop: Bool, from start: (Int, Int) = (0, 0), _ poses: [Pose], _ notes: String) {
    let dir = root + "/anim/" + name
    try? FileManager.default.removeItem(atPath: dir)
    try! FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
    var prev = loop ? (poses.last!.hx, poses.last!.hy) : start, frames: [String] = [], last = base
    for (i, p) in poses.enumerated() {
        let hair = (max(p.hx - 1, min(p.hx + 1, prev.0)), max(p.hy - 1, min(p.hy + 1, prev.1)))
        last = render(p, hair: hair); prev = (p.hx, p.hy)
        let file = String(format: "frame-%02d.png", i); save(last, dir + "/" + file)
        frames.append("    {\"file\": \"\(file)\", \"ms\": \(p.ms)}")
    }
    if !loop { precondition(last == base, "\(name) must end on the idle pose") }
    let json = "{\n  \"action\": \"\(name)\",\n  \"loop\": \(loop),\n  \"frames\": [\n\(frames.joined(separator: ",\n"))\n  ],\n  \"notes\": \"\(notes)\"\n}\n"
    try! json.write(toFile: dir + "/anim.json", atomically: true, encoding: .utf8)
    print(name, poses.count, "frames", poses.map(\.ms).reduce(0, +), "ms")
}

// ---- actions -------------------------------------------------------------------------------------------------
write("nod", loop: false, [
    Pose(ms: 100, hy: -1),                  // anticipation: chin up
    Pose(ms: 60, hy: 0), Pose(ms: 60, hy: 1),
    Pose(ms: 200, hy: 2, lids: .half),      // down, eyes follow
    Pose(ms: 80, hy: 1), Pose(ms: 90, hy: 0),
    Pose(ms: 100, hy: 1),                   // smaller second nod
    Pose(ms: 110, hy: 1, lids: .half),
    Pose(ms: 100, hy: 0), Pose(ms: 160),    // settle, crown lands
], "Yes nod: chin up 1 px, down 2 px, back, a smaller 1 px nod, settle; the crown of the hair lands a frame late.")


write("look", loop: true, [
    Pose(ms: 700),
    Pose(ms: 60, iris: -1), Pose(ms: 80, iris: -2),
    Pose(ms: 110, hx: -1, iris: -2), Pose(ms: 700, hx: -1, iris: -2),   // head leans after the eyes
    Pose(ms: 70, iris: 0), Pose(ms: 70, iris: 2),
    Pose(ms: 110, hx: 1, iris: 2), Pose(ms: 700, hx: 1, iris: 2),
    Pose(ms: 60, hx: 1, iris: 1), Pose(ms: 100, iris: 0), Pose(ms: 400),
    Pose(ms: 50, lids: .half), Pose(ms: 70, lids: .closed), Pose(ms: 50, lids: .half),
], "Waiting: eyes look left, the head leans 1 px after them, then right, back to centre and a blink.")

let zPath: [(Int, Int, Int)] = [(49, 6, 0), (49, 5, 0), (50, 4, 0), (50, 3, 1), (50, 2, 1), (50, 1, 2), (50, 0, 2)]
let breath = [0, 0, -1, -1, -1, -1, 0, 0, 0]   // shoulders: rest, rise, hold, fall
var sleep: [Pose] = []
for i in 0..<breath.count {
    let prevBody = breath[(i + breath.count - 1) % breath.count]
    sleep.append(Pose(ms: i == 0 || i == 8 ? 500 : 300, hy: 1 + prevBody, by: breath[i], lids: .closed,
                      z: (1...7).contains(i) ? zPath[i - 1] : nil))   // head droops 1 px and rides the breath a frame late
}
write("sleep", loop: true, sleep, "Asleep: eyes shut, head drooped 1 px, slow breath lifts the shoulders then the head, a small z floats up and fades.")

write("wake", loop: false, from: (0, 1), [   // starts from the sleep pose (head drooped 1 px)
    Pose(ms: 400, hy: 1, lids: .closed),
    Pose(ms: 160, hy: 1, lids: .half), Pose(ms: 120, hy: 1, lids: .closed),   // heavy lids
    Pose(ms: 200, hy: 1, lids: .half), Pose(ms: 200, hy: 1),
    Pose(ms: 120, hy: 0, by: -1, lids: .closed),                              // stretch: shoulders, then head, up
    Pose(ms: 450, hy: -1, by: -1, lids: .closed),
    Pose(ms: 120, lids: .half), Pose(ms: 250),
    Pose(ms: 50, lids: .half), Pose(ms: 70, lids: .closed), Pose(ms: 50, lids: .half),
    Pose(ms: 200),
], "Wake: lids open slowly, a stretch lifts the shoulders and head 1 px, a blink, then the idle pose.")
