import Foundation
import AppKit
// usage: sheet.swift <out.jpg> <cols> <cellw> <img...>
let a = CommandLine.arguments
let cols = Int(a[2])!, cw = CGFloat(Int(a[3])!)
let imgs = a[4...].compactMap { NSImage(contentsOfFile: $0) }
let ch = cw * imgs[0].size.height / imgs[0].size.width
let rows = (imgs.count + cols - 1) / cols
let W = Int(cw) * cols, H = Int(ch) * rows
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
NSColor.white.setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
for (i, im) in imgs.enumerated() {
    let r = i / cols, c = i % cols
    im.draw(in: NSRect(x: CGFloat(c) * cw, y: CGFloat(H) - CGFloat(r + 1) * ch, width: cw, height: ch))
}
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .jpeg, properties: [.compressionFactor: 0.7])!.write(to: URL(fileURLWithPath: a[1]))
