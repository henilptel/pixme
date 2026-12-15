import Cocoa
import ImageIO
// Full-resolution copies of the pixel-me sprite and every animation, scaled by a whole number with no smoothing.
// Writes export/sprite/*.png and, per action, export/<action>/<action>.png (animated PNG, transparent),
// <action>.gif (on black, like the Touch Bar) and frames/frame-NN.png.
// One-shot actions loop in the copies with a 1.2 s hold on the last frame, so a viewer can see them; anim.json keeps the real timing.
// Usage: swift tools/anim-export.swift [scale]   (default 16: 61 px -> 976 px)
let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
let S = CommandLine.arguments.count > 1 ? Int(CommandLine.arguments[1])! : 16
let out = root.appendingPathComponent("export")
let fm = FileManager.default
try? fm.removeItem(at: out)

func load(_ u: URL) -> CGImage { CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(u as CFURL, nil)!, 0, nil)! }
func scaled(_ img: CGImage, black: Bool = false) -> CGImage {
    let w = img.width * S, h = img.height * S
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.interpolationQuality = .none
    if black { ctx.setFillColor(CGColor(gray: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: w, height: h)) }
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    return ctx.makeImage()!
}
func dir(_ u: URL) { try! fm.createDirectory(at: u, withIntermediateDirectories: true) }
func write(_ imgs: [CGImage], _ delays: [Double], _ u: URL, gif: Bool) {
    let d = CGImageDestinationCreateWithURL(u as CFURL, (gif ? "com.compuserve.gif" : "public.png") as CFString, imgs.count, nil)!
    if imgs.count > 1 {
        CGImageDestinationSetProperties(d, (gif ? [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]]
                                                : [kCGImagePropertyPNGDictionary: [kCGImagePropertyAPNGLoopCount: 0]]) as CFDictionary)
    }
    for (i, img) in imgs.enumerated() {
        let p = gif ? [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFUnclampedDelayTime: delays[i]]]
                    : [kCGImagePropertyPNGDictionary: [kCGImagePropertyAPNGUnclampedDelayTime: delays[i]]]
        CGImageDestinationAddImage(d, img, imgs.count > 1 ? p as CFDictionary : nil)
    }
    precondition(CGImageDestinationFinalize(d), "could not write \(u.path)")
}

// the still sprite: full body and the Touch Bar crop (x 6...53, y 0...47)
dir(out.appendingPathComponent("sprite"))
let base = load(root.appendingPathComponent("anim/idle/frame-00.png"))
write([scaled(base)], [0], out.appendingPathComponent("sprite/me.png"), gif: false)
write([scaled(base.cropping(to: CGRect(x: 6, y: 0, width: 48, height: 48))!)], [0], out.appendingPathComponent("sprite/me-touchbar-crop.png"), gif: false)

struct Frame: Decodable { let file: String; let ms: Int }
struct Anim: Decodable { let action: String; let loop: Bool?; let frames: [Frame] }
let animDir = root.appendingPathComponent("anim")
var names: [String] = []
for name in try! fm.contentsOfDirectory(atPath: animDir.path).sorted() {
    let j = animDir.appendingPathComponent("\(name)/anim.json")
    guard let data = try? Data(contentsOf: j) else { continue }
    let a = try! JSONDecoder().decode(Anim.self, from: data)
    let o = out.appendingPathComponent(name); dir(o.appendingPathComponent("frames"))
    let src = a.frames.map { load(animDir.appendingPathComponent("\(name)/\($0.file)")) }
    var delays = a.frames.map { Double($0.ms) / 1000 }
    if a.loop != true { delays[delays.count - 1] += 1.2 }
    let big = src.map { scaled($0) }
    for (i, img) in big.enumerated() { write([img], [0], o.appendingPathComponent(String(format: "frames/frame-%02d.png", i)), gif: false) }
    write(big, delays, o.appendingPathComponent("\(name).png"), gif: false)
    write(src.map { scaled($0, black: true) }, delays, o.appendingPathComponent("\(name).gif"), gif: true)
    names.append(name)
}
print("\(S)x (\(61 * S) px): sprite + \(names.count) actions -> \(out.path)")
