import AVFoundation
// usage: tts <jobs file>    each line: <output.wav> TAB <text>    macOS voice "Linh" (vi-VN), native sample rate
let lines = try! String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8).split(separator: "\n").map { $0.split(separator: "\t", maxSplits: 1).map(String.init) }
guard let voice = AVSpeechSynthesisVoice.speechVoices().first(where: { $0.language == "vi-VN" }) else { print("no Vietnamese voice"); exit(1) }
let synth = AVSpeechSynthesizer()
var i = 0, file: AVAudioFile? = nil, failed = 0
func next() {
    guard i < lines.count else { print("rendered \(i), failed \(failed), voice \(voice.name)"); exit(failed == 0 ? 0 : 1) }
    let out = lines[i][0], u = AVSpeechUtterance(string: lines[i][1]); i += 1
    u.voice = voice; u.rate = AVSpeechUtteranceDefaultSpeechRate * 0.92
    let part = out + ".part.wav"; file = nil; var ended = false
    synth.write(u) { buf in
        guard let b = buf as? AVAudioPCMBuffer, !ended else { return }
        if b.frameLength == 0 {
            ended = true; let ok = file != nil; file = nil
            if ok { try? FileManager.default.removeItem(atPath: out); do { try FileManager.default.moveItem(atPath: part, toPath: out) } catch { failed += 1 } } else { failed += 1; print("empty:", out) }
            DispatchQueue.main.async { next() }; return
        }
        if file == nil { file = try? AVAudioFile(forWriting: URL(fileURLWithPath: part), settings: [AVFormatIDKey: kAudioFormatLinearPCM, AVSampleRateKey: b.format.sampleRate, AVNumberOfChannelsKey: 1, AVLinearPCMBitDepthKey: 16, AVLinearPCMIsFloatKey: false], commonFormat: b.format.commonFormat, interleaved: b.format.isInterleaved) }
        try? file?.write(from: b)
    }
}
DispatchQueue.main.async { next() }
RunLoop.main.run()
