import Cocoa
// anim-mood: idle-depth and mood animations for the pixel-me sprite (spec: anim/SPEC.md).
//   fidget, yawn (one shot) and music, tired (loops), from anim/idle/frame-00.png (61 x 61).
// Layers as in anim-head: head = rows 0...39 + jaw (row 40, x 26...36) + chin line (row 41, x 28...33); the crown
// (rows 0...8) lands a frame after the head. Every colour is read from the sprite, plus at most one accent per action.
// Usage: swift tools/anim-mood.swift        (writes anim/<action>/frame-NN.png + anim.json)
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
                             isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let c = img[y][x]
        var q = [Int(c >> 24 & 255), Int(c >> 16 & 255), Int(c >> 8 & 255), Int(c & 255)]; r.setPixel(&q, atX: x, y: y) } }
    try! r.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: p))
}

let base = load(root + "/anim/idle/frame-00.png")
func col(_ x: Int, _ y: Int, _ hex: UInt32) -> UInt32 {   // a sprite colour, checked so a changed source fails loudly
    let c = base[y][x]; precondition(c == hex << 8 | 255, "colour at \(x),\(y) is \(String(c, radix: 16))"); return c }
func accent(_ hex: UInt32) -> UInt32 { hex << 8 | 255 }

// ---- palette (all from the sprite) -------------------------------------------------------------------------
let skin = col(30, 33, 0xF0E6DD), skinHi = col(16, 30, 0xF9F4EE), lidShade = col(29, 24, 0xE1D3CD)
let shade1 = col(16, 26, 0xDFCEC7), shade2 = col(16, 27, 0xD9C7BF), shadow = col(29, 32, 0xC7AB9D)   // ear and nose shadows
let lash = col(20, 24, 0x030304), lash2 = col(21, 24, 0x0B0B0B)
let white25 = col(21, 25, 0xD1D2D1), white26 = col(20, 26, 0xF5F8F8), whiteHi = col(22, 25, 0xFBFCFD)
let lip = col(30, 35, 0x988174), lipHi = col(28, 35, 0x9E8679)
let mouthDeep = col(39, 25, 0x291813), mouthIn = col(19, 36, 0x472D29)          // darkest iris brown, face-side brown
let blush = col(21, 30, 0xEECECA), outline = col(42, 33, 0x101B1C)
let gDark = col(19, 40, 0x28251F), gShade = col(21, 42, 0x32332B), gShade2 = col(20, 44, 0x373C3B)
let gMid = col(20, 42, 0x4F4F4F), gLight = col(21, 41, 0x6C6C6C), gLight2 = col(12, 55, 0x727272), gSpec = col(29, 57, 0xBBBBBB)
let fade = [white26, col(33, 56, 0xC2C2C2), gLight2]   // effect fade: bright, fading, almost gone (as sleep's z)

// ---- eyes ----------------------------------------------------------------------------------------------------
// Each eye: lash line row 24 (w0...w1), whites + iris rows 25-26, iris bottom on the lower lid (row 27),
// outer lash tail at rows 25-26 (x 19 left, x 42 right). x 28 (rows 19...26) is a hair strand: never touched.
struct Eye { let w0: Int, w1: Int, iris: Int, tail: Int }
let eyePair = [Eye(w0: 20, w1: 27, iris: 22, tail: 19), Eye(w0: 34, w1: 41, iris: 36, tail: 42)]
enum Lids { case open, half, heavy, slit, closed, squeeze }

