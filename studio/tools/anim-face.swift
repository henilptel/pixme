import Cocoa
// Face-expression sprite animations: idle, happy, sad (surprised is in anim-expr.swift; spec: anim/SPEC.md).
// Edits whole pixels of anim/idle/frame-00.png (61 x 61) using the sprite's own colours, plus one accent (stronger blush).
// Usage: swift tools/anim-face.swift   (run from anywhere; paths are relative to this file)
let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
let src = NSBitmapImageRep(data: try! Data(contentsOf: root.appendingPathComponent("anim/idle/frame-00.png")))!
let N = 61
typealias Img = [[UInt32]]   // 0xRRGGBBAA
func rgba(_ x: Int, _ y: Int) -> UInt32 {   // raw stored bytes, no colour-space conversion
    var q = [Int](repeating: 0, count: 4); src.getPixel(&q, atX: x, y: y)
    return q[3] == 0 ? 0 : UInt32(q[0]) << 24 | UInt32(q[1]) << 16 | UInt32(q[2]) << 8 | UInt32(q[3])
}
let base: Img = (0..<N).map { y in (0..<N).map { x in rgba(x, y) } }

// colours read from the base (asserted below so a changed base fails loudly instead of drifting)
let SKIN = base[29][25], LASH = base[24][22], WHITE_SH = base[25][21], OUTL = base[25][19]
let MOUTH = base[35][30], BLUSH = base[30][21], DARK = base[36][19]   // DARK: the face-side brown (open mouth)
let BLUSH2: UInt32 = 0xE5B6B0FF   // the one accent: a deeper step of the sprite's own blush
assert(SKIN == 0xF0E6DDFF && LASH == 0x030304FF && WHITE_SH == 0xD1D2D1FF && OUTL == 0x101B1CFF)
assert(MOUTH == 0x988174FF && BLUSH == 0xEECECAFF && DARK == 0x472D29FF)

// ---- eyes: 9 columns from the outer corner (i = 0) to the inner corner (i = 8), rows 23...27.
// Left eye x = 19 + i, right eye x = 42 - i (mirrored shape, each eye keeps its own iris pixels).
// '.' keep   's' skin   'L' this column's lash pixel (row 24; the outer corner borrows its neighbour)   'o' corner outline   'w' shaded white
let eyes: [String: [String]] = [
    "open":   [".........", ".........", ".........", ".........", "........."],
    "half":   [".........", "sssssssss", ".LLLLLLLL", ".........", "........."],          // lid down 1 row: iris looks down
    "closed": [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"],          // line on row 26, outer end up
    "happy":  [".........", "ssLLLLLss", "sLsssssLs", "LsssssssL", "sssssssss"],   // arc
    "sad":    [".........", "sssssssss", ".LLLLLLLL", ".L.......", "........."],          // heavy lid, outer end droops
    "wide":   [".LLLLLLLL", "owwwwwwww", ".........", ".........", "........."],          // lash up 1 row, white above iris
]
func drawEye(_ img: inout Img, _ state: String) {
    let p = eyes[state]!
    for (r, row) in p.enumerated() { let y = 23 + r
        for (i, ch) in row.enumerated() { for x in [19 + i, 42 - i] {
            switch ch {
            case "s": img[y][x] = SKIN
            case "L": img[y][x] = base[24][x < 31 ? max(x, 20) : min(x, 41)]   // corners borrow the nearest lash pixel
            case "o": img[y][x] = OUTL
            case "w": img[y][x] = WHITE_SH
            default: break
            } } } }
}

// ---- brows (row 22, left x 20...27, right x 33...40). "up": whole brow up 1 row; "sad": inner 2 pixels up 1 row.
func drawBrows(_ img: inout Img, _ state: String) {
    let L = Array(20...27), R = Array(33...40)
    func lift(_ xs: [Int]) { for x in xs { img[21][x] = base[22][x]; img[22][x] = SKIN } }
    switch state {
    case "up": lift(L); lift(R)
    case "sad": lift([26, 27]); lift([33, 34])
    default: break
    }
}

// ---- mouth: rows 33...36, x 27...34.  '.' keep  's' skin  'S' lip  'd' open mouth (dark)
let mouths: [String: [String]] = [
    "flat":     ["........", "........", "........", "........"],
    "press":    ["........", "........", ".sSSSSs.", "........"],       // anticipation: lips pressed, 2 px narrower
    "smile":    ["........", ".S....S.", ".sSSSSs.", "........"],       // corners up 1
    "grin":     ["........", "S......S", ".SSSSSS.", "..SSSS.."],       // overshoot: wider, fuller
    "frown":    ["........", "........", ".sSSSSs.", ".S....S."],       // corners down 1
    "o":        ["........", "...SS...", ".sSddSs.", "...SS..."],       // small open mouth
    "O":        ["...SS...", "..SddS..", ".sSddSs.", "...SS..."],       // bigger, for the pop
]
func drawMouth(_ img: inout Img, _ state: String) {
    for (r, row) in mouths[state]!.enumerated() { for (i, ch) in row.enumerated() { let x = 27 + i, y = 33 + r
        switch ch { case "s": img[y][x] = SKIN; case "S": img[y][x] = MOUTH; case "d": img[y][x] = DARK; default: break } } }
}

// ---- blush (row 30, x 20...22 and 39...41): "strong" adds a row above and a deeper core
func drawBlush(_ img: inout Img, _ strong: Bool) {
    guard strong else { return }
    for x in [20, 21, 22, 39, 40, 41] { img[29][x] = BLUSH; img[30][x] = BLUSH2 }
}

// ---- breathing: the body (rows 40...57) rises 1 px. The head stays; the neck shortens by 1 row, like shoulders lifting.
// Row 57 repeats (rows 57...60 of the hoodie are identical). Body pixels go into row 39 only where the head is empty.
func breathe(_ img: inout Img) {
    let old = img
    for x in 0..<N where old[39][x] & 0xFF == 0 { img[39][x] = old[40][x] }
    for y in 40...56 { img[y] = old[y + 1] }
}

struct F { var eye = "open", mouth = "flat", brow = "", blush = false, up = false, ms: Int }
func render(_ f: F) -> Img {
    var img = base
    drawBrows(&img, f.brow); drawEye(&img, f.eye); drawMouth(&img, f.mouth); drawBlush(&img, f.blush)
    if f.up { breathe(&img) }
    return img
}
func write(_ img: Img, _ url: URL) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let v = img[y][x]
        var q = [Int(v >> 24 & 255), Int(v >> 16 & 255), Int(v >> 8 & 255), Int(v & 255)]; rep.setPixel(&q, atX: x, y: y) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: url)
}
// identical frames share one file; files are numbered in order of first use
func emit(_ action: String, loop: Bool, _ frames: [F], _ notes: String) {
    let dir = root.appendingPathComponent("anim/\(action)")
    try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
    for f in (try? FileManager.default.contentsOfDirectory(atPath: dir.path)) ?? [] where f.hasPrefix("frame-") { try? FileManager.default.removeItem(at: dir.appendingPathComponent(f)) }
    var files: [Img] = [], list: [[String: Any]] = []
    for f in frames { let img = render(f)
        var i = files.firstIndex(of: img) ?? -1
        if i < 0 { i = files.count; files.append(img); write(img, dir.appendingPathComponent(String(format: "frame-%02d.png", i))) }
        list.append(["file": String(format: "frame-%02d.png", i), "ms": f.ms]) }
    let json: [String: Any] = ["action": action, "loop": loop, "frames": list, "notes": notes]
    try! JSONSerialization.data(withJSONObject: json, options: [.prettyPrinted, .sortedKeys]).write(to: dir.appendingPathComponent("anim.json"))
    print("\(action): \(frames.count) frames (\(files.count) unique), \(frames.reduce(0) { $0 + $1.ms }) ms, loop \(loop)")
}

