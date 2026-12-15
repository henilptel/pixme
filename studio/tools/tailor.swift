import Cocoa
// Tailor: hand-built pixel clothing for the 61 x 61 pixel-me sprite, made like the original art:
//  - one light source (top left), 5-tone ramps with hue shifting (shadows cooler, highlights warmer)
//  - selective outlines (a darker shade of the cloth, not black), soft folds, no pillow shading
//  - collars, lapels, plackets and seams drawn as small hand-made pixel patches
// Usage: swift tailor.swift <sprites/me-native-transparent.png> <out dir> [zoom.png]
let src = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!, out = CommandLine.arguments[2]
let N = 61, CX = 30
struct P { var r, g, b, a: CGFloat }
let clear = P(r: 0, g: 0, b: 0, a: 0)
func hex(_ h: UInt32) -> P { P(r: CGFloat(h >> 16 & 255) / 255, g: CGFloat(h >> 8 & 255) / 255, b: CGFloat(h & 255) / 255, a: 1) }
var head = [[P]](repeating: [P](repeating: clear, count: N), count: N)
for y in 0..<N { for x in 0..<N { let c = src.colorAt(x: x, y: y)!.usingColorSpace(.deviceRGB)!; head[y][x] = P(r: c.redComponent, g: c.greenComponent, b: c.blueComponent, a: c.alphaComponent) } }
// Skin ramp taken from the original face (light, base, shade, line)
let SK = [hex(0xF6EEE6), hex(0xEDE2D7), hex(0xD9C6BA), hex(0xB59A8E), hex(0x5A3B33)]

// ---- body form ------------------------------------------------------------------------------------------
// Silhouette of neck + shoulders (rows 42...60): for each row the left and right edge of the clothed body.
// Shoulders slope from the neck to row 52, then the upper arms go almost straight down.
// half-widths per row from 44 down: a smooth trapezius curve into round shoulders, then the upper arms
let halfWidth: [Int: Int] = [44: 7, 45: 10, 46: 13, 47: 16, 48: 18, 49: 20, 50: 22, 51: 23, 52: 24, 53: 25, 54: 26, 55: 26, 56: 27, 57: 27, 58: 27, 59: 28, 60: 28]
func edges(_ y: Int) -> (Int, Int) { let hw = halfWidth[y] ?? 0; return (CX - hw, CX + hw) }
let neckL = CX - 5, neckR = CX + 5      // neck: x 25...35
// tone 0 highlight ... 3 shadow, 4 outline. Light from the top left.
func tone(_ x: Int, _ y: Int) -> Int {
    let (l, r) = edges(y)
    if x == l || x == r || y == 60 { return 4 }
    let dl = x - l, dr = r - x
    let (pl, pr) = edges(y - 1)
    let topEdge = y == 44 || x < pl + 1 || x > pr - 1                // first pixel row under the slope
    if topEdge { return x < CX ? 0 : 2 }                            // left shoulder lit, right one in shade
    if x < CX && dl <= 1 && y < 54 { return 0 }
    if dr <= 1 { return 3 }                                          // right side turns away from the light
    if dr <= 3 && y > 50 { return 2 }
    if (x == CX - 19 || x == CX + 19) && y >= 52 { return 3 }        // arm / chest seams
    if x == CX - 18 && y >= 53 { return 0 }                          // light catches the left seam
    if y >= 57 && x > CX - 4 { return 2 }                            // chest turns down into shadow
    return 1
}
// ---- drawing helpers ------------------------------------------------------------------------------------
typealias Ramp = [P]   // 0 highlight, 1 base, 2 mid shadow, 3 shadow, 4 outline
func ramp(_ h: [UInt32]) -> Ramp { h.map(hex) }
struct Canvas { var px: [[P]]
    mutating func set(_ x: Int, _ y: Int, _ c: P) { if x >= 0, y >= 0, x < N, y < N { px[y][x] = c } } }
