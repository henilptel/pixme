import Cocoa
let im = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!
let w = im.pixelsWide, h = im.pixelsHigh
func px(_ x: Int, _ y: Int) -> Int { let c = im.colorAt(x: x, y: y)!.usingColorSpace(.deviceRGB)!; return Int(c.redComponent * 255) + Int(c.greenComponent * 255) + Int(c.blueComponent * 255) }
var ex = [Int](repeating: 0, count: w), ey = [Int](repeating: 0, count: h)
for y in stride(from: 0, to: h, by: 2) { for x in 1..<w where abs(px(x, y) - px(x - 1, y)) > 40 { ex[x] += 1 } }
for x in stride(from: 0, to: w, by: 2) { for y in 1..<h where abs(px(x, y) - px(x, y - 1)) > 40 { ey[y] += 1 } }
func best(_ e: [Int]) -> (Double, Double) { var b = (0.0, 0.0)
    for off in stride(from: 0.0, to: 7.5, by: 0.25) { var s = 0; for (i, v) in e.enumerated() where v > 0 { let r = (Double(i) - off).truncatingRemainder(dividingBy: 7.5); if r < 0.75 || r > 6.75 || (r < 0 && r > -0.75) { s += v } }
        let sc = Double(s) / Double(e.reduce(0, +)); if sc > b.0 { b = (sc, off) } }; return b }
print("x:", best(ex), "y:", best(ey))
