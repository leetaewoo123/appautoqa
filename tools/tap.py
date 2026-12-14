# 메가커피 앱 화면을 안전하게 탭하는 도구 (단말 탐색용)
#
# 안전장치
#  1) 탭하기 전에 매번 화면을 새로 읽고, 화면이 메가커피 앱(PKG)이 아니면 탭하지 않고 종료한다.
#  2) 실주문 방지: 금지 문구가 들어간 요소/영역은 절대 탭하지 않는다.
#  3) 좌표 탭(--xy)은 --expect로 지정한 문구가 화면에 있을 때만 탭한다 (화면 확인 없는 좌표 탭 금지).
#  4) 반복 탭(--repeat)도 매 회 1)~3)을 다시 확인한다.
#
# 사용
#  python tools/tap.py "텍스트" [n번째(0부터)] [--contains]
#  python tools/tap.py --xy X Y --expect "화면에 있어야 할 문구" [--repeat N]
import sys, re, subprocess, xml.etree.ElementTree as ET, os

os.environ['MSYS_NO_PATHCONV'] = '1'
PKG = 'co.kr.waldlust.megacoffee'
FORBIDDEN = ['바로 주문', '바로주문', '주문하기', '결제', '선물하기', '구매', '충전', '메가월렛']
# 덤프 파일은 저장소 밖으로 나가지 않도록 .explore/(gitignore)에 저장
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.explore')
os.makedirs(S, exist_ok=True)
CUR = os.path.join(S, 'cur.xml')


def fail(msg):
    sys.exit(f'중단: {msg}')


def read_screen():
    """현재 화면을 새로 읽는다. 이전 덤프가 남아 있으면 지우고 읽어서, 오래된 화면으로 판단하지 않게 한다."""
    if os.path.exists(CUR):
        os.remove(CUR)
    subprocess.run(['adb', 'shell', 'uiautomator', 'dump', '/sdcard/u.xml'], capture_output=True)
    subprocess.run(['adb', 'pull', '/sdcard/u.xml', CUR], capture_output=True)
    subprocess.run(['adb', 'shell', 'rm', '-f', '/sdcard/u.xml'], capture_output=True)
    if not os.path.exists(CUR):
        fail('화면을 읽지 못함')
    root = ET.parse(CUR).getroot()
    pkgs = {n.get('package') for n in root.iter('node') if n.get('package')}
    focus = subprocess.run(['adb', 'shell', 'dumpsys', 'window'], capture_output=True, text=True, encoding='utf-8', errors='ignore').stdout
    focus = next((l.strip() for l in focus.splitlines() if 'mCurrentFocus' in l), '')
    if pkgs != {PKG} or PKG not in focus:
        fail(f'메가커피 앱 화면이 아님 → 탭하지 않음 (화면 패키지: {sorted(pkgs)}, 포커스: {focus[:90]})')
    return root


def label(n):
    return (n.get('text') or '') + '|' + (n.get('content-desc') or '')


def screen_has(root, text):
    return any(text in label(n) for n in root.iter('node'))


def tap(x, y):
    subprocess.run(['adb', 'shell', 'input', 'tap', str(x), str(y)])


def tap_text(target, idx, contains):
    if any(f in target for f in FORBIDDEN):
        fail(f'금지 문구가 포함된 대상 "{target}"')
    root = read_screen()
    parent = {c: p for p in root.iter() for c in p}
    hits = [n for n in root.iter('node')
            if any((v == target) or (contains and target in v) for v in (n.get('text') or '', n.get('content-desc') or ''))]
    if len(hits) <= idx:
        fail(f'못 찾음: "{target}" (발견 {len(hits)}개)')
    n = hits[idx]
    # 클릭 가능한 가장 가까운 조상 (없으면 자기 자신)
    c = n
    while c is not None and c.get('clickable') != 'true':
        c = parent.get(c)
    c = c if c is not None and c.tag == 'node' else n
    # 조상 안의 모든 텍스트에 금지 문구가 있으면 거부
    texts = ' '.join(label(x) for x in c.iter('node'))
    if any(f in texts for f in FORBIDDEN):
        fail(f'탭 영역 안에 금지 문구 포함 → {texts[:80]}')
    x1, y1, x2, y2 = map(int, re.findall(r'\d+', c.get('bounds')))
    tap((x1 + x2) // 2, (y1 + y2) // 2)
    print(f'탭: "{target}" @ {c.get("bounds")}')


def tap_xy(x, y, expect, repeat):
    for i in range(repeat):
        root = read_screen()
        if not screen_has(root, expect):
            fail(f'예상 화면 문구 "{expect}" 없음 → 탭하지 않음 ({i}/{repeat}회 탭함)')
        # 좌표가 금지 문구 요소 위면 거부
        for n in root.iter('node'):
            b = n.get('bounds')
            if not b:
                continue
            x1, y1, x2, y2 = map(int, re.findall(r'\d+', b))
            if x1 <= x <= x2 and y1 <= y <= y2 and n.get('clickable') == 'true':
                texts = ' '.join(label(k) for k in n.iter('node'))
                if any(f in texts for f in FORBIDDEN):
                    fail(f'좌표 ({x},{y})가 금지 문구 영역 → {texts[:80]}')
        tap(x, y)
    print(f'좌표 탭 ({x},{y}) x{repeat} [확인 문구: "{expect}"]')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__ or '사용법은 파일 상단 주석 참고')
    if a[0] == '--xy':
        if '--expect' not in a:
            fail('좌표 탭은 --expect "화면 문구"가 필수')
        x, y = int(a[1]), int(a[2])
        expect = a[a.index('--expect') + 1]
        repeat = int(a[a.index('--repeat') + 1]) if '--repeat' in a else 1
        tap_xy(x, y, expect, repeat)
    else:
        idx = int(a[1]) if len(a) > 1 and a[1].isdigit() else 0
        tap_text(a[0], idx, '--contains' in a)
