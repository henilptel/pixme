import Cocoa
// Hand animations for the 61 x 61 pixel-me sprite (anim/idle/frame-00.png): hello, bye, coffee, facepalm.
// Rules: anim/SPEC.md. Whole pixels only; every colour is copied from the base sprite's stored bytes, except one
// accent per action (coffee: the mug).
//  - One hand style for all actions: the character's right hand (viewer's left), a 1 px dark outline in the jaw's
//    outline colour, skin and shade from the face, a grey hoodie sleeve with a ribbed cuff that runs down out of frame.
//  - Hand poses are drawn by hand (templates below); a wave tilt is the pose sheared about the wrist, 1 px per step.
//  - Head layer as in anim-head.swift: rows 0...39 + jaw + chin line; the crown follows a frame late.
// Usage: swift tools/anim-hands.swift      (writes anim/<action>/frame-NN.png + anim.json)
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
func pal(_ hex: UInt32) -> UInt32 {   // a colour that exists in the sprite (fails loudly if the base changes)
    let c = hex << 8 | 255
    precondition(base.contains { $0.contains(c) }, "colour \(String(hex, radix: 16)) is not in the base sprite"); return c }

// ---- palette (all from the base) --------------------------------------------------------------------------------
let SKIN = pal(0xF0E6DD), LIGHT = pal(0xF3EAE4), HI = pal(0xF9F4EE)             // face skin, its light and highlight
let SH1 = pal(0xE1D3CD), SH2 = pal(0xDFCEC7), SH3 = pal(0xD9C7BF), SH4 = pal(0xC7AB9D)   // face shades (nose, jaw)
let OUTL = pal(0x101B1C)                                                         // jaw outline
let WHITE_SH = pal(0xD1D2D1), WHITE = pal(0xF5F8F8)
let MOUTH = pal(0x988174), DARK = pal(0x472D29), BLUSH = pal(0xEECECA)
let G_LIGHT = pal(0x727272), G_MID = pal(0x6C6C6C), G_WARM = pal(0x666162)     // hoodie greys, light to dark
let G_SH = pal(0x5B595A), G_DEEP = pal(0x4F4F4F), G_SEAM = pal(0x4A4748), G_OUT = pal(0x28251F)
let STEAM_A = pal(0xD6D6D6), STEAM_B = pal(0xC2C2C2), STEAM_C = pal(0xBBBBBB)   // light greys (eye white, zip)
let COFFEE = pal(0x352218)                                                       // darkest iris brown
let MUG: UInt32 = 0xD9603BFF                                                     // coffee's one accent

// template characters -> colour
let ink: [Character: UInt32] = [
    "#": OUTL, "k": HI, "m": LIGHT, "s": SKIN, "r": SH1, "o": SH2, "q": SH3,
    "6": G_LIGHT, "Y": G_MID, "V": G_WARM, "X": G_SH, "0": G_DEEP, "Z": G_SEAM, "D": G_OUT,
    "Q": SH4, "w": WHITE, "z": WHITE_SH, "c": COFFEE, "A": MUG, "h": HI,
]

