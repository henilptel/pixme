import Cocoa
// anim-work: more "working" loops for the pixel-me sprite (anim/idle/frame-00.png, 61 x 61; rules in anim/SPEC.md).
//   working-typing    MacBook lid from behind with a lit apple, screen glow, eyes on the screen, shoulders alternate with the keys
//   working-coding    "</>" and "{}" are typed in the top corners, the eyes glance up at each, then they fade
//   working-building  a progress bar fills in chunks, stalls, completes with a flash and a small nod, then resets
//   working-reviewing three list items at the left get ticked one by one, then an approving nod and the list clears
// anim/working (reading) is made by tools/anim-fx.swift and is not touched here.
// Layers as in anim-head.swift: head = rows 0...39 plus jaw (row 40) and chin (row 41); the hair crown (rows 0...8)
// follows the head a frame late. Every colour is read from the base sprite, plus one accent per loop.
// Usage: swift tools/anim-work.swift          (writes anim/working-<type>/frame-NN.png + anim.json)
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
let used = Set(base.joined())
func pal(_ hex: UInt32) -> UInt32 {   // a colour the sprite already uses; fails loudly if the base changes
    let c = hex << 8 | 255; precondition(used.contains(c), "colour \(String(hex, radix: 16)) is not in the sprite"); return c }
func accent(_ hex: UInt32) -> UInt32 { hex << 8 | 255 }
let skin = pal(0xF0E6DD), lip = pal(0x988174)
let white25 = pal(0xD1D2D1), white26 = pal(0xF5F8F8)
let silverHi = pal(0xD6D6D6), silver = pal(0xBBBBBB), greyMid = pal(0x727272), greyDim = pal(0x4F4F4F), outline = pal(0x101B1C)
let glyphFade = [white26, silver, greyMid]   // fresh, cooling, almost gone

