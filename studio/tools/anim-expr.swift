import Cocoa
// anim-expr: three facial actions for the pixel-me sprite (spec: anim/SPEC.md): surprised, celebrate, camera.
// Edits whole pixels of anim/idle/frame-00.png (61 x 61) by copying the sprite's own stored bytes.
// Accents: blush E5B6B0 (allowed by the spec), confetti gold FFC83D.
// Usage: swift tools/anim-expr.swift   (paths are found from this file; writes only anim/surprised, anim/celebrate, anim/camera)
let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
let src = NSBitmapImageRep(data: try! Data(contentsOf: root.appendingPathComponent("anim/idle/frame-00.png")))!
let N = 61
precondition(src.pixelsWide == N && src.pixelsHigh == N)
typealias Img = [[UInt32]]   // 0xRRGGBBAA, 0 = transparent
func rgba(_ x: Int, _ y: Int) -> UInt32 {   // raw stored bytes, no colour-space conversion
    var q = [Int](repeating: 0, count: 4); src.getPixel(&q, atX: x, y: y)
    return q[3] == 0 ? 0 : UInt32(q[0]) << 24 | UInt32(q[1]) << 16 | UInt32(q[2]) << 8 | UInt32(q[3])
}
let base: Img = (0..<N).map { y in (0..<N).map { x in rgba(x, y) } }

// ---- palette: every colour is read from the base (asserted, so a changed base fails loudly) -----------------
let SKIN = base[29][25], LASH = base[24][22]
let WHITE = base[26][20], WHITE_SH = base[25][21], WHITE_X = base[25][20], HILITE = base[25][22]
let IRIS1 = base[25][23], IRIS2 = base[26][23], IRIS3 = base[26][25], IRIS4 = base[26][22]   // darkest ... lightest
let BROWN = base[27][23], DEEP = base[25][39]       // dark face-side brown, deepest iris brown
let MAUVE = base[36][18]                              // dark red-brown from the hair: the open-mouth inside
let LIP = base[35][30], LIP_HI = base[35][28]        // base mouth line, its lighter end
let BLUSH = base[30][21], BLUSH2: UInt32 = 0xE5B6B0FF   // accent: a deeper step of the sprite's own blush
let SHADE = base[28][16]                             // skin shade (side of the face), for lid and cheek curves
let NOSE = base[32][29]
let GOLD: UInt32 = 0xFFC83DFF                        // accent: confetti
let GREY1 = base[25][21], GREY2 = base[57][29]       // flash cooling: eye-white grey, then the hoodie-zip grey
assert(SKIN == 0xF0E6DDFF && LASH == 0x030304FF && WHITE == 0xF5F8F8FF && WHITE_SH == 0xD1D2D1FF && HILITE == 0xFBFCFDFF)
assert(IRIS1 == 0x352218FF && IRIS2 == 0x513423FF && IRIS3 == 0x756250FF && IRIS4 == 0x83664DFF)
assert(BROWN == 0x472D29FF && DEEP == 0x291813FF && MAUVE == 0x583A40FF && LIP == 0x988174FF && LIP_HI == 0x9E8679FF)
assert(BLUSH == 0xEECECAFF && SHADE == 0xD9C7BFFF && NOSE == 0xC7AB9DFF && GREY2 == 0xBBBBBBFF)

// ---- templates: one char per pixel -------------------------------------------------------------------------
// '.' keep   's' skin   'L' the lash pixel of this column (row 24, clamped to the lash)   'K' lash black
// 'r' the brow pixel of this column (row 22)   'W' white  'y' white under the lid  'x' white, outer corner  'h' catch-light
// '1'...'4' iris dark...light   'k' dark brown   'd' deepest brown   'e' mouth inside (mauve)   'm' lip   'q' lip, light end
// 'b' blush   'B' deep blush   'p' skin shade
func colour(_ ch: Character, _ x: Int, _ y: Int) -> UInt32? {
    switch ch {
    case "s": return SKIN
    case "L": return base[24][x < 31 ? min(max(x, 20), 27) : min(max(x, 34), 41)]
    case "K": return LASH
    case "r": return base[22][x]
    case "W": return WHITE
    case "y": return WHITE_SH
    case "x": return WHITE_X
    case "h": return HILITE
    case "1": return IRIS1
    case "2": return IRIS2
    case "3": return IRIS3
    case "4": return IRIS4
    case "k": return BROWN
    case "d": return DEEP
    case "e": return MAUVE
    case "m": return LIP
    case "q": return LIP_HI
    case "b": return BLUSH
    case "B": return BLUSH2
    case "p": return SHADE
    default: return nil
    }
}
// Paint rows at (x0, y0). mirror: column i lands at x = 60 - (x0 + i), so a left-eye template draws the right eye
// as its mirror image (the eyes mirror exactly about x = 30.5: 19 <-> 42, 27 <-> 34).
func paint(_ img: inout Img, _ x0: Int, _ y0: Int, _ rows: [String], mirror: Bool = false) {
    for (r, row) in rows.enumerated() { for (i, ch) in row.enumerated() {
        let x = mirror ? 61 - (x0 + i) : x0 + i, y = y0 + r
        if let c = colour(ch, x, y) { img[y][x] = c }
    } }
}

