#!/bin/bash
# 雀かめ iPhoneアプリ版を作る（Mac で実行。Node.js と Xcode が必要）
#   使い方：このフォルダで  bash setup-ios.sh
#   2回目以降（アプリの中身だけ更新）も同じコマンドでよい
set -e
cd "$(dirname "$0")"

echo "== 1. 部品をインストール"
npm install

echo "== 2. アプリの中身（最新の雀かめ）をコピー"
npm run copy

echo "== 3. iPhone用のプロジェクトを作る（初回だけ）"
if [ ! -d ios ]; then npx cap add ios; fi
npx cap sync ios

echo "== 4. iPhoneの設定（横画面固定・カメラの許可・ステータスバー非表示）"
P=ios/App/App/Info.plist
PB=/usr/libexec/PlistBuddy
$PB -c "Delete :UISupportedInterfaceOrientations" "$P" 2>/dev/null || true
$PB -c "Add :UISupportedInterfaceOrientations array" "$P"
$PB -c "Add :UISupportedInterfaceOrientations:0 string UIInterfaceOrientationLandscapeRight" "$P"
$PB -c "Add :UISupportedInterfaceOrientations:1 string UIInterfaceOrientationLandscapeLeft" "$P"
$PB -c "Delete :UISupportedInterfaceOrientations~ipad" "$P" 2>/dev/null || true
$PB -c "Add :UISupportedInterfaceOrientations~ipad array" "$P"
$PB -c "Add :UISupportedInterfaceOrientations~ipad:0 string UIInterfaceOrientationLandscapeRight" "$P"
$PB -c "Add :UISupportedInterfaceOrientations~ipad:1 string UIInterfaceOrientationLandscapeLeft" "$P"
$PB -c "Delete :NSCameraUsageDescription" "$P" 2>/dev/null || true
$PB -c "Add :NSCameraUsageDescription string 手牌や河を撮影して牌を読み取るためにカメラを使います" "$P"
$PB -c "Delete :UIStatusBarHidden" "$P" 2>/dev/null || true
$PB -c "Add :UIStatusBarHidden bool true" "$P"
$PB -c "Delete :UIViewControllerBasedStatusBarAppearance" "$P" 2>/dev/null || true
$PB -c "Add :UIViewControllerBasedStatusBarAppearance bool false" "$P"
$PB -c "Delete :UIRequiresFullScreen" "$P" 2>/dev/null || true
$PB -c "Add :UIRequiresFullScreen bool true" "$P"

echo "== 5. アプリのアイコン"
ICON=ios/App/App/Assets.xcassets/AppIcon.appiconset
if [ -d "$ICON" ]; then sips -z 1024 1024 ../icon-512.png --out "$ICON/AppIcon-512@2x.png" >/dev/null; fi

echo "== 6. Xcode を開きます（Signing でチームを選んで ▶ で実機に入れてください）"
npx cap open ios