// ---- face edits (the expression vocabulary of anim-face.swift, redrawn here) ------------------------------------
// Eyes: 9 columns from the outer corner (i = 0) to the inner corner (i = 8), rows 23...27; left eye x = 19 + i,
// right eye x = 42 - i. '.' keep  's' skin  'L' that column's lash pixel  'w' eye white  'W' shaded white
let eyeShapes: [String: [String]] = [
    "open":   [".........", ".........", ".........", ".........", "........."],
    "half":   [".........", "sssssssss", ".LLLLLLLL", ".........", "........."],   // lid down 1 row
    "closed": [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"],   // line on row 26
    "happy":  [".........", "ssLLLLLss", "sLsssssLs", "LsssssssL", "sssssssss"],   // arcs
    "squint": [".........", "sssssssss", ".LLLLLLLL", ".ssssssss", "........."],   // smiling lids: half, lower lid up
]
func drawEyes(_ f: inout Img, _ state: String) {
    for (r, row) in eyeShapes[state]!.enumerated() { let y = 23 + r
        for (i, ch) in row.enumerated() { for x in [19 + i, 42 - i] {
            switch ch {
            case "s": f[y][x] = SKIN
            case "L": f[y][x] = base[24][x < 31 ? max(x, 20) : min(x, 41)]
            default: break
            } } } }
}
// Eyes rolled up: the iris moves up 1 row (its top hides under the lash line), white shows below it; dx sideways.
func eyesUp(_ f: inout Img, dx: Int) {
    for ex in [20, 34] {
        for rel in 1...6 { f[27][ex + rel] = WHITE; f[25][ex + rel] = rel <= 1 || rel >= 6 ? base[25][ex + rel] : WHITE_SH
                           f[26][ex + rel] = rel <= 1 || rel >= 6 ? base[26][ex + rel] : WHITE }
        for j in 0..<4 { f[25][ex + 2 + dx + j] = base[26][ex + 2 + j]; f[26][ex + 2 + dx + j] = base[27][ex + 2 + j] }
    }
}
// Brows (row 22): "up" lifts both 1 row; "flat" lowers the inner ends 1 row (deadpan).
func drawBrows(_ f: inout Img, _ state: String) {
    switch state {
    case "up": for x in Array(20...27) + Array(33...40) { f[21][x] = base[22][x]; f[22][x] = SKIN }
    default: break
    }
}
// Mouth: rows 33...36, x 27...34.  '.' keep  's' skin  'S' lip  'd' inside
let mouths: [String: [String]] = [
    "flat":  ["........", "........", "........", "........"],
    "press": ["........", "........", ".sSSSSs.", "........"],   // 2 px narrower: deadpan / anticipation
    "smile": ["........", ".S....S.", ".sSSSSs.", "........"],   // corners up 1
    "grin":  ["........", "S......S", ".SddddS.", "..SSSS.."],   // open smile
    "ahh":   ["........", ".S....S.", ".sSddSs.", "...SS..."],   // small open, content
    "o":     ["........", "...SS...", ".sSddSs.", "...SS..."],   // sip
]
func drawMouth(_ f: inout Img, _ state: String) {
    for (r, row) in mouths[state]!.enumerated() { for (i, ch) in row.enumerated() { let x = 27 + i, y = 33 + r
        switch ch { case "s": f[y][x] = SKIN; case "S": f[y][x] = MOUTH; case "d": f[y][x] = DARK; default: break } } }
}
func drawBlush(_ f: inout Img) { for x in [20, 21, 22, 39, 40, 41] { f[29][x] = BLUSH } }

// ---- head / body layers (as anim-head.swift) --------------------------------------------------------------------
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (26...36).contains(x)) || (y == 41 && (28...33).contains(x)) }
var body = base
for y in 0...41 { for x in 0..<N where isHead(x, y) { body[y][x] = 0 } }
for y in 38...41 { for x in 25...36 where body[y][x] == 0 { body[y][x] = base[42][x] } }   // neck behind the head

// ---- hand poses -------------------------------------------------------------------------------------------------
// Drawn with their outline. (ax, ay) = the wrist's bottom-centre pixel; it sits 2 rows above the cuff's top row.
struct Hand { var rows: [String]; var ax: Int; var ay: Int }
let OPEN = Hand(rows: [            // palm to the viewer, fingers spread, thumb out toward the face
    ".....#.......",
    "...##m##.....",
    "..#m#s#m#....",
    "..#s#s#s#....",
    ".##s#s#s#....",
    "#m#s#s#s#....",
    "#s#sqsqs#..#.",
    "#sqsssss#.#m#",
    "#mssssss##ms#",
    "#msssssso#so#",
    "#sssssssoso#.",
    "#sssrssssso#.",
    ".#ssrsssoo#..",
    "..#sssooo#...",
    "..#ssoooq#...",
], ax: 5, ay: 14)

