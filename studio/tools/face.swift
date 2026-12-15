import Cocoa
// Face only: the head of the 61 x 61 sprite (rows 0...42, x 8...53: hair, face, chin outline), nothing below the chin.
// Output 46 x 46: 3 empty rows on top for hats, the chin on the bottom row. At 144 DPI it shows as a 23 pt icon, 1:1.
let src = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!, out = CommandLine.arguments[2]
let W = 46, H = 46, x0 = 8, top = 3
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
for y in 0..<H { for x in 0..<W { rep.setColor(NSColor(deviceRed: 0, green: 0, blue: 0, alpha: 0), atX: x, y: y) } }
for y in 0...42 { for x in 0..<W { let sy = y, ty = y + top; guard ty < H else { continue }
    rep.setColor(src.colorAt(x: x0 + x, y: sy)!, atX: x, y: ty) } }
// the hair ends hang to row 42; anything below the chin is gone by construction
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
print("ok")