// ---- eyes: rows 21...28. Left eye columns x 19...28 (19 = outer lash tail, 20...27 = eye, 28 = hair strand, kept).
// A shape with an iris has its own right-eye template (x 33...42) so the catch-light stays top-left on both eyes;
// a shape without one is mirrored.
struct Eye { let left: [String]; let right: [String]? }
let eyeShapes: [String: Eye] = [
    // lid down one row (squint / half blink)
    "half": Eye(left: ["..........", "..........", "..........",
                       ".ssssssss.",
                       ".LLLLLLLL.",
                       "..........", "..........", ".........."], right: nil),
    // surprised: the lash arches up 1 and the brow follows (the gap under it is the hair's shadow, so no light stripe);
    // the iris shrinks to 3 x 2 and floats in white, catch-light kept
    "wide": Eye(left: ["..rrrrrr..",
                       "..pppppp..",
                       "..LLLLLL..",
                       ".LyyyyyyL.",
                       ".xWh11WW..",
                       ".WW423WWW.",
                       "s.WWWWWW..",
                       ".........."],
                right: ["..rrrrrr..",
                        "..pppppp..",
                        "..LLLLLL..",
                        ".LyyyyyyL.",
                        "..WWh11Wx.",
                        ".WWW423WW.",
                        "..WWWWWW.s",
                        ".........."]),
    // happy closed eye: an upward arc, 2 px thick on the slopes, over the full eye width (x 19...27); it sits one row
    // lower than the lash so two rows of lid skin separate it from the brow (no thin light line between dark lines)
    "happy": Eye(left: ["..........", "..........", "..........",
                        "sssssssss.",
                        "ssLLLLLss.",
                        "sLLsssLLs.",
                        "LLsssssLL.",
                        ".........."], right: nil),
]
func drawEye(_ img: inout Img, _ state: String, only side: Int? = nil) {   // side 0 = left (x 19...28), 1 = right
    guard let e = eyeShapes[state] else { return }
    if side != 1 { paint(&img, 19, 21, e.left) }
    if side != 0 { if let r = e.right { paint(&img, 33, 21, r) } else { paint(&img, 19, 21, e.left, mirror: true) } }
}
// Wink: the right eye closes into a downward-curved line; the outer end is thicker (the lash tail).
let winkHalf = ["..........", "..........", "..........",
                ".ssssssss.",
                ".LLLLLLLLL",
                "..........", "..........", ".........."]
let wink = ["..........", "..........", "..........",
            ".ssssssss.",
            ".LsssssLLL",
            ".sLsssLLss",
            "..sLLLss..",
            ".........."]

// ---- mouth: rows 33...37, x 27...34 (base: row 35, x 28...33) --------------------------------------------------
let mouths: [String: [String]] = [
    "press": ["........", "........", ".smmmms.", "........", "........"],        // lips pressed, 2 px narrower
    "O":     ["........", "..kkkk..", ".keeeek.", ".keBBek.", "..kkkk.."],         // the pop: round O, 6 x 4, overshoot
    "o":     ["........", "...kk...", ".skeeks.", "..kBBk..", "...kk..."],         // the hold: round o, 4 x 4 (2 px opening)
    "oo":    ["........", "...kk...", ".skeeks.", "...kk...", "........"],         // closing: 4 x 3
    "grin":  ["........", "kkkkkkkk", ".keeeek.", "..kBBk..", "........"],         // open D smile, 8 x 3, tongue
    "grin0": ["........", ".kkkkkk.", ".skeeks.", "........", "........"],         // opening, 6 x 2
    "smile": ["........", ".m....m.", ".smmmms.", "........", "........"],         // closed smile, corners up
    "smirk": ["........", "......mq", ".qmmmms.", "........", "........"],         // right corner up
    "smirk0": ["........", "........", ".qmmmmq.", "........", "........"],
]
func drawMouth(_ img: inout Img, _ state: String) { if let m = mouths[state] { paint(&img, 27, 33, m) } }

