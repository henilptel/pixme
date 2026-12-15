import Cocoa
// Wardrobe: new outfits WITH new shapes (not recoloured hoodies) and head accessories, on the 61 x 61 pixel-me sprite.
// Usage: swift wardrobe.swift <sprites/me-native-transparent.png> <out dir>
// Map of the sprite (rows from the top): hair 4-25, eyes 27-29 (left x 19-28, right x 34-42), face 26-42, chin 42,
// ears near x 14 and 46, rows 28-34. Everything from row 43 down that is not skin is the old hoodie.
let src = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!, out = CommandLine.arguments[2]
let N = 61, CX = 30
struct P { var r, g, b, a: CGFloat }
let clear = P(r: 0, g: 0, b: 0, a: 0)
func hex(_ h: UInt32, _ a: CGFloat = 1) -> P { P(r: CGFloat(h >> 16 & 255) / 255, g: CGFloat(h >> 8 & 255) / 255, b: CGFloat(h & 255) / 255, a: a) }
func shade(_ p: P, _ k: CGFloat) -> P { k < 0 ? P(r: p.r * (1 + k), g: p.g * (1 + k), b: p.b * (1 + k), a: p.a) : P(r: p.r + (1 - p.r) * k, g: p.g + (1 - p.g) * k, b: p.b + (1 - p.b) * k, a: p.a) }
var base = [[P]](repeating: [P](repeating: clear, count: N), count: N)
for y in 0..<N { for x in 0..<N { let c = src.colorAt(x: x, y: y)!.usingColorSpace(.deviceRGB)!; base[y][x] = P(r: c.redComponent, g: c.greenComponent, b: c.blueComponent, a: c.alphaComponent) } }
let skin = hex(0xEDE2D7), skinShade = hex(0xD2C0B4)