func baseCanvas() -> Canvas {
    // Rows 0...42 stay exactly as drawn in the original: face, chin outline and the hair ends.
    var c = Canvas(px: head)
    for y in 43..<N { for x in 0..<N { c.px[y][x] = clear } }             // drop the old hoodie
    // The original neck, kept narrow (x 28...33) with its dark outline at x 27 and 34, as in the photo.
    let line = head[43][27]
    for y in 43...49 {
        c.set(27, y, line); c.set(34, y, line)
        for x in 28...33 { c.set(x, y, y == 43 ? SK[2] : (x >= 32 ? SK[2] : SK[1])) }   // shadow under the chin, right side in shade
    }
    return c
}
func cloth(_ c: inout Canvas, _ r: Ramp, from y0: Int = 44) {
    for y in y0..<N { let (l, rr) = edges(y); guard rr > l else { continue }; for x in l...rr { c.set(x, y, r[tone(x, y)]) } }
}
// A pixel patch: rows of characters, '.' = keep, digits = ramp tone, letters = named colours.
func patch(_ c: inout Canvas, _ x0: Int, _ y0: Int, _ rows: [String], _ map: [Character: P]) {
    for (j, row) in rows.enumerated() { for (i, ch) in row.enumerated() where ch != "." { if let p = map[ch] { c.set(x0 + i, y0 + j, p) } } }
}
func rmap(_ r: Ramp, extra: [Character: P] = [:]) -> [Character: P] {
    var m: [Character: P] = ["0": r[0], "1": r[1], "2": r[2], "3": r[3], "4": r[4], "s": SK[1], "t": SK[2], "u": SK[3]]
    for (k, v) in extra { m[k] = v }; return m
}

