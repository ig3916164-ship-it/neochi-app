#!/usr/bin/env python3
"""npx cap add ios のあとに実行。iOSプロジェクトに必要な設定を書き込む。"""
import os, plistlib, re, shutil, glob

# Swiftで直接鳴らす試験（他のアプリと一緒に鳴らせるか）：Web側から postMessage で play / vol / stop を受け取る
NATIVE_EXT = """

// MARK: - ねおちレシピ：Swiftで直接鳴らす（他のアプリと一緒に鳴らせる）
extension AppDelegate: WKScriptMessageHandler {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let d = message.body as? [String: Any], let cmd = d["cmd"] as? String, let id = d["id"] as? String else { return }
        let vol = Float((d["vol"] as? Double) ?? 0)
        switch cmd {
        case "play":
            guard let path = d["path"] as? String else { return }
            let url = Bundle.main.bundleURL.appendingPathComponent("public").appendingPathComponent(path)
            do {
                if !NeochiSleep.shared.active {
                    let ses = AVAudioSession.sharedInstance()
                    try ses.setCategory(.playback, mode: .default, options: [.mixWithOthers])
                    try ses.setActive(true)
                }
                let p = try AVAudioPlayer(contentsOf: url)
                p.numberOfLoops = -1
                p.volume = vol
                p.prepareToPlay()
                neochiPlayers[id]?.stop()
                neochiPlayers[id] = p
                p.play()
                neochiNatReply(id, ok: true, msg: "")
            } catch {
                neochiNatReply(id, ok: false, msg: String(describing: error))
            }
        case "vol":
            neochiPlayers[id]?.volume = vol
        case "stop":
            neochiPlayers[id]?.stop()
            neochiPlayers[id] = nil
        case "session":
            // Web側で「音の時計が止まっている」と分かったとき：オーディオセッションを有効にし直す
            neochiAudio()
        case "sleepStart":
            let ig = (d["ignore"] as? [String]) ?? []
            let cl = (d["clips"] as? Bool) ?? true
            let fu = (d["full"] as? Bool) ?? false
            NeochiSleep.shared.alarmAt = (d["alarm"] as? Double) ?? 0
            NeochiSleep.shared.alarmWin = (d["win"] as? Double) ?? 0
            NeochiSleep.shared.onEvent = { [weak self] k, o in self?.neochiSleepSend(k, o) }
            AVAudioSession.sharedInstance().requestRecordPermission { ok in
                DispatchQueue.main.async {
                    if !ok { self.neochiSleepSend("start", ["ok": false, "err": "mic"]); return }
                    if let err = NeochiSleep.shared.start(ignore: ig, clips: cl, full: fu) {
                        self.neochiAudio()
                        self.neochiSleepSend("start", ["ok": false, "err": err])
                    } else {
                        self.neochiSleepSend("start", ["ok": true])
                    }
                }
            }
        case "sleepStop":
            let r = NeochiSleep.shared.stop()
            neochiAudio()
            neochiSleepSend("stop", r)
        case "sleepStatus":
            neochiSleepSend("status", NeochiSleep.shared.status())
        case "sleepAlarmOff":
            NeochiSleep.shared.alarmOff()
        case "sleepSnooze":
            NeochiSleep.shared.snooze((d["min"] as? Double) ?? 5)
        case "sleepAlarm":
            NeochiSleep.shared.alarmAt = (d["alarm"] as? Double) ?? 0
            NeochiSleep.shared.alarmWin = (d["win"] as? Double) ?? 0
        case "sleepDel":
            if let p = d["path"] as? String { NeochiSleep.deleteFile(p) }
        case "sleepDelAll":
            NeochiSleep.deleteAll()
        default:
            break
        }
    }
    func neochiSleepSend(_ kind: String, _ obj: [String: Any]) {
        guard let data = try? JSONSerialization.data(withJSONObject: obj), let js = String(data: data, encoding: .utf8) else { return }
        DispatchQueue.main.async {
            (self.window?.rootViewController as? CAPBridgeViewController)?.bridge?.webView?.evaluateJavaScript("window.__sleep&&window.__sleep('\\(kind)',\\(js))", completionHandler: nil)
        }
    }
    func neochiNatReply(_ id: String, ok: Bool, msg: String) {
        let m = msg.replacingOccurrences(of: "\\\\", with: "").replacingOccurrences(of: "'", with: "").replacingOccurrences(of: "\\n", with: " ")
        DispatchQueue.main.async {
            (self.window?.rootViewController as? CAPBridgeViewController)?.bridge?.webView?.evaluateJavaScript("window.__natReply&&window.__natReply('\\(id)',\\(ok),'\\(m)')", completionHandler: nil)
        }
    }
}
"""


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, 'ios', 'App', 'App')

# 1) Info.plist
p = os.path.join(APP, 'Info.plist')
with open(p, 'rb') as f:
    pl = plistlib.load(f)
pl['CFBundleDisplayName'] = 'ねおちレシピ'
pl['NSMicrophoneUsageDescription'] = '睡眠の記録で、いびきや寝言などを聞き分けて、鳴ったところだけ短く録音するためにマイクを使います。録音はこのiPhoneの中だけに保存され、どこにも送られません。'
modes = pl.get('UIBackgroundModes', [])
if 'audio' not in modes:
    modes.append('audio')
pl['UIBackgroundModes'] = modes                      # 画面を消しても音を流す
pl['ITSAppUsesNonExemptEncryption'] = False          # 輸出コンプライアンス質問を省略
pl['UISupportedInterfaceOrientations'] = ['UIInterfaceOrientationPortrait']
pl['UIStatusBarStyle'] = 'UIStatusBarStyleLightContent'
pl['UIViewControllerBasedStatusBarAppearance'] = False
# 広告（Google AdMob）：テスト版はGoogle公式のテスト用アプリID。本番ではAdMobで発行したIDに差し替える
pl['GADApplicationIdentifier'] = os.environ.get('ADMOB_APP_ID', 'ca-app-pub-3940256099942544~1458002511')
sk = pl.get('SKAdNetworkItems', [])
if not any(x.get('SKAdNetworkIdentifier') == 'cstr6suwn9.skadnetwork' for x in sk):
    sk.append({'SKAdNetworkIdentifier': 'cstr6suwn9.skadnetwork'})
pl['SKAdNetworkItems'] = sk
with open(p, 'wb') as f:
    plistlib.dump(pl, f)
print('Info.plist patched')

# 2) AppDelegate.swift: 再生用のオーディオセッション
#    ・消音スイッチ中も鳴る／画面オフ・バックグラウンドでも続く
#    ・mixWithOthers：YouTubeなど他のアプリが鳴っても止められない（着信はiOSが止める）
p = os.path.join(APP, 'AppDelegate.swift')
s = open(p, encoding='utf-8').read()
if 'neochiAudio' not in s:
    s = s.replace('import UIKit', 'import UIKit\nimport AVFoundation\nimport SoundAnalysis', 1)
    helper = (
        '\n    func neochiAudio() {\n'
        '        if NeochiSleep.shared.active { return }  // 睡眠の記録中は録音できる設定のまま\n'
        '        let ses = AVAudioSession.sharedInstance()\n'
        '        // すでに正しい設定なら設定は触らない（触り直すと再生中の音が一瞬途切れるため）。\n'
        '        // ただし「有効にする」は毎回やる：長く離れたあとや他のアプリのあとに、設定は残ったまま無効になっていて、\n'
        '        // 音の時計が止まったまま（作り直しても無音）になっていた。すでに有効なら何も起きない\n'
        '        if ses.category == .playback && ses.categoryOptions.contains(.mixWithOthers) { try? ses.setActive(true); return }\n'
        '        do {\n'
        '            try ses.setCategory(.playback, mode: .default, options: [.mixWithOthers])\n'
        '            try ses.setActive(true)\n'
        '        } catch { print("AVAudioSession error: \\(error)") }\n'
        '    }\n'
        '    var neochiTimer: Timer?\n'
        '    func neochiGuard() {\n'
        '        neochiTimer?.invalidate()\n'
        '        neochiTimer = Timer.scheduledTimer(withTimeInterval: 1.0, repeats: true) { [weak self] _ in\n'
        '            let ses = AVAudioSession.sharedInstance()\n'
        '            if ses.category != .playback || !ses.categoryOptions.contains(.mixWithOthers) { self?.neochiAudio() }\n'
        '        }\n'
        '        RunLoop.main.add(neochiTimer!, forMode: .common)\n'
        '    }\n'
        '    func neochiWebView() {\n'
        '        DispatchQueue.main.async {\n'
        '            if !self.neochiMsgOn, let wv = (self.window?.rootViewController as? CAPBridgeViewController)?.bridge?.webView {\n'
        '                wv.configuration.userContentController.add(self, name: "neochiNative")\n'
        '                self.neochiMsgOn = true\n'
        '            }\n'
        '            if let sv = (self.window?.rootViewController as? CAPBridgeViewController)?.bridge?.webView?.scrollView {\n'
        '                sv.showsVerticalScrollIndicator = false\n'
        '                sv.showsHorizontalScrollIndicator = false\n'
        '            }\n'
        '        }\n'
        '    }\n'
        '    // iPhone本体の音量をアプリ（Web側）へ伝える：音を大きくしたときの雑音おさえに使う\n'
        '    var neochiVolObs: NSKeyValueObservation?\n'
        '    var neochiPlayers: [String: AVAudioPlayer] = [:]\n'
        '    var neochiMsgOn = false\n'
        '    func neochiVolWatch() {\n'
        '        neochiVolObs = AVAudioSession.sharedInstance().observe(\\.outputVolume, options: [.initial, .new]) { [weak self] ses, _ in\n'
        '            self?.neochiSendVol(ses.outputVolume)\n'
        '        }\n'
        '    }\n'
        '    func neochiSendVol(_ v: Float) {\n'
        '        DispatchQueue.main.async {\n'
        '            (self.window?.rootViewController as? CAPBridgeViewController)?.bridge?.webView?.evaluateJavaScript("window.__sysVol&&window.__sysVol(\\(v))", completionHandler: nil)\n'
        '        }\n'
        '    }\n'
        '    @objc func neochiInterrupt(_ n: Notification) {\n'
        '        guard let v = n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,\n'
        '              let t = AVAudioSession.InterruptionType(rawValue: v) else { return }\n'
        '        if t == .ended { neochiAudio(); NeochiSleep.shared.resumeIfNeeded(); for p in neochiPlayers.values where !p.isPlaying { p.play() } }\n'
        '    }\n'
    )
    s, n = re.subn(r'(class AppDelegate[^{]*\{)', lambda m: m.group(1) + helper, s, count=1)
    assert n == 1, 'class not found'
    s, n = re.subn(r'(didFinishLaunchingWithOptions[^{]*\{)', lambda m: m.group(1) + '\n        application.applicationSupportsShakeToEdit = false  // 振ると出る「取り消す」を出さない\n        neochiAudio()\n        neochiGuard()\n        neochiVolWatch()\n        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { [weak self] in self?.neochiSendVol(AVAudioSession.sharedInstance().outputVolume) }\n        NotificationCenter.default.addObserver(self, selector: #selector(neochiInterrupt(_:)), name: AVAudioSession.interruptionNotification, object: nil)\n', s, count=1)
    assert n == 1, 'didFinishLaunching not found'
    for fn in ['applicationWillResignActive', 'applicationDidEnterBackground', 'applicationDidBecomeActive']:
        extra = '\n        neochiWebView()\n        neochiSendVol(AVAudioSession.sharedInstance().outputVolume)' if fn == 'applicationDidBecomeActive' else ''
        s = re.sub(r'(func ' + fn + r'\(_ application: UIApplication\) \{)', lambda m: m.group(1) + '\n        neochiAudio()' + extra, s, count=1)
    if 'import WebKit' not in s:
        s = s.replace('import Capacitor', 'import Capacitor\nimport WebKit', 1)
    s += NATIVE_EXT
    s += open(os.path.join(ROOT, 'scripts', 'sleep_swift.txt'), encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(s)
print('AppDelegate patched')

# 3) 最低iOSを15.0へ（新しいXcodeは14.0を受け付けない）
pb = os.path.join(ROOT, 'ios', 'App', 'App.xcodeproj', 'project.pbxproj')
t = open(pb, encoding='utf-8').read()
t = re.sub(r'IPHONEOS_DEPLOYMENT_TARGET = 1[0-4]\.\d+;', 'IPHONEOS_DEPLOYMENT_TARGET = 15.0;', t)
open(pb, 'w', encoding='utf-8').write(t)
pf = os.path.join(ROOT, 'ios', 'App', 'Podfile')
if os.path.exists(pf):
    t = open(pf, encoding='utf-8').read()
    t = re.sub(r"platform :ios, '[\d.]+'", "platform :ios, '15.0'", t)
    hook = "  installer.pods_project.targets.each do |tg|\n    tg.build_configurations.each { |c| c.build_settings['IPHONEOS_DEPLOYMENT_TARGET'] = '15.0' }\n  end\n"
    if 'post_install do |installer|' in t and "= '15.0' }" not in t:
        t = t.replace('post_install do |installer|\n', 'post_install do |installer|\n' + hook, 1)
    elif 'post_install' not in t:
        t += '\npost_install do |installer|\n' + hook + 'end\n'
    open(pf, 'w', encoding='utf-8').write(t)
print('deployment target 15.0')

# 4) アイコンとスプラッシュ
icon = os.path.join(ROOT, 'resources', 'icon-1024.png')
for f in glob.glob(os.path.join(APP, 'Assets.xcassets', 'AppIcon.appiconset', '*.png')):
    shutil.copy(icon, f)
splash = os.path.join(ROOT, 'resources', 'splash-2732.png')
for f in glob.glob(os.path.join(APP, 'Assets.xcassets', 'Splash.imageset', '*.png')):
    shutil.copy(splash, f)
print('assets replaced')
