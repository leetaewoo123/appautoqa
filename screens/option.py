"""옵션 선택 화면 (온도, 옵션 그룹, 수량, 금액, 담기)과 옵션 바텀시트"""
from core.screen import won
from data.menu import MENU, MSG


class OptionScreen:
    def __init__(self, app):
        self.app = app

    # ---------- 하단 패널: 수량 [-] n [+] / 금액 / 담기 ----------
    def _panel(self, s):
        return s.find('담기').parent.parent

    def quantity(self):
        s = self.app.screen()
        return int(self._panel(s).children('TextView')[0].text)

    def price(self):
        s = self.app.screen()
        return won(self._panel(s).children('TextView')[1].text)

    def _qty_button(self, which):
        s = self.app.screen()
        minus, plus = self._panel(s).children('ImageView')[:2]
        self.app.tap_node(plus if which == '+' else minus, s)

    def plus(self, times=1):
        for _ in range(times):
            self._qty_button('+')

    def minus(self, times=1):
        for _ in range(times):
            self._qty_button('-')

    def set_quantity(self, n):
        """수량을 n으로 맞춘다 (현재 수량에서 +/- 반복)"""
        cur = self.quantity()
        if n > cur:
            self.plus(n - cur)
        elif n < cur:
            self.minus(cur - n)
        assert self.quantity() == n, f'수량을 {n}으로 맞추지 못함 (현재 {self.quantity()})'

    def add_to_cart(self):
        self.app.tap_text('담기')
        self.app.wait_for(MSG['added'])

    def cart_badge(self):
        """우측 상단 장바구니 아이콘의 숫자"""
        s = self.app.screen()
        icon = [n for n in s.nodes if n.clickable and n.bounds[0] >= 1100 and n.bounds[3] <= 320][0]
        digits = [t for t in icon.texts() if t.isdigit()]
        return int(digits[0]) if digits else 0

    def open_cart(self):
        s = self.app.screen()
        icon = [n for n in s.nodes if n.clickable and n.bounds[0] >= 1100 and n.bounds[3] <= 320][0]
        self.app.tap_node(icon, s)
        self.app.wait_for('메가오더 장바구니')

    # ---------- 스크롤 ----------
    def _list(self, s):
        return [n for n in s.nodes if n.el.get('scrollable') == 'true'][0]

    def scroll_to(self, text, index=0):
        """옵션 목록에서 문구가 보이는 곳까지 스크롤한다 (아래로 찾고, 없으면 위로)"""
        for direction in ('up', 'down'):
            for _ in range(5):
                s = self.app.screen()
                hits = s.find_all(text)
                lst = self._list(s)
                if len(hits) > index and lst.bounds[1] < hits[index].center[1] < lst.bounds[3] - 40:
                    return s, hits[index]
                self.app.swipe(lst, direction, 0.4)
        raise RuntimeError(f'옵션 화면에서 "{text}"을(를) 찾지 못함')

    def scroll_top(self):
        for _ in range(5):
            s = self.app.screen()
            if s.has(MENU):
                return s
            self.app.swipe(self._list(s), 'down', 0.8)
        return self.app.screen()

    # ---------- 온도 ----------
    def temperature(self):
        """메뉴 이름 바로 아래에 표시된 현재 온도"""
        s = self.scroll_top()
        name = s.find(MENU)
        after = s.nodes[s.nodes.index(name) + 1:]
        return next(n.text for n in after if n.text in ('ICE', 'HOT'))

    def select_temperature(self, temp):
        s = self.scroll_top()
        buttons = s.find_all(temp)
        self.app.tap_node(max(buttons, key=lambda n: n.bounds[1]), s)   # 제목 아래의 버튼 쪽

    # ---------- 옵션 그룹 ----------
    def group_summary(self, group, index=0):
        """옵션 그룹 행에 표시된 선택 내용 (예: '2샷 추가 +1,200원'). 선택이 없으면 ''"""
        s, title = self.scroll_to(group, index)
        row = title.clickable_ancestor()
        texts = [t for t in row.texts() if t != group]
        return texts[0] if texts else ''

    def open_group(self, group, index=0):
        s, title = self.scroll_to(group, index)
        self.app.tap_node(title.clickable_ancestor(), s)
        self.app.wait_for('적용하기')
        return OptionSheet(self.app, group)

    def choose(self, group, *options, index=0):
        """그룹 시트를 열고 옵션들을 선택한 뒤 적용한다"""
        sheet = self.open_group(group, index)
        for o in options:
            sheet.toggle(o)
        sheet.apply()

    def tap_personal_cup(self):
        from data.menu import PERSONAL_CUP
        s, node = self.scroll_to(PERSONAL_CUP)
        self.app.tap_node(node.clickable_ancestor(), s)


class OptionSheet:
    """옵션 그룹 바텀시트. 단말 뒤로가기로는 닫히지 않아 닫기버튼으로 닫는다."""

    def __init__(self, app, group):
        self.app = app
        self.group = group

    def items(self):
        """시트의 옵션 행 {옵션 이름: 추가 가격}. 행 = 이름(+가격) 텍스트를 가진 클릭 가능한 요소"""
        s = self.app.screen()
        out = {}
        for n in s.nodes:
            t = n.texts()
            if n.clickable and 1 <= len(t) <= 2 and t[0] not in (self.group, '적용하기'):
                out[t[0]] = won(t[1]) if len(t) == 2 else 0
        return out

    def toggle(self, option):
        self.app.tap_text(option)

    def apply(self):
        self.app.tap_text('적용하기')
        self.app.wait_until(lambda s: not s.has('적용하기'), '옵션 시트 닫힘')

    def close(self):
        self.app.tap_text('닫기버튼')
        self.app.wait_until(lambda s: not s.has('적용하기'), '옵션 시트 닫힘')
