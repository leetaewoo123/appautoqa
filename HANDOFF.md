# 작업 인계 (다른 PC에서 이어서 하기)

> 집 PC의 Claude Code에서 이 저장소를 연 뒤 **"HANDOFF.md 읽고 이어서 하자"** 라고 말하면 된다.
> 마지막 업데이트: 2026-12-11

## 0. 처음 시작하기 (아무것도 설치되지 않은 Windows PC 기준, VS Code 없어도 됨)

1. 설치 (처음 한 번만, 순서대로)
   - Git : https://git-scm.com → 기본 옵션으로 설치 (Git Bash가 같이 설치됨)
   - Node.js LTS : https://nodejs.org → 기본 옵션으로 설치
   - Claude Code : **Git Bash**를 열고 `npm install -g @anthropic-ai/claude-code` (또는 Claude 데스크톱 앱)
     - 처음 `claude` 실행 시 Claude 계정 로그인 필요
2. 저장소 받기 — Git Bash에서 실행. 비공개 저장소라 처음에 GitHub 로그인 창이 뜨면 **개인 계정(leetaewoo123)** 으로 로그인
   ```bash
   git clone https://github.com/leetaewoo123/appautoqa.git
   cd appautoqa
   claude
   ```
3. Claude Code에서 **"HANDOFF.md 읽고 예외 케이스 분석 이어서 하자"** 라고 말하기
4. 폰 분석에 필요한 Python, adb 설치는 아래 6번 참고 (Claude Code에 도와달라고 해도 됨)

## 1. 프로젝트 한 줄 요약

메가커피 Android 앱의 주문 흐름(메뉴 선택 → 옵션 선택 → 장바구니 담기)을 테스트 설계하고,
기준에 따라 선정한 케이스를 Appium으로 자동화하는 개인 QA 포트폴리오.
"테스트를 설계하고, 기준을 가지고 자동화하는 QA"로 보이는 것이 목표.

## 2. 지금까지 한 것

- 원래 설계서(PDF)의 TC-ORDER-01~04를 실제 단말에서 수동으로 사전 탐색 → 모두 기대대로 동작.
- 사전 탐색에서 발견한 동작으로 케이스 보강 → TC-ORDER-01~11 + 각 TC에 예외/경계값 스텝 추가.
- 자동화 선정 기준(필수: 안전성·안정성 / 점수: 반복성·명확성·수동비용·유지보수) 정의 및 적용.
  - **결과: 01~10 자동화, 11(매장 변경) 수동.** 이 판정은 확정 사항.
- 설계 문서: `docs/` (엑셀, PDF). 원본 데이터는 `docs/tc-data.js` 하나.

## 3. 다음 할 일

### 3-1. 예외 케이스 분석 (단말에서 실제 동작 확인) ← 다음 작업

새로 추가한 예외/경계값 스텝의 **기대 결과가 실제 앱 동작과 맞는지** 단말에서 확인한다.
(예상 소요 40분~1시간)

| 묶음 | 확인할 스텝 |
|---|---|
| 옵션 화면 | 01-6 옵션 없이 담기, 01-7 담기 2회 연속 클릭, 02-5 수량 20 + 유료 옵션, 02-6 20→19, 03-7 샷 선택 그룹 변경, 03-8 선택/해제 반복, 05-4 온도별 옵션 혼합, 05-5 복원 상태로 담기, 06-4 해제 후 재선택, 06-5 당도 선택 복수 선택 |
| 장바구니 | 04-6 재진입 유지, 04-7 삭제 취소, 07 전체(15+5, +1), 08 전체(다른 온도, 옵션 선택 순서), 09 전체(전체선택 해제, 미선택 삭제) |
| 앱 상태 | 10 전체(재실행, 백그라운드), 11-3 매장 변경 안내에서 취소 |

- 실제 동작이 기대 결과와 다르면 **테스트를 실제 동작에 맞추지 말고**, 결함인지 / 기대 결과를 잘못 적은 것인지 구분해서 사용자에게 보고하고 결정을 받는다.
- 확인 결과에 따라 `docs/tc-data.js`의 기대 결과를 수정하고 `npm run docs`로 엑셀/PDF 재생성.
- 이 분석은 사전 탐색이므로 **결과 칸(RESULTS)에는 기입하지 않는다.** 결과는 자동화 실행 후에 채운다.
- 확인 필요(미확정): TC-05에서 ICE→HOT 초기화는 사용자가 "의도된 동작"이라고 확인함. HOT→ICE로 돌아올 때 **이전 값 복원**도 의도된 동작인지는 명시적으로 확인받지 않았음.

### 3-2. 자동화 저장소 구현