let RELAXED = Hand(rows: [         // palm to the viewer, fingers together, thumb in: rising and lowering
    "...###.......",
    "..#msm##.....",
    ".#mqsqss#....",
    ".#sqsqsq#....",
    "#msqsqsq#....",
    "#ssqsqsqo#...",
    "#msssssso#...",
    "#msssssso##..",
    "#mssssssoso#.",
    "#ssssssssoo#.",
    "#ssrsssssso#.",
    ".#ssrsssoo#..",
    "..#sssooo#...",
    "..#ssoooq#...",
], ax: 5, ay: 13)
let MUGHAND = Hand(rows: [         // fingers wrapped round the mug's front, thumb up its side; the mug is the accent
    ".....#######....",
    "...##zcccccz#...",
    "..#m#hAAAAAA###.",
    ".#ms#hAAAAAA#AA#",
    "#mss####AAAA#.A#",
    "#msssskm#AAA#.A#",
    "#sssQQQQ##AA#AA#",
    "#mssssskm#AA###.",
    "#ssoQQQ##AAA#...",
    "#msssskm#AAA#...",
    "#ssoo#######....",
    ".#sooq#.........",
    ".#soqq#.........",
    ".#sooq#.........",
], ax: 3, ay: 13)

let PALM_ON = Hand(rows: [         // facepalm: back of the hand pressed on the face, thumb hidden behind it
    ".....#.....",
    "...##m##...",
    "..#m#s#m#..",
    "..#sQsQs##.",
    "..#sQsQs#m#",
    "..#sQsQsQs#",
    "..#sQsQsQo#",
    "..#kskskmo#",
    "..#msssooq#",
    "..#mssssoq#",
    "..#msssooq#",
    "..#mssooq#.",
    "...#sooq#..",
    "...#sooq#..",
], ax: 5, ay: 13)

// Tilt about the wrist: each row above the wrist moves sideways by round(height * t) (|t| <= 1: 1 px steps).
func tilt(_ h: Hand, _ t: Double) -> Hand {
    let shift = h.rows.indices.map { Int((Double(h.ay - $0) * t).rounded()) }
    let lo = min(0, shift.min()!), w = h.rows.map(\.count).max()! + shift.max()! - lo
    let rows = h.rows.enumerated().map { j, r in
        String(repeating: ".", count: shift[j] - lo) + r + String(repeating: ".", count: w - r.count - shift[j] + lo) }
    return Hand(rows: rows, ax: h.ax - lo, ay: h.ay)
}

// ---- arm: a sleeve from the cuff (top row cy, centre cx) down to the elbow below the frame ----------------------
func drawArm(_ o: inout Img, cx: Int, cy: Int, elbow: (Int, Int)) {
    var mask = [[Character]](repeating: [Character](repeating: " ", count: N), count: N)
    for y in max(0, cy)..<max(N, cy) {
        let t = Double(y - cy) / Double(elbow.1 - cy)
        let c = Int((Double(cx) + Double(elbow.0 - cx) * t).rounded())
        let cuff = y - cy < 3, hw = cuff ? 3 : 4                       // snug ribbed cuff, the sleeve puffs out below it
        let l = c - hw, r = c + hw
        for x in max(0, l)..<max(max(0, l), min(N, r + 1)) {
            let k: Character
            if cuff { k = y - cy == 2 ? "Z" : x == l ? "6" : x == r ? "X" : (x - l) % 2 == 1 ? "V" : "Y" }   // ribs
            else if y - cy == 3 { k = x == l ? "Y" : x >= r - 1 ? "X" : "V" }                    // fold under the cuff
            else { k = x == l ? "6" : x == r ? "X" : x == r - 1 ? "V" : "Y" }                  // sleeve: lit left
            mask[y][x] = k
        }
    }
    for y in 0..<N { for x in 0..<N where mask[y][x] == " " {
        if [(0, 1), (0, -1), (1, 0), (-1, 0)].contains(where: { let u = x + $0.0, v = y + $0.1
            return u >= 0 && v >= 0 && u < N && v < N && mask[v][u] != " " }) { o[y][x] = G_OUT } } }
    for y in 0..<N { for x in 0..<N where mask[y][x] != " " { o[y][x] = ink[mask[y][x]]! } }
}
func drawHand(_ o: inout Img, _ h: Hand, at x: Int, _ y: Int) {
    for (j, r) in h.rows.enumerated() { for (i, ch) in r.enumerated() where ch != "." {
        let u = x - h.ax + i, v = y - h.ay + j
        if u >= 0 && v >= 0 && u < N && v < N { o[v][u] = ink[ch]! } } }
}

