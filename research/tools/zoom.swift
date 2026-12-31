import Foundation
import PDFKit
import AppKit
// usage: zoom.swift <pdf> <page> <out.jpg> <x0> <y0> <x1> <y1>   (fractions of the page, origin top-left)
let a = CommandLine.arguments
guard a.count == 8, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])), let page = doc.page(at: Int(a[2])! - 1) else { print("usage/cannot open"); exit(1) }
let f = a[4...7].map { CGFloat(Double($0)!) }
let box = page.bounds(for: .mediaBox)
let scale: CGFloat = 1800 / max(box.width, box.height)
let full = page.thumbnail(of: NSSize(width: box.width * scale, height: box.height * scale), for: .mediaBox)
let W = full.size.width, H = full.size.height
let src = NSRect(x: f[0] * W, y: (1 - f[3]) * H, width: (f[2] - f[0]) * W, height: (f[3] - f[1]) * H)
let out = NSImage(size: src.size)
out.lockFocus(); full.draw(in: NSRect(origin: .zero, size: src.size), from: src, operation: .copy, fraction: 1); out.unlockFocus()
let rep = NSBitmapImageRep(data: out.tiffRepresentation!)!
try! rep.representation(using: .jpeg, properties: [.compressionFactor: 0.8])!.write(to: URL(fileURLWithPath: a[3]))
print("wrote", a[3], Int(src.width), "x", Int(src.height))