// ---- face ---------------------------------------------------------------------------------------------------
// Eyes: 9 columns from the outer corner (i = 0) to the inner corner (i = 8), rows 23...27; left x = 19 + i,
// right x = 42 - i (same tables as anim-face.swift, so blinks match idle).  's' skin  'L' that column's lash pixel
let lids: [String: [String]] = [
    "half":   [".........", "sssssssss", ".LLLLLLLL", ".........", "........."],   // lid down 1 row: looking down
    "closed": [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"],
]
enum Eye { case open, up, down, closed }
let irisX = [22, 36]   // 4 x 3 iris block, rows 25...27
func drawEyes(_ f: inout Img, _ eye: Eye, dx: Int) {
    if dx != 0 || eye == .up {
        for ix in irisX {
            for y in 25...27 { for x in ix..<(ix + 4) { f[y][x] = y == 25 ? white25 : y == 26 ? white26 : skin } }
            // looking up: the iris keeps its top two rows and white shows under it (row 27)
            for i in 0..<4 { for k in 0..<(eye == .up ? 2 : 3) { f[25 + k][ix + i + dx] = base[25 + k][ix + i] } }
            if eye == .up { for x in (ix - 1 + dx)...(ix + 4 + dx) { f[27][x] = white26 } }
        }
    }
    guard let p = eye == .down ? lids["half"] : eye == .closed ? lids["closed"] : nil else { return }
    for (r, row) in p.enumerated() { let y = 23 + r
        for (i, ch) in row.enumerated() { for x in [19 + i, 42 - i] {
            if ch == "s" { f[y][x] = skin } else if ch == "L" { f[y][x] = base[24][x < 31 ? max(x, 20) : min(x, 41)] }
        } } }
}
// Mouth rows 33...36, x 27...34 (anim-face.swift tables).  's' skin  'S' lip
let mouths: [String: [String]] = [
    "flat": ["........", "........", "........", "........"],
    "press": ["........", "........", ".sSSSSs.", "........"],   // concentrating: 2 px narrower
    "smile": ["........", ".S....S.", ".sSSSSs.", "........"],   // corners up 1
]
func drawMouth(_ f: inout Img, _ m: String) {
    for (r, row) in mouths[m]!.enumerated() { for (i, ch) in row.enumerated() {
        if ch == "s" { f[33 + r][27 + i] = skin } else if ch == "S" { f[33 + r][27 + i] = lip } } }
}

// ---- layers (anim-head.swift) -----------------------------------------------------------------------------------
func isHead(_ x: Int, _ y: Int) -> Bool { y <= 39 || (y == 40 && (26...36).contains(x)) || (y == 41 && (28...33).contains(x)) }
var body = base
for y in 0...41 { for x in 0..<N where isHead(x, y) { body[y][x] = 0 } }
for y in 38...41 { for x in 25...36 where body[y][x] == 0 { body[y][x] = base[42][x] } }   // neck behind the head

struct Pose {
    var ms: Int, hx = 0, hy = 0, by = 0, eye = Eye.open, dx = 0, mouth = "flat"
    var shoulder = 0                       // typing: -1 left shoulder dips 1 px, +1 right shoulder dips
    var fx: (inout Img) -> Void = { _ in }
}
func fxPut(_ o: inout Img, _ x: Int, _ y: Int, _ c: UInt32) {
    precondition((6...53).contains(x) && (0...47).contains(y), "effect pixel \(x),\(y) is outside the Touch Bar crop")
    o[y][x] = c
}
func render(_ p: Pose, hair: (Int, Int)) -> Img {
    var o = Img(repeating: [UInt32](repeating: 0, count: N), count: N)
    for y in 0..<N { let sy = min(N - 1, y - p.by); if sy >= 0 { o[y] = body[sy] } }
    if p.shoulder != 0 {   // the shoulder strip outside the lid drops 1 px: an arm reaching for a key
        let xs = p.shoulder < 0 ? Array(0...17) : Array(44..<N)
        for x in xs { for y in stride(from: N - 1, through: 41, by: -1) { o[y][x] = o[y - 1][x] } }
    }
    var f = base; drawEyes(&f, p.eye, dx: p.dx); drawMouth(&f, p.mouth)
    func put(_ sy: Int, _ dx: Int, _ dy: Int, to ty: Int? = nil) {
        for x in 0..<N where isHead(x, sy) && f[sy][x] != 0 {
            let tx = x + dx, t = ty ?? sy + dy; if tx >= 0, tx < N, t >= 0, t < N { o[t][tx] = f[sy][x] } }
    }
    for sy in 9...41 { put(sy, p.hx, p.hy) }
    for sy in 0...8 { put(sy, hair.0, hair.1) }
    if hair.1 < p.hy { for t in (9 + hair.1)..<(9 + p.hy) { put(8, hair.0, 0, to: t) } }   // stretch gap
    p.fx(&o)
    return o
}

// Identical frames share one file; files are numbered in order of first use.
func write(_ name: String, _ poses: [Pose], _ notes: String) {
    let dir = root + "/anim/" + name
    try? FileManager.default.removeItem(atPath: dir)
    try! FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
    var prev = (poses.last!.hx, poses.last!.hy), files: [Img] = [], list: [String] = []
    for p in poses {
        let hair = (max(p.hx - 1, min(p.hx + 1, prev.0)), max(p.hy - 1, min(p.hy + 1, prev.1)))
        let img = render(p, hair: hair); prev = (p.hx, p.hy)
        var i = files.firstIndex(of: img) ?? -1
        if i < 0 { i = files.count; files.append(img); save(img, dir + String(format: "/frame-%02d.png", i)) }
        list.append(String(format: "    {\"file\": \"frame-%02d.png\", \"ms\": %d}", i, p.ms))
    }
    let blinks = poses.filter { $0.eye == .closed }.count
    precondition(blinks >= 1 && blinks <= 2, "\(name): one blink per loop")
    let json = "{\n  \"action\": \"\(name)\",\n  \"loop\": true,\n  \"frames\": [\n\(list.joined(separator: ",\n"))\n  ],\n  \"notes\": \"\(notes)\"\n}\n"
    try! json.write(toFile: dir + "/anim.json", atomically: true, encoding: .utf8)
    print(name, poses.count, "frames,", files.count, "files,", poses.map(\.ms).reduce(0, +), "ms")
}

// 3 x 5 glyphs for the code effects
let glyphs: [Character: [String]] = [
    "<": ["..#", ".#.", "#..", ".#.", "..#"], ">": ["#..", ".#.", "..#", ".#.", "#.."], "/": ["..#", "..#", ".#.", "#..", "#.."],
    "{": [".##", ".#.", "#..", ".#.", ".##"], "}": ["##.", ".#.", "..#", ".#.", "##."],
]
func glyph(_ o: inout Img, _ ch: Character, _ x: Int, _ y: Int, _ c: UInt32) {
    for (j, row) in glyphs[ch]!.enumerated() { for (i, b) in row.enumerated() where b == "#" { fxPut(&o, x + i, y + j, c) } }
}
func dissolve(_ o: inout Img, _ xs: ClosedRange<Int>, _ ys: ClosedRange<Int>, keep: [UInt32: UInt32] = [:]) {   // checker fade-out
    for y in ys { for x in xs where (x + y) % 2 == 0 { o[y][x] = keep[o[y][x]] ?? o[y][x] } }
}

// ---- typing -------------------------------------------------------------------------------------------------------
do {
    let glow = accent(0x8FD3FF)   // accent: cool screen light
    // MacBook lid from behind (the screen faces him): x 17...44, top edge row 41 with the corners cut 1 px, a dark
    // hinge line on row 47 (the last row the bar shows), then the back edge of the base (rows 48...50, full view only).
    // Light from the top left: bright top edge and left side, darker right side and lower-right corner.
    // The screen's cool glow spills over the top edge onto his chin and collar (row 40).
    // Logo: a hand-drawn 6 x 5 pixel apple (leaf over the stem notch, round body, a 1 px bite on the right), lit white
    // like a backlit lid; it reads better at 30 x 30 than a darker silver mark, which turns into a grey smudge.
    let logo = white26
    let apple = ["...#..", ".##.##", "#####.", "#####.", ".####."]
    func lid(_ o: inout Img) {
        for y in 41...46 { for x in 17...44 where !(y == 41 && (x == 17 || x == 44)) {
            o[y][x] = y == 41 || x == 17 ? silverHi : x == 44 || (y == 46 && x >= 38) ? greyMid : silver } }
        for x in 17...44 { o[47][x] = outline }                                   // hinge
        for y in 48...50 { for x in 16...45 { o[y][x] = y == 50 ? outline : y == 48 && x > 16 ? silverHi : silver } }
        for x in 20...41 { o[40][x] = glow }
        let x0 = 31 - apple[0].count / 2
        for (j, row) in apple.enumerated() { for (i, b) in row.enumerated() where b == "#" { o[42 + j][x0 + i] = logo } }
    }
    var poses: [Pose] = []
    func key(_ ms: Int, _ s: Int, dx: Int, hy: Int = 0, eye: Eye = .down, mouth: String = "flat") {
        poses.append(Pose(ms: ms, hy: hy, eye: eye, dx: dx, mouth: mouth, shoulder: s, fx: lid))
    }
    // burst 1: the caret runs right, the eyes follow it, the head dips once on the busiest keys
    key(110, -1, dx: -1); key(90, 1, dx: -1); key(100, -1, dx: 0); key(90, 1, dx: 0, hy: 1)
    key(100, -1, dx: 0, hy: 1); key(90, 1, dx: 1); key(100, -1, dx: 1); key(90, 1, dx: 1)
    key(360, 0, dx: 1)                                       // pause: read the line back
    key(80, 0, dx: 0, eye: .closed); key(70, 0, dx: 0)       // blink, eyes return to the line start
    key(200, 0, dx: -1, mouth: "press")
    // burst 2: shorter, lips pressed, then a longer think before the loop starts again
    key(100, 1, dx: -1, mouth: "press"); key(90, -1, dx: 0, mouth: "press"); key(100, 1, dx: 0, mouth: "press"); key(90, -1, dx: 1, mouth: "press")
    key(420, 0, dx: 1, mouth: "press"); key(90, 0, dx: 0)
    write("working-typing", poses, "Typing on a MacBook seen from behind: silver lid with a lit apple, the screen glow on his chin, eyes down following the caret, shoulders alternate with the keys, the head dips once, a blink and a pause between two bursts.")
}

// ---- coding -------------------------------------------------------------------------------------------------------
do {
    let caretC = accent(0x3FB950)   // accent: editor green caret
    // "</>" at the top left (x 6...16), "{}" at the top right (x 45...51), rows 1...5, clear of the hair.
    let left: [(Character, Int)] = [("<", 6), ("/", 10), (">", 14)], right: [(Character, Int)] = [("{", 45), ("}", 49)]
    // state: how many glyphs are typed (n), fade step (0 fresh ... 3 gone), caret at the next slot
    func code(_ l: Int, _ lf: Int, _ r: Int, _ rf: Int, caret: Int? = nil) -> (inout Img) -> Void {
        return { o in
            if lf < 3 { for (ch, x) in left.prefix(l) { glyph(&o, ch, x, 1, glyphFade[lf]) } }
            if rf < 3 { for (ch, x) in right.prefix(r) { glyph(&o, ch, x, 1, glyphFade[rf]) } }
            if let c = caret { for y in 1...5 { fxPut(&o, c, y, caretC) } }
        }
    }
    let poses: [Pose] = [
        Pose(ms: 220, eye: .down, dx: -1, fx: code(0, 0, 0, 3, caret: 6)),     // typing, caret waiting at the top left
        Pose(ms: 130, eye: .down, dx: -1, fx: code(1, 0, 0, 3, caret: 10)),
        Pose(ms: 130, eye: .down, dx: -1, fx: code(2, 0, 0, 3, caret: 14)),
        Pose(ms: 150, eye: .down, dx: -1, fx: code(3, 0, 0, 3)),
        Pose(ms: 70, eye: .open, dx: -1, fx: code(3, 0, 0, 3)),                // glance up at it: eyes first...
        Pose(ms: 520, hy: -1, eye: .up, dx: -2, fx: code(3, 0, 0, 3)),         // ...then the chin lifts 1 px
        Pose(ms: 90, eye: .open, dx: 0, fx: code(3, 1, 0, 3)),
        Pose(ms: 160, eye: .down, dx: 1, fx: code(3, 1, 0, 3, caret: 45)),     // back to work; the left one cools
        Pose(ms: 130, eye: .down, dx: 1, fx: code(3, 2, 1, 0, caret: 49)),
        Pose(ms: 150, eye: .down, dx: 1, fx: code(3, 3, 2, 0)),
        Pose(ms: 70, eye: .open, dx: 1, fx: code(0, 3, 2, 0)),
        Pose(ms: 240, hy: -1, eye: .up, dx: 2, fx: code(0, 3, 2, 0)),
        Pose(ms: 90, hy: -1, eye: .closed, fx: code(0, 3, 2, 0)),             // blink while looking up
        Pose(ms: 200, hy: -1, eye: .up, dx: 2, fx: code(0, 3, 2, 0)),
        Pose(ms: 90, eye: .open, dx: 0, fx: code(0, 3, 2, 1)),
        Pose(ms: 140, eye: .down, dx: -1, fx: code(0, 3, 2, 2)),
    ]
    write("working-coding", poses, "Coding: a green caret types </> at the top left, the eyes and chin lift to it, then {} at the top right; each glance holds, one blink, and the code cools from white to grey and fades.")
}

// ---- building ------------------------------------------------------------------------------------------------------
do {
    let fillC = accent(0x3FB950)   // accent: build green
    // Bar over the chest: outline x 15...46, rows 43...47; inside x 16...45 (30 px), rows 44...46.
    func bar(_ n: Int, flash: Bool = false, lead: Bool = true) -> (inout Img) -> Void {
        return { o in
            for y in 43...47 { for x in 15...46 {
                let edge = y == 43 || y == 47 || x == 15 || x == 46
                fxPut(&o, x, y, edge ? (y == 43 || x == 15 ? silver : greyMid) : outline) } }
            for y in 44...46 { for x in 16..<(16 + n) {
                fxPut(&o, x, y, flash ? white26 : (lead && n < 30 && x == 15 + n) ? white26 : fillC) } }
        }
    }
    // eyes follow the bar's leading edge: x 16...45 -> iris -1, 0, +1
    func look(_ n: Int) -> Int { n < 10 ? -1 : n < 21 ? 0 : 1 }
    var poses: [Pose] = []
    for (n, ms) in [(0, 260), (3, 110), (7, 110), (10, 140), (12, 160)] { poses.append(Pose(ms: ms, eye: .down, dx: look(n), fx: bar(n))) }
    // stall: lips press, a glance up at the viewer (is it stuck?), a blink, back down
    poses += [Pose(ms: 380, eye: .down, dx: 0, mouth: "press", fx: bar(12, lead: false)),
              Pose(ms: 320, eye: .open, dx: 0, mouth: "press", fx: bar(12, lead: false)),
              Pose(ms: 80, eye: .closed, mouth: "press", fx: bar(12, lead: false)),
              Pose(ms: 120, eye: .down, dx: 0, mouth: "press", fx: bar(13))]
    for (n, ms) in [(18, 90), (23, 90), (27, 110), (29, 160)] { poses.append(Pose(ms: ms, eye: .down, dx: look(n), fx: bar(n))) }
    // done: white flash, smile, a small 1 px nod, then the bar empties for the next build
    poses += [Pose(ms: 70, eye: .open, dx: 0, mouth: "smile", fx: bar(30, flash: true)),
              Pose(ms: 110, hy: 1, eye: .open, mouth: "smile", fx: bar(30)),
              Pose(ms: 420, eye: .open, mouth: "smile", fx: bar(30)),
              Pose(ms: 160, eye: .down, dx: -1, fx: bar(0))]
    write("working-building", poses, "Waiting on a build: a green bar fills in chunks while the eyes follow its edge, stalls (lips press, a glance up, a blink), finishes with a white flash, a smile and a 1 px nod, then empties.")
}

// ---- reviewing -----------------------------------------------------------------------------------------------------
do {
    let tickC = accent(0x3FB950)   // accent: approve green
    // Three items at the left of the face: a 3 x 3 box (x 6...8) and a text line (x 10...) on its middle row.
    let items: [(y: Int, len: Int)] = [(28, 3), (32, 6), (36, 5)]
    let tick = ["..#", "#.#", ".#."]
    // shown: items drawn; ticked: items ticked; pop: the next tick as a 1 px dot; fade: 1 = checker dissolve
    func list(_ shown: Int, _ ticked: Int, pop: Bool = false, fade: Int = 0) -> (inout Img) -> Void {
        return { o in
            if fade >= 2 { return }
            for (k, it) in items.prefix(shown).enumerated() {
                if k < ticked {
                    for (j, row) in tick.enumerated() { for (i, b) in row.enumerated() where b == "#" { fxPut(&o, 6 + i, it.y + j, tickC) } }
                } else if pop && k == ticked { fxPut(&o, 7, it.y + 1, tickC); for i in [0, 2] { fxPut(&o, 6 + i, it.y, greyDim); fxPut(&o, 6 + i, it.y + 2, greyDim) } }
                else { for j in 0...2 { for i in 0...2 where !(i == 1 && j == 1) { fxPut(&o, 6 + i, it.y + j, greyMid) } } }
                for x in 10..<(10 + it.len) { fxPut(&o, x, it.y + 1, silver) }
            }
            if fade == 1 { for y in 28...38 { for x in 6...15 where (x + y) % 2 == 0 { o[y][x] = base[y][x] } } }
        }
    }
    var poses: [Pose] = [
        Pose(ms: 70, eye: .open, dx: -1, fx: list(1, 0)),          // the list writes in, top to bottom
        Pose(ms: 70, eye: .open, dx: -2, fx: list(2, 0)),
        Pose(ms: 120, hx: -1, eye: .open, dx: -2, fx: list(3, 0)), // the head leans toward it
    ]
    for k in 0..<3 {
        let hy = k == 2 ? 1 : 0                                    // the chin drops for the last item
        poses += [Pose(ms: 260, hx: -1, hy: hy, eye: .down, dx: -2, fx: list(3, k)),   // read the item
                  Pose(ms: 60, hx: -1, hy: hy, eye: .down, dx: -2, fx: list(3, k, pop: true)),
                  Pose(ms: 160, hx: -1, hy: hy, eye: .down, dx: -1, fx: list(3, k + 1))]  // ticked; eyes run along the line
    }
    poses += [
        Pose(ms: 100, eye: .open, dx: 0, fx: list(3, 3)),          // back to centre
        Pose(ms: 110, hy: 1, eye: .open, mouth: "smile", fx: list(3, 3)),   // approving nod
        Pose(ms: 380, eye: .open, mouth: "smile", fx: list(3, 3)),
        Pose(ms: 80, eye: .closed, mouth: "smile", fx: list(3, 3)),
        Pose(ms: 220, eye: .open, mouth: "smile", fx: list(3, 3)),
        Pose(ms: 90, eye: .open, fx: list(3, 3, fade: 1)),         // the list clears
        Pose(ms: 380, eye: .open, fx: list(0, 0)),
    ]
    write("working-reviewing", poses, "Reviewing: a three-item list writes in at the left, the head leans and the eyes read each item down the list while a green tick pops in, then a smiling 1 px nod, a blink, and the list clears.")
}
