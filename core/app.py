"""운영 앱을 안전하게 조작하는 드라이버 래퍼.

안전장치 (모든 탭에 적용)
 1) 탭하기 전에 화면을 새로 읽고, 메가커피 앱 화면이 아니면 탭하지 않고 중단한다.
 2) 주문/결제로 이어지는 문구(FORBIDDEN)가 있는 버튼 영역은 탭하지 않고 중단한다.
    텍스트로 찾든 위치로 누르든 같은 검사를 거친다.
"""
import time

from core.screen import Screen

PKG = 'co.kr.waldlust.megacoffee'
# 실제 주문/결제/사전예약으로 이어질 수 있는 문구. 이 문구가 있는 버튼은 절대 누르지 않는다.
FORBIDDEN = ['주문하기', '바로 주문', '바로주문', '결제', '선물하기', '구매', '충전', '메가월렛', '사전예약', '품절']


# 메가커피가 포커스를 가진 상태에서 화면 정보에 함께 잡히는 '뒤에 깔린 창'의 앱.
# 단말에 설정 앱이 열려 있으면 화면 전환 순간 그 창이 같이 잡힌다. 이 앱의 요소는 빼고 읽는다.
# (포커스가 메가커피가 아니거나 다른 앱이 섞이면 지금처럼 중단한다)
BACKGROUND_OK = {'com.android.settings'}


class UnsafeTapError(Exception):
    """금지 영역 탭 시도, 또는 메가커피 앱이 아닌 화면에서의 탭 시도"""


class App:
    def __init__(self, driver):
        self.d = driver

    # ---------- 화면 읽기 ----------
    def screen(self, wait=5):
        """현재 화면을 새로 읽는다.
        다른 앱 요소가 섞여 있으면(앱 시작 직후 시스템 창 등) wait초까지 다시 읽어 보고,
        그래도 메가커피 앱 화면이 아니면 중단한다. 이 경우 아무것도 탭하지 않는다."""
        end = time.time() + wait
        while True:
            s = Screen(self.d.page_source, skip_packages=BACKGROUND_OK)
            current = self.d.current_package
            if current == PKG and (not s.packages or s.packages <= {PKG} | BACKGROUND_OK) and s.nodes:
                return s
            if time.time() > end:
                raise UnsafeTapError(f'메가커피 앱 화면이 아님 → 중단 (현재 앱: {current}, 화면: {sorted(s.packages)})')
            time.sleep(1)

    def wait_for(self, text, contains=False, timeout=10):
        """문구가 화면에 나타날 때까지 기다린 뒤 그 화면을 돌려준다."""
        end = time.time() + timeout
        while True:
            s = self.screen()
            if s.has(text, contains):
                return s
            if time.time() > end:
                raise TimeoutError(f'"{text}" 문구가 {timeout}초 안에 나타나지 않음. 화면: {s.texts()[:15]}')
            time.sleep(0.5)

    def wait_until(self, predicate, desc, timeout=10):
        end = time.time() + timeout
        while True:
            s = self.screen()
            if predicate(s):
                return s
            if time.time() > end:
                raise TimeoutError(f'{desc} 상태가 {timeout}초 안에 되지 않음. 화면: {s.texts()[:15]}')
            time.sleep(0.5)

    # ---------- 탭 (모두 안전 검사를 거친다) ----------
    def forbidden_regions(self, s):
        """금지 문구가 들어간 요소의 '클릭 가능한 조상' 영역들"""
        return [n.clickable_ancestor() for n in s.nodes if any(f in n.label for f in FORBIDDEN)]

    def _check(self, x, y, s):
        for region in self.forbidden_regions(s):
            if region.contains(x, y):
                raise UnsafeTapError(f'({x},{y})는 금지 영역 {region} ({" ".join(region.texts())[:40]}) → 탭하지 않음')

    def tap_point(self, x, y, s):
        """좌표 탭. s는 방금 읽은 화면이어야 한다 (그 화면 기준으로 금지 영역을 검사)."""
        self._check(x, y, s)
        self.d.execute_script('mobile: clickGesture', {'x': x, 'y': y})
        time.sleep(0.4)

    def tap_node(self, node, s, times=1):
        """times=2면 화면을 다시 읽지 않고 연속으로 누른다 (빠른 중복 클릭 검증용). 금지 영역 검사는 동일."""
        for _ in range(times - 1):
            self._check(*node.center, s)
            self.d.execute_script('mobile: clickGesture', {'x': node.center[0], 'y': node.center[1]})
        self.tap_point(*node.center, s)

    def tap_text(self, text, contains=False, index=0, timeout=10):
        """문구로 찾아서 그 문구를 감싼 버튼(클릭 가능한 조상)을 탭한다."""
        if any(f in text for f in FORBIDDEN):
            raise UnsafeTapError(f'금지 문구 "{text}" → 탭하지 않음')
        s = self.wait_for(text, contains, timeout)
        node = s.find_all(text, contains)[index]
        self.tap_node(node.clickable_ancestor(), s)

    # ---------- 기타 ----------
    def back(self):
        self.d.back()
        time.sleep(0.6)

    def swipe(self, area, direction='up', percent=0.6):
        """area(Node) 안에서 스와이프. 탭이 아니라 스크롤 동작이다.
        빠르게 밀면 관성으로 목록 끝까지 넘어가 원하는 요소를 건너뛰므로 천천히 민다."""
        x1, y1, x2, y2 = area.bounds
        self.d.execute_script('mobile: swipeGesture', {
            'left': x1 + 10, 'top': y1 + 10, 'width': x2 - x1 - 20, 'height': y2 - y1 - 20,
            'direction': direction, 'percent': percent, 'speed': 1000,
        })
        time.sleep(0.8)

    def restart(self):
        """앱 완전 종료 후 재실행"""
        self.d.terminate_app(PKG)
        time.sleep(1)
        self.d.activate_app(PKG)
        time.sleep(3)

    def to_background(self, seconds=3):
        self.d.background_app(seconds)
        time.sleep(1)