func drawEyes(_ f: inout Img, _ lids: Lids, iris dx: Int) {
    for e in eyePair {
        let xs = e.w0...e.w1, inner = (e.w0 + 1)...(e.w1 - 1), lo = min(e.tail, e.w0), hi = max(e.tail, e.w1)
        if dx != 0 {   // move the 4 x 3 iris block; vacated cells become eye white or, on row 27, skin
            for y in 25...27 { for x in e.iris..<(e.iris + 4) { f[y][x] = y == 25 ? white25 : y == 26 ? white26 : skin } }
            for y in 25...27 { for i in 0..<4 { f[y][e.iris + i + dx] = base[y][e.iris + i] } }
        }
        switch lids {
        case .open: break
        case .half:     // upper lid down 1 row: hides the iris top and its catch-light
            for x in xs { f[25][x] = base[24][x]; f[24][x] = skin }
        case .heavy:    // tired: half, plus the heavy lid itself shaded above the lash
            for x in xs { f[25][x] = base[24][x]; f[24][x] = skin }
            for x in inner { f[24][x] = lidShade }
        case .slit:     // nearly shut: lash on row 26 over a sliver of iris, shaded lid above
            for x in lo...hi { f[24][x] = skin; f[25][x] = skin }
            for x in inner { f[25][x] = lidShade }
            for x in xs { f[26][x] = base[24][x] }
            f[26][e.tail] = base[26][e.tail]
        case .closed:   // relaxed shut (as anim-head): lash curves down onto the lower lid, lid shade above
            for y in 24...27 { for x in lo...hi { f[y][x] = skin } }
            let m = (lo + hi) / 2
            for x in (m - 2)...(m + 2) { f[27][x] = lash; f[26][x] = lidShade }
            for x in [m - 3, m + 3, m - 4, m + 4] { f[26][x] = lash2 }
        case .squeeze:  // screwed shut: a thick straight lash with the lids bunched above and below
            for y in 24...27 { for x in lo...hi { f[y][x] = skin } }
            for x in xs { f[26][x] = base[24][x] }
            for x in (e.w0 + 2)...(e.w1 - 2) { f[25][x] = lash2 }
            for x in inner { f[24][x] = lidShade; f[27][x] = lidShade }
            f[25][e.tail] = lash2   // outer corner pinched up
        }
    }
}
func underEyes(_ f: inout Img) {   // tired shading under each eye: a soft arc, darkest under the iris
    for e in eyePair { for (i, c) in [shade1, shade2, shadow, shadow, shade2, shade1].enumerated() { f[28][e.w0 + 1 + i] = c } }
}

// ---- mouth: rows 33...38, x 26...35. '.' keep, 's' skin, 'S' lip, 'R' lit lip, 'C' deep inside, 'l' inside ------
let mouths: [String: [String]] = [
    "smile": ["..........", "..S....S..", "..sSSSSs..", "..........", "..........", ".........."],   // corners up 1
    "press": ["..........", "..........", "..sSSSSs..", "..........", "..........", ".........."],   // lips pressed, narrower
    "o":     ["..........", "....SS....", "..sSCCSs..", "....RR....", "..........", ".........."],   // small open
    "mid":   ["..........", "...SSSS...", "..SCCCCS..", "..SllllS..", "...RRRR...", ".........."],
    "full":  ["..........", "...SSSS...", "..SCCCCS..", "..SllllS..", "..SllllS..", "...RRRR..."],   // + jaw drop = 4 rows dark
    "slack": ["..........", "..........", "..RSllSS..", "..........", "..........", ".........."],   // lips parted
    "puff":  ["..........", "..........", ".RSSSssss.", "..........", "..........", ".........."],   // pushed left
]
func drawMouth(_ f: inout Img, _ m: String) {
    guard let rows = mouths[m] else { return }
    for (r, row) in rows.enumerated() { for (i, ch) in row.enumerated() { let x = 26 + i, y = 33 + r
        switch ch { case "s": f[y][x] = skin; case "S": f[y][x] = lip; case "R": f[y][x] = lipHi
        case "C": f[y][x] = mouthDeep; case "l": f[y][x] = mouthIn; default: break } } }
}
// Right cheek puffed: the jaw outline bulges out (1 px, 2 px at the mouth line), shade on the lower round, the blush deepens.
func puffCheek(_ f: inout Img, _ deep: UInt32) {
    for (y, x0, x1) in [(32, 42, 43), (33, 42, 43), (34, 41, 43), (35, 41, 42), (36, 40, 41), (37, 39, 40)] {
        let o = f[y][x0]; for x in x0..<x1 { f[y][x] = skin }; f[y][x1] = o }
    f[34][42] = shade1; f[35][41] = shade1; f[36][40] = shade1   // the round turns away from the light
    for x in 39...41 { f[31][x] = deep }; f[32][40] = blush; f[32][41] = blush
}

