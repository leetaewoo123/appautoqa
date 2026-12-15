"""pytest 공통 설정: Appium 세션, 장바구니 보호, TC 스텝 결과 기록"""
import os

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from dotenv import load_dotenv

from core.app import App, PKG
from core.steps import Steps, save_results
from screens.cart import CartScreen
from screens.menu import MenuScreen
from screens.option import OptionScreen
from screens.popup import Popup

load_dotenv()
_records = {}


def pytest_configure(config):
    config.addinivalue_line('markers', 'tc(id): 설계서의 테스트 ID (예: TC-ORDER-01)')


@pytest.fixture(scope='session')
def driver():
    opts = UiAutomator2Options()
    opts.platform_name = 'Android'
    opts.udid = os.getenv('DEVICE_UDID')
    opts.app_package = PKG
    opts.app_activity = '.ui.main.MainActivity'
    opts.no_reset = True                 # 앱 데이터(로그인 상태)를 지우지 않는다
    opts.new_command_timeout = 300
    d = webdriver.Remote(os.getenv('APPIUM_SERVER_URL', 'http://127.0.0.1:4723'), options=opts)
    yield d
    d.quit()


class Ui:
    """화면 객체 묶음 + 여러 TC에서 쓰는 흐름"""

    def __init__(self, app):
        self.app = app
        self.menu = MenuScreen(app)
        self.option = OptionScreen(app)
        self.cart = CartScreen(app)
        self.popup = Popup(app)

    def open_option(self, temp='ICE'):
        """메뉴 화면 → 아메리카노 옵션 화면 (새로 진입, 원하는 온도 선택)"""
        self.menu.open()
        self.menu.open_item()
        if self.option.temperature() != temp:
            self.option.select_temperature(temp)

    def add_item(self, temp='ICE', qty=1, choices=(), after='more'):
        """옵션 화면에서 온도/옵션/수량을 고르고 담기. after='cart'면 장바구니로 이동"""
        self.open_option(temp)
        for group, *options in choices:
            self.option.choose(group, *options)
        self.option.set_quantity(qty)
        self.app.tap_text('담기')
        if after == 'cart':
            self.popup.go_cart()
        else:
            self.popup.more_menu()

    def go_cart(self):
        self.menu.open()
        self.menu.open_cart()

    def clear_cart(self):
        self.go_cart()
        self.cart.clear()
        self.menu.open()


@pytest.fixture(scope='session')
def ui(driver):
    """세션 시작 시 장바구니가 비어 있는지 확인한다.
    비어 있지 않으면 사용자가 담은 상품일 수 있으므로 아무것도 지우지 않고 실행을 중단한다.
    (비어 있음을 확인한 뒤에 생긴 상품은 모두 테스트가 담은 것이므로 테스트 후 삭제한다)"""
    u = Ui(App(driver))
    u.go_cart()
    if not u.cart.is_empty():
        pytest.exit('장바구니에 테스트 전부터 상품이 있음 → 사용자 상품 보호를 위해 실행 중단', returncode=3)
    u.menu.open()
    return u


@pytest.fixture
def clean(ui):
    """각 TC 전후로 장바구니를 비운다 (테스트가 담은 상품만 있음)"""
    ui.clear_cart()
    yield ui
    ui.clear_cart()


@pytest.fixture
def steps(request):
    marker = request.node.get_closest_marker('tc')
    s = Steps(marker.args[0])
    yield s
    _records[s.tc_id] = s.as_record()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    """스텝 안에서 검증이 실패해도 다음 스텝을 진행했으므로, 테스트가 끝난 뒤 실패를 모아서 알린다"""
    result = yield
    s = item.funcargs.get('steps')
    if s is not None and s.failures:
        raise AssertionError('\n'.join(s.failures))
    return result


def pytest_sessionfinish(session):
    if _records:
        save_results(_records)
