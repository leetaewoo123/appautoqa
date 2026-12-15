"""공통 팝업: 확인 팝업, 담기 완료 팝업, 삭제 확인 팝업"""
from data.menu import MSG


class Popup:
    def __init__(self, app):
        self.app = app

    def wait(self, message, contains=True, timeout=5):
        return self.app.wait_for(message, contains, timeout)

    def is_shown(self, message, contains=True):
        return self.app.screen().has(message, contains)

    def appears(self, message, contains=True, timeout=5):
        """문구가 timeout 안에 나타나면 True (검증용: 안 나타나도 예외 대신 False)"""
        try:
            self.app.wait_for(message, contains, timeout)
            return True
        except TimeoutError:
            return False

    def message(self):
        """지금 떠 있는 팝업의 안내 문구 (팝업이 없으면 '')"""
        s = self.app.screen()
        texts = [t for t in s.texts() if t not in ('확인', '취소', '장바구니 가기', '메뉴 더보기')]
        return texts[0] if len(s.texts()) <= 4 and texts else ''

    def confirm(self):
        self.app.tap_text('확인')

    def cancel(self):
        self.app.tap_text('취소')

    # 담기 완료 팝업
    def go_cart(self):
        self.app.wait_for(MSG['added'])
        self.app.tap_text('장바구니 가기')

    def more_menu(self):
        self.app.wait_for(MSG['added'])
        self.app.tap_text('메뉴 더보기')
