"""테스트 데이터. 시즌마다 바뀔 수 있는 메뉴, 옵션, 가격, 문구는 코드와 분리해 여기서 관리한다.
(2026-12 사전 탐색 기준, 앱 v2.1.3)
"""

CATEGORY = '커피'
MENU = '아메리카노'

BASE_PRICE = {'ICE': 2000, 'HOT': 1700}
MAX_QTY = 20

# 옵션 그룹: 그룹 이름 → {옵션 이름: 추가 가격}
SHOT = '샷 선택'            # ICE 전용, 최대 1개
TOPPING = '토핑 선택'       # ICE, 최대 1개
SWEET = '당도 선택'         # HOT, 복수 선택 가능

OPTIONS = {
    SHOT: {'연하게': 0, '샷 추가': 600, '2샷 추가': 1200},
    TOPPING: {'휘핑추가': 500, '타피오카 펄 추가': 700},
    SWEET: {'연유 추가': 700, '저당 스테비아 추가': 600},
}

PERSONAL_CUP = '개인컵(텀블러)에 주문할게요'

MSG = {
    'added': '장바구니에 추가했습니다.',
    'max_qty': '최대 20개까지 주문할 수 있습니다.',
    'max_one': '최대 1개까지 선택할 수 있습니다',
    'delete_confirm': '선택한 메뉴를 삭제하시겠습니까?',
    'cart_empty': '장바구니가 비어 있습니다.',
    'select_menu': '메뉴를 선택해 주세요.',
    'personal_cup': '개인컵 사용 안내를 확인해주세요!',
}


def price(temp, qty=1, *options):
    """기대 금액 계산: (기본 가격 + 옵션 가격 합) × 수량"""
    extra = sum(v for opts in OPTIONS.values() for k, v in opts.items() if k in options)
    return (BASE_PRICE[temp] + extra) * qty
