# 화면 UI 트리에서 텍스트/설명이 일치하는 요소의 클릭 가능한 조상을 찾아 탭한다.
# 실주문 방지: 금지 문구가 들어간 요소는 절대 탭하지 않는다.
# 사용: python tap.py "텍스트" [n번째(0부터)] [--contains]
import sys, re, subprocess, xml.etree.ElementTree as ET, os
os.environ['MSYS_NO_PATHCONV'] = '1'
FORBIDDEN = ['바로 주문', '바로주문', '주문하기', '결제', '선물하기', '구매', '충전', '메가월렛']
# 덤프 파일은 저장소 밖으로 나가지 않도록 .explore/(gitignore)에 저장
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.explore')
os.makedirs(S, exist_ok=True)
target, idx = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 0
contains = '--contains' in sys.argv
if any(f in target for f in FORBIDDEN):
    sys.exit(f'거부: 금지 문구가 포함된 대상 "{target}"')
subprocess.run(['adb', 'shell', 'uiautomator', 'dump', '/sdcard/u.xml'], capture_output=True)
subprocess.run(['adb', 'pull', '/sdcard/u.xml', os.path.join(S, 'cur.xml')], capture_output=True)
root = ET.parse(os.path.join(S, 'cur.xml')).getroot()
parent = {c: p for p in root.iter() for c in p}
def label(n): return (n.get('text') or '') + '|' + (n.get('content-desc') or '')
hits = [n for n in root.iter('node') if any((v == target) or (contains and target in v) for v in (n.get('text') or '', n.get('content-desc') or ''))]
if len(hits) <= idx:
    sys.exit(f'못 찾음: "{target}" (발견 {len(hits)}개)')
n = hits[idx]
# 클릭 가능한 가장 가까운 조상 (없으면 자기 자신)
c = n
while c is not None and c.get('clickable') != 'true':
    c = parent.get(c)
c = c if c is not None and c.tag == 'node' else n
# 조상 안의 모든 텍스트에 금지 문구가 있으면 거부
texts = ' '.join(label(x) for x in c.iter('node'))
if any(f in texts for f in FORBIDDEN):
    sys.exit(f'거부: 탭 영역 안에 금지 문구 포함 → {texts[:80]}')
x1, y1, x2, y2 = map(int, re.findall(r'\d+', c.get('bounds')))
subprocess.run(['adb', 'shell', 'input', 'tap', str((x1 + x2) // 2), str((y1 + y2) // 2)])
print(f'탭: "{target}" @ {c.get("bounds")}')