// ---- layers --------------------------------------------------------------------------------------------------
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (26...36).contains(x)) || (y == 41 && (28...33).contains(x)) }
// Jaw drop (yawn): below the mouth, the face from row 36 down moves 1 px down (row 36 repeats): a 1 px stretch.
func isJaw(_ x: Int, _ y: Int) -> Bool { (22...39).contains(x) && (37...42).contains(y) && isHead(x, y - 1) }
func dropJaw(_ f: inout Img) { for x in 22...39 { for y in stride(from: 42, through: 37, by: -1) where isHead(x, y - 1) { f[y][x] = f[y - 1][x] } } }

var body = base
for y in 0...41 { for x in 0..<N where isHead(x, y) { body[y][x] = 0 } }
for y in 38...41 { for x in 25...36 where body[y][x] == 0 { body[y][x] = base[42][x] } }   // neck behind the head

// ---- headphones (drawn on the head layer): a 2 px band over the hair, cups over the ears ------------------------
// Band: an ellipse through the cup tops (x 16.5 / 44.5) and the crown (y 3.5); outer edge lit grey, inner edge dark,
// a specular fleck on the upper left (light from the top left). Cups: 5 x 9, pad toward the face, accent stripe.
let band: [(Int, Int, UInt32)] = {
    let cx = 30.5, cy = 23.5, a = 14.0, b = 20.0
    let pts = (0...720).map { i -> (Double, Double) in let t = Double(i) * .pi / 720; return (cx - a * cos(t), cy - b * sin(t)) }
    var out: [(Int, Int, UInt32)] = []
    for y in 0...22 { for x in 10...51 {
        let px = Double(x), py = Double(y)
        let d = pts.map { ($0.0 - px) * ($0.0 - px) + ($0.1 - py) * ($0.1 - py) }.min()!.squareRoot()
        guard d < 0.95 else { continue }
        let r = ((px - cx) / a) * ((px - cx) / a) + ((py - cy) / b) * ((py - cy) / b)
        let ang = atan2(cy - py, px - cx) * 180 / .pi   // 90 = top, 180 = left
        out.append((x, y, r < 1 ? gShade : (ang > 112 && ang < 142 ? gSpec : ang > 60 ? gLight2 : gLight)))
    } }
    return out
}()
let cupL = [".DDD.", "D660D", "D6a01", "D6a01", "D0a01", "D0001", "D0021", "D222D", ".DDD."]   // x 14...18, rows 23...31
let cupR = [".DDD.", "D660D", "16a0D", "10a0D", "10a2D", "1002D", "1022D", "D222D", ".DDD."]   // x 43...47
func drawPhones(_ o: inout Img, _ hx: Int, _ hy: Int, _ acc: UInt32) {
    for (x, y, c) in band { o[y + hy][x + hx] = c }
    for (cup, x0) in [(cupL, 14), (cupR, 43)] { for (r, row) in cup.enumerated() { for (i, ch) in row.enumerated() {
        let c: UInt32? = ["D": gDark, "6": gLight2, "0": gMid, "1": gShade, "2": gShade2, "a": acc][ch]
        if let c { o[23 + r + hy][x0 + i + hx] = c } } } }
}

// ---- effects (screen space, must stay inside the Touch Bar crop x 6...53, y 0...47) ----------------------------
func fx(_ o: inout Img, _ x: Int, _ y: Int, _ c: UInt32) {
    precondition((6...53).contains(x) && (0...47).contains(y), "effect pixel \(x),\(y) outside the Touch Bar crop"); o[y][x] = c
}
let noteGlyph = [".##", ".#.", ".#.", "##.", "##."]   // eighth note, 3 x 5: flag, stem, head

// ---- poses ---------------------------------------------------------------------------------------------------
struct Pose {
    var ms: Int
    var hx = 0, hy = 0, by = 0                          // head and body offsets (-1 = up)
    var lids = Lids.open, iris = 0, mouth = ""
    var jaw = false, puff = false, under = false, tear = false, phones = false
    var notes: [(Int, Int, Int)] = []                   // x, y, fade step
}
var accentColour: UInt32 = 0