// ---- frames -----------------------------------------------------------------------------------------------------
struct Arm { var hand: Hand; var cx: Int; var cy: Int; var elbow: (Int, Int) }
struct F {
    var ms: Int, eyes = "open", mouth = "flat", brows = "", blush = false, up = 0   // up: eyes rolled, dx
    var hx = 0, hy = 0, arm: Arm? = nil, fx: [(Int, Int, UInt32)] = []
}
func render(_ f: F, hair: (Int, Int)) -> Img {
    var face = base
    drawBrows(&face, f.brows); drawEyes(&face, f.eyes); if f.up != 0 { eyesUp(&face, dx: f.up) }
    drawMouth(&face, f.mouth); if f.blush { drawBlush(&face) }
    var o = body
    func put(_ sy: Int, _ dx: Int, _ dy: Int, to ty: Int? = nil) {
        for x in 0..<N where isHead(x, sy) && face[sy][x] != 0 {
            let tx = x + dx, t = ty ?? sy + dy; if tx >= 0, tx < N, t >= 0, t < N { o[t][tx] = face[sy][x] } }
    }
    for sy in 9...41 { put(sy, f.hx, f.hy) }
    for sy in 0...8 { put(sy, hair.0, hair.1) }
    if hair.1 < f.hy { for t in (9 + hair.1)..<(9 + f.hy) { put(8, hair.0, 0, to: t) } }
    if let a = f.arm { drawArm(&o, cx: a.cx, cy: a.cy, elbow: a.elbow); drawHand(&o, a.hand, at: a.cx, a.cy - 2) }
    for (x, y, c) in f.fx { precondition((6...53).contains(x) && (0...47).contains(y), "effect outside the Touch Bar crop"); o[y][x] = c }
    return o
}

// identical frames share one file; files are numbered in order of first use
func write(_ name: String, _ frames: [F], _ notes: String) {
    let dir = root + "/anim/" + name
    try? FileManager.default.removeItem(atPath: dir)
    try! FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
    var prev = (0, 0), files: [Img] = [], list: [String] = [], imgs: [Img] = []
    for f in frames {
        let hair = (max(f.hx - 1, min(f.hx + 1, prev.0)), max(f.hy - 1, min(f.hy + 1, prev.1)))
        let img = render(f, hair: hair); prev = (f.hx, f.hy); imgs.append(img)
        var i = files.firstIndex(of: img) ?? -1
        if i < 0 { i = files.count; files.append(img); save(img, dir + String(format: "/frame-%02d.png", i)) }
        list.append(String(format: "    {\"file\": \"frame-%02d.png\", \"ms\": %d}", i, f.ms))
    }
    precondition(imgs.first! == base && imgs.last! == base, "\(name) must start and end on the base pose")
    let json = "{\n  \"action\": \"\(name)\",\n  \"loop\": false,\n  \"frames\": [\n\(list.joined(separator: ",\n"))\n  ],\n  \"notes\": \"\(notes)\"\n}\n"
    try! json.write(toFile: dir + "/anim.json", atomically: true, encoding: .utf8)
    print(name, frames.count, "frames,", files.count, "files,", frames.map(\.ms).reduce(0, +), "ms")
}

// ---- actions ----------------------------------------------------------------------------------------------------
func wave(_ h: Hand, _ cx: Int, _ cy: Int) -> Arm { Arm(hand: h, cx: cx, cy: cy, elbow: (0, 66)) }