// The body without the hoodie: a neck and a shoulder silhouette that every outfit fills.
func bare() -> [[P]] {
    var i = base
    for y in 43..<N { for x in 0..<N { i[y][x] = clear } }
    for y in 43...48 { for x in (CX - 4)...(CX + 4) { i[y][x] = (x == CX - 4 || x == CX + 4) ? skinShade : skin } }
    return i
}
func torso(_ y: Int) -> ClosedRange<Int>? { guard y >= 47 else { return nil }; let hw = min(29, 7 + Int(Double(y - 47) * 2.6)); return (CX - hw)...(CX + hw) }
func inTorso(_ x: Int, _ y: Int) -> Bool { torso(y)?.contains(x) ?? false }
// fill the torso with a colour: 1 px darker outline, lighter shoulders, darker towards the bottom
func body(_ i: inout [[P]], _ c: UInt32) {
    let p = hex(c)
    for y in 47..<N { guard let r = torso(y) else { continue }
        for x in r { let edge = x == r.lowerBound || x == r.upperBound || y == 47
            let k: CGFloat = edge ? -0.45 : (y < 51 && abs(x - CX) > 8 ? 0.12 : 0) - CGFloat(y - 47) * 0.012
            i[y][x] = shade(p, k) } }
}
func px(_ i: inout [[P]], _ x: Int, _ y: Int, _ c: UInt32, _ a: CGFloat = 1) { if x >= 0, y >= 0, x < N, y < N { i[y][x] = hex(c, a) } }
func rect(_ i: inout [[P]], _ x0: Int, _ y0: Int, _ x1: Int, _ y1: Int, _ c: UInt32) { for y in y0...y1 { for x in x0...x1 { px(&i, x, y, c) } } }
func vneck(_ i: inout [[P]], _ fill: UInt32, depth: Int = 13, edge: UInt32? = nil) {   // a V from the neck down
    for y in 47..<min(N, 47 + depth) { let w = (y - 47) / 2 + 2
        for x in (CX - w)...(CX + w) where inTorso(x, y) { px(&i, x, y, fill) }
        if let e = edge { px(&i, CX - w - 1, y, e); px(&i, CX + w + 1, y, e) } }
}
typealias Dress = (inout [[P]]) -> Void
let looks: [(String, String, Dress)] = [
  ("tee", "White crew-neck tee", { i in body(&i, 0xEDEDED); for x in (CX - 5)...(CX + 5) { px(&i, x, 48, 0xC8C8C8) } }),
  ("chain", "Black tee + gold chain", { i in body(&i, 0x1C1C1F); for k in -6...6 { px(&i, CX + k, 50 + abs(k) / 3, 0xE0B23A) }; px(&i, CX, 53, 0xFFD45A) }),
  ("blazer", "Blazer, shirt and tie", { i in body(&i, 0x1F2C55); vneck(&i, 0xF4F4F4, depth: 12, edge: 0x3B4F86); for y in 48...58 { px(&i, CX, y, 0xC0281F); if y > 50 { px(&i, CX - 1, y, 0xC0281F); px(&i, CX + 1, y, 0x8E1B15) } }
      px(&i, CX - 8, 56, 0xE5E5E5); px(&i, CX - 9, 56, 0xE5E5E5) }),
  ("turtleneck", "Black turtleneck", { i in body(&i, 0x1A1A1D); for y in 43...48 { for x in (CX - 5)...(CX + 5) { px(&i, x, y, y % 2 == 0 ? 0x26262A : 0x1A1A1D) } } }),
  ("puffer", "Orange puffer jacket", { i in body(&i, 0xE8742E); for y in stride(from: 49, to: N, by: 3) { if let r = torso(y) { for x in r { px(&i, x, y, 0xB4531C) } } }
      for y in 43...48 { for x in (CX - 6)...(CX + 6) where abs(x - CX) > 2 || y > 46 { px(&i, x, y, 0xD2621F) } }; for y in 47..<N { px(&i, CX, y, 0x6E3210) } }),
  ("scarf", "Camel coat + striped scarf", { i in body(&i, 0xB8895A); for y in 45...50 { for x in (CX - 8)...(CX + 8) { px(&i, x, y, (x + 40) % 4 < 2 ? 0xC0281F : 0xF2E6D0) } }
      for y in 50...58 { px(&i, CX + 5, y, y % 3 == 0 ? 0xF2E6D0 : 0xC0281F); px(&i, CX + 6, y, y % 3 == 0 ? 0xF2E6D0 : 0xC0281F) } }),
  ("headphones", "Headphones + grey tee", { i in body(&i, 0x6E6E74)
      for x in 13...47 { let y = 4 + Int(pow(Double(x - 30) / 17, 2) * 9); px(&i, x, y, 0x1C1C1F); px(&i, x, y + 1, 0x3A3A40) }
      rect(&i, 9, 25, 13, 35, 0x1C1C1F); rect(&i, 47, 25, 51, 35, 0x1C1C1F); rect(&i, 10, 27, 12, 33, 0xD97757); rect(&i, 48, 27, 50, 33, 0xD97757) }),
  ("glasses", "Round glasses + navy tee", { i in body(&i, 0x22305A)
      for (cx0, cx1) in [(19, 28), (34, 43)] { for x in cx0...cx1 { px(&i, x, 26, 0x111111); px(&i, x, 31, 0x111111) }; for y in 26...31 { px(&i, cx0, y, 0x111111); px(&i, cx1, y, 0x111111) } }
      for x in 29...33 { px(&i, x, 27, 0x111111) } }),
  ("beanie", "Knit beanie + dark tee", { i in body(&i, 0x3A3A40)
      for y in 4...14 { let hw = y < 7 ? 10 + (y - 4) * 3 : 19; for x in (CX - hw)...(CX + hw) { px(&i, x, y, (x + y) % 3 == 0 ? 0x2F7A57 : 0x3C9A6E) } }
      for x in (CX - 20)...(CX + 20) { px(&i, x, 14, 0x2A6A4A); px(&i, x, 15, 0x2A6A4A) }; rect(&i, CX - 2, 1, CX + 2, 3, 0xF2E6D0) }),
  ("cap", "Baseball cap + white tee", { i in body(&i, 0xEDEDED)
      for y in 4...12 { let hw = y < 7 ? 9 + (y - 4) * 3 : 18; for x in (CX - hw)...(CX + hw) { px(&i, x, y, 0x23408E) } }
      for x in (CX - 18)...(CX + 26) { px(&i, x, 13, 0x1A2F6A); px(&i, x, 14, 0x1A2F6A) }; px(&i, CX, 5, 0xF2F2F2) }),
  ("crown", "Crown + royal cape", { i in body(&i, 0x8E1B2A)
      for x in 17...43 { for y in 4...7 { px(&i, x, y, 0xE0B23A) } }; for x in stride(from: 17, through: 43, by: 6) { for y in 0...3 where y >= 3 - (x % 12 == 5 ? 3 : 1) { px(&i, x, y, 0xE0B23A); px(&i, x + 1, y, 0xE0B23A) } }
      px(&i, 24, 5, 0xC0281F); px(&i, 30, 5, 0x2F7AD9); px(&i, 36, 5, 0x2FBF71)
      for y in 47...49 { if let r = torso(y) { for x in r { px(&i, x, y, (x + y) % 4 == 0 ? 0x111111 : 0xF4F0E8) } } } }),
  ("wizard", "Wizard hat + starry robe", { i in body(&i, 0x3B2A7A)
      for y in 0...13 { let hw = 2 + y * 3 / 2; for x in (CX - hw + 4)...(CX + hw + 4) where x < N { px(&i, x, y, 0x4A36A0) } }
      for x in 8...54 { px(&i, x, 13, 0x2E2266); px(&i, x, 14, 0x2E2266) }; px(&i, 36, 6, 0xFFD45A); px(&i, 31, 10, 0xFFD45A)
      for (x, y) in [(20, 52), (38, 50), (26, 57), (44, 56), (14, 58)] { px(&i, x, y, 0xFFD45A) } }),
  ("astronaut", "Astronaut helmet + suit", { i in body(&i, 0xE6E9EE); rect(&i, CX - 5, 52, CX + 5, 57, 0x9AA0A8); px(&i, CX - 3, 54, 0xF85149); px(&i, CX, 54, 0x3FB950); px(&i, CX + 3, 54, 0x3D7BF7)
      for a in stride(from: 0.0, to: 2 * Double.pi, by: 0.02) { let x = Int(30 + 27 * cos(a)), y = Int(24 + 24 * sin(a)); if y < 47 { px(&i, x, y, 0xBFE6FF, 0.95); px(&i, x, y + 1, 0x7FB8E0, 0.6) } }
      px(&i, 16, 10, 0xFFFFFF); px(&i, 17, 9, 0xFFFFFF) }),
  ("graduate", "Graduation cap + gown", { i in body(&i, 0x111114); vneck(&i, 0xF4F4F4, depth: 6)
      for y in 2...7 { let hw = 22 - abs(y - 4) * 3; for x in (CX - hw)...(CX + hw) { px(&i, x, y, 0x1A1A1D) } }; rect(&i, CX - 8, 8, CX + 8, 11, 0x1A1A1D)
      for y in 5...16 { px(&i, CX + 18, y, 0xE0B23A) } }),
  ("visor", "Cyber visor + high-collar jacket", { i in body(&i, 0x0E0E14); for y in 43...49 { px(&i, CX - 6, y, 0x22E6FF); px(&i, CX + 6, y, 0xFF3EA5) }
      for y in 26...30 { for x in 16...45 { px(&i, x, y, y == 28 ? 0xBFF8FF : 0x22E6FF, y == 26 || y == 30 ? 0.7 : 1) } } }),
  ("chef", "Chef hat + double-breasted jacket", { i in body(&i, 0xF4F4F4)
      for y in 0...12 { let hw = y < 9 ? 15 + Int(3 * sin(Double(y) / 2)) : 13; for x in (CX - hw)...(CX + hw) { px(&i, x, y, (x / 5 + y / 4) % 2 == 0 ? 0xFFFFFF : 0xE6E6E6) } }
      for y in stride(from: 50, to: N, by: 3) { px(&i, CX - 5, y, 0x9AA0A8); px(&i, CX + 5, y, 0x9AA0A8) } }),
]
func write(_ name: String, _ img: [[P]]) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let p = img[y][x]; rep.setColor(NSColor(deviceRed: p.r, green: p.g, blue: p.b, alpha: p.a), atX: x, y: y) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/look-\(name).png"))
}
for (key, _, dress) in looks { var img = bare(); dress(&img); write(key, img) }
print(looks.map { "\($0.0)|\($0.1)" }.joined(separator: "\n"))
