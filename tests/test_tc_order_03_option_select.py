"""TC-ORDER-03 옵션 선택/해제 및 가격 반영 검증"""
import pytest

from data.menu import MSG, SHOT, SWEET, TOPPING, price


@pytest.mark.tc('TC-ORDER-03')
def test_tc_order_03_option_select(clean, steps):
    ui = clean
    ui.open_option('ICE')                                   # 사전 조건: 수량 1, 옵션 미선택

    with steps.step(1, 'ICE / HOT 선택'):
        ui.option.select_temperature('HOT')
        assert ui.option.temperature() == 'HOT' and ui.option.price() == 1700
        ui.option.select_temperature('ICE')
        assert ui.option.temperature() == 'ICE' and ui.option.price() == 2000

    with steps.step(2, '개인컵 옵션 선택'):
        ui.option.tap_personal_cup()
        assert ui.popup.appears(MSG['personal_cup']), '개인컵 사용 안내 문구가 나타나지 않음'
        if ui.app.screen().has('확인'):
            ui.popup.confirm()

    with steps.step(3, '2샷 추가 선택 후 적용하기'):
        ui.option.choose(SHOT, '2샷 추가')
        assert '2샷 추가' in ui.option.group_summary(SHOT)
        assert ui.option.price() == price('ICE', 1, '2샷 추가') == 3200

    with steps.step(4, '옵션 선택 후 적용하지 않고 닫기(X)'):
        sheet = ui.option.open_group(TOPPING)
        sheet.toggle('휘핑추가')
        sheet.close()
        assert ui.option.group_summary(TOPPING) == '', '적용하지 않은 옵션이 반영됨'
        assert ui.option.price() == 3200

    with steps.step(5, '옵션 여러 개 순차 선택 후 적용 (HOT)'):
        ui.option.select_temperature('HOT')
        assert ui.option.price() == 1700
        ui.option.choose(SWEET, '연유 추가')
        assert ui.option.price() == 2400
        ui.option.choose(SWEET, '저당 스테비아 추가')
        assert ui.option.price() == 3000

    with steps.step(6, '선택한 옵션 순차 해제 후 적용'):
        ui.option.choose(SWEET, '연유 추가')
        assert ui.option.price() == 2300
        ui.option.choose(SWEET, '저당 스테비아 추가')
        assert ui.option.price() == 1700
        assert ui.option.group_summary(SWEET) == ''

    with steps.step(7, '샷 선택에서 샷 추가 선택 후 2샷 추가 선택'):
        ui.open_option('ICE')                               # 새로 진입해 옵션 없는 상태에서 시작
        ui.option.choose(SHOT, '샷 추가')
        assert ui.option.price() == 2600
        sheet = ui.option.open_group(SHOT)
        sheet.toggle('2샷 추가')
        assert ui.popup.appears(MSG['max_one']), "'최대 1개까지' 팝업이 나타나지 않음"
        ui.popup.confirm()
        sheet.toggle('샷 추가')                             # 기존 선택 해제 후
        sheet.toggle('2샷 추가')                            # 2샷 추가 선택
        sheet.apply()
        assert '2샷 추가' in ui.option.group_summary(SHOT)
        assert ui.option.price() == 3200, '가격이 중복 합산됨'

    with steps.step(8, '같은 옵션을 선택 → 해제 → 선택 반복 후 적용'):
        sheet = ui.option.open_group(TOPPING)
        for _ in range(3):
            sheet.toggle('휘핑추가')
        sheet.apply()
        assert ui.option.price() == 3700, '옵션 가격이 1회만 반영되지 않음'
