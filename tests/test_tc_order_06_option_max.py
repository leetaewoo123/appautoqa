"""TC-ORDER-06 옵션 그룹별 최대 선택 제한 검증"""
import pytest

from data.menu import BASE_PRICE, MSG, SWEET, TOPPING


@pytest.mark.tc('TC-ORDER-06')
def test_tc_order_06_option_max(clean, steps):
    ui = clean
    ui.open_option('ICE')

    with steps.step(1, '토핑 선택에서 휘핑추가 선택'):
        ui.option.choose(TOPPING, '휘핑추가')
        assert '휘핑추가' in ui.option.group_summary(TOPPING)

    with steps.step(2, '같은 그룹의 타피오카 펄 추가 선택'):
        sheet = ui.option.open_group(TOPPING)
        sheet.toggle('타피오카 펄 추가')
        assert ui.popup.appears(MSG['max_one']), "'최대 1개까지' 팝업이 나타나지 않음"

    with steps.step(3, '팝업 확인 후 선택 상태 확인'):
        ui.popup.confirm()
        sheet.apply()
        summary = ui.option.group_summary(TOPPING)
        assert '휘핑추가' in summary and '타피오카' not in summary, f'선택 상태 불일치: {summary}'
        assert ui.option.price() == 2500

    with steps.step(4, '휘핑추가 해제 후 타피오카 펄 추가 선택'):
        sheet = ui.option.open_group(TOPPING)
        sheet.toggle('휘핑추가')
        sheet.toggle('타피오카 펄 추가')
        assert not ui.popup.appears(MSG['max_one'], timeout=2), '해제 후 재선택인데 제한 팝업이 나타남'
        sheet.apply()
        assert '타피오카' in ui.option.group_summary(TOPPING)
        assert ui.option.price() == 2700

    with steps.step(5, '복수 선택 그룹(당도 선택)의 모든 항목 선택 (HOT)'):
        ui.option.select_temperature('HOT')
        sheet = ui.option.open_group(SWEET)
        items = sheet.items()
        for name in items:
            sheet.toggle(name)
            assert not ui.popup.appears(MSG['max_one'], timeout=1), f'{name} 선택 시 제한 팝업이 나타남'
        sheet.apply()
        assert ui.option.price() == BASE_PRICE['HOT'] + sum(items.values()), f'가격 누적 오류 (옵션: {items})'
