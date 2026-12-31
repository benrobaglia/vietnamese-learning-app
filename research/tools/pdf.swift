import Foundation
import PDFKit
import AppKit

// usage: pdf.swift <pdf> text <from> <to>   |   pdf.swift <pdf> png <outdir> <page> [page...]
let args = CommandLine.arguments
guard args.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    print("cannot open"); exit(1)
}
print("pages:", doc.pageCount)
if args[2] == "text" {
    let from = Int(args[3])!, to = min(Int(args[4])!, doc.pageCount)
    for i in from...to {
        let s = doc.page(at: i - 1)?.string ?? ""
        print("=== page \(i) (\(s.count) chars) ===")
        print(s)
    }
} else if args[2] == "png" {
    let out = args[3]
    for a in args[4...] {
        guard let n = Int(a), let page = doc.page(at: n - 1) else { continue }
        let box = page.bounds(for: .mediaBox)
        let scale: CGFloat = 1400 / max(box.width, box.height)
        let size = NSSize(width: box.width * scale, height: box.height * scale)
        let img = page.thumbnail(of: size, for: .mediaBox)
        if let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
           let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.7]) {
            let path = "\(out)/p\(String(format: "%03d", n)).jpg"
            try? data.write(to: URL(fileURLWithPath: path))
            print("wrote", path)
        }
    }
}
