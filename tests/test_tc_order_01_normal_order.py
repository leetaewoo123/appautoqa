"""TC-ORDER-01 정상 주문 흐름 검증"""
import pytest

from data.menu import MENU, MSG, SHOT, TOPPING, price


@pytest.mark.tc('TC-ORDER-01')
def test_tc_order_01_normal_order(clean, steps):
    ui = clean
    with steps.step(1, '메뉴 목록 화면 진입'):
        ui.menu.open()
        assert ui.menu.is_here(ui.app.screen()), '메뉴 목록 화면이 아님'

    with steps.step(2, '아메리카노 선택'):
        ui.menu.open_item()
        assert ui.app.screen().has(MENU), '아메리카노 옵션 선택 화면이 아님'
        badge_before = ui.option.cart_badge()

    with steps.step(3, '옵션 선택 (ICE, 2샷 추가, 휘핑추가)'):
        assert ui.option.temperature() == 'ICE'
        ui.option.choose(SHOT, '2샷 추가')
        ui.option.choose(TOPPING, '휘핑추가')
        assert '2샷 추가' in ui.option.group_summary(SHOT)
        assert '휘핑추가' in ui.option.group_summary(TOPPING)
        assert ui.option.price() == price('ICE', 1, '2샷 추가', '휘핑추가') == 3700

    with steps.step(4, '제품 수량 2로 설정'):
        ui.option.set_quantity(2)
        assert ui.option.price() == 7400

    with steps.step(5, '담기 버튼 클릭'):
        ui.app.tap_text('담기')
        assert ui.popup.appears(MSG['added']), "'장바구니에 추가했습니다.' 팝업이 나타나지 않음"
        ui.popup.more_menu()
        assert ui.option.cart_badge() == badge_before + 2, '장바구니 아이콘 수량이 담은 수량만큼 증가하지 않음'

    with steps.step(8, '담기 후 팝업에서 메뉴 더보기 선택'):
        assert ui.option.quantity() == 2, '직전 수량이 유지되지 않음'
        assert '2샷 추가' in ui.option.group_summary(SHOT), '직전 옵션이 유지되지 않음'
        assert '휘핑추가' in ui.option.group_summary(TOPPING), '직전 옵션이 유지되지 않음'

    with steps.step(6, '옵션 추가 없이 온도만 선택 후 담기'):
        ui.add_item('ICE', 1, after='cart')
        plain = ui.cart.find_line('ICE', '')
        assert plain and plain[0].qty == 1 and plain[0].price == price('ICE'), f'기본 가격으로 담기지 않음: {plain}'

    with steps.step(7, '담기 버튼을 빠르게 2회 연속 클릭'):
        ui.open_option('ICE')
        s = ui.app.screen()
        ui.app.tap_node(s.find('담기').clickable_ancestor(), s, times=2)
        ui.popup.go_cart()
        plain = ui.cart.find_line('ICE', '')
        assert plain and plain[0].qty == 2, f'중복 클릭으로 2개 이상 담김: {plain}'
