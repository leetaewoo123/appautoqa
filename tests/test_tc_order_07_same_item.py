"""TC-ORDER-07 동일 상품·동일 옵션 재담기 검증

스텝 3, 5는 이슈 I-01(같은 상품을 다시 담으면 최대 수량 20을 넘어 담김)로 FAIL이 예상된다.
요구사항 명세가 없어 기대 결과는 옵션 화면의 수량 상한(20)을 기준으로 둔다 (설계서 6.3 참고).
"""
import pytest

from data.menu import MAX_QTY, MSG, price


def add_again(ui, qty):
    """같은 메뉴·같은 옵션(ICE, 옵션 없음)을 qty개 담고, 뜬 팝업 문구를 돌려준다"""
    ui.open_option('ICE')
    ui.option.set_quantity(qty)
    ui.app.tap_text('담기')
    s = ui.app.wait_until(lambda s: s.has(MSG['added']) or s.has('최대', contains=True), '담기 결과 팝업')
    message = ui.popup.message()
    if s.has(MSG['added']):
        ui.popup.more_menu()
    else:
        ui.popup.confirm()
    return message


def cart_qty(ui):
    ui.go_cart()
    lines = ui.cart.all_lines()
    return lines, (lines[0].qty if lines else 0)


@pytest.mark.tc('TC-ORDER-07')
def test_tc_order_07_same_item(clean, steps):
    ui = clean

    with steps.step(1, '아메리카노(ICE, 옵션 없음) 수량 15 담기'):
        add_again(ui, 15)
        lines, qty = cart_qty(ui)
        assert len(lines) == 1 and qty == 15

    with steps.step(2, '같은 메뉴·같은 옵션으로 수량 5 담기'):
        add_again(ui, 5)
        lines, qty = cart_qty(ui)
        assert len(lines) == 1, '한 줄로 합쳐지지 않음'
        assert qty == MAX_QTY

    with steps.step(3, '같은 메뉴·같은 옵션으로 수량 1 추가 담기'):
        message = add_again(ui, 1)
        lines, qty = cart_qty(ui)
        assert qty <= MAX_QTY, f'최대 수량을 넘어 {qty}개로 담김 (이슈 I-01)'
        assert '최대 20개' in message, f"최대 수량 안내 팝업 대신 '{message}' 노출 (이슈 I-01)"

    with steps.step(4, '장바구니 확인'):
        lines, qty = cart_qty(ui)
        assert qty == MAX_QTY and lines[0].price == price('ICE', MAX_QTY) == 40000, \
            f'수량 {qty}, 금액 {lines[0].price}'

    with steps.step(5, '장바구니를 비운 뒤 수량 19 담기 후 같은 메뉴·같은 옵션으로 수량 2 담기'):
        ui.clear_cart()
        add_again(ui, 19)
        message = add_again(ui, 2)
        lines, qty = cart_qty(ui)
        assert qty <= MAX_QTY, f'최대 수량을 넘어 {qty}개로 담김 (이슈 I-01)'
        assert '최대 20개' in message, f"최대 수량 안내 팝업 대신 '{message}' 노출 (이슈 I-01)"
