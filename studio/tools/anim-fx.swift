import Cocoa
// anim-fx: actions with small effects for the pixel-me sprite (see anim/SPEC.md).
//   thinking, working (loops) and celebrate, camera, alert (one shot), from anim/idle/frame-00.png (61 x 61).
// Usage: swift tools/anim-fx.swift          (paths are found from this file's own location)
// Every colour except the two accents (confetti gold, sweat blue) is read from the base sprite.
let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
let N = 61

struct C: Equatable { var r, g, b, a: UInt8 }
let clear = C(r: 0, g: 0, b: 0, a: 0)
func hex(_ h: UInt32) -> C { C(r: UInt8(h >> 16 & 255), g: UInt8(h >> 8 & 255), b: UInt8(h & 255), a: 255) }

struct Cv {
    var px = [C](repeating: clear, count: N * N)
    subscript(x: Int, y: Int) -> C {
        get { x >= 0 && y >= 0 && x < N && y < N ? px[y * N + x] : clear }
        set { if x >= 0 && y >= 0 && x < N && y < N { px[y * N + x] = newValue } }
    }
}

// ---- base sprite (raw bytes, no colour conversion) ----------------------------------------------------
let src = NSBitmapImageRep(data: try! Data(contentsOf: root.appendingPathComponent("anim/idle/frame-00.png")))!
precondition(src.pixelsWide == N && src.pixelsHigh == N)
var base = Cv()
for y in 0..<N { for x in 0..<N {
    var p = [Int](repeating: 255, count: 4); src.getPixel(&p, atX: x, y: y)
    base[x, y] = p[3] == 0 ? clear : C(r: UInt8(p[0]), g: UInt8(p[1]), b: UInt8(p[2]), a: 255)
} }

// ---- palette, sampled from the sprite --------------------------------------------------------------------
let skin = base[30, 33]        // face base tone
let lash = base[20, 24]        // near-black lash line
let white = base[20, 26]       // bright eye white
let whiteHi = base[22, 25]     // iris catch-light (brightest white)
let whiteGrey = base[21, 25]   // eye white under the lid
let irisDark = base[23, 25], irisMid = base[23, 26]
let lip = base[29, 35], lipLight = base[28, 35]
let mouthIn = base[23, 27]     // darkest iris brown, used inside the open mouth
let gold = hex(0xFFC83D)       // accent: confetti
let blue = hex(0x7CC8F5)       // accent: sweat drop

// ---- eyes ------------------------------------------------------------------------------------------------
// Each eye: interior x ex...ex+7 (rel 0...7). Row 24 lash line, rows 25-26 whites + iris (rel 2...5),
// row 27 iris bottom (rel 2...5) on the lower lid. Outer lash tail at rows 25-26 (x 19 left, x 42 right).
let eyes = [(ex: 20, outer: 19), (ex: 34, outer: 42)]
func irisRow(_ ex: Int, _ k: Int) -> [C] { (2...5).map { base[ex + $0, 25 + k] } }
func whiteAt(_ ex: Int, _ rel: Int, _ y: Int) -> C {          // the eye's own white at that spot, else a plain white
    let b = base[ex + rel, y]
    return (rel <= 1 || rel >= 6) && (y == 25 || y == 26) ? b : (y == 25 ? whiteGrey : white)
}
// Iris placement: rows = which iris rows (0 top ... 2 bottom) go to rows 25, 26, 27; dx moves it sideways.
// whiteBelow opens row 27 (rel 1...6) so white shows under the iris.
func eyeOpen(_ c: inout Cv, dx: Int, rows: [Int?], whiteBelow: Bool = false) {
    for (ex, _) in eyes {
        for rel in 0...7 { c[ex + rel, 25] = whiteAt(ex, rel, 25); c[ex + rel, 26] = whiteAt(ex, rel, 26)
            c[ex + rel, 27] = whiteBelow && (1...6).contains(rel) ? white : skin }
        for (i, k) in rows.enumerated() { guard let k else { continue }
            for (j, col) in irisRow(ex, k).enumerated() { c[ex + 2 + dx + j, 25 + i] = col } }
    }
}
func eyeLookUpRight(_ c: inout Cv) { eyeOpen(&c, dx: 1, rows: [0, 1, nil], whiteBelow: true) }
// Lid lowered one row: lash at 25, iris bottom half at 26-27. Also the half-blink in-between.
func eyeDown(_ c: inout Cv, dx: Int = 0, only: Int? = nil) {
    for (i, (ex, _)) in eyes.enumerated() where only == nil || only == i {
        for rel in 0...7 {
            c[ex + rel, 25] = base[ex + rel, 24]; c[ex + rel, 24] = skin
            c[ex + rel, 26] = whiteAt(ex, rel, 26); c[ex + rel, 27] = skin
        }
        for (j, col) in irisRow(ex, 1).enumerated() { c[ex + 2 + dx + j, 26] = col }
        for (j, col) in irisRow(ex, 2).enumerated() { c[ex + 2 + dx + j, 27] = col }
    }
}
func eyeClosed(_ c: inout Cv, only: Int? = nil) {
    for (i, (ex, outer)) in eyes.enumerated() where only == nil || only == i {
        for rel in 0...7 { c[ex + rel, 24] = skin; c[ex + rel, 25] = skin; c[ex + rel, 26] = base[ex + rel, 24]; c[ex + rel, 27] = skin }
        c[outer, 25] = skin
    }
}
// Happy closed eye: an upward arch (^).
func eyeHappy(_ c: inout Cv, only: Int? = nil) {
    for (i, (ex, outer)) in eyes.enumerated() where only == nil || only == i {
        for rel in 0...7 { for y in 24...27 { c[ex + rel, y] = skin } }
        c[outer, 25] = skin; c[outer, 26] = skin
        for rel in 2...5 { c[ex + rel, 24] = lash }
        c[ex + 1, 25] = lash; c[ex + 6, 25] = lash; c[ex, 26] = lash; c[ex + 7, 26] = lash
    }
}
// Wide, alarmed: whites open down to row 27, iris shrinks to a 2 x 2 pupil in the middle.
func eyeWide(_ c: inout Cv) {
    for (ex, _) in eyes {
        for rel in 0...7 { c[ex + rel, 25] = whiteAt(ex, rel, 25); c[ex + rel, 26] = whiteAt(ex, rel, 26); c[ex + rel, 27] = (1...6).contains(rel) ? white : skin }
        c[ex + 3, 26] = irisDark; c[ex + 4, 26] = irisDark; c[ex + 3, 27] = irisMid; c[ex + 4, 27] = irisDark
    }
}

