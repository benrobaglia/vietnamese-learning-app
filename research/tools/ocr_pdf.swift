// Machine reading of scanned pages with the Mac's built-in text recognition (Vietnamese + English).
// usage: ocr_pdf.swift <pdf> <out.json> <width px> <first page> <last page>
// out: {"<page>": [{"x":..,"y":..,"w":..,"h":..,"conf":..,"text":".."}, ...]}  boxes are page fractions, origin top-left
import Foundation
import Vision
import PDFKit
import AppKit
let a = CommandLine.arguments
guard a.count == 6, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])), let width = Double(a[3]), let p0 = Int(a[4]), let p1 = Int(a[5]) else { print("usage/cannot open"); exit(1) }
var out: [String: [[String: Any]]] = [:]
for n in p0...p1 {
    guard let page = doc.page(at: n - 1) else { continue }
    let box = page.bounds(for: .mediaBox)
    let scale = CGFloat(width) / box.width
    let W = Int(box.width * scale), H = Int(box.height * scale)
    guard let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { continue }
    ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
    ctx.scaleBy(x: scale, y: scale); ctx.translateBy(x: -box.minX, y: -box.minY)
    page.draw(with: .mediaBox, to: ctx)
    guard let cg = ctx.makeImage() else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["vi-VT", "en-US"]
    try VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    var rows: [[String: Any]] = []
    for o in (req.results ?? []) {
        guard let t = o.topCandidates(1).first else { continue }
        let b = o.boundingBox
        rows.append(["x": Double(b.minX), "y": Double(1 - b.maxY), "w": Double(b.width), "h": Double(b.height), "conf": Double(t.confidence), "text": t.string])
    }
    out[String(n)] = rows
}
try JSONSerialization.data(withJSONObject: out, options: [.sortedKeys]).write(to: URL(fileURLWithPath: a[2]))
print("pages", out.count, "lines", out.values.reduce(0) { $0 + $1.count })
