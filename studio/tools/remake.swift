import Cocoa
// Rebuilds the pixel avatar on its native grid (7.5 px cells, offset 2): one colour per cell (median of the cell's
// centre), a small palette, the plum background made transparent (flood fill from the edges).
let im = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!
let out = CommandLine.arguments[2]
let cell = 7.5, off = 2.0, offY = 0.5   // the grid starts at x 2.0 and y 0.5 (measured)
let n = Int((Double(im.pixelsWide) - off) / cell)   // cells per side
typealias RGB = (r: Int, g: Int, b: Int)
func at(_ x: Int, _ y: Int) -> RGB { let c = im.colorAt(x: min(max(x, 0), im.pixelsWide - 1), y: min(max(y, 0), im.pixelsHigh - 1))!.usingColorSpace(.deviceRGB)!
    return (Int(c.redComponent * 255), Int(c.greenComponent * 255), Int(c.blueComponent * 255)) }
var grid = [[RGB]](repeating: [RGB](repeating: (0, 0, 0), count: n), count: n)
for j in 0..<n { for i in 0..<n {
    let cx = Int(off + (Double(i) + 0.5) * cell), cy = Int(offY + (Double(j) + 0.5) * cell)
    var rs = [Int](), gs = [Int](), bs = [Int]()
    for dy in 0...0 { for dx in 0...0 { let p = at(cx + dx, cy + dy); rs.append(p.r); gs.append(p.g); bs.append(p.b) } }
    grid[j][i] = (rs[0], gs[0], bs[0])
} }
// palette: merge colours closer than a threshold (keeps the artist's flat colours, drops JPEG-like noise)
var palette = [RGB]()
func d(_ a: RGB, _ b: RGB) -> Int { abs(a.r - b.r) + abs(a.g - b.g) + abs(a.b - b.b) }
var counts = [Int]()
for row in grid { for p in row {
    if let k = palette.firstIndex(where: { d($0, p) < 16 }) { counts[k] += 1 } else { palette.append(p); counts.append(1) } } }
for j in 0..<n { for i in 0..<n { let p = grid[j][i]; grid[j][i] = palette.min(by: { d($0, p) < d($1, p) })! } }
// background = the colour of the corner cell; flood fill from all edges
let bg = grid[0][0]
var clear = [[Bool]](repeating: [Bool](repeating: false, count: n), count: n)
var stack = [(Int, Int)](); for k in 0..<n { stack += [(k, 0), (k, n - 1), (0, k), (n - 1, k)] }
while let (i, j) = stack.popLast() { if i < 0 || j < 0 || i >= n || j >= n || clear[j][i] || d(grid[j][i], bg) > 40 { continue }
    clear[j][i] = true; stack += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)] }
func write(_ name: String, withBG: Bool) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    for j in 0..<n { for i in 0..<n { let p = grid[j][i]
        rep.setColor(NSColor(deviceRed: CGFloat(p.r) / 255, green: CGFloat(p.g) / 255, blue: CGFloat(p.b) / 255, alpha: (!withBG && clear[j][i]) ? 0 : 1), atX: i, y: j) } }
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/\(name)"))
}
write("me-native.png", withBG: true); write("me-native-transparent.png", withBG: false)
let used = Set(grid.flatMap { $0 }.map { "\($0.r),\($0.g),\($0.b)" })
print("grid \(n)x\(n), palette \(used.count) colours")
print(used.sorted().joined(separator: " "))
