"""TC-ORDER-10 앱 재실행 후 장바구니 유지 검증 (7일 보관은 기간이 길어 수동 확인)"""
import pytest

from data.menu import SHOT


def snapshot(ui):
    return [(ln.name, ln.options, ln.temp, ln.qty, ln.price) for ln in ui.cart.all_lines()]


@pytest.mark.tc('TC-ORDER-10')
def test_tc_order_10_cart_persist(clean, steps):
    ui = clean
    ui.add_item('ICE', 2, [(SHOT, '2샷 추가')], after='cart')   # 사전 조건: 장바구니에 상품 1개
    before = snapshot(ui)

    with steps.step(1, '앱 완전 종료 후 재실행'):
        ui.app.restart()
        ui.menu.open()                                       # 재실행 후에는 매장을 다시 선택해야 함
        assert ui.menu.is_here(ui.app.screen())

    with steps.step(2, '장바구니 화면 진입'):
        ui.menu.open_cart()
        assert snapshot(ui) == before, f'재실행 후 장바구니가 달라짐: {before} → {snapshot(ui)}'

    with steps.step(3, '앱을 백그라운드로 전환 후 복귀'):
        ui.app.to_background(3)
        assert snapshot(ui) == before, '백그라운드 복귀 후 장바구니가 달라짐'