// hello: squint (anticipation), the hand pops up beside the face and overshoots 1 px, opens, waves 2.5 times
// (tilt out, upright in-between, tilt in), settles, drops out of frame; happy arcs and an open grin throughout.
let hL = wave(tilt(OPEN, -0.3), 14, 27), hM = wave(OPEN, 15, 27), hR = wave(tilt(OPEN, 0.3), 16, 27)
func happy(_ ms: Int, _ a: Arm?, mouth: String = "grin") -> F { F(ms: ms, eyes: "happy", mouth: mouth, blush: true, arm: a) }
write("hello", [
    F(ms: 80),
    F(ms: 70, eyes: "half", mouth: "press", arm: wave(RELAXED, 10, 58)),
    happy(60, wave(RELAXED, 12, 45)),
    happy(60, wave(RELAXED, 14, 35)),
    happy(70, wave(OPEN, 15, 26)),                 // overshoot
    happy(60, hM),
    happy(110, hL), happy(50, hM), happy(110, hR), happy(50, hM),
    happy(100, hL), happy(50, hM), happy(100, hR), happy(50, hM),
    happy(110, hL), happy(60, hM),
    happy(140, hM, mouth: "smile"),
    happy(70, wave(RELAXED, 14, 33), mouth: "smile"),
    happy(60, wave(RELAXED, 12, 43), mouth: "smile"),
    happy(60, wave(RELAXED, 10, 55), mouth: "smile"),
    F(ms: 150, mouth: "smile"),
    F(ms: 120),
], "Hello: a quick squint, the hand pops up beside the face and waves two and a half times with happy eyes and a grin, then drops away.")

// bye: slower and smaller, a soft goodbye. The hand rises at cheek height, rocks 1-2 px twice, a slow blink mid-wave,
// gentle smiling lids and a closed smile; it sinks away slowly.
func soft(_ ms: Int, _ a: Arm?, eyes: String = "open") -> F { F(ms: ms, eyes: eyes, mouth: "smile", blush: eyes == "happy", arm: a) }
let bL = wave(tilt(OPEN, -0.15), 13, 31), bM = wave(OPEN, 13, 31), bR = wave(tilt(OPEN, 0.15), 13, 31)
write("bye", [
    F(ms: 60),
    F(ms: 100, mouth: "smile", arm: wave(RELAXED, 10, 56)),
    soft(100, wave(RELAXED, 12, 45)),
    soft(110, wave(RELAXED, 13, 37)),
    soft(160, bM),
    soft(200, bL), soft(110, bM),
    soft(70, bR, eyes: "half"), soft(150, bR, eyes: "closed"), soft(70, bM, eyes: "half"),   // slow blink
    soft(200, bL), soft(100, bM),
    soft(170, bM, eyes: "happy"),
    soft(100, wave(RELAXED, 13, 38), eyes: "happy"),
    soft(100, wave(RELAXED, 12, 46), eyes: "happy"),
    soft(100, wave(RELAXED, 10, 56), eyes: "happy"),
    F(ms: 140, mouth: "smile"),
    F(ms: 80),
], "Bye: a smaller, slower wave at cheek height with a closed smile and a slow blink, then a warm eyes-closed smile as the hand sinks away.")

