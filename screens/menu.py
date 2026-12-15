"""메가오더 진입, 매장 선택, 메뉴 목록 화면"""
import os
import time

from data.menu import CATEGORY, MENU


def store_name():
    name = os.getenv('STORE_NAME')
    if not name:
        raise RuntimeError('.env에 STORE_NAME(테스트 매장 이름)이 없음')
    return name


class MenuScreen:
    def __init__(self, app):
        self.app = app
        self.store = store_name()

    def is_here(self, s):
        """메뉴 목록 화면: 상단 '메가오더' 제목 + 카테고리 탭 + 하단 매장 바"""
        title = s.find('메가오더')
        return (title is not None and title.bounds[1] < 400
                and s.has(CATEGORY) and s.has(self.store) and not s.has('메가오더 장바구니'))

    def open(self):
        """어느 화면에서든 메뉴 목록 화면(테스트 매장 선택 상태)까지 이동한다."""
        for _ in range(20):
            s = self.app.screen()
            if self.is_here(s):
                return
            if not s.texts():                                            # 앱 시작 화면(스플래시) / 화면 전환 중
                time.sleep(1)
            elif s.has('오늘 하루 보지 않기') and s.has('닫기'):        # 이벤트 팝업
                self.app.tap_text('닫기')
            elif s.has('매장 선택하기'):                                 # 매장 상세
                if not s.has(self.store):
                    raise RuntimeError(f'매장 상세가 테스트 매장({self.store})이 아님 → 중단')
                self.app.tap_text('매장 선택하기')
            elif s.has('매장 정보') and s.has('가까운 매장'):             # 매장 목록
                near = s.find('가까운 매장').bounds[1]
                targets = [n for n in s.find_all(self.store) if n.bounds[1] > near]
                if not targets:
                    raise RuntimeError(f'가까운 매장 목록에 {self.store}이(가) 없음 → 중단')
                self.app.tap_node(targets[0], s)
            elif s.has('닫기버튼'):                                      # 옵션 바텀시트
                self.app.tap_text('닫기버튼')
            elif s.has('취소') and s.has('확인'):                        # 확인 팝업은 취소 쪽으로
                self.app.tap_text('취소')
            elif s.has('확인') and len(s.texts()) <= 3:                  # 단순 안내 팝업
                self.app.tap_text('확인')
            elif s.has('메뉴 더보기'):                                   # 담기 완료 팝업
                self.app.tap_text('메뉴 더보기')
            elif s.has('옵션 선택') or s.has('메가오더 장바구니'):            # 옵션 화면, 장바구니
                self.app.back()
            else:
                # 하단 탭의 '메가오더'. 홈 화면에서는 글자 없는 아이콘이라 하단 탭 5개 중 가운데를 누른다.
                tab = [n for n in s.find_all('메가오더') if n.bounds[1] > 2600]
                nav = sorted((n for n in s.nodes if n.clickable and n.bounds[1] >= 2650 and n.bounds[3] <= 2960
                              and n.bounds[2] - n.bounds[0] < 400), key=lambda n: n.bounds[0])
                if tab:
                    self.app.tap_node(tab[0].clickable_ancestor(), s)
                elif s.has('홈') and len(nav) == 5:
                    self.app.tap_node(nav[2], s)
                else:
                    raise RuntimeError(f'알 수 없는 화면 → 중단 (화면: {s.texts()[:15]})')
        raise RuntimeError('메뉴 화면으로 이동하지 못함')

    def open_item(self, name=MENU, category=CATEGORY):
        """카테고리 탭 → 메뉴 선택 → 옵션 선택 화면"""
        s = self.app.screen()
        tabs = [n for n in s.find_all(category) if n.clickable and n.bounds[1] < 600]
        self.app.tap_node(tabs[0], s)
        for _ in range(6):
            s = self.app.screen()
            items = [n for n in s.find_all(name) if n.cls == 'TextView' and n.bounds[1] > 600]
            if items and items[0].bounds[3] < 2480:
                self.app.tap_node(items[0].clickable_ancestor(), s)
                self.app.wait_for('옵션 선택')
                return
            lists = [n for n in s.nodes if n.el.get('scrollable') == 'true' and n.bounds[3] - n.bounds[1] > 1000]
            self.app.swipe(lists[0], 'up', 0.5)
        raise RuntimeError(f'메뉴 목록에서 {name}을(를) 찾지 못함')

    def _cart_button(self, s):
        """하단 매장 바 오른쪽의 장바구니 버튼 (매장 바 자체를 누르면 매장 변경으로 가므로 버튼만 누른다)"""
        bar = [n for n in s.find_all(self.store) if n.bounds[1] > 2300][0].clickable_ancestor()
        return [k for k in bar.kids if k.clickable and k.bounds[0] > 1000][0]

    def cart_badge(self):
        s = self.app.screen()
        digits = [t for t in self._cart_button(s).texts() if t.isdigit()]
        return int(digits[0]) if digits else 0

    def open_cart(self):
        s = self.app.screen()
        self.app.tap_node(self._cart_button(s), s)
        self.app.wait_for('메가오더 장바구니')
