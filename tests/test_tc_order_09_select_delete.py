"""TC-ORDER-09 장바구니 전체선택/선택삭제 검증"""
import pytest

from data.menu import MSG, SHOT


@pytest.mark.tc('TC-ORDER-09')
def test_tc_order_09_select_delete(clean, steps):
    ui = clean
    # 사전 조건: 장바구니에 상품 2개 이상 (3줄 담기)
    ui.add_item('ICE', 1)
    ui.add_item('ICE', 1, [(SHOT, '2샷 추가')])
    ui.add_item('HOT', 1, after='cart')

    with steps.step(1, '상품 1개만 선택 후 선택삭제 → 확인'):
        before = ui.cart.count()
        target = ui.cart.line(0)
        ui.cart.check(0)
        ui.cart.delete_selected()
        ui.popup.wait(MSG['delete_confirm'])
        ui.popup.confirm()
        remaining = ui.cart.all_lines()
        assert ui.cart.count() == before - 1, '선택한 상품만 삭제되지 않음'
        assert all((ln.temp, ln.options) != (target.temp, target.options) for ln in remaining), '선택한 상품이 남아 있음'

    with steps.step(2, '전체선택 클릭'):
        n = ui.cart.count()
        ui.cart.toggle_all()
        assert ui.cart.selected() == n, f"'전체선택 {n}/{n}'이 아님"

    with steps.step(3, '전체선택 다시 클릭'):
        ui.cart.toggle_all()
        assert ui.cart.selected() == 0, "'전체선택 0/N'이 아님"

    with steps.step(4, '아무 상품도 선택하지 않고 선택삭제 클릭'):
        n = ui.cart.count()
        ui.cart.delete_selected()
        if ui.popup.appears(MSG['select_menu'], timeout=3):
            ui.popup.confirm()
        assert ui.cart.count() == n, '선택하지 않았는데 상품이 삭제됨'

    with steps.step(5, '전체선택 후 선택삭제 → 확인'):
        ui.cart.toggle_all()
        ui.cart.delete_selected()
        ui.popup.wait(MSG['delete_confirm'])
        ui.popup.confirm()
        assert ui.popup.appears(MSG['cart_empty']), '모든 상품이 삭제되지 않음'