// ---- mouth (base: row 35, x 28...33) -----------------------------------------------------------------------
func mouth(_ c: inout Cv, _ px: [(Int, Int, C)]) {
    for y in 34...36 { for x in 27...34 { c[x, y] = skin } }
    for (x, y, col) in px { c[x, y] = col }
}
let mouthSmall: [(Int, Int, C)] = [(29, 35, lipLight), (30, 35, lip), (31, 35, lip), (32, 35, lip)]
let mouthSmile: [(Int, Int, C)] = [(28, 34, lip), (33, 34, lip), (29, 35, mouthIn), (30, 35, mouthIn), (31, 35, mouthIn), (32, 35, mouthIn), (30, 36, lip), (31, 36, lip)]
let mouthSmirk: [(Int, Int, C)] = [(28, 34, lip), (29, 35, lip), (30, 35, lip), (31, 35, lip), (32, 35, lipLight)]
let mouthWorry: [(Int, Int, C)] = [(29, 36, lipLight), (30, 35, lip), (31, 35, lip), (32, 36, lipLight)]

// ---- layers ------------------------------------------------------------------------------------------------
// Head = rows 0...39, body = rows 40...60. headDy moves the head; hairDy moves only the hair cap
// (rows 0...12: -1 stretches it up, +1 squashes it down) so the hair settles a frame after the head.
// bodyDy moves the whole sprite; the hoodie bottom refills from row 60 (rows 57...60 are identical).
let hairSplit = 12
func compose(_ face: Cv, headDy: Int = 0, hairDy: Int = 0, bodyDy: Int = 0) -> Cv {
    var head = Cv()
    for y in 0...39 { for x in 0..<N {
        var sy = y
        if y <= hairSplit { sy = hairDy < 0 ? y + 1 : (hairDy > 0 ? y - 1 : y) }
        head[x, y] = sy < 0 ? clear : face[x, sy]
    } }
    var out = Cv()
    for y in 40..<N { for x in 0..<N { out[x, y] = face[x, y] } }
    if headDy < 0 { for x in 20...41 { out[x, 39] = face[x, 40] } }   // neck gap: the collar and neck from row 40
    for y in 0...39 { for x in 0..<N where head[x, y].a > 0 { out[x, y + headDy] = head[x, y] } }
    if bodyDy == 0 { return out }
    var moved = Cv()
    for y in 0..<N { for x in 0..<N { let sy = min(y - bodyDy, N - 1); moved[x, y] = sy < 0 ? clear : out[x, sy] } }
    return moved
}

// ---- effects (screen space; must stay inside the Touch Bar crop x 6...53, y 0...47) -----------------------
func fx(_ c: inout Cv, _ x: Int, _ y: Int, _ col: C) {
    precondition((6...53).contains(x) && (0...47).contains(y), "effect pixel \(x),\(y) outside the Touch Bar crop")
    c[x, y] = col
}
func dot(_ c: inout Cv, _ x: Int, _ y: Int, _ s: Int, _ col: C) { for i in 0..<s { for j in 0..<s { fx(&c, x + i, y + j, col) } } }

