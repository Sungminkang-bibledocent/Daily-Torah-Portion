# 매일 토라포션

유대력(히브리력)과 주간 토라포션, 오늘의 알리야·하프타라·절기를 한 화면에서 보는 한국어 묵상 앱입니다.
PWA(웹앱)이자 Capacitor로 감싼 Android/iOS 앱 프로젝트입니다.

- **개인정보처리방침 (공개 URL)**: https://sungminkang-bibledocent.github.io/daily-torah-portion/privacy-policy.html
- 홈페이지: https://bibledocent.org
- 문의: info@bibledocent.org

앱은 회원가입·로그인·광고·분석 도구가 없고, 어떤 개인정보도 수집하거나 전송하지 않습니다.
메모와 “읽음” 표시는 이용자 기기(localStorage)에만 저장됩니다.

## 폴더 구성

```
daily-torah-portion/
├── www/                         ← 웹앱 본체 (PWA, 스토어 앱에도 이 폴더가 들어감)
│   ├── index.html               ← 앱 화면 (유대력·파라샤·알리야·하프타라·절기·메모·강의/도서 링크)
│   ├── manifest.json            ← 앱 이름·아이콘·색상 정보
│   ├── sw.js                    ← 오프라인 캐싱 Service Worker
│   └── icons/                   ← PWA 아이콘 (알레프 א)
├── store-assets/                ← 스토어 등록용 자산
│   ├── privacy-policy.html      ← 개인정보처리방침 (docs/privacy-policy.html 과 같은 내용)
│   ├── store-listing-ko.md      ← 스토어 등록 문구·데이터 안전 답변
│   ├── screenshots/             ← Play 스크린샷 4장 (1080×1920)
│   ├── android-res/             ← Android 런처 아이콘 (Capacitor res/ 구조)
│   ├── play-store-icon-512.png · feature-graphic-1024x500.png · app-store-icon-1024.png
├── docs/                        ← GitHub Pages (main /docs) 공개 페이지
│   ├── index.html               ← 안내 페이지
│   └── privacy-policy.html      ← 개인정보처리방침
├── tools/make_icons.py          ← 아이콘 재생성 스크립트 (Python + Pillow)
├── capacitor.config.json        ← Capacitor 설정 (appId com.bibledocent.dailytorahportion, webDir www)
├── package.json                 ← Capacitor 9.2.1 의존성·스크립트
└── .github/workflows/build-android.yml  ← Android AAB 자동 빌드
```

## 로컬에서 실행

```bash
python3 -m http.server 4173 --directory www   # 브라우저에서 http://localhost:4173
```

## Android 빌드

Node.js 24 이상, JDK 21, Android SDK가 필요합니다.

```bash
npm install
npx cap add android
cp -R store-assets/android-res/. android/app/src/main/res/
npx cap sync android
cd android && ./gradlew bundleRelease
```

결과물: `android/app/build/outputs/bundle/release/app-release.aab`

### GitHub Actions 자동 빌드

`main` 브랜치에 푸시하거나 **Actions → Build Android AAB → Run workflow** 로 실행합니다.
워크플로는 `npm install` → `npx cap add android` → `npx cap sync android` → `./gradlew bundleRelease` 를 수행하고
`.aab` 와 테스트용 debug `.apk` 를 아티팩트로 올립니다.

서명된 release AAB를 만들려면 저장소 **Settings → Secrets and variables → Actions** 에 아래 4개 Secret을 등록하세요.
값이 없으면 **unsigned AAB + debug APK** 를 만들어 검증용으로 올립니다.

| Secret | 설명 |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | 업로드 키 저장소(.jks/.keystore) 파일을 base64로 인코딩한 값 (`base64 -w0 daily-torah-portion.jks`) |
| `ANDROID_KEYSTORE_PASSWORD` | 키 저장소 비밀번호 |
| `ANDROID_KEY_ALIAS` | 키 별칭 (alias) |
| `ANDROID_KEY_PASSWORD` | 키 비밀번호 |

> ⚠️ 서명 키(keystore)와 비밀번호는 분실하면 앱 업데이트를 올릴 수 없습니다. 안전한 곳에 백업하세요.

## iOS 빌드 (macOS + Xcode)

```bash
npm install
npx cap add ios
cp store-assets/app-store-icon-1024.png ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png
npx cap sync ios
npx cap open ios


```

## 개인정보처리방침 공개 주소 (GitHub Pages)

저장소 **Settings → Pages** 에서 Source를 **Deploy from a branch → main → /docs** 로 설정하면 아래 주소로 공개됩니다.

- https://sungminkang-bibledocent.github.io/daily-torah-portion/privacy-policy.html
- https://sungminkang-bibledocent.github.io/daily-torah-portion/
