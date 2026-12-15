import Cocoa
// Merch on the REAL photo body: the face, hair, neck and hoodie shape stay exactly as in the photo.
//  1. Move the whole sprite up 3 rows (the photo has 4 empty rows above the hair) and repeat the hoodie's last row
//     3 times at the bottom: 3 more rows of chest, nothing redrawn.
//  2. Recolour only the hoodie (grey/black pixels from row 40 down, not skin), from each pixel's brightness, so the
//     photo's own folds, hood and drawstrings stay.
//  3. Place a print centred on the chest, below the open neck and between the drawstrings.
// Usage: swift merch.swift <sprites/me-native-transparent.png> <out dir>
let src = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!, out = CommandLine.arguments[2]
let N = 61, UP = 3
struct P { var r, g, b, a: CGFloat }
func hex(_ h: UInt32) -> P { P(r: CGFloat(h >> 16 & 255) / 255, g: CGFloat(h >> 8 & 255) / 255, b: CGFloat(h & 255) / 255, a: 1) }
func at(_ x: Int, _ y: Int) -> P { let c = src.colorAt(x: x, y: y)!.usingColorSpace(.deviceRGB)!; return P(r: c.redComponent, g: c.greenComponent, b: c.blueComponent, a: c.alphaComponent) }
var img = [[P]](repeating: [P](repeating: P(r: 0, g: 0, b: 0, a: 0), count: N), count: N)
for y in 0..<N { for x in 0..<N { let sy = min(N - 1, y + UP); img[y][x] = at(x, sy) } }   // shift up, last row repeated
// hoodie mask (after the shift): not skin, grey or near-black, from row 40 down
func isSkin(_ p: P) -> Bool { p.r > 0.66 && p.r - p.b > 0.03 }
func isCloth(_ x: Int, _ y: Int) -> Bool { let p = img[y][x]; return y >= 40 && p.a > 0.5 && !isSkin(p) && ((abs(p.r - p.g) < 0.06 && abs(p.g - p.b) < 0.06) || p.r < 0.16) }
let cloth = (0..<N).map { y in (0..<N).map { x in isCloth(x, y) } }
func lum(_ p: P) -> CGFloat { (p.r + p.g + p.b) / 3 }
func mix(_ a: P, _ b: P, _ k: CGFloat) -> P { P(r: a.r + (b.r - a.r) * k, g: a.g + (b.g - a.g) * k, b: a.b + (b.b - a.b) * k, a: 1) }
// map the photo's grey (about 0.04 ... 0.70) onto a new 3-stop ramp: dark, mid, light
func recolor(_ base: [[P]], _ d: UInt32, _ m: UInt32, _ l: UInt32) -> [[P]] {
    var o = base
    for y in 0..<N { for x in 0..<N where cloth[y][x] { let k = min(1, max(0, (lum(base[y][x]) - 0.04) / 0.62))
        o[y][x] = k < 0.5 ? mix(hex(d), hex(m), k * 2) : mix(hex(m), hex(l), (k - 0.5) * 2) } }
    return o
}
func stamp(_ o: inout [[P]], _ x0: Int, _ y0: Int, _ rows: [String], _ map: [Character: P]) {
    for (j, row) in rows.enumerated() { for (i, ch) in row.enumerated() { if let p = map[ch], cloth[y0 + j][x0 + i] || ch != "." { o[y0 + j][x0 + i] = p } } }
}
func write(_ name: String, _ o: [[P]]) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: N, pixelsHigh: N, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for y in 0..<N { for x in 0..<N { let p = o[y][x]; rep.setColor(NSColor(deviceRed: p.r, green: p.g, blue: p.b, alpha: p.a), atX: x, y: y) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/\(name).png"))
}
// report where the open neck ends and where the drawstrings are, to place the print
var neckBottom = 0, strings: [Int] = []
for y in 40..<N { for x in 20...40 where isSkin(img[y][x]) && img[y][x].a > 0.5 { neckBottom = max(neckBottom, y) } }
for x in 20...40 { let p = img[N - 2][x]; if lum(p) > 0.55 && cloth[N - 2][x] { strings.append(x) } }
print("neck ends at row \(neckBottom), drawstring columns \(strings)")

write("me-raised", img)
// GitHub Invertocat hoodie: the photo's hoodie in GitHub black, a white Octocat on the chest
var gh = recolor(img, 0x050608, 0x1A1D23, 0x3A3F49)
let octo = ["..o.....o..", "..oo...oo..", "..ooooooo..", ".ooooooooo.", ".oo.ooo.oo.", ".ooooooooo.", "..ooooooo..", "...o.o.o...", "..o..o..o.."]
stamp(&gh, 25, neckBottom + 2, octo, ["o": hex(0xF4F4F4)])
for y in 0..<N { for x in 0..<N where cloth[y][x] && lum(img[y][x]) > 0.6 && y > neckBottom + 10 { gh[y][x] = hex(0xD6D6D6) } }   // drawstrings stay light
write("merch-invertocat", gh)
