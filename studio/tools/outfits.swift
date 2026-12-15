import Cocoa
// Re-dresses the 61 x 61 sprite: every outfit pixel (grey or black, row 43 and below, not skin) is recoloured from
// its brightness, so the folds and shading of the original hoodie stay; patterns and details are drawn on top.
let src = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!, out = CommandLine.arguments[2]
let N = 61
struct P { var r, g, b, a: CGFloat }
var base = [[P]](repeating: [P](repeating: P(r: 0, g: 0, b: 0, a: 0), count: N), count: N)
var outfit = [[Bool]](repeating: [Bool](repeating: false, count: N), count: N)
var lum = [[CGFloat]](repeating: [CGFloat](repeating: 0, count: N), count: N)
var V = [[Bool]](repeating: [Bool](repeating: false, count: N), count: N)   // the skin V of the open neck, rows 44-51
for y in 0..<N { for x in 0..<N {
    let c = src.colorAt(x: x, y: y)!.usingColorSpace(.deviceRGB)!
    let p = P(r: c.redComponent, g: c.greenComponent, b: c.blueComponent, a: c.alphaComponent); base[y][x] = p
    let skin = p.r > 0.66 && p.r - p.b > 0.03
    let grey = abs(p.r - p.g) < 0.06 && abs(p.g - p.b) < 0.06
    if p.a > 0.5 && y >= 43 && !skin && (grey || p.r < 0.16) { outfit[y][x] = true }
    if p.a > 0.5 && y >= 44 && y <= 51 && skin { V[y][x] = true }
    lum[y][x] = (p.r + p.g + p.b) / 3
} }
// brightness of the original hoodie spans about 0.04 (black) to 0.7 (light grey): normalise to 0...1
func t(_ x: Int, _ y: Int) -> CGFloat { min(1, max(0, (lum[y][x] - 0.04) / 0.62)) }
func hex(_ h: UInt32) -> P { P(r: CGFloat(h >> 16 & 255) / 255, g: CGFloat(h >> 8 & 255) / 255, b: CGFloat(h & 255) / 255, a: 1) }
func mix(_ a: P, _ b: P, _ k: CGFloat) -> P { P(r: a.r + (b.r - a.r) * k, g: a.g + (b.g - a.g) * k, b: a.b + (b.b - a.b) * k, a: 1) }
func ramp(_ dark: UInt32, _ mid: UInt32, _ light: UInt32, _ k: CGFloat) -> P { k < 0.5 ? mix(hex(dark), hex(mid), k * 2) : mix(hex(mid), hex(light), (k - 0.5) * 2) }
typealias Dress = (inout [[P]]) -> Void
func recolor(_ img: inout [[P]], _ dark: UInt32, _ mid: UInt32, _ light: UInt32) {
    for y in 0..<N { for x in 0..<N where outfit[y][x] { img[y][x] = ramp(dark, mid, light, t(x, y)) } } }