- Appium(UiAutomator2) + WebdriverIO + TypeScript, Screen Object 패턴.
- 테스트 이름에 TC ID 포함 (설계서 TC ↔ 스크립트 1:1).
- 메뉴명/옵션명/가격은 테스트 데이터로 분리. 매장명은 `.env`.
- 금지 버튼 클릭 차단 가드, 테스트 종료 시 테스트가 담은 상품만 삭제.

## 4. 반드시 지킬 규칙

- **결제/주문은 절대 하지 않는다.** 주문하기, 바로 주문, QR로 주문하기, 결제, 선물하기, 메가월렛, 충전, 구매 버튼은 누르지 않는다. 누르는 버튼은 **담기**까지만.
- 매장은 **단말 위치 기준 가장 가까운 매장**을 사용. 매장명은 코드/문서에 쓰지 않고 `.env`에만 둔다.
- 장바구니는 시작 시 0개였다. 테스트가 담은 상품만 삭제해서 원래 상태로 되돌린다.
- TC-11 매장 변경은 **안내 팝업에서 취소**까지만 확인. 실제 변경은 사용자 허락을 받고, 확인 후 원래 매장으로 되돌린다.
- 단말은 개인 계정으로 로그인되어 있다 → **단말 캡처를 저장소에 올리지 않는다** (`.explore/`, `*.png`는 gitignore).
- 커밋은 개인 계정으로만: `git config user.name leetaewoo123`, `git config user.email 96154411+leetaewoo123@users.noreply.github.com` (저장소 로컬 설정).
- 대화는 한국어로.

## 5. 앱 탐색 메모

- 앱: `co.kr.waldlust.megacoffee` (v2.1.3), 실행 액티비티 `.ui.main.MainActivity`
- 단말: SM-S928N (Galaxy S24 Ultra), Android 17
- Compose UI라 resource-id가 거의 없음 → 텍스트/content-desc 기반으로 찾는다.
- 하단 "메가오더" 탭은 텍스트 없는 아이콘. 실행 시 이벤트 팝업("닫기")이나 일시적인 네트워크 팝업이 뜰 수 있음 → 앱 재실행.
- 진입 경로: 메가오더 → 매장 선택 → "매장 선택하기" → 커피 → 아메리카노 → 옵션 선택 화면.
- 옵션 선택 창(바텀시트)은 뒤로가기 키로 안 닫힘 → content-desc `닫기버튼`.
- 확인된 문구: `최대 20개까지 주문할 수 있습니다.`, `최대 1개까지 선택할 수 있습니다.`, `장바구니에 추가했습니다.`, `선택한 메뉴를 삭제하시겠습니까?`, `장바구니가 비어 있습니다.`
- 가격: ICE 2,000 / HOT 1,700 / 2샷 추가 +1,200 / 샷 추가 +600 / 휘핑추가 +500 / 타피오카 펄 +700 / 연유 추가 +700 / 저당 스테비아 +600
- 장바구니 수량 −/+ 버튼과 삭제(X)는 텍스트가 없어 좌표(bounds)로 찾는다.

## 6. 집 PC 환경 준비

1. Node.js 설치 후 `npm install` (문서 재생성용: exceljs, playwright)
   - PDF 생성에 브라우저가 필요하면 `npx playwright install chromium`
2. Android platform-tools(adb) : https://developer.android.com/tools/releases/platform-tools
   → 압축 해제 (예: `C:\platform-tools`) → 시스템 환경 변수 PATH에 추가
   - 삼성 단말이 인식 안 되면 Samsung Android USB Driver 설치
   - 단말: 설정 → 휴대전화 정보 → 소프트웨어 정보 → 빌드번호 7번 탭(개발자 모드) → 개발자 옵션 → USB 디버깅 켜기
   - USB 연결 후 단말에 뜨는 "USB 디버깅 허용" 승인 → `adb devices`에 `device`로 보이면 성공
3. Python 3 : https://www.python.org → 설치 시 **"Add python.exe to PATH" 체크** (단말 탐색 도구용)
4. 자동화 단계에서: `npm i -g appium` → `appium driver install uiautomator2`

### 단말 탐색 도구 (`tools/`)

```bash
bash tools/dump.sh 이름          # 현재 화면의 텍스트/버튼 목록 출력 (.explore/에 저장)
python tools/tap.py "담기"       # 텍스트로 찾아 탭 (금지 문구가 있으면 탭을 거부)
python tools/tap.py "토핑" 0 --contains
python tools/tap.py --xy 120 212 --expect "옵션 선택"   # 좌표 탭은 화면 문구 확인 필수
```

- tap.py는 메가커피 앱 화면이 아니면 탭하지 않는다. **화면 확인 없이 좌표를 연달아 누르지 않는다** (2026-12-14 다른 앱이 열린 사고 이후 규칙).
- Git Bash에서 adb로 `/sdcard` 경로를 쓸 때는 `MSYS_NO_PATHCONV=1`이 필요하다 (스크립트에 포함됨).
