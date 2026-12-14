from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DEFAULT_ORDERS_PATH = Path(__file__).resolve().parent / "siparisler.json"
REQUIRED_ORDER_FIELDS = (
    "siparis_no",
    "urun",
    "durum",
    "kargo_firmasi",
    "tahmini_teslim",
)
_ORDER_NUMBER_RE = re.compile(r"\bSP[-\s]?(\d{4})\b", re.IGNORECASE)


class OrderDataError(Exception):
    """Sipariş verisi okunamadığında veya şemaya uymadığında oluşur."""


def extract_order_numbers(text: str) -> list[str]:
    """Metindeki SP sipariş numaralarını sırayı koruyarak tekilleştirir."""
    numbers: list[str] = []
    seen: set[str] = set()

    for match in _ORDER_NUMBER_RE.finditer(text):
        number = f"SP-{match.group(1)}"
        if number not in seen:
            seen.add(number)
            numbers.append(number)

    return numbers


def load_orders(
    path: str | Path = DEFAULT_ORDERS_PATH,
) -> dict[str, dict[str, Any]]:
    """JSON sipariş listesini doğrular ve sipariş numarasına göre indeksler."""
    orders_path = Path(path)
    try:
        with orders_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError as exc:
        raise OrderDataError(f"Sipariş dosyası bulunamadı: {orders_path}") from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise OrderDataError("Sipariş dosyası geçerli UTF-8 JSON değil.") from exc
    except OSError as exc:
        raise OrderDataError("Sipariş dosyası okunamadı.") from exc

    if not isinstance(data, list):
        raise OrderDataError("Sipariş dosyasının kök değeri bir liste olmalıdır.")

    orders: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(data):
        if not isinstance(record, dict):
            raise OrderDataError(f"{index}. sipariş kaydı bir nesne olmalıdır.")
        missing = [field for field in REQUIRED_ORDER_FIELDS if field not in record]
        if missing:
            raise OrderDataError(
                f"{index}. sipariş kaydında zorunlu alan(lar) eksik: "
                f"{', '.join(missing)}"
            )
        order_number = record["siparis_no"]
        if not isinstance(order_number, str) or not order_number.strip():
            raise OrderDataError(f"{index}. sipariş kaydının siparis_no alanı geçersiz.")
        orders[order_number.strip().upper()] = record

    return orders


def lookup_orders(
    text: str,
    orders_path: str | Path = DEFAULT_ORDERS_PATH,
) -> tuple[list[str], str | None]:
    """Metindeki siparişleri bulur ve güvenli, okunaklı bağlam üretir."""
    numbers = extract_order_numbers(text)
    if not numbers:
        return [], None

    orders = load_orders(orders_path)
    lines: list[str] = []

    for number in numbers:
        record = orders.get(number)
        if record is None:
            lines.append(
                f"SİPARİŞ BULUNAMADI: {number} "
                "(Kayıtlarda yer almıyor; durum veya tarih uydurma.)"
            )
            continue

        def display(value: Any) -> str:
            return "Belirtilmemiş" if value is None or value == "" else str(value)

        lines.extend(
            [
                f"Sipariş numarası: {number}",
                f"Ürün: {display(record['urun'])}",
                f"Durum: {display(record['durum'])}",
                f"Kargo firması: {display(record['kargo_firmasi'])}",
                f"Tahmini teslim: {display(record['tahmini_teslim'])}",
            ]
        )

    return numbers, "\n".join(lines)