// ---- blush: base is row 30, x 20...22 and 39...41 ----------------------------------------------------------------
func drawBlush(_ img: inout Img, _ level: Int, only side: Int? = nil, lift: Bool = false) {
    guard level > 0 else { return }
    for (i, xs) in [Array(20...22), Array(39...41)].enumerated() where side == nil || side == i {
        for x in xs {
            if lift { img[29][x] = BLUSH2; img[30][x] = BLUSH }
            else { img[30][x] = BLUSH2; if level > 1 { img[29][x] = BLUSH; img[31][x] = BLUSH } }
        }
        if level > 1 && !lift { for x in [xs[0] - 1, xs[2] + 1] { img[30][x] = BLUSH2 } }   // strong: a 5 x 3 oval
    }
}

// ---- layers ---------------------------------------------------------------------------------------------------
// Head = rows 0...39, the chin (row 40, x 27...35) and the chin line (row 41, x 28...33); the rest is the body.
// headDx/headDy move the head over the body; hairDy/hairDx move only the hair cap (rows 0...12) on top of that, so it
// settles a frame late (hairDy -1 stretches the cap up, +1 squashes it down). bodyDy moves everything (the hoodie
// bottom refills from row 60; rows 57...60 are identical). Any opaque pixel pushed off the canvas is an error:
// the hair must never clip.
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (27...35).contains(x)) || (y == 41 && (28...33).contains(x)) }
func compose(_ f: Img, headDx: Int = 0, headDy: Int = 0, hairDx: Int = 0, hairDy: Int = 0, bodyDy: Int = 0) -> Img {
    var out = f
    for y in 0..<N { for x in 0..<N where isHead(x, y) {   // uncovered head area: neck/collar below it, else empty
        out[y][x] = f[y][x] != 0 && y >= 39 && !isHead(x, y + 1) ? f[y + 1][x] : 0
    } }
    for y in 0..<N { for x in 0..<N where isHead(x, y) {
        var sx = x, sy = y
        if y <= 12 { sx = x - hairDx; sy = hairDy < 0 ? y + 1 : (hairDy > 0 ? y - 1 : y) }
        let v = sx >= 0 && sx < N && sy >= 0 ? f[sy][sx] : 0
        guard v != 0 else { continue }
        let tx = x + headDx, ty = y + headDy
        precondition(tx >= 0 && tx < N && ty >= 0 && ty < N, "head pixel \(x),\(y) clipped")
        out[ty][tx] = v
    } }
    if bodyDy == 0 { return out }
    precondition(bodyDy >= -1 && bodyDy <= 1)
    if bodyDy < 0 { precondition(out[0].allSatisfy { $0 == 0 }, "the hop clips the hair at the top") }
    return (0..<N).map { y in let sy = min(y - bodyDy, N - 1); return sy < 0 ? [UInt32](repeating: 0, count: N) : out[sy] }
}

// ---- effects: screen space, must stay inside the Touch Bar crop (x 6...53, y 0...47) -------------------------
func fx(_ c: inout Img, _ x: Int, _ y: Int, _ col: UInt32) {
    precondition((6...53).contains(x) && (0...47).contains(y), "effect pixel \(x),\(y) outside the Touch Bar crop")
    c[y][x] = col
}

