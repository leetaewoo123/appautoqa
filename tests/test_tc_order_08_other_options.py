"""TC-ORDER-08 동일 상품·다른 옵션 담기 검증"""
import pytest

from data.menu import SHOT, TOPPING


@pytest.mark.tc('TC-ORDER-08')
def test_tc_order_08_other_options(clean, steps):
    ui = clean

    with steps.step(1, '아메리카노(ICE, 2샷 추가) 수량 1 담기'):
        ui.add_item('ICE', 1, [(SHOT, '2샷 추가')], after='cart')
        ln = ui.cart.line(0)
        assert '2샷 추가' in ln.options and ln.price == 3200

    with steps.step(2, '아메리카노(ICE, 옵션 없음) 수량 1 담기'):
        ui.add_item('ICE', 1, after='cart')
        assert ui.cart.count() == 2, '기존 상품과 별도 줄로 담기지 않음'

    with steps.step(3, '장바구니 상품별 금액 확인'):
        shot = [ln for ln in ui.cart.all_lines() if '2샷 추가' in ln.options]
        plain = ui.cart.find_line('ICE', '')
        assert shot and shot[0].price == 3200, f'2샷 추가 상품 금액: {shot}'
        assert plain and plain[0].price == 2000, f'옵션 없는 상품 금액: {plain}'

    with steps.step(4, '아메리카노(HOT, 옵션 없음) 수량 1 담기'):
        ui.add_item('HOT', 1, after='cart')
        assert ui.cart.count() == 3, 'ICE 상품과 별도 줄로 담기지 않음'
        assert ui.cart.find_line('HOT', ''), 'HOT 상품 줄이 없음'

    with steps.step(5, '같은 옵션을 다른 순서로 선택해 담기'):
        ui.add_item('ICE', 1, [(TOPPING, '휘핑추가'), (SHOT, '2샷 추가')])
        ui.add_item('ICE', 1, [(SHOT, '2샷 추가'), (TOPPING, '휘핑추가')], after='cart')
        both = [ln for ln in ui.cart.all_lines() if '2샷 추가' in ln.options and '휘핑추가' in ln.options]
        assert len(both) == 1 and both[0].qty == 2, f'한 줄로 합쳐지지 않음: {both}'
