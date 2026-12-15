"""TC-ORDER-02 제품 수량 최소/최대 제한 검증"""
import pytest

from data.menu import MAX_QTY, MSG, SHOT, price


@pytest.mark.tc('TC-ORDER-02')
def test_tc_order_02_quantity_limit(clean, steps):
    ui = clean
    ui.open_option('ICE')                                   # 사전 조건: 옵션 화면, 수량 1

    with steps.step(1, '수량 1에서 감소(-) 버튼 클릭'):
        ui.option.minus()
        assert ui.option.quantity() == 1, '수량이 1 미만으로 감소함'

    with steps.step(2, '증가(+) 버튼 반복 클릭'):
        for q in range(2, 6):
            ui.option.plus()
            assert ui.option.quantity() == q
            assert ui.option.price() == price('ICE', q), f'수량 {q}의 가격이 수량 × 단가가 아님'

    with steps.step(3, '수량이 최대값(20)까지 증가함'):
        ui.option.set_quantity(MAX_QTY)
        assert ui.option.price() == price('ICE', MAX_QTY) == 40000

    with steps.step(4, '수량 20에서 증가(+) 버튼 클릭'):
        ui.option.plus()
        assert ui.popup.appears(MSG['max_qty']), '최대 수량 안내 팝업이 나타나지 않음'
        ui.popup.confirm()
        assert ui.option.quantity() == MAX_QTY, '수량이 20을 넘음'

    with steps.step(5, '수량 20 상태에서 유료 옵션(2샷 추가) 적용'):
        ui.option.choose(SHOT, '2샷 추가')
        assert ui.option.price() == price('ICE', MAX_QTY, '2샷 추가') == 64000

    with steps.step(6, '수량 20에서 감소(-) 버튼 클릭'):
        ui.option.minus()
        assert ui.option.quantity() == 19
        assert ui.option.price() == price('ICE', 19, '2샷 추가') == 60800
