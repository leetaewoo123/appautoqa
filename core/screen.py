"""화면(page source) 파싱.

메가커피 앱은 Compose UI라 resource-id가 거의 없다.
그래서 화면 XML을 한 번 읽어서 텍스트, 위치, 부모-자식 관계로 요소를 찾는다.
"""
import re
import xml.etree.ElementTree as ET


def won(text):
    """'3,700원' → 3700"""
    digits = re.sub(r'[^0-9]', '', text or '')
    return int(digits) if digits else None


class Node:
    """화면 요소 1개. 부모 링크를 가지고 있어 클릭 가능한 조상을 찾을 수 있다."""

    def __init__(self, el, parent):
        self.el = el
        self.parent = parent
        self.kids = []

    @property
    def text(self):
        return self.el.get('text') or ''

    @property
    def desc(self):
        return self.el.get('content-desc') or ''

    @property
    def label(self):
        return f'{self.text}|{self.desc}'

    @property
    def cls(self):
        return (self.el.get('class') or self.el.tag).split('.')[-1]

    @property
    def clickable(self):
        return self.el.get('clickable') == 'true'

    @property
    def bounds(self):
        x1, y1, x2, y2 = map(int, re.findall(r'-?\d+', self.el.get('bounds') or '[0,0][0,0]'))
        return x1, y1, x2, y2

    @property
    def center(self):
        x1, y1, x2, y2 = self.bounds
        return (x1 + x2) // 2, (y1 + y2) // 2

    def contains(self, x, y):
        x1, y1, x2, y2 = self.bounds
        return x1 <= x <= x2 and y1 <= y <= y2

    def iter(self):
        """자기 자신 + 모든 자손 (문서 순서)"""
        yield self
        for k in self.kids:
            yield from k.iter()

    def texts(self):
        return [n.text for n in self.iter() if n.text]

    def children(self, cls):
        return [k for k in self.kids if k.cls == cls]

    def clickable_ancestor(self):
        """가장 가까운 클릭 가능한 조상(자기 포함). 없으면 자기 자신."""
        n = self
        while n is not None and not n.clickable:
            n = n.parent
        return n or self

    def __repr__(self):
        return f'<{self.cls} "{self.text or self.desc}" {self.bounds}>'


class Screen:
    """page source 1회분. 탭/검증은 항상 새로 읽은 Screen 기준으로 한다."""

    def __init__(self, xml, skip_packages=()):
        """skip_packages: 화면 정보에서 뺄 패키지 (뒤에 깔린 다른 앱 창). packages에는 그대로 남긴다."""
        root = ET.fromstring(xml.encode('utf-8') if isinstance(xml, str) else xml)
        self.nodes = []
        self.packages = set()
        self.skip = set(skip_packages)
        for top in root:
            self._build(top, None)

    def _build(self, el, parent):
        if el.get('package') in self.skip:          # 뒤에 깔린 다른 앱 창: 요소와 자손 모두 제외
            self.packages.add(el.get('package'))
            return
        node = Node(el, parent)
        if parent is not None:
            parent.kids.append(node)
        self.nodes.append(node)
        if el.get('package'):
            self.packages.add(el.get('package'))
        for c in el:
            self._build(c, node)

    def find_all(self, text, contains=False):
        def match(v):
            return v == text or (contains and text in v)
        return [n for n in self.nodes if match(n.text) or match(n.desc)]

    def find(self, text, contains=False, index=0):
        hits = self.find_all(text, contains)
        return hits[index] if len(hits) > index else None

    def has(self, text, contains=False):
        return self.find(text, contains) is not None

    def texts(self):
        return [n.text for n in self.nodes if n.text]