// ---- idle: two 2.6 s breaths, blinks 2.8 s and 2.4 s apart (the second lands mid-inhale so the loop does not feel mechanical)
func blink(up: Bool) -> [F] { [F(eye: "half", up: up, ms: 50), F(eye: "closed", up: up, ms: 90), F(eye: "half", up: up, ms: 60)] }
emit("idle", loop: true, [F(ms: 900)] + blink(up: false) + [F(ms: 300), F(up: true, ms: 1300), F(ms: 1300), F(up: true, ms: 100)]
     + blink(up: true) + [F(up: true, ms: 1000)],
     "Neutral face: shoulders rise 1 px every 2.6 s, eyes blink every 2.4-2.8 s.")

// ---- happy: press (anticipation) -> grin with arc eyes (overshoot) -> smile hold -> eyes reopen -> neutral
emit("happy", loop: false, [
    F(ms: 120),
    F(eye: "half", mouth: "press", ms: 100),
    F(eye: "happy", mouth: "grin", blush: true, ms: 110),
    F(eye: "happy", mouth: "smile", blush: true, ms: 900),
    F(eye: "half", mouth: "smile", blush: true, ms: 90),
    F(mouth: "smile", blush: true, ms: 450),
    F(mouth: "smile", ms: 150),
    F(ms: 200),
], "Eyes curve into happy arcs and the mouth smiles after a small squint; settles back to neutral.")

// ---- sad: slow lids down, brows lift inside, mouth turns down; one slow blink; back to neutral
emit("sad", loop: false, [
    F(ms: 200),
    F(eye: "half", ms: 220),
    F(eye: "sad", mouth: "frown", brow: "sad", ms: 1300),
    F(eye: "closed", mouth: "frown", brow: "sad", ms: 220),
    F(eye: "sad", mouth: "frown", brow: "sad", ms: 1000),
    F(eye: "half", mouth: "frown", ms: 260),
    F(eye: "half", ms: 220),
    F(ms: 300),
], "Lids drop and the eyes look down, inner brows lift and the mouth turns down; slow, then back to neutral.")