// ---- output ---------------------------------------------------------------------------------------------------
func png(_ img: Img, _ url: URL) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: N * 4, bitsPerPixel: 32)!
    let d = rep.bitmapData!
    for y in 0..<N { for x in 0..<N { let v = img[y][x], i = (y * N + x) * 4
        d[i] = UInt8(v >> 24 & 255); d[i + 1] = UInt8(v >> 16 & 255); d[i + 2] = UInt8(v >> 8 & 255); d[i + 3] = UInt8(v & 255) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: url)
}
func save(_ action: String, notes: String, _ frames: [(Img, Int)]) {
    precondition(frames.first!.0 == base && frames.last!.0 == base, "\(action) must start and end on the base pose")
    let dir = root.appendingPathComponent("anim/\(action)"), fm = FileManager.default
    try? fm.createDirectory(at: dir, withIntermediateDirectories: true)
    for f in (try? fm.contentsOfDirectory(atPath: dir.path)) ?? [] where f.hasPrefix("frame-") { try? fm.removeItem(at: dir.appendingPathComponent(f)) }
    var list: [[String: Any]] = []
    for (i, (img, ms)) in frames.enumerated() {
        let name = String(format: "frame-%02d.png", i)
        png(img, dir.appendingPathComponent(name)); list.append(["file": name, "ms": ms])
    }
    let json: [String: Any] = ["action": action, "loop": false, "frames": list, "notes": notes]
    try! JSONSerialization.data(withJSONObject: json, options: [.prettyPrinted, .sortedKeys]).write(to: dir.appendingPathComponent("anim.json"))
    print(action, frames.count, "frames", frames.map { $0.1 }.reduce(0, +), "ms")
}
struct Pose { var eye = "", mouth = "", blush = 0 }
func face(_ p: Pose, _ extra: (inout Img) -> Void = { _ in }) -> Img {
    var img = base
    drawEye(&img, p.eye); drawMouth(&img, p.mouth); drawBlush(&img, p.blush); extra(&img)
    return img
}

// ---- surprised -------------------------------------------------------------------------------------------------
// Anticipation: a quick squint, lips pressed, head dips 1 px (hair lags up). Reaction: the head pops up 1 px with the
// hair a frame late, eyes open wide with brows up and a round O; hold on a smaller o; ease back through a half lid.
do {
    let squint = face(Pose(eye: "half", mouth: "press"))
    let pop = face(Pose(eye: "wide", mouth: "O"))
    let hold = face(Pose(eye: "wide", mouth: "o"))
    let back = face(Pose(mouth: "oo"))
    save("surprised", notes: "A quick squint and 1 px dip, then the head pops up 1 px (hair a frame late), the eyes open round with small irises, the brows arch up and the mouth makes an O; a hold, then it eases back to idle.", [
        (base, 100),
        (compose(squint, headDy: 1, hairDy: -1), 90),     // anticipation: dip, hair lags (stays up)
        (compose(pop, headDy: -1, hairDy: 1), 60),       // pop: head up, hair still down
        (compose(pop, headDy: -1), 80),                  // hair catches up
        (compose(hold, headDy: -1), 650),                // hold
        (compose(back, hairDy: -1), 90),                 // head back down, hair a frame late
        (compose(face(Pose(eye: "half"))), 70),          // a relaxed half blink as it settles
        (base, 200),
    ])
}

// ---- celebrate -------------------------------------------------------------------------------------------------
do {
    let joy = face(Pose(eye: "happy", mouth: "grin", blush: 2))
    let joy0 = face(Pose(eye: "happy", mouth: "grin0", blush: 2))
    let smile = face(Pose(mouth: "smile", blush: 1))
    // Confetti: 2 px pieces that flip (wide / tall) each frame. Burst at the apex, arc out, flutter down.
    let paths: [(UInt32, [(Int, Int)])] = [
        (GOLD,  [(24, 3), (20, 1), (16, 0), (13, 1), (11, 3), (10, 6), (9, 10), (8, 14), (9, 18)]),
        (WHITE, [(21, 6), (17, 5), (13, 5), (10, 7), (8, 10), (7, 13), (8, 17), (7, 21), (6, 25)]),
        (WHITE, [(36, 2), (40, 0), (44, 0), (47, 1), (49, 3), (50, 6), (51, 10), (50, 14), (51, 18)]),
        (GOLD,  [(39, 5), (43, 4), (47, 5), (49, 7), (51, 10), (52, 14), (51, 18), (52, 22), (51, 26)]),
        (GOLD,  [(30, 1), (28, 0), (26, 0), (24, 1)]),
    ]
    func confetti(_ c: inout Img, _ t: Int) {   // drawn behind the sprite: pieces burst out from behind the head
        guard t >= 0 else { return }
        func piece(_ x: Int, _ y: Int, _ col: UInt32) { if c[y][x] == 0 { fx(&c, x, y, col) } }
        for (col, p) in paths where t < p.count {
            let (x, y) = p[t]
            piece(x, y, col); if t % 2 == 0 { piece(x + 1, y, col) } else { piece(x, y + 1, col) }
        }
    }
    // (face, bodyDy, headDy, hairDy, ms, confetti step)
    let keys: [(Img, Int, Int, Int, Int, Int)] = [
        (base, 0, 0, 0, 100, -1),
        (joy0, 1, 0, 1, 120, -1),    // anticipation: dip 1 px, hair squashes, eyes squeeze shut
        (joy, 0, -1, 1, 60, -1),     // launch: neck stretches 1 px, hair drags
        (joy, -1, 0, 0, 100, 0),     // apex (crown on row 0, never above), confetti bursts
        (joy, -1, 0, 0, 110, 1),     // hang
        (joy, 0, 0, -1, 70, 2),      // fall: hair trails up
        (joy, 0, 1, 1, 90, 3),       // land: head squashes 1 px into the collar, hair keeps going
        (joy, 0, 0, -1, 90, 4),      // rebound: hair springs back
        (joy, 0, 0, 0, 110, 5),
        (joy, 0, 0, 0, 110, 6),
        (joy, 0, 0, 0, 120, 7),
        (joy, 0, 0, 0, 140, 8),
        (smile, 0, 0, 0, 260, -1),   // eyes open, closed smile
        (base, 0, 0, 0, 200, -1),
    ]
    var frames: [(Img, Int)] = []
    for k in keys { var c = compose(k.0, headDy: k.2, hairDy: k.3, bodyDy: k.1); confetti(&c, k.5); frames.append((c, k.4)) }
    save("celebrate", notes: "Eyes close into happy arcs with a wide open smile and stronger blush, a 1 px dip and hop with squash and stretch and the hair a frame late, gold and white confetti bursts and flutters down; back to idle.", frames)
}

