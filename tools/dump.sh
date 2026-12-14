# 현재 화면 UI 트리를 덤프해 요약 출력 + 스크린샷 저장. 사용: bash tools/dump.sh <이름>
export MSYS_NO_PATHCONV=1
S="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))/.explore"; mkdir -p "$S"   # 캡처에 개인정보가 있을 수 있어 gitignore 폴더에 저장
adb shell uiautomator dump /sdcard/u.xml >/dev/null && adb pull /sdcard/u.xml "$S/$1.xml" >/dev/null && adb shell rm /sdcard/u.xml
adb exec-out screencap -p > "$S/$1.png"
python - "$S/$1.xml" <<'PY'
import sys, xml.etree.ElementTree as ET
for n in ET.parse(sys.argv[1]).getroot().iter('node'):
    t, d, r = n.get('text'), n.get('content-desc'), n.get('resource-id')
    if t or d or (n.get('clickable')=='true'):
        print(f"{'C' if n.get('clickable')=='true' else ' '} {n.get('class').split('.')[-1]:<14} text={t!r:<28} desc={d!r:<20} id={r.split('/')[-1] if r else ''} {n.get('bounds')}")
PY