func render(_ p: Pose, hair: (Int, Int)) -> Img {
    var o = Img(repeating: [UInt32](repeating: 0, count: N), count: N)
    for y in 0..<N { let sy = min(N - 1, y - p.by); if sy >= 0 { o[y] = body[sy] } }   // body; the bottom row repeats
    var f = base
    drawEyes(&f, p.lids, iris: p.iris); drawMouth(&f, p.mouth)
    if p.puff { puffCheek(&f, accentColour) }
    if p.under { underEyes(&f) }
    if p.tear { f[27][41] = whiteHi; f[28][41] = accentColour; f[28][42] = accentColour; f[29][42] = accentColour }   // right eye, outer corner
    if p.jaw { dropJaw(&f) }
    let mask: (Int, Int) -> Bool = { x, y in isHead(x, y) || (p.jaw && isJaw(x, y)) }
    func put(_ sy: Int, _ dx: Int, _ dy: Int, to ty: Int? = nil) {
        for x in 0..<N where mask(x, sy) && f[sy][x] != 0 {
            let tx = x + dx, t = ty ?? sy + dy; if tx >= 0, tx < N, t >= 0, t < N { o[t][tx] = f[sy][x] } }
    }
    for sy in 9...42 { put(sy, p.hx, p.hy) }                                               // head
    let hair = p.phones ? (p.hx, p.hy) : hair   // the headphones' band holds the hair down: no follow-through under it
    for sy in 0...8 { put(sy, hair.0, hair.1) }                                            // crown, a frame late
    if hair.1 < p.hy { for t in (9 + hair.1)..<(9 + p.hy) { put(8, hair.0, 0, to: t) } }   // stretch gap
    if p.phones { drawPhones(&o, p.hx, p.hy, accentColour) }
    for (nx, ny, k) in p.notes { for (j, row) in noteGlyph.enumerated() { for (i, ch) in row.enumerated() where ch == "#" {
        fx(&o, nx + i, ny + j, fade[k]) } } }
    return o
}

// identical frames share one file; one-shot actions must start and end on the idle pose
func write(_ name: String, loop: Bool, accent acc: UInt32 = 0, _ poses: [Pose], _ notes: String) {
    accentColour = acc
    let dir = root + "/anim/" + name
    try? FileManager.default.removeItem(atPath: dir)
    try! FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
    var prev = loop ? (poses.last!.hx, poses.last!.hy) : (0, 0), files: [Img] = [], list: [[String: Any]] = [], imgs: [Img] = []
    for p in poses {
        let hair = (max(p.hx - 1, min(p.hx + 1, prev.0)), max(p.hy - 1, min(p.hy + 1, prev.1)))
        let img = render(p, hair: hair); prev = (p.hx, p.hy); imgs.append(img)
        var i = files.firstIndex(of: img) ?? -1
        if i < 0 { i = files.count; files.append(img); save(img, dir + String(format: "/frame-%02d.png", i)) }
        list.append(["file": String(format: "frame-%02d.png", i), "ms": p.ms])
    }
    if !loop { precondition(imgs.first! == base && imgs.last! == base, "\(name) must start and end on the idle pose") }
    let json: [String: Any] = ["action": name, "loop": loop, "frames": list, "notes": notes]
    try! JSONSerialization.data(withJSONObject: json, options: [.prettyPrinted, .sortedKeys]).write(to: URL(fileURLWithPath: dir + "/anim.json"))
    print("\(name): \(poses.count) frames (\(files.count) unique), \(poses.map(\.ms).reduce(0, +)) ms, loop \(loop)")
}

// ---- fidget (one shot): glance left, cheek puff with a shoulder roll, a blink, back to idle -------------------------
write("fidget", loop: false, accent: accent(0xE5B6B0), [
    Pose(ms: 200),
    Pose(ms: 60, iris: -1), Pose(ms: 380, iris: -2),                    // glance left, hold
    Pose(ms: 50, iris: -1), Pose(ms: 40), Pose(ms: 50, iris: 1),        // eyes sweep across
    Pose(ms: 280, iris: 2),                                             // glance right
    Pose(ms: 60, iris: 1),
    Pose(ms: 110, by: -1, mouth: "press"),                              // eyes back, lips press, shoulders rise
    Pose(ms: 130, hy: -1, by: -1, mouth: "puff", puff: true),           // cheek puffs, the head follows the shoulders up
    Pose(ms: 200, hy: -1, mouth: "puff", puff: true),                   // shoulders drop first...
    Pose(ms: 180, mouth: "puff", puff: true),                           // ...then the head; the hair lands last
    Pose(ms: 90, mouth: "press"),                                       // let the air out
    Pose(ms: 140),
    Pose(ms: 50, lids: .half), Pose(ms: 90, lids: .closed), Pose(ms: 50, lids: .half),
    Pose(ms: 250),
], "Bored fidget: eyes glance left then right, lips press and the right cheek puffs in a 1 px shoulder shrug, a blink, back to idle.")