// ---- output ------------------------------------------------------------------------------------------------
func png(_ c: Cv, _ url: URL) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: N * 4, bitsPerPixel: 32)!
    let d = rep.bitmapData!
    for i in 0..<(N * N) { let p = c.px[i]; d[i * 4] = p.r; d[i * 4 + 1] = p.g; d[i * 4 + 2] = p.b; d[i * 4 + 3] = p.a }
    try! rep.representation(using: .png, properties: [:])!.write(to: url)
}
func save(_ action: String, loop: Bool, notes: String, _ frames: [(Cv, Int)]) {
    let dir = root.appendingPathComponent("anim/\(action)")
    let fm = FileManager.default
    try? fm.createDirectory(at: dir, withIntermediateDirectories: true)
    for f in (try? fm.contentsOfDirectory(atPath: dir.path)) ?? [] where f.hasPrefix("frame-") { try? fm.removeItem(at: dir.appendingPathComponent(f)) }
    var list: [[String: Any]] = []
    for (i, (c, ms)) in frames.enumerated() {
        let name = String(format: "frame-%02d.png", i)
        png(c, dir.appendingPathComponent(name)); list.append(["file": name, "ms": ms])
    }
    let json: [String: Any] = ["action": action, "loop": loop, "frames": list, "notes": notes]
    try! JSONSerialization.data(withJSONObject: json, options: [.prettyPrinted, .sortedKeys]).write(to: dir.appendingPathComponent("anim.json"))
    print(action, frames.count, "frames", frames.map { $0.1 }.reduce(0, +), "ms")
}
func face(_ edit: (inout Cv) -> Void) -> Cv { var c = base; edit(&c); return c }

// ---- working (loop) ----------------------------------------------------------------------------------------
do {
    // Reading a line: the iris steps left to right while the head nods twice; then a blink and the eyes go back.
    func f(_ dx: Int, _ head: Int, _ hair: Int, closed: Bool = false) -> Cv {
        compose(face { closed ? eyeClosed(&$0) : eyeDown(&$0, dx: dx) }, headDy: head, hairDy: hair)
    }
    save("working", loop: true, notes: "Eyes down, reading left to right; two 1 px head nods with the hair settling a frame late; one blink per loop.", [
        (f(-1, 0, 0), 220), (f(-1, 1, -1), 90), (f(-1, 1, 0), 180), (f(0, 0, 1), 90), (f(0, 0, 0), 220),
        (f(1, 1, -1), 90), (f(1, 1, 0), 180), (f(1, 0, 1), 90), (f(1, 0, 0), 260),
        (f(0, 0, 0, closed: true), 110),   // loops back to frame 0: eyes return to the line start
    ])
}

// ---- alert (one shot) --------------------------------------------------------------------------------------
do {
    let wide = face { eyeWide(&$0); mouth(&$0, mouthWorry) }
    let wideFlat = face { eyeWide(&$0) }
    // Sweat drop (3 x 3, point up, catch-light top left) slides down beside the right temple on an arc,
    // speeding up as it goes (ease in), then shrinks away.
    func drop(_ c: inout Cv, _ x: Int, _ y: Int, size: Int) {
        switch size {
        case 1: fx(&c, x + 1, y + 1, blue); fx(&c, x + 1, y + 2, blue)
        default:
            fx(&c, x + 1, y, blue)
            fx(&c, x, y + 1, whiteHi); fx(&c, x + 1, y + 1, blue); fx(&c, x + 2, y + 1, blue)
            fx(&c, x, y + 2, blue); fx(&c, x + 1, y + 2, blue); fx(&c, x + 2, y + 2, blue)
        }
    }
    func with(_ f: Cv, head: Int = 0, hair: Int = 0, _ d: (Int, Int, Int)?) -> Cv {
        var c = compose(f, headDy: head, hairDy: hair)
        if let d { drop(&c, d.0, d.1, size: d.2) }
        return c
    }
    save("alert", loop: false, notes: "Eyes snap wide with small pupils and white above them and a 1 px startle, a sweat drop forms at the right temple and slides down beside the face on an arc, then the face settles.", [
        (with(wide, head: -1, hair: 1, nil), 70),            // startle: head up, hair lags
        (with(wide, hair: -1, nil), 80),                      // head back, hair follows through
        (with(wide, (45, 16, 1)), 140),                       // drop forms at the temple
        (with(wide, (45, 16, 3)), 300),                       // hold
        (with(wide, (46, 18, 3)), 120),                       // slides, speeding up on an arc
        (with(wide, (47, 21, 3)), 100),
        (with(wide, (48, 25, 3)), 90),
        (with(wide, (48, 30, 3)), 80),
        (with(wide, (47, 34, 1)), 80),                        // thins out and is gone
        (with(wideFlat, nil), 260),
        (compose(face { eyeDown(&$0) }), 80),                 // settle through a half-lid
        (base, 220),
    ])
}
