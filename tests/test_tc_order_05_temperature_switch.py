"""TC-ORDER-05 ICE/HOT 전환 시 선택값 처리 검증"""
import pytest

from data.menu import MAX_QTY, SHOT, SWEET, price


@pytest.mark.tc('TC-ORDER-05')
def test_tc_order_05_temperature_switch(clean, steps):
    ui = clean
    ui.open_option('ICE')

    with steps.step(1, 'ICE에서 옵션(2샷 추가) 선택, 수량 20 설정'):
        ui.option.choose(SHOT, '2샷 추가')
        ui.option.set_quantity(MAX_QTY)
        assert ui.option.price() == price('ICE', MAX_QTY, '2샷 추가') == 64000

    with steps.step(2, 'HOT으로 전환'):
        ui.option.select_temperature('HOT')
        assert ui.option.quantity() == 1, '수량이 1로 초기화되지 않음'
        assert ui.option.price() == 1700, '옵션이 초기화되지 않음'

    with steps.step(3, '다시 ICE로 전환'):
        ui.option.select_temperature('ICE')
        assert ui.option.quantity() == MAX_QTY, 'ICE 수량이 복원되지 않음'
        assert '2샷 추가' in ui.option.group_summary(SHOT), 'ICE 옵션이 복원되지 않음'
        assert ui.option.price() == 64000

    with steps.step(4, 'HOT에서 옵션(연유 추가) 선택 후 담기'):
        ui.option.select_temperature('HOT')
        ui.option.choose(SWEET, '연유 추가')
        ui.app.tap_text('담기')
        ui.popup.go_cart()
        ln = ui.cart.line(0)
        assert ln.temp == 'HOT' and '연유 추가' in ln.options, f'HOT 옵션이 담기지 않음: {ln}'
        assert '2샷' not in ln.options, 'ICE에서 선택한 옵션이 함께 담김'

    with steps.step(5, 'ICE → HOT → ICE 전환 후 바로 담기'):
        ui.clear_cart()
        ui.open_option('ICE')
        ui.option.choose(SHOT, '2샷 추가')
        ui.option.set_quantity(2)
        ui.option.select_temperature('HOT')
        ui.option.select_temperature('ICE')
        ui.app.tap_text('담기')
        ui.popup.go_cart()
        ln = ui.cart.line(0)
        assert ln.temp == 'ICE' and '2샷 추가' in ln.options and ln.qty == 2, f'복원된 상태로 담기지 않음: {ln}'
        assert ln.price == price('ICE', 2, '2샷 추가')