// ---- yawn (one shot): squint and tip back, mouth opens tall with a 1 px jaw stretch, eyes screw shut, close, slow blink --
write("yawn", loop: false, accent: accent(0x7CC8F5), [
    Pose(ms: 150),
    Pose(ms: 140, hy: -1, by: -1, lids: .half, mouth: "o"),                         // anticipation: squint, inhale, tip back
    Pose(ms: 120, hy: -1, by: -1, lids: .closed, mouth: "mid"),
    Pose(ms: 150, hy: -1, by: -1, lids: .squeeze, mouth: "full", jaw: true),         // full yawn
    Pose(ms: 650, hy: -1, by: -1, lids: .squeeze, mouth: "full", jaw: true, tear: true),
    Pose(ms: 180, hy: -1, lids: .squeeze, mouth: "mid", tear: true),                 // exhale: shoulders drop first
    Pose(ms: 140, lids: .closed, mouth: "o", tear: true),                            // head settles, hair lands late
    Pose(ms: 220, lids: .closed, mouth: "press"),
    Pose(ms: 160, lids: .half), Pose(ms: 260),
    Pose(ms: 80, lids: .half), Pose(ms: 220, lids: .closed), Pose(ms: 120, lids: .half),   // slow blink
    Pose(ms: 300),
], "Yawn: eyes squint and the head tips back 1 px on the inhale, the mouth opens into a tall dark oval with a 1 px jaw stretch while the eyes screw shut and a small tear shows, then it closes, a slow blink, back to idle.")

// ---- music (loop): headphones, eyes closed, a small smile; the head dips on every beat, swaying left and right ----
do {
    var poses: [Pose] = []
    for beat in 0..<4 { let s = beat % 2 == 0 ? -1 : 1
        for (hx, hy, ms) in [(s, 1, 100), (s, 1, 140), (s, 0, 120), (0, 0, 240)] {
            poses.append(Pose(ms: ms, hx: hx, hy: hy, lids: .closed, mouth: "smile", phones: true)) } }
    let wobble = [0, 1, 1, 0, 0, 1, 1, 0, 0, 1]
    func note(_ k: Int, right: Bool) -> (Int, Int, Int) {   // k = 0...9: rises 2 px a frame beside the cup, then fades
        (right ? 50 + wobble[k] : 7 - wobble[k], 19 - 2 * k, k < 6 ? 0 : k < 8 ? 1 : 2) }
    for t in 0..<16 {
        if t <= 9 { poses[t].notes.append(note(t, right: true)) }
        let k = (t + 8) % 16; if k <= 9 { poses[t].notes.append(note(k, right: false)) }
    }
    write("music", loop: true, accent: accent(0xD97757), poses,
          "Headphones on, eyes closed with a small smile; the head dips 1 px on every beat (100 bpm) swaying left and right, the hair held by the band, eighth notes rise and fade on each side.")
}

// ---- tired (loop): heavy lids and shading, slow breath, the eyes sink shut, the head droops and catches ------------
write("tired", loop: true, [
    Pose(ms: 500, lids: .heavy, under: true),
    Pose(ms: 800, by: -1, lids: .heavy, under: true),                  // slow inhale
    Pose(ms: 400, lids: .heavy, under: true),
    Pose(ms: 300, lids: .slit, under: true),                           // slow blink: lids sink...
    Pose(ms: 250, lids: .closed, under: true),
    Pose(ms: 450, hy: 1, lids: .closed, mouth: "slack", under: true),  // ...the head droops
    Pose(ms: 120, hy: 2, lids: .closed, mouth: "slack", under: true),  // and starts to fall
    Pose(ms: 100, under: true),                                        // catch: head snaps up, eyes open
    Pose(ms: 150, lids: .half, under: true),                           // hair lands, lids get heavy again
    Pose(ms: 300, lids: .heavy, under: true),
], "Tired: heavy lids and faint shading under the eyes, a slow breath, the eyes sink shut and the head droops 2 px, then catches itself.")
