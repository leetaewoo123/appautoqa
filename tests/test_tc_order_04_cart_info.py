"""TC-ORDER-04 장바구니 반영 정보 정확성 검증"""
import pytest

from data.menu import MAX_QTY, MENU, MSG, SHOT, TOPPING


@pytest.mark.tc('TC-ORDER-04')
def test_tc_order_04_cart_info(clean, steps):
    ui = clean
    # 사전 조건: TC-ORDER-01로 상품 1개 담은 상태 (ICE, 2샷 추가, 휘핑추가, 수량 2)
    ui.add_item('ICE', 2, [(SHOT, '2샷 추가'), (TOPPING, '휘핑추가')])

    with steps.step(1, '장바구니 화면 진입'):
        ui.go_cart()
        assert ui.app.screen().has('메가오더 장바구니')

    with steps.step(2, '장바구니 내 상품 확인'):
        ln = ui.cart.line(0)
        assert ln.name == MENU and ln.temp == 'ICE'
        assert '2샷 추가' in ln.options and '휘핑추가' in ln.options, f'옵션 불일치: {ln.options}'
        assert ln.qty == 2 and ln.price == 7400, f'수량/금액 불일치: {ln.qty}, {ln.price}'

    with steps.step(3, '장바구니 아이콘 숫자 확인'):
        ui.menu.open()
        assert ui.menu.cart_badge() == 2, '아이콘 숫자가 전체 수량과 다름'
        ui.menu.open_cart()

    with steps.step(4, '감소(-) 버튼으로 수량 1까지 감소 후 한 번 더 클릭'):
        ui.cart.minus(0, 2)
        ln = ui.cart.line(0)
        assert ln.qty == 1 and ln.price == 3700

    with steps.step(5, '증가(+) 버튼 반복 클릭'):
        for q in range(2, 5):
            ui.cart.plus(0)
            ln = ui.cart.line(0)
            assert ln.qty == q and ln.price == 3700 * q

    with steps.step(6, '수량 20에서 증가(+) 버튼 클릭'):
        ui.cart.plus(0, MAX_QTY - ui.cart.line(0).qty)
        ui.cart.plus(0)
        assert ui.popup.appears(MSG['max_qty']), '최대 수량 안내 팝업이 나타나지 않음'
        ui.popup.confirm()
        ln = ui.cart.line(0)
        assert ln.qty == MAX_QTY and ln.price == 74000

    with steps.step(7, '장바구니를 나갔다가 다시 진입'):
        ui.go_cart()
        ln = ui.cart.line(0)
        assert ln.qty == MAX_QTY and ln.price == 74000, '변경한 수량/금액이 유지되지 않음'

    with steps.step(8, '상품 삭제(X) → 취소'):
        ui.cart.delete(0)
        ui.popup.cancel()
        assert ui.cart.count() == 1, '취소했는데 상품이 삭제됨'

    with steps.step(9, '상품 삭제(X) → 확인'):
        ui.cart.delete(0)
        ui.popup.confirm()
        assert ui.popup.appears(MSG['cart_empty']), '삭제 후 빈 장바구니 문구가 나타나지 않음'