// ---- garments -------------------------------------------------------------------------------------------
// shared parts
func inBody(_ x: Int, _ y: Int) -> Bool { let (l, r) = edges(y); return r > l && x > l && x < r }
// A pointed shirt collar around the neck: two leaves from the neck sides down to points at (CX -/+ gap, tipY).
func shirtCollar(_ c: inout Canvas, _ r: Ramp, gap: Int = 2, tipY: Int = 48, open: Bool = true) {
    for y in 43...tipY { let k = y - 43
        let outer = 7 - k / 2, inner = max(gap, 5 - k)                     // leaf runs from the neck side to the point
        for side in [-1, 1] where inner <= outer { for d in inner...outer {
            let x = CX + side * d
            let edge = d == outer || y == tipY || d == inner
            c.set(x, y, edge ? r[4] : (side < 0 ? r[0] : r[1])) } }
        if open { for d in 0..<inner where y < tipY { c.set(CX - d, y, y < 46 ? SK[2] : SK[1]); c.set(CX + d, y, y < 46 ? SK[2] : SK[2]) } }
    }
}
let looks: [(String, String, (inout Canvas) -> Void)] = [
  ("oxford", "Light-blue oxford shirt, open collar", { c in
    let shirt = ramp([0xF2F7FD, 0xC3D7EE, 0x9DB9DD, 0x7898C6, 0x4A6390])
    cloth(&c, shirt)
    shirtCollar(&c, ramp([0xFFFFFF, 0xE3ECF7, 0xC3D7EE, 0x9DB9DD, 0x4A6390]))
    for y in 49..<N { c.set(CX, y, shirt[0]); c.set(CX + 1, y, shirt[3]) }                // button placket
    for y in stride(from: 51, to: N, by: 4) { c.set(CX, y, hex(0xFFFFFF)); c.set(CX - 1, y, shirt[3]) }   // buttons
    for x in (CX - 12)...(CX - 7) { c.set(x, 53, shirt[3]) }; for y in 53...56 { c.set(CX - 12, y, shirt[3]); c.set(CX - 7, y, shirt[3]) }  // chest pocket
  }),
  ("blazer", "Navy blazer, white shirt, burgundy tie", { c in
    let navy = ramp([0x56699F, 0x2E3D6E, 0x25335E, 0x1A2549, 0x0D1329])
    let shirt = ramp([0xFFFFFF, 0xF0F1F5, 0xD6D9E2, 0xB7BCCB, 0x7E859A])
    cloth(&c, navy)
    for y in 44..<N {                                                         // the V opening, lapels and notch
        let vw = max(1, 7 - (y - 44) / 2)
        for x in (CX - vw)...(CX + vw) where inBody(x, y) { c.set(x, y, x < CX ? shirt[1] : shirt[2]) }
        for side in [-1, 1] {
            let notch = (y == 48 || y == 49) ? 1 : 0
            for d in (vw + 1)...(vw + 3 + notch) where inBody(CX + side * d, y) {
                let x = CX + side * d
                c.set(x, y, d == vw + 1 ? navy[4] : (side < 0 ? navy[0] : navy[2])) }
            if inBody(CX + side * (vw + 4 + notch), y) { c.set(CX + side * (vw + 4 + notch), y, navy[4]) }
        }
    }
    shirtCollar(&c, shirt, gap: 1, tipY: 47, open: false)
    for y in 45...46 { for x in (CX - 1)...(CX + 1) { c.set(x, y, hex(0x6B1A28)) } }      // tie knot
    for y in 47..<N { let w = y < 50 ? 0 : 1
        for x in (CX - w)...(CX + w) { c.set(x, y, x > CX ? hex(0x6B1A28) : hex(0x962A3E)) }
        if (y - 47) % 3 == 0 { c.set(CX - w, y, hex(0xB8455A)) } }                           // tie stripes
    for x in (CX - 16)...(CX - 12) { c.set(x, 54, shirt[1]) }; c.set(CX - 15, 53, shirt[0]); c.set(CX - 13, 53, shirt[2])  // pocket square
  }),
  ("crew", "Black crew-neck tee", { c in
    let black = ramp([0x4E4E5A, 0x2C2C35, 0x23232B, 0x191920, 0x0A0A0E])
    cloth(&c, black)
    for y in 43...45 { let hw = 6 + (y - 43); for x in (CX - hw)...(CX + hw) where abs(x - CX) >= 4 - (y - 43) {
        c.set(x, y, (abs(x - CX) == hw) ? black[4] : (x % 2 == 0 ? black[0] : black[2])) } }   // ribbed neckband
    for x in (CX - 4)...(CX + 4) { c.set(x, 43, SK[2]) }
  }),
  ("denim", "Denim jacket over a white tee", { c in
    let denim = ramp([0x9CBDE3, 0x5582B6, 0x44709F, 0x335884, 0x1B3152])
    cloth(&c, denim)
    for y in 44...46 { let hw = 5 + (y - 44); for x in (CX - hw)...(CX + hw) { c.set(x, y, abs(x - CX) == hw ? hex(0x9A9AAA) : (y == 44 ? SK[2] : hex(0xF2F2F5))) } }  // white tee neckline
    for y in 43...49 { let k = y - 43; for side in [-1, 1] { let outer = 9 - k / 3, inner = 6 + k / 2
        if inner <= outer { for d in inner...outer { c.set(CX + side * d, y, d == outer || d == inner || y == 49 ? denim[4] : (side < 0 ? hex(0xB3CDEC) : denim[1])) } } } }   // denim collar
    for y in 47..<N { let w = 6 - min(4, (y - 47) / 2); c.set(CX - w, y, denim[4]); c.set(CX + w, y, denim[4]); for x in (CX - w + 1)...(CX + w - 1) { c.set(x, y, hex(0xF2F2F5)) } }  // open front, tee
    let stitch = hex(0xD2AE62)
    for side in [-1, 1] {
        for x in 9...14 { c.set(CX + side * x, 52, stitch) }                                  // yoke seam
        for x in 9...14 { c.set(CX + side * x, 54, denim[4]) }; for y in 54...57 { c.set(CX + side * 9, y, denim[4]); c.set(CX + side * 14, y, denim[4]) }  // pocket flap
        c.set(CX + side * 11, 55, hex(0xE6C27A)); c.set(CX + side * 12, 55, hex(0xB08A44)) }   // copper button
  }),
  ("sweater", "Cream cable-knit sweater over a shirt", { c in
    let cream = ramp([0xFFF8EB, 0xEEE1C7, 0xDBC9A7, 0xC0AB86, 0x8C7757])
    cloth(&c, cream)
    for y in 44...46 { let hw = 6 + (y - 44); for x in (CX - hw)...(CX + hw) {               // ribbed round neck
        c.set(x, y, abs(x - CX) == hw ? cream[4] : (x % 2 == 0 ? cream[2] : cream[1])) } }
    for x in (CX - 4)...(CX + 4) { c.set(x, 44, SK[2]) }
    for side in [-1, 1] { for d in 2...4 { c.set(CX + side * d, 45, hex(0xFFFFFF)); c.set(CX + side * d, 46 - (d == 4 ? 0 : 0), d == 2 ? hex(0xFFFFFF) : cream[2]) } }  // shirt collar points
    for col in [CX - 12, CX - 5, CX + 5, CX + 12] { for y in 48..<N where inBody(col, y) {   // cables: a twisted rope, 3 px wide
        let ph = (y - 48) % 4
        c.set(col - 1, y, ph < 2 ? cream[0] : cream[3]); c.set(col, y, ph == 1 || ph == 3 ? cream[3] : cream[0]); c.set(col + 1, y, ph < 2 ? cream[3] : cream[0]) } }
  }),
  ("bomber", "Olive bomber jacket", { c in
    let olive = ramp([0x93A163, 0x606E3B, 0x4F5A31, 0x3B4525, 0x1E2614])
    cloth(&c, olive)
    for y in 43...46 { let hw = 6 + (y - 43); for x in (CX - hw)...(CX + hw) where abs(x - CX) >= 5 - (y - 43) {
        c.set(x, y, abs(x - CX) == hw ? hex(0x0A0A0A) : (x % 2 == 0 ? hex(0x2A2A2A) : hex(0x161616))) } }   // ribbed collar
    for y in 47..<N { c.set(CX, y, hex(0xBDBDBD)); c.set(CX + 1, y, olive[4]) }; c.set(CX, 47, hex(0xF0F0F0)); c.set(CX, 48, hex(0xF0F0F0))   // zip + pull
    for y in 52...55 { for x in (CX - 23)...(CX - 20) { c.set(x, y, y == 52 || y == 55 || x == CX - 23 || x == CX - 20 ? olive[4] : olive[0]) } }; c.set(CX - 21, 53, hex(0xC8C8C8))  // sleeve pocket
    for side in [-1, 1] { for d in 6...10 { c.set(CX + side * d, 56 + (d - 6) / 3, olive[3]) } }                  // slash pockets
  }),
]
func write(_ name: String, _ c: Canvas) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let p = c.px[y][x]; rep.setColor(NSColor(deviceRed: p.r, green: p.g, blue: p.b, alpha: p.a), atX: x, y: y) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/tailor-\(name).png"))
}
// Clothes are drawn on their own layer and then lowered by DY rows, so the neck shows under the chin as in the photo.
let DY = 2
for (k, _, make) in looks {
    var layer = Canvas(px: [[P]](repeating: [P](repeating: clear, count: N), count: N)); make(&layer)
    var c = baseCanvas()
    for y in 43..<N { for x in 0..<N { let src = y - DY; if src >= 43, layer.px[src][x].a > 0.5 { c.px[y][x] = layer.px[src][x] } } }
    write(k, c)
}
print(looks.map { "\($0.0)|\($0.1)" }.joined(separator: "\n"))
