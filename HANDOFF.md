# 작업 인계 (다른 PC에서 이어서 하기)

> 집 PC의 Claude Code에서 이 저장소를 연 뒤 **"HANDOFF.md 읽고 이어서 하자"** 라고 말하면 된다.
> 마지막 업데이트: 2026-12-15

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
3. Claude Code에서 **"HANDOFF.md 읽고 자동화 구현 이어서 하자"** 라고 말하기
4. 폰 분석에 필요한 Python, adb 설치는 아래 6번 참고 (Claude Code에 도와달라고 해도 됨)

## 1. 프로젝트 한 줄 요약

메가커피 Android 앱의 주문 흐름(메뉴 선택 → 옵션 선택 → 장바구니 담기)을 테스트 설계하고,
기준에 따라 선정한 케이스를 Appium으로 자동화하는 개인 QA 포트폴리오.
"테스트를 설계하고, 기준을 가지고 자동화하는 QA"로 보이는 것이 목표.

## 2. 지금까지 한 것

- 원래 설계서(PDF)의 TC-ORDER-01~04를 실제 단말에서 수동으로 사전 탐색 → 모두 기대대로 동작.
- 사전 탐색에서 발견한 동작으로 케이스 보강 → TC-ORDER-01~11 + 각 TC에 예외/경계값 스텝 추가.
- 자동화 선정 기준(필수: 안전성·안정성 / 점수: 반복성·명확성·수동비용·유지보수) 정의 및 적용.
  - **결과: 01~10 자동화, 11(매장 변경)·12(품절 메뉴) 수동.** 이 판정은 확정 사항.
- 설계 문서: `docs/` (엑셀, PDF). 원본 데이터는 `docs/tc-data.js` 하나.
- 예외 케이스 분석 완료 (12-14). 문서 반영 완료 (12-15):
  - **이슈 I-01**: 같은 상품을 다시 담으면 20을 넘어 담김 (20+1, 19+2 → 21).
    요구사항 명세가 없어 **'결함 의심(요구사항 확인 필요)'** 으로 분류. 옵션 화면 상한(20)과의 불일치가 판단 근거.
    TC-07 기대 결과(최대 20)는 유지 → 자동화 실행 시 07-3, 07-5는 FAIL이 정상.
  - 기대 결과 수정: 03-7(샷 그룹 '최대 1개' 팝업), 08-3(장바구니엔 합계 없음, 상품별 금액), 11(안내 없이 즉시 변경, 장바구니 유지).
  - 스텝 추가: 01-8 메뉴 더보기 시 옵션 유지, 04-3 아이콘 숫자 = 전체 수량, 07-5 19+2.
  - TC-ORDER-12 품절 메뉴 추가 (수동). 품절 버튼은 사전예약(실제 주문)으로 이어질 수 있어 누르지 않음.
  - 필수 옵션(온도)은 항상 기본 선택 → 미선택 상황 테스트 불가, TC 작성 안 함.
  - 삭제한 상품이 화면 꺼짐 후 1회 다시 나타남, 재현 안 됨 → 관찰 사항으로만 기록.
- 이 분석은 사전 탐색이므로 **결과 칸(RESULTS)에는 기입하지 않았다.** 결과는 자동화 실행 후에 채운다.

## 3. 다음 할 일

### 3-1. 자동화 구현 — 완료, 단말 실행 완료 (2026-12-15)

- 구조와 실행 방법은 README.md 참고. Appium + Python + pytest, Screen Object.
- **실행 결과: 10건 중 PASS 9건, FAIL 1건 (TC-07 스텝 3~5, 이슈 I-01 재현).** `docs/results.json` → PDF/엑셀 반영 완료.
- 실행 후 단말 상태: 메가커피 메뉴 화면, 장바구니 0개, 화면 꺼짐 방지 원래 값(0)으로 복구.
- 단말 실행 시 주의사항 (실제로 겪은 것):
  - Appium 서버는 `ANDROID_HOME`이 필요하다. adb가 `C:\platform-tools`에 있으면 `ANDROID_HOME=C:\`로 띄운다.
  - 실행 중 화면이 꺼지면 잠금 화면이 떠서 안전장치가 멈춘다. 사용자 허락을 받고 `adb shell svc power stayon usb`, 끝나면 `svc power stayon false`.
  - 단말에 설정 앱이 열려 있으면 화면 전환 순간 그 창이 page source에 섞인다 → `core/app.py`의 `BACKGROUND_OK`로 제외 처리함.
  - 앱 시작 직후에는 화면이 비어 있다 → 메뉴 진입 시 기다리도록 처리함.
  - 옵션 목록은 빠르게 스와이프하면 관성으로 끝까지 넘어간다 → 스와이프 속도 1000으로 고정.
- TC-11, 12 수동 수행 PASS (2026-12-15, 사용자 수행) → results.json 기입 완료. 전체 12건 중 PASS 11, FAIL 1.
- 다음 할 일 후보: 실행 리포트(pytest-html 등) 추가.
- `.env`(gitignore)에 `DEVICE_UDID`, `STORE_NAME` 필요 (`.env.example` 참고).

## 4. 반드시 지킬 규칙

- **결제/주문은 절대 하지 않는다.** 주문하기, 바로 주문, QR로 주문하기, 결제, 선물하기, 메가월렛, 충전, 구매 버튼은 누르지 않는다. 누르는 버튼은 **담기**까지만.
- 매장은 **단말 위치 기준 가장 가까운 매장**을 사용. 매장명은 코드/문서에 쓰지 않고 `.env`에만 둔다.
- 장바구니는 시작 시 0개였다. 테스트가 담은 상품만 삭제해서 원래 상태로 되돌린다.
- 매장 변경은 안내 없이 바로 바뀐다. 매장을 바꿀 때는 사용자 허락을 받고, 확인 후 원래 매장으로 되돌린다.
- 실제 동작이 기대 결과와 다르면 **테스트를 실제 동작에 맞추지 말고**, 결함인지 / 기대 결과를 잘못 적은 것인지 구분해서 사용자에게 보고하고 결정을 받는다.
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
