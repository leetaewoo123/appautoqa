"""메가오더 장바구니 화면"""
import re
from dataclasses import dataclass

from core.screen import won
from data.menu import MSG


@dataclass
class CartLine:
    name: str
    options: str
    temp: str
    qty: int
    price: int
    node: object   # 상품 카드 (탭할 때 사용)


class CartScreen:
    def __init__(self, app):
        self.app = app

    def is_empty(self):
        return self.app.screen().has(MSG['cart_empty'], contains=True)

    @staticmethod
    def _parse(card):
        texts = card.texts()
        temp = next((t for t in texts if t in ('ICE', 'HOT')), '')
        options = next((t for t in texts if '(+' in t), '')
        qty = next((int(t) for t in texts if t.isdigit()), 0)
        price = next((won(t) for t in texts if t.endswith('원') and '(+' not in t), 0)
        return CartLine(texts[0], options, temp, qty, price, card)

    def _cards(self, s):
        """상품 카드 = 수량 [-][+]와 삭제(X) 이미지 버튼 3개를 가진 클릭 가능한 요소"""
        return [n for n in s.nodes if n.clickable and len(n.children('ImageView')) == 3]

    def lines(self):
        """현재 화면에 온전히 보이는 상품 줄 (가격까지 보이는 카드만)"""
        s = self.app.screen()
        return [self._parse(c) for c in self._cards(s) if any(t.endswith('원') for t in c.texts())]

    def count(self):
        """'전체선택 n/N'의 N = 장바구니 상품 줄 수"""
        s = self.app.screen()
        node = s.find('전체선택', contains=True)
        return int(re.search(r'/(\d+)', node.text).group(1)) if node else 0

    def selected(self):
        s = self.app.screen()
        node = s.find('전체선택', contains=True)
        return int(re.search(r'(\d+)/', node.text).group(1)) if node else 0

    def line(self, index=0):
        return self.lines()[index]

    def all_lines(self):
        """아래로 스크롤하며 모든 상품 줄을 모은다 (이름+옵션+온도가 같은 줄은 한 번만)"""
        seen, out = set(), []
        for _ in range(4):
            for ln in self.lines():
                key = (ln.name, ln.options, ln.temp)
                if key not in seen:
                    seen.add(key)
                    out.append(ln)
            if len(out) >= self.count():
                break
            s = self.app.screen()
            lst = [n for n in s.nodes if n.el.get('scrollable') == 'true'][0]
            self.app.swipe(lst, 'up', 0.5)
        return out

    def find_line(self, temp, options=''):
        """온도와 옵션 문구로 상품 줄을 찾는다. options=''이면 옵션 없는 줄"""
        return [ln for ln in self.all_lines() if ln.temp == temp and ln.options == options]

    def _card_button(self, index, which):
        s = self.app.screen()
        card = [c for c in self._cards(s) if any(t.endswith('원') for t in c.texts())][index]
        minus, plus, delete = card.children('ImageView')
        check = card.children('View')[0]
        target = {'-': minus, '+': plus, 'x': delete, 'check': check}[which]
        self.app.tap_node(target, s)

    def plus(self, index=0, times=1):
        for _ in range(times):
            self._card_button(index, '+')

    def minus(self, index=0, times=1):
        for _ in range(times):
            self._card_button(index, '-')

    def delete(self, index=0):
        """상품 삭제(X) → 확인 팝업이 뜬 상태에서 멈춘다 (확인/취소는 테스트가 고른다)"""
        self._card_button(index, 'x')
        self.app.wait_for(MSG['delete_confirm'])

    def check(self, index=0):
        self._card_button(index, 'check')

    def toggle_all(self):
        self.app.tap_text('전체선택', contains=True)

    def delete_selected(self):
        self.app.tap_text('선택삭제')

    def clear(self):
        """테스트가 담은 상품 전체 삭제 (시작 시 장바구니가 비어 있었음을 확인한 경우에만 호출)"""
        if self.is_empty():
            return
        if self.selected() != self.count():
            self.toggle_all()
        self.delete_selected()
        self.app.wait_for(MSG['delete_confirm'])
        self.app.tap_text('확인')
        self.app.wait_for(MSG['cart_empty'], contains=True)