func put(_ img: inout [[P]], _ x: Int, _ y: Int, _ c: UInt32) { if x >= 0, y >= 0, x < N, y < N, img[y][x].a > 0.5 || outfit[y][x] || V[y][x] { img[y][x] = hex(c) } }
func fillV(_ img: inout [[P]], _ c: UInt32, from: Int = 44) { for y in from...51 { for x in 0..<N where V[y][x] { img[y][x] = hex(c) } } }
let cx = 30   // centre column
let outfits: [(String, String, Dress)] = [
  ("original", "Original hoodie", { _ in }),
  ("claude", "Claude-orange hoodie", { i in recolor(&i, 0x3A1A10, 0xC4643F, 0xF2A27E) }),
  ("plum", "Plum hoodie (your background colour)", { i in recolor(&i, 0x241020, 0x6B3A5E, 0xB07CA0) }),
  ("merch", "Black hoodie with a small Clawd", { i in recolor(&i, 0x0A0A0C, 0x26262B, 0x4A4A52)
      for (dx, dy) in [(0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(0,1),(1,1),(2,1),(3,1),(4,1),(5,1),(-1,1),(6,1),(1,2),(4,2)] { put(&i, cx + 4 + dx, 55 + dy, 0xD97757) } }),
  ("suit", "Navy suit, white shirt, red tie", { i in recolor(&i, 0x0B1226, 0x1E2C55, 0x3B4F86); fillV(&i, 0xF2F2F2, from: 46)
      for y in 47...58 { put(&i, cx + 1, y, 0xB3261E); if y > 49 { put(&i, cx, y, 0xB3261E); put(&i, cx + 2, y, 0x8C1C16) } } }),
  ("denim", "Denim jacket over a white tee", { i in recolor(&i, 0x10233F, 0x2F5D8C, 0x7FA8D1); fillV(&i, 0xEDEDED, from: 47)
      for y in 43..<N where y % 6 == 0 { for x in 0..<N where outfit[y][x] { i[y][x] = hex(0xC9A96E) } } }),
  ("plaid", "Red flannel", { i in for y in 0..<N { for x in 0..<N where outfit[y][x] {
      let k = t(x, y); let band = (x % 6 < 2) || (y % 6 < 2), cross = (x % 6 < 2) && (y % 6 < 2)
      i[y][x] = cross ? ramp(0x050505, 0x1A1A1A, 0x333333, k) : band ? ramp(0x3A0606, 0x7A1010, 0xA83030, k) : ramp(0x5E0A0A, 0xB51F1F, 0xE04848, k) } } }),
  ("turtleneck", "Cream turtleneck", { i in recolor(&i, 0x6B5B45, 0xD8C9A8, 0xF3EAD6); fillV(&i, 0xE4D6B8)
      for y in 44...51 { for x in 0..<N where V[y][x] && y % 2 == 0 { i[y][x] = hex(0xCDBD9C) } } }),
  ("labcoat", "Lab coat over a blue shirt", { i in recolor(&i, 0x9AA0A8, 0xE6E9EE, 0xFFFFFF); fillV(&i, 0x4F7FC0, from: 47)
      for y in 47..<N { put(&i, cx - 5, y, 0xB8BEC6); put(&i, cx + 6, y, 0xB8BEC6) }; put(&i, cx - 10, 54, 0x3D7BF7); put(&i, cx - 10, 55, 0x3D7BF7) }),
  ("raincoat", "Yellow raincoat", { i in recolor(&i, 0x6B4A00, 0xF2C230, 0xFFE58A)
      for y in 46..<N where y % 4 == 0 { put(&i, cx + 1, y, 0x3A2A00) } }),
  ("varsity", "Varsity jacket", { i in recolor(&i, 0x0A2A16, 0x1F6B3B, 0x3FA266)
      for y in 43..<N { for x in 0..<N where outfit[y][x] && (x < 12 || x > 48) { i[y][x] = ramp(0x8C8270, 0xEDE3CC, 0xFFFFFF, t(x, y)) } }
      for x in 0..<N where outfit[52][x] { i[52][x] = hex(0xEDE3CC) }; for (dx, dy) in [(0,0),(1,0),(0,1),(0,2),(1,2),(0,3)] { put(&i, 17 + dx, 55 + dy, 0xEDE3CC) } }),
  ("hawaii", "Hawaiian shirt", { i in recolor(&i, 0x0B4A4A, 0x1C9C95, 0x5FD3C9)
      for y in 43..<N { for x in 0..<N where outfit[y][x] && (x * 7 + y * 11) % 17 == 0 { i[y][x] = hex(0xFFD166); put(&i, x + 1, y, 0xFF7AA2) } } }),
  ("matrix", "Matrix hoodie", { i in recolor(&i, 0x020403, 0x0A140D, 0x1C2A20)
      for x in stride(from: 4, to: N, by: 3) { let len = 2 + (x * 5) % 6; let y0 = 44 + (x * 7) % 12
          for k in 0..<len where y0 + k < N && outfit[y0 + k][x] { i[y0 + k][x] = hex(k == len - 1 ? 0xB8FFC9 : 0x2BD35A) } } }),
  ("kimono", "Indigo kimono", { i in recolor(&i, 0x0D1030, 0x23306E, 0x4A5AAA); fillV(&i, 0xEDE6D6, from: 46)
      for k in 0..<12 { put(&i, cx - 7 + k / 2 + 0, 46 + k, 0xEDE6D6); put(&i, cx + 8 - k / 2, 46 + k, 0xEDE6D6) }
      for y in 43..<N { for x in 0..<N where outfit[y][x] && (x + y) % 9 == 0 { i[y][x] = hex(0x6A7AC8) } } }),
  ("space", "Space suit", { i in recolor(&i, 0x7E848C, 0xDCE0E6, 0xFFFFFF)
      for x in 14..<48 { put(&i, x, 52, 0xD97757); put(&i, x, 53, 0xB0552F) }; for (dx, dy) in [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2)] { put(&i, 40 + dx, 56 + dy, 0x3D7BF7) } }),
  ("leather", "Leather jacket", { i in recolor(&i, 0x050506, 0x1C1B1E, 0x5A5860)
      for y in 47..<N { put(&i, cx - 6, y, 0xC9CED6) }; for y in 54...56 { put(&i, 12, y, 0xC9CED6); put(&i, 47, y, 0xC9CED6) } }),
  ("octo", "Black tee with an octocat", { i in recolor(&i, 0x08080A, 0x1A1A1E, 0x323238); fillV(&i, 0x1A1A1E, from: 49)
      for (dx, dy) in [(1,0),(2,0),(3,0),(0,1),(1,1),(2,1),(3,1),(4,1),(0,2),(4,2),(0,3),(1,3),(2,3),(3,3),(4,3),(1,4),(3,4),(-1,0),(5,0)] { put(&i, cx - 2 + dx, 54 + dy, 0xF2F2F2) } }),
  ("neon", "Cyber hoodie with neon trim", { i in recolor(&i, 0x050508, 0x14141C, 0x2A2A3A)
      for y in 43..<N { for x in 0..<N where outfit[y][x] && (!outfit[y][max(0, x - 1)] || !outfit[y][min(N - 1, x + 1)]) { i[y][x] = hex(y % 2 == 0 ? 0x22E6FF : 0xFF3EA5) } } }),
]
for (key, _, dress) in outfits {
    var img = base; dress(&img)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let p = img[y][x]; rep.setColor(NSColor(deviceRed: p.r, green: p.g, blue: p.b, alpha: p.a), atX: x, y: y) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/outfit-\(key).png"))
}
print(outfits.map { "\($0.0)|\($0.1)" }.joined(separator: "\n"))
