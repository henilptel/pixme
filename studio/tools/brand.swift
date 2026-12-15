import Cocoa
// Brand looks (Claude, Clawd, GitHub) built with the Tailor method: hand-built pixel clothing for the 61 x 61 pixel-me sprite, made like the original art:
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
// ---- motifs (pixel prints) ----------------------------------------------------------------------------
func motif(_ c: inout Canvas, _ x0: Int, _ y0: Int, _ rows: [String], _ map: [Character: P]) { patch(&c, x0, y0, rows, map) }
let spark = ["...o...", ".o.o.o.", "..ooo..", "ooooooo", "..ooo..", ".o.o.o.", "...o..."]
let clawdArt = [".oooooooooooo.", ".oo.oooooo.oo.", ".oo.oooooo.oo.", "oooooooooooooo", "oooooooooooooo", ".oooooooooooo.", ".o.o......o.o.", ".o.o......o.o."]
let octocat = [".o.....o.", ".oo...oo.", ".ooooooo.", "ooooooooo", "oo.ooo.oo", "ooooooooo", ".ooooooo.", "..o.o.o..", ".o..o..o."]
let orange = hex(0xD97757), orangeHi = hex(0xEE9A78), orangeLo = hex(0xB0552F)
let ghGreens = [hex(0x161B22), hex(0x0E4429), hex(0x006D32), hex(0x26A641), hex(0x39D353)]
// sweatshirt / tee shapes reuse cloth(); neck finishes:
func crewNeck(_ c: inout Canvas, _ r: Ramp) {
    for y in 44...46 { let hw = 6 + (y - 44); for x in (CX - hw)...(CX + hw) {
        c.set(x, y, abs(x - CX) == hw ? r[4] : (x % 2 == 0 ? r[0] : r[2])) } }
    for x in (CX - 4)...(CX + 4) { c.set(x, 44, SK[2]) }
}
func hood(_ c: inout Canvas, _ r: Ramp) {   // a hood lying around the neck, open in a V
    for y in 43...50 { let hw = 9 - max(0, y - 46) / 2; let open = max(0, 4 - (y - 43))
        for x in (CX - hw)...(CX + hw) where abs(x - CX) >= open {
            let ring = abs(x - CX) >= hw - 2
            c.set(x, y, abs(x - CX) == hw || abs(x - CX) == open ? r[4] : (ring ? (x < CX ? r[0] : r[2]) : r[3])) } }
}
typealias Hat = (inout Canvas) -> Void
// half-width of a hat crown at row y: a circle that sits on the head (centre row 19, radius 19)
func dome(_ y: Int) -> Int { Int((361.0 - pow(Double(y - 19), 2)).squareRoot().rounded()) }
let looks: [(String, String, (inout Canvas) -> Void, Hat?)] = [
  ("thinking", "Claude 'thinking' cap + black tee", { c in
      let black = ramp([0x4E4E5A, 0x2C2C35, 0x23232B, 0x191920, 0x0A0A0E]); cloth(&c, black); crewNeck(&c, black) },
   { c in let cap = ramp([0xFBF4E6, 0xE9DCC3, 0xD5C5A6, 0xB8A584, 0x7C6A4C])
      for y in 1...12 { let hw = dome(y); for x in (CX - hw)...(CX + hw) {                         // round crown that follows the head
          let e = abs(x - CX) >= hw - 0 || y == 1
          let k = e ? 4 : (x < CX - hw / 2 ? 0 : (x > CX + hw / 2 ? 2 : 1))
          c.set(x, y, cap[(y == 2 && !e) ? 0 : k]) } }
      for x in (CX - 1)...(CX + 1) { c.set(x, 1, cap[3]) }                                         // top button
      for y in 2...12 where y % 3 != 0 { c.set(CX - 6, y, cap[2]); c.set(CX + 6, y, cap[3]) }         // panel seams
      for x in (CX - 19)...(CX + 19) { let curve = abs(x - CX) > 14 ? 1 : 0                           // brim, curved, darker underneath
          c.set(x, 13 - curve, cap[1]); c.set(x, 14 - curve, cap[3]); c.set(x, 15 - curve, cap[4]) }
      for (i, x) in ((CX - 5)...(CX + 5)).enumerated() { c.set(x, 8, i % 3 == 2 ? cap[1] : orange); if i % 4 == 1 { c.set(x, 7, orange) } }   // "thinking", embroidered
   }),
  ("spark", "Claude-orange sweatshirt with the spark", { c in
      let o = ramp([0xF4A27F, 0xD97757, 0xC66A48, 0xA9543A, 0x6A2E1E]); cloth(&c, o); crewNeck(&c, o)
      motif(&c, CX - 3, 49, spark, ["o": hex(0xFFF4EC)]) }, nil),
  ("clawd-tee", "Black tee with a Clawd print", { c in
      let black = ramp([0x4E4E5A, 0x2C2C35, 0x23232B, 0x191920, 0x0A0A0E]); cloth(&c, black); crewNeck(&c, black)
      motif(&c, CX - 7, 49, clawdArt, ["o": orange]) }, nil),
  ("clawd-beanie", "Clawd beanie + cream sweatshirt", { c in
      let cream = ramp([0xFFF8EB, 0xEEE1C7, 0xDBC9A7, 0xC0AB86, 0x8C7757]); cloth(&c, cream); crewNeck(&c, cream)
      motif(&c, CX - 3, 50, spark, ["o": orange]) },
   { c in
      for y in 1...12 { let hw = dome(y); for x in (CX - hw)...(CX + hw) {                         // knit dome
          let e = abs(x - CX) >= hw || y == 1
          c.set(x, y, e ? orangeLo : ((x + y) % 4 == 0 ? orangeLo : (x < CX - 4 ? orangeHi : orange))) } }
      for y in 12...15 { for x in (CX - 19)...(CX + 19) { c.set(x, y, (x % 2 == 0) ? hex(0x9A4428) : orangeLo) } }   // ribbed cuff
      for (ex, ey) in [(CX - 6, 6), (CX + 6, 6)] { for d in 0...2 { c.set(ex, ey + d, hex(0x141414)) } }          // Clawd's eyes
      for y in 12...13 { for x in [CX - 22, CX - 21, CX - 20, CX + 20, CX + 21, CX + 22] { c.set(x, y, orange) } } // Clawd's arms
      c.set(CX - 23, 12, orangeLo); c.set(CX + 23, 12, orangeLo)
   }),
  ("invertocat", "GitHub black Invertocat hoodie", { c in
      let black = ramp([0x55555F, 0x2E2E36, 0x24242C, 0x1A1A21, 0x0A0A0E]); cloth(&c, black); hood(&c, black)
      motif(&c, CX - 4, 51, octocat, ["o": hex(0xF2F2F2)])
      for y in 51...55 { c.set(CX - 3, y, hex(0xBDBDBD)); c.set(CX + 3, y, hex(0xBDBDBD)) }; c.set(CX - 3, 56, hex(0xF2F2F2)); c.set(CX + 3, 56, hex(0xF2F2F2)) }, nil),
  ("contrib", "GitHub contribution-graph sweater", { c in
      let dark = ramp([0x3A414C, 0x21262D, 0x1C2128, 0x161B22, 0x0B0E12]); cloth(&c, dark); crewNeck(&c, dark)
      let levels = [0,1,3,2,4,1,0,2,3,4,3,1, 1,2,4,3,1,0,3,4,2,1,2,3, 2,4,3,1,0,2,4,3,1,3,4,2, 0,3,2,4,2,3,1,0,4,2,1,3, 3,1,0,2,4,4,2,3,1,0,3,4]
      for j in 0..<5 { for i in 0..<12 { let x = CX - 11 + i * 2, y = 49 + j * 2; c.set(x, y, ghGreens[levels[j * 12 + i]]) } } }, nil),
  ("octo-bomber", "GitHub bomber with an Octocat patch", { c in
      let olive = ramp([0x4A4F5A, 0x2A2E36, 0x22252C, 0x191C22, 0x0B0D11]); cloth(&c, olive)
      for y in 43...46 { let hw = 6 + (y - 43); for x in (CX - hw)...(CX + hw) where abs(x - CX) >= 5 - (y - 43) { c.set(x, y, abs(x - CX) == hw ? hex(0x0A0A0A) : (x % 2 == 0 ? ghGreens[3] : ghGreens[2])) } }
      for y in 47..<N { c.set(CX, y, hex(0xBDBDBD)); c.set(CX + 1, y, olive[4]) }
      for y in 50...58 { for x in (CX - 18)...(CX - 8) { c.set(x, y, (y == 50 || y == 58 || x == CX - 18 || x == CX - 8) ? ghGreens[3] : hex(0x0D1117)) } }
      motif(&c, CX - 17, 50, octocat, ["o": hex(0xF2F2F2)]) }, nil),
  ("patches", "Denim jacket with Claude, Clawd and GitHub patches", { c in
      let denim = ramp([0x9CBDE3, 0x5582B6, 0x44709F, 0x335884, 0x1B3152]); cloth(&c, denim)
      for y in 44...46 { let hw = 5 + (y - 44); for x in (CX - hw)...(CX + hw) { c.set(x, y, abs(x - CX) == hw ? hex(0x9A9AAA) : (y == 44 ? SK[2] : hex(0xF2F2F5))) } }
      for y in 47..<N { let w = 5 - min(3, (y - 47) / 2); c.set(CX - w, y, denim[4]); c.set(CX + w, y, denim[4]); for x in (CX - w + 1)...(CX + w - 1) { c.set(x, y, hex(0xF2F2F5)) } }
      for y in 50...58 { for x in (CX - 20)...(CX - 8) { c.set(x, y, hex(0x111114)) } }; motif(&c, CX - 18, 50, octocat, ["o": hex(0xF2F2F2)])
      for y in 51...57 { for x in (CX + 9)...(CX + 17) { c.set(x, y, hex(0xFFF4EC)) } }; motif(&c, CX + 10, 51, spark, ["o": orange])
      motif(&c, CX + 7, 43, [".oooo.", "o.oo.o", "oooooo", ".o..o."], ["o": orange]) }, nil),
]
func write(_ name: String, _ c: Canvas) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let p = c.px[y][x]; rep.setColor(NSColor(deviceRed: p.r, green: p.g, blue: p.b, alpha: p.a), atX: x, y: y) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/brand-\(name).png"))
}
let DY = 2
for (k, _, make, hat) in looks {
    var layer = Canvas(px: [[P]](repeating: [P](repeating: clear, count: N), count: N)); make(&layer)
    var c = baseCanvas()
    for y in 43..<N { for x in 0..<N { let src = y - DY; if src >= 43, layer.px[src][x].a > 0.5 { c.px[y][x] = layer.px[src][x] } } }
    hat?(&c)
    write(k, c)
}
print(looks.map { "\($0.0)|\($0.1)" }.joined(separator: "\n"))
