// The QR code of the site, tools/site/site-qr.svg:  swift tools/site/site-qr.swift > tools/site/site-qr.svg
// Level H: up to 30% may be covered, so the namam fits in the middle. Run again only if the address changes.
import CoreImage
import Foundation
let address = "https://tirumalem.github.io/Sundarakandam/preview/"
let f = CIFilter(name: "CIQRCodeGenerator")!
f.setValue(address.data(using: .utf8), forKey: "inputMessage"); f.setValue("H", forKey: "inputCorrectionLevel")
let im = f.outputImage!, r = im.extent, w = Int(r.width)
var px = [UInt8](repeating: 0, count: w * w * 4)
CIContext().render(im, toBitmap: &px, rowBytes: w * 4, bounds: r, format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB))
var on = (0..<w).map { y in (0..<w).map { x in px[(y * w + x) * 4] < 128 } }
let a = on.firstIndex { $0.contains(true) }!, n = w - 2 * a   // without the white edge
on = (0..<n).map { y in Array(on[y + a][a..<(a + n)]) }
let red = "#8e1016", gold = "#d9a02a", q = 4, m = 3   // q: the white edge the code needs; m: the frame
let s = n + 2 * (q + m), c = Double(s) / 2, hole = Double(n) * 0.135
var o = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 \(s) \(s)\"><rect width=\"\(s)\" height=\"\(s)\" rx=\"4\" fill=\"\(red)\"/>"
o += "<rect x=\"1.1\" y=\"1.1\" width=\"\(Double(s) - 2.2)\" height=\"\(Double(s) - 2.2)\" rx=\"3\" fill=\"none\" stroke=\"\(gold)\" stroke-width=\".5\"/>"
o += "<rect x=\"\(m)\" y=\"\(m)\" width=\"\(n + 2 * q)\" height=\"\(n + 2 * q)\" rx=\"1.6\" fill=\"#fffdf7\"/>"
let finder = { (x: Int, y: Int) in (x < 7 || x >= n - 7) && y < 7 || x < 7 && y >= n - 7 }
var d = ""
for y in 0..<n { for x in 0..<n where on[y][x] && !finder(x, y) {
  if hypot(Double(x) + 0.5 - Double(n) / 2, Double(y) + 0.5 - Double(n) / 2) < hole + 1.1 { continue }
  d += "M\(x + q + m) \(y + q + m)h1v1h-1z" } }
o += "<path fill=\"\(red)\" d=\"\(d)\"/>"
for (x, y) in [(0, 0), (n - 7, 0), (0, n - 7)] { let X = Double(x + q + m), Y = Double(y + q + m)
  o += "<rect x=\"\(X + 0.5)\" y=\"\(Y + 0.5)\" width=\"6\" height=\"6\" rx=\"1.5\" fill=\"none\" stroke=\"\(red)\"/><rect x=\"\(X + 2)\" y=\"\(Y + 2)\" width=\"3\" height=\"3\" rx=\".8\" fill=\"\(red)\"/>" }
let k = hole * 1.32 / 24.0
o += "<circle cx=\"\(c)\" cy=\"\(c)\" r=\"\(hole)\" fill=\"\(red)\" stroke=\"\(gold)\" stroke-width=\".5\"/><g transform=\"translate(\(c) \(c)) scale(\(k)) translate(-16 -16.2)\"><path fill=\"#fff\" d=\"M5.6 4.6Q7.5 4 9.4 4.6V15.5C9.4 20.4 12 23 16 23S22.6 20.4 22.6 15.5V4.6Q24.5 4 26.4 4.6V16C26.4 23.4 22.4 28 16 28S5.6 23.4 5.6 16Z\"/><path fill=\"#ffc22e\" d=\"M16 4.6C17.7 10 18.3 17 17.9 23.4H14.1C13.7 17 14.3 10 16 4.6Z\"/></g></svg>"
print(o)
