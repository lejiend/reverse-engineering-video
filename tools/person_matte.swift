// Person cut-out (matte) for every frame of a video, with Apple's Vision framework. Runs on this Mac only.
// Build once:  swiftc -O person_matte.swift -o person_matte
// Use:         ./person_matte in.mp4 START END [fg] |   (fg = person plus chair / held objects)
//              ./person_matte in.mp4 START END | ffmpeg -f rawvideo -pix_fmt gray -s WxH -r FPS -i - matte.mp4
// Prints "WxH FPS FRAMES" on stderr. Output: one 8-bit grey frame per video frame (white = person).
import AVFoundation
import Vision
import CoreImage

let a = CommandLine.arguments
guard a.count >= 2 else { FileHandle.standardError.write("usage: person_matte in.mp4 [start] [end]\n".data(using: .utf8)!); exit(2) }
let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let start = a.count > 2 ? Double(a[2])! : 0
let dur = CMTimeGetSeconds(asset.duration)
let end = a.count > 3 ? min(Double(a[3])!, dur) : dur
guard let track = asset.tracks(withMediaType: .video).first else { exit(3) }
let reader = try! AVAssetReader(asset: asset)
reader.timeRange = CMTimeRange(start: CMTime(seconds: start, preferredTimescale: 600), end: CMTime(seconds: end, preferredTimescale: 600))
let out = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
reader.add(out); reader.startReading()
let size = track.naturalSize.applying(track.preferredTransform)
let W = Int(abs(size.width)), H = Int(abs(size.height))
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let fgMode = a.count > 4 && a[4] == "fg"
let ctx = CIContext()
let stdout = FileHandle.standardOutput
var n = 0
var buf = [UInt8](repeating: 0, count: W * H)
let grey = CGColorSpaceCreateDeviceGray()
while let sb = out.copyNextSampleBuffer(), let px = CMSampleBufferGetImageBuffer(sb) {
    let h = VNImageRequestHandler(cvPixelBuffer: px, options: [:])
    var maskOpt: CVPixelBuffer? = nil
    if fgMode {
        // person plus what they sit on or hold: every salient foreground object
        let fg = VNGenerateForegroundInstanceMaskRequest()
        try! h.perform([fg])
        if let r = fg.results?.first { maskOpt = try? r.generateScaledMaskForImage(forInstances: r.allInstances, from: h) }
    } else {
        try! h.perform([req]); maskOpt = req.results?.first?.pixelBuffer
    }
    guard let mask = maskOpt else { stdout.write(Data(buf)); n += 1; continue }
    var img = CIImage(cvPixelBuffer: mask)
    let sx = CGFloat(W) / img.extent.width, sy = CGFloat(H) / img.extent.height
    img = img.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
    buf.withUnsafeMutableBytes { p in
        ctx.render(img, toBitmap: p.baseAddress!, rowBytes: W, bounds: CGRect(x: 0, y: 0, width: W, height: H), format: .L8, colorSpace: grey)
    }
    stdout.write(Data(buf)); n += 1
}
FileHandle.standardError.write("\(W)x\(H) \(track.nominalFrameRate) \(n)\n".data(using: .utf8)!)
