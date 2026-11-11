
import re


def check_baggage(booking_result: dict) -> dict:
    """예약 옵션별 위탁수하물 포함 여부를 확인한다."""

    options = booking_result.get("booking_options", [])
    checked_options = []

    for option in options:
        together = option.get("together", {})

        if not isinstance(together, dict):
            continue

        baggage = together.get("baggage_prices") or []
        if isinstance(baggage, str):
            baggage = [baggage]

        details = [str(item) for item in baggage]

        status =  classify_checked_baggage(details)

        for detail in details:
            text = detail.lower()

            # 기내수하물은 위탁수하물로 인정하지 않음
            if "carry-on" in text or "cabin bag" in text:
                continue

            # 위탁수하물임을 명시한 문구만 검사
            if not any(word in text for word in [
                "checked", "hold baggage"
            ]):
                continue

            # 무료 위탁수하물 1개 이상, 15kg 이상 명시
            weight = re.search(
                r"(\d+(?:\.\d+)?)\s*kg", text
            )

            free = (
                "free" in text
                or "included" in text
            ) and not any(word in text for word in [
                "not free", "not included",
                "no free", "not refundable"
            ])

            if free and weight and float(weight.group(1)) >= 15:
                # 수하물 개수가 명확하지 않으면 확정하지 않음
                count = re.search(
                    r"(\d+)\s*(?:free\s+)?checked\s+bags?",
                    text
                )

                if count and int(count.group(1)) >= 1:
                    status = "INCLUDED"
                    break

        checked_options.append({
            "book_with": together.get("book_with"),
            "status": status,
            "details": details,
            "price": together.get("price"),
        })

    return {
        "status": (
            "INCLUDED"
            if any(o["status"] == "INCLUDED" for o in checked_options)
            else "UNKNOWN"
        ),
        "options": checked_options,
    }

def classify_checked_baggage(details: list) -> str:
    """위탁수하물의 무료 여부와 무게를 구분한다."""

    for detail in details:
        text = detail.lower().strip()

        if "carry-on" in text or "cabin bag" in text:
            continue

        if "checked" not in text and "hold baggage" not in text:
            continue

        free = "free" in text or "included" in text

        if not free:
            return "EXTRA_FEE"

        weight_match = re.search(r"(\d+(?:\.\d+)?)\s*kg", text)

        if not weight_match:
            return "WEIGHT_UNKNOWN"

        if float(weight_match.group(1)) >= 15:
            return "INCLUDED"

    return "UNKNOWN"