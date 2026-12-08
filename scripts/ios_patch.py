#!/usr/bin/env python3
"""npx cap add ios のあとに実行。iOSプロジェクトに必要な設定を書き込む。"""
import os, plistlib, re, shutil, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, 'ios', 'App', 'App')

# 1) Info.plist
p = os.path.join(APP, 'Info.plist')
with open(p, 'rb') as f:
    pl = plistlib.load(f)
pl['CFBundleDisplayName'] = 'ねおちレシピ'
modes = pl.get('UIBackgroundModes', [])
if 'audio' not in modes:
    modes.append('audio')
pl['UIBackgroundModes'] = modes                      # 画面を消しても音を流す
pl['ITSAppUsesNonExemptEncryption'] = False          # 輸出コンプライアンス質問を省略
pl['UISupportedInterfaceOrientations'] = ['UIInterfaceOrientationPortrait']
pl['UIStatusBarStyle'] = 'UIStatusBarStyleLightContent'
pl['UIViewControllerBasedStatusBarAppearance'] = False
with open(p, 'wb') as f:
    plistlib.dump(pl, f)
print('Info.plist patched')

# 2) AppDelegate.swift: 再生用のオーディオセッション（消音スイッチ中も鳴る・バックグラウンド継続）
p = os.path.join(APP, 'AppDelegate.swift')
s = open(p, encoding='utf-8').read()
if 'AVAudioSession' not in s:
    s = s.replace('import UIKit', 'import UIKit\nimport AVFoundation', 1)
    s, n = re.subn(
        r'(didFinishLaunchingWithOptions[^{]*\{)',
        r'\1\n        do {\n            try AVAudioSession.sharedInstance().setCategory(.playback, mode: .default, options: [])\n            try AVAudioSession.sharedInstance().setActive(true)\n        } catch { print("AVAudioSession error: \\(error)") }\n',
        s, count=1)
    assert n == 1, 'AppDelegate pattern not found'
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