// ---- camera ----------------------------------------------------------------------------------------------------
// Wink at the camera: the right eye snaps shut, the cheek lifts, a smirk, the head leans 1 px toward the wink;
// the flash fires while the eye is closed (top-left corner, white, cooling to grey) and the eye opens again.
do {
    func winkFace(_ eye: [String]?, _ mouth: String, cheek: Bool) -> Img {
        var img = base
        if let eye { paint(&img, 33, 21, eye) }
        drawMouth(&img, mouth); if cheek { drawBlush(&img, 1, only: 1, lift: true) }
        return img
    }
    let half = winkFace(winkHalf, "smirk0", cheek: false)
    let shut = winkFace(wink, "smirk", cheek: true)
    let opening = winkFace(winkHalf, "smirk", cheek: true)
    let after = winkFace(nil, "smirk0", cheek: false)
    func ray(_ c: inout Img, _ deg: Double, _ r0: Int, _ r1: Int, _ col: UInt32) {
        let a = deg * .pi / 180
        for r in r0...r1 { fx(&c, 6 + Int((cos(a) * Double(r)).rounded()), Int((sin(a) * Double(r)).rounded()), col) }
    }
    func burst(_ img: Img, core rad: Int, _ rays: [(Double, Int, Int)], _ col: UInt32) -> Img {
        var c = img
        if rad > 0 { for y in 0...rad { for x in 0...rad where x * x + y * y <= rad * rad + 1 { fx(&c, 6 + x, y, col) } } }
        for (d, r0, r1) in rays { ray(&c, d, r0, r1, col) }
        return c
    }
    let lean = compose(shut, headDx: 1)
    save("camera", notes: "Wink at the camera: the right eye snaps shut into a curved line, the cheek lifts, a smirk and a 1 px lean toward the wink; the flash fires from the top-left corner while the eye is closed, then the eye opens and the face settles.", [
        (base, 100),
        (compose(half, headDx: 1, hairDx: -1), 50),                                         // quick close, head leans, hair lags
        (compose(shut, headDx: 1), 70),                                                    // shut
        (burst(lean, core: 2, [(0, 4, 5), (45, 4, 4), (90, 4, 5)], HILITE), 60),           // flash
        (burst(lean, core: 3, [(0, 5, 11), (90, 5, 11), (45, 5, 9)], HILITE), 90),
        (burst(lean, core: 1, [(0, 9, 13), (90, 9, 13), (45, 8, 10)], GREY1), 90),
        (burst(lean, core: 0, [(0, 14, 14), (90, 14, 14), (45, 11, 11)], GREY2), 80),
        (compose(opening, hairDx: 1), 70),                                                 // eye opening, head back, hair lags
        (compose(after), 160),
        (base, 200),
    ])
}