// coffee: the mug rises into view with steam, eyes drop to it, it lifts to the mouth, eyes close, the head tips back
// 1 px for the sip, the mug lowers, a content open "ahh" with closed happy eyes, steam curls up and fades.
func mug(_ cx: Int, _ cy: Int) -> Arm { Arm(hand: MUGHAND, cx: cx, cy: cy, elbow: (14, 74)) }
// steam: 1 px wisps that sway as they rise, from the mug's rim centre (rim = cuff top - 15, centre = cuff x + 5)
func steam(_ cx: Int, _ cy: Int, _ phase: Int) -> [(Int, Int, UInt32)] {
    let x = cx + 5, y = cy - 16
    let wisps: [[(Int, Int, UInt32)]] = [
        [(0, -1, STEAM_C), (1, -2, STEAM_C)],
        [(0, -2, STEAM_C), (1, -3, STEAM_C), (0, -4, STEAM_B), (-2, -1, STEAM_C)],
        [(1, -4, STEAM_B), (0, -5, STEAM_B), (1, -6, STEAM_A), (-2, -2, STEAM_C), (-1, -3, STEAM_C)],
        [(0, -7, STEAM_A), (1, -8, STEAM_A), (-2, -4, STEAM_B), (-1, -5, STEAM_B), (2, -1, STEAM_C)],
        [(-2, -6, STEAM_A), (-1, -7, STEAM_A), (2, -2, STEAM_C), (3, -3, STEAM_B)],
        [(2, -4, STEAM_B), (3, -5, STEAM_A)],
        [(3, -6, STEAM_A)],
    ]
    return phase < wisps.count ? wisps[phase].map { (x + $0.0, y + $0.1, $0.2) } : []
}
write("coffee", [
    F(ms: 150),
    F(ms: 90, arm: mug(10, 61)),
    F(ms: 100, eyes: "half", arm: mug(12, 57)),                                   // held low at the side: steam over the hair
    F(ms: 170, eyes: "half", arm: mug(12, 56), fx: steam(12, 56, 0)),
    F(ms: 170, eyes: "half", mouth: "smile", arm: mug(12, 56), fx: steam(12, 56, 1)),
    F(ms: 170, eyes: "half", mouth: "smile", arm: mug(12, 56), fx: steam(12, 56, 2)),
    F(ms: 70, eyes: "half", arm: mug(17, 53)),                                    // lifts on an arc to the mouth
    F(ms: 70, eyes: "closed", arm: mug(23, 49)),
    F(ms: 90, eyes: "closed", arm: mug(26, 47)),
    F(ms: 520, eyes: "closed", hy: -1, arm: mug(26, 46)),          // sip: head tips back, the mug with it
    F(ms: 260, eyes: "closed", hy: -1, arm: mug(26, 45)),          // last of it
    F(ms: 100, eyes: "closed", arm: mug(25, 48)),
    F(ms: 90, eyes: "happy", mouth: "ahh", blush: true, arm: mug(19, 52)),
    F(ms: 160, eyes: "happy", mouth: "ahh", blush: true, arm: mug(13, 56), fx: steam(13, 56, 0)),
    F(ms: 170, eyes: "happy", mouth: "ahh", blush: true, arm: mug(13, 56), fx: steam(13, 56, 2)),
    F(ms: 170, eyes: "happy", mouth: "smile", blush: true, arm: mug(13, 57), fx: steam(13, 57, 3)),
    F(ms: 140, eyes: "happy", mouth: "smile", blush: true, arm: mug(11, 60), fx: steam(11, 60, 4)),
    F(ms: 130, eyes: "happy", mouth: "smile", blush: true, fx: steam(11, 60, 5)),
    F(ms: 120, mouth: "smile", fx: steam(11, 60, 6)),
    F(ms: 200, mouth: "smile"),
    F(ms: 150),
], "Coffee: a steaming red mug rises at the side, eyes drop to it, it arcs up to the mouth, eyes close and the head tips back 1 px to sip, then a content ahh as it lowers and the steam curls away.")

// facepalm: eyes roll up (anticipation) and shut, the hand slaps up over the left eye and forehead, the head dips
// 1 px with it, a hold, then the hand drags slowly down the face and drops away; deadpan lids and a pressed mouth.
func palm(_ cx: Int, _ cy: Int, _ t: Double = 0.34) -> Arm { Arm(hand: tilt(PALM_ON, t), cx: cx - 2, cy: cy, elbow: (6, 72)) }
write("facepalm", [
    F(ms: 80),
    F(ms: 110, mouth: "press", up: -1),
    F(ms: 130, mouth: "press", up: 1),
    F(ms: 70, eyes: "closed", mouth: "press"),
    F(ms: 50, eyes: "closed", mouth: "press", arm: palm(18, 58, 0.15)),
    F(ms: 50, eyes: "closed", mouth: "press", arm: palm(22, 44, 0.25)),
    F(ms: 60, eyes: "closed", mouth: "press", arm: palm(24, 34)),               // overshoot up
    F(ms: 420, eyes: "closed", mouth: "press", hy: 1, arm: palm(24, 36)),       // contact: head dips with the hand
    F(ms: 160, eyes: "closed", mouth: "press", hy: 1, arm: palm(24, 37)),       // slow drag down
    F(ms: 150, eyes: "half", mouth: "press", arm: palm(24, 38)),
    F(ms: 130, eyes: "half", mouth: "press", arm: palm(24, 40)),
    F(ms: 90, eyes: "half", mouth: "press", arm: palm(22, 45, 0.25)),            // and away
    F(ms: 80, eyes: "half", mouth: "press", arm: palm(18, 54, 0.15)),
    F(ms: 260, eyes: "half", mouth: "press"),
    F(ms: 80, eyes: "closed"),
    F(ms: 120),
], "Facepalm: eyes roll and shut, the hand slaps up over the eye and forehead and the head dips 1 px, a hold, then a slow drag down the face; deadpan lids and a pressed mouth.")
