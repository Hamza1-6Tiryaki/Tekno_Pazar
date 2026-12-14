"""TeknoPazar Mağaza Vitrin, Katalog ve Sipariş Takip Arayüz Bileşenleri."""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

import streamlit as st

from order_lookup import OrderDataError, load_orders

DEFAULT_KB_PATH = Path(__file__).resolve().parent / "bilgi_bankasi.md"
FREE_SHIPPING_THRESHOLD_TL = 1500

CATEGORY_META: dict[str, dict[str, str]] = {
    "Ses": {"icon": "🎧", "bg": "#EEF2FF", "accent": "#3730A3"},
    "Giyilebilir Teknoloji": {"icon": "⌚", "bg": "#FEF3C7", "accent": "#92400E"},
    "Bilgisayar": {"icon": "💻", "bg": "#E0E7FF", "accent": "#1D1763"},
    "Telefon": {"icon": "📱", "bg": "#EDE9FE", "accent": "#5B21B6"},
    "Tablet": {"icon": "📲", "bg": "#E0F2FE", "accent": "#075985"},
    "Aksesuar": {"icon": "⌨️", "bg": "#F1F5F9", "accent": "#334155"},
    "Monitör": {"icon": "🖥️", "bg": "#E0E7FF", "accent": "#1E3A8A"},
    "Depolama": {"icon": "💾", "bg": "#ECFDF5", "accent": "#065F46"},
}
DEFAULT_CATEGORY_META = {"icon": "📦", "bg": "#F3F4F6", "accent": "#1D1763"}

STORE_CSS = """
<style>
.block-container {
  max-width: 1140px;
  padding-top: 3rem;
  padding-bottom: 3rem;
}

/* Top announcement bar */
.tp-announcement {
  background: #14104A;
  color: #E8E6F7;
  border-radius: 10px 10px 0 0;
  padding: 0.5rem 1.25rem;
  font-size: 0.78rem;
  font-weight: 500;
  display: flex;
  justify-content: center;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.45rem 0.9rem;
  letter-spacing: 0.15px;
}
.tp-announcement strong {
  color: #E8C068;
  font-weight: 700;
}
.tp-ann-sep {
  color: rgba(232, 192, 104, 0.55);
}

/* Storefront navbar / header */
.tp-store-header {
  background: linear-gradient(135deg, #1D1763 0%, #271F7D 58%, #312796 100%);
  color: #FFFFFF;
  padding: 1.35rem 1.6rem 1.1rem 1.6rem;
  border-radius: 0 0 16px 16px;
  border-bottom: 4px solid #C69738;
  margin-bottom: 1.35rem;
  box-shadow: 0 10px 28px rgba(29, 23, 99, 0.14);
}
.tp-header-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}
.tp-brand-group {
  display: flex;
  align-items: center;
  gap: 13px;
}
.tp-logo-mark {
  width: 44px;
  height: 44px;
  border-radius: 11px;
  background: linear-gradient(135deg, #E8C068 0%, #C69738 100%);
  color: #1D1763;
  font-weight: 900;
  font-size: 1.15rem;
  display: flex;
  align-items: center;
  justify-content: center;
  letter-spacing: -0.5px;
  box-shadow: 0 4px 12px rgba(198, 151, 56, 0.35);
  flex-shrink: 0;
}
.tp-brand-title {
  font-size: 1.55rem;
  font-weight: 800;
  letter-spacing: 0.2px;
  margin: 0;
  line-height: 1.15;
  color: #FFFFFF;
}
.tp-brand-title span {
  color: #E8C068;
}
.tp-brand-sub {
  margin: 2px 0 0 0;
  font-size: 0.84rem;
  color: #D9D6F2;
  font-weight: 400;
}
.tp-status-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.13);
  border: 1px solid rgba(255, 255, 255, 0.24);
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  color: #FFFFFF;
  backdrop-filter: blur(4px);
}
.tp-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #34D399;
  box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.28);
  display: inline-block;
}
.tp-dot.offline {
  background: #F87171;
  box-shadow: 0 0 0 3px rgba(248, 113, 113, 0.28);
}
.tp-metrics-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  margin-top: 1rem;
  padding-top: 0.85rem;
  border-top: 1px solid rgba(255, 255, 255, 0.14);
}
.tp-metric-chip {
  font-size: 0.77rem;
  color: #E6E4F8;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 8px;
  padding: 4px 10px;
}
.tp-metric-chip strong {
  color: #FFFFFF;
  font-weight: 700;
}

/* Tabs polish */
button[data-baseweb="tab"] {
  font-weight: 700 !important;
  font-size: 0.94rem !important;
  padding: 0.65rem 1.15rem !important;
  color: #475569 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
  color: #1D1763 !important;
}

/* Catalog summary bar */
.tp-catalog-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0.35rem 0 0.9rem 0;
  font-size: 0.84rem;
  color: #525B70;
}
.tp-catalog-meta strong {
  color: #1D1763;
}

/* Product cards */
.tp-product-card {
  background: #FFFFFF;
  border: 1px solid #E2E4F0;
  border-radius: 14px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 256px;
  margin-bottom: 0.5rem;
  box-shadow: 0 2px 10px rgba(29, 23, 99, 0.05);
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.tp-product-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 26px rgba(29, 23, 99, 0.11);
  border-color: #C69738;
}
.tp-product-card.out-of-stock {
  opacity: 0.92;
  border-color: #F1D5D5;
}
.tp-card-visual {
  padding: 0.85rem 1rem 0.75rem 1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(29, 23, 99, 0.06);
}
.tp-card-icon-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
}
.tp-card-icon {
  font-size: 1.55rem;
  line-height: 1;
}
.tp-cat-tag {
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.35px;
  padding: 3px 9px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(29, 23, 99, 0.1);
}
.tp-stock-badge {
  font-size: 0.72rem;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 999px;
  white-space: nowrap;
}
.tp-stock-in {
  background: #DCFCE7;
  color: #166534;
  border: 1px solid #BBF7D0;
}
.tp-stock-out {
  background: #FEE2E2;
  color: #991B1B;
  border: 1px solid #FECACA;
}
.tp-card-body {
  padding: 0.9rem 1rem 0.65rem 1rem;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}
.tp-card-title {
  font-size: 1rem;
  font-weight: 800;
  color: #1A1F36;
  line-height: 1.3;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 2.6em;
}
.tp-card-specs {
  font-size: 0.81rem;
  color: #5B6478;
  line-height: 1.45;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 2.9em;
}
.tp-card-footer {
  padding: 0.7rem 1rem 0.85rem 1rem;
  border-top: 1px solid #F1F2F8;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.tp-card-price {
  font-size: 1.18rem;
  font-weight: 800;
  color: #1D1763;
  letter-spacing: -0.2px;
}
.tp-ship-tag {
  font-size: 0.71rem;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 6px;
}
.tp-ship-free {
  background: #FEF8E7;
  color: #9A6B11;
  border: 1px solid #F3DC9B;
}
.tp-ship-std {
  background: #F3F4F6;
  color: #64748B;
}
.tp-empty-state {
  background: #FFFFFF;
  border: 1px dashed #CBD5E1;
  border-radius: 14px;
  padding: 2rem 1.5rem;
  text-align: center;
  color: #475569;
  margin: 1rem 0;
}
.tp-empty-state strong {
  color: #1D1763;
  display: block;
  font-size: 1rem;
  margin-bottom: 0.25rem;
}

/* Order tracking cards */
.tp-order-card {
  background: #FFFFFF;
  border: 1px solid #DCD9EC;
  border-left: 5px solid #1D1763;
  border-radius: 13px;
  padding: 1rem 1.2rem;
  margin-top: 0.65rem;
  margin-bottom: 0.65rem;
  box-shadow: 0 3px 12px rgba(29, 23, 99, 0.06);
}
.tp-order-card.tp-order-ok {
  border-left-color: #16A34A;
}
.tp-order-card.tp-order-warn {
  border-left-color: #C69738;
}
.tp-order-card.tp-order-err {
  border-color: #FECACA;
  border-left-color: #DC2626;
  background: #FFFBFB;
}
.tp-order-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 0.6rem;
}
.tp-order-title-group {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.tp-order-id {
  font-weight: 800;
  color: #1D1763;
  font-size: 0.96rem;
  letter-spacing: 0.2px;
}
.tp-order-product {
  font-size: 0.9rem;
  font-weight: 600;
  color: #1F2430;
}
.tp-order-badge {
  font-size: 0.75rem;
  font-weight: 700;
  padding: 4px 11px;
  border-radius: 999px;
  background: #EEF2FF;
  color: #1D1763;
  border: 1px solid #C7D2FE;
  white-space: nowrap;
}
.tp-order-badge.ok {
  background: #DCFCE7;
  color: #166534;
  border-color: #BBF7D0;
}
.tp-order-badge.warn {
  background: #FEF3C7;
  color: #92400E;
  border-color: #FDE68A;
}
.tp-order-badge.err {
  background: #FEE2E2;
  color: #991B1B;
  border-color: #FECACA;
}

/* 4-step order progress tracker */
.tp-progress {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin: 0.9rem 0 0.85rem 0;
  position: relative;
}
.tp-step {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  position: relative;
  z-index: 1;
}
.tp-step-bar {
  position: absolute;
  top: 13px;
  left: -50%;
  right: 50%;
  height: 3px;
  background: #E2E8F0;
  z-index: 0;
}
.tp-step.done .tp-step-bar,
.tp-step.active .tp-step-bar {
  background: #1D1763;
}
.tp-step.active.delayed .tp-step-bar {
  background: #D97706;
}
.tp-step-dot {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: #F1F5F9;
  border: 2px solid #CBD5E1;
  color: #64748B;
  font-size: 0.74rem;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  z-index: 2;
}
.tp-step.done .tp-step-dot {
  background: #1D1763;
  border-color: #1D1763;
  color: #FFFFFF;
}
.tp-step.active .tp-step-dot {
  background: #C69738;
  border-color: #1D1763;
  color: #FFFFFF;
  box-shadow: 0 0 0 4px rgba(198, 151, 56, 0.24);
}
.tp-step.active.delivered .tp-step-dot {
  background: #16A34A;
  border-color: #16A34A;
  box-shadow: 0 0 0 4px rgba(22, 163, 74, 0.22);
}
.tp-step.active.delayed .tp-step-dot {
  background: #D97706;
  border-color: #B45309;
  box-shadow: 0 0 0 4px rgba(217, 119, 6, 0.24);
}
.tp-step-label {
  margin-top: 6px;
  font-size: 0.73rem;
  font-weight: 600;
  color: #64748B;
  line-height: 1.25;
  padding: 0 4px;
}
.tp-step.done .tp-step-label,
.tp-step.active .tp-step-label {
  color: #1D1763;
  font-weight: 700;
}
.tp-step.active.delayed .tp-step-label {
  color: #B45309;
}

.tp-order-notice {
  background: #FEF2F2;
  border: 1px solid #FECACA;
  color: #991B1B;
  border-radius: 8px;
  padding: 0.55rem 0.8rem;
  font-size: 0.83rem;
  margin: 0.45rem 0 0.6rem 0;
}
.tp-order-meta-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 18px;
  padding-top: 0.6rem;
  border-top: 1px solid #F1F2F8;
  font-size: 0.83rem;
  color: #4B5563;
}
.tp-order-meta-grid strong {
  color: #1F2430;
}

/* Sidebar & Chat styling */
.tp-sidebar-brand {
  background: linear-gradient(135deg, #1D1763 0%, #2C2484 100%);
  color: #FFFFFF;
  padding: 0.95rem 1.05rem;
  border-radius: 12px;
  border-bottom: 3px solid #C69738;
  margin-bottom: 0.95rem;
}
.tp-sidebar-brand h3 {
  margin: 0;
  font-size: 1.15rem;
  font-weight: 800;
  color: #FFFFFF;
}
.tp-sidebar-brand span {
  color: #E8C068;
}
.tp-sidebar-brand p {
  margin: 3px 0 0 0;
  font-size: 0.78rem;
  color: #D8D6F0;
}
.tp-perks {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 0.9rem;
}
.tp-perk {
  background: #F5F4FB;
  border: 1px solid #E3E0F3;
  border-radius: 9px;
  padding: 8px 11px;
  font-size: 0.82rem;
  color: #1F2430;
}
.tp-perk strong {
  color: #1D1763;
}
div[data-testid="stChatMessage"] {
  background: #FFFFFF;
  border: 1px solid #E8E6F4;
  border-radius: 13px;
  padding: 0.9rem 1.05rem;
  margin-bottom: 0.7rem;
  box-shadow: 0 2px 6px rgba(29, 23, 99, 0.04);
}
</style>
"""


def _parse_price_tl(price_str: str) -> int:
    """'34.999 TL' gibi fiyat metninden tamsayı TL değerini çıkarır."""
    digits = re.sub(r"[^\d]", "", price_str)
    return int(digits) if digits else 0


def parse_catalog(kb_path: str | Path = "bilgi_bankasi.md") -> list[dict[str, Any]]:
    """`bilgi_bankasi.md` içindeki Markdown ürün tablosunu yapılandırılmış listeye dönüştürür."""
    path = Path(kb_path)
    if not path.exists() and str(kb_path) == "bilgi_bankasi.md":
        path = DEFAULT_KB_PATH
    if not path.exists():
        return []

    content = path.read_text(encoding="utf-8")
    products: list[dict[str, Any]] = []
    in_table = False

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line.startswith("|"):
            if in_table:
                break
            continue

        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 5:
            continue

        # Header or separator row
        if cells[0].lower().startswith("ürün adı"):
            in_table = True
            continue
        if all(set(cell) <= {"-", ":", " "} for cell in cells):
            continue

        if not in_table:
            continue

        name, category, price, stock, specs = cells[:5]
        stock_lower = stock.lower()
        in_stock = not ("stokta yok" in stock_lower or "tükendi" in stock_lower)
        meta = CATEGORY_META.get(category, DEFAULT_CATEGORY_META)
        price_value = _parse_price_tl(price)

        products.append(
            {
                "name": name,
                "category": category,
                "price": price,
                "price_value": price_value,
                "stock": stock,
                "in_stock": in_stock,
                "specs": specs,
                "icon": meta["icon"],
                "free_shipping": price_value >= FREE_SHIPPING_THRESHOLD_TL,
            }
        )

    return products


def render_store_header(is_ready: bool) -> None:
    """Üst duyuru şeridi ve modern TeknoPazar mağaza başlığını render eder."""
    dot_cls = "" if is_ready else "offline"
    status_label = "7/24 Çevrimiçi Destek" if is_ready else "Bağlantı Bekleniyor"
    safe_status = html.escape(status_label)

    st.markdown(
        f"""
<div class="tp-announcement">
  <span>🚚 <strong>1.500 TL Üzeri</strong> Ücretsiz Kargo</span>
  <span class="tp-ann-sep">&middot;</span>
  <span>↩️ <strong>14 Gün</strong> Kolay İade</span>
  <span class="tp-ann-sep">&middot;</span>
  <span>🛡️ <strong>2 Yıl</strong> Distribütör Garantisi</span>
  <span class="tp-ann-sep">&middot;</span>
  <span>💳 Vade Farksız <strong>3 Taksit</strong></span>
</div>
<div class="tp-store-header">
  <div class="tp-header-main">
    <div class="tp-brand-group">
      <div class="tp-logo-mark">TP</div>
      <div>
        <div class="tp-brand-title">Tekno<span>Pazar</span></div>
        <p class="tp-brand-sub">Türkiye'nin Online Elektronik &amp; Teknoloji Mağazası</p>
      </div>
    </div>
    <div class="tp-status-pill"><span class="tp-dot {dot_cls}"></span>{safe_status}</div>
  </div>
  <div class="tp-metrics-bar">
    <div class="tp-metric-chip">⚡ <strong>Aynı Gün Kargo</strong> (15.00'e kadar)</div>
    <div class="tp-metric-chip">🛒 <strong>14 Seçkin Ürün</strong> &middot; 8 Kategori</div>
    <div class="tp-metric-chip">📦 <strong>Anlık Sipariş Takibi</strong> (SP-XXXX)</div>
    <div class="tp-metric-chip">🎧 <strong>Yapay Zeka</strong> Müşteri Destek</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_storefront_catalog(products: list[dict[str, Any]]) -> str | None:
    """Aranabilir, filtrelenebilir 3 sütunlu e-ticaret ürün vitrini sunar."""
    if not products:
        st.markdown(
            """
<div class="tp-empty-state">
  <strong>Ürün kataloğu şu anda yüklenemedi.</strong>
  Lütfen daha sonra tekrar deneyin veya canlı destek asistanımıza sorun.
</div>
""",
            unsafe_allow_html=True,
        )
        return None

    col_search, col_sort = st.columns([2.2, 1], gap="medium")
    with col_search:
        query = st.text_input(
            "Ürün Ara",
            placeholder="🔍 Ürün, kategori veya özellik ara... (Örn: Laptop, ANC, 5G, SSD)",
            label_visibility="collapsed",
            key="tp_catalog_search",
        )
    with col_sort:
        sort_option = st.selectbox(
            "Sıralama ve Filtre",
            options=[
                "Önerilen Sıralama",
                "Fiyat: Düşükten Yükseğe",
                "Fiyat: Yüksekten Düşüğe",
                "Sadece Stoktakiler",
            ],
            label_visibility="collapsed",
            key="tp_catalog_sort",
        )

    categories: list[str] = ["Tümü"]
    for item in products:
        cat = str(item.get("category", ""))
        if cat and cat not in categories:
            categories.append(cat)

    if hasattr(st, "pills"):
        selected_category = st.pills(
            "Kategori",
            options=categories,
            default="Tümü",
            label_visibility="collapsed",
            key="tp_catalog_category",
        )
    else:
        selected_category = st.radio(
            "Kategori",
            options=categories,
            horizontal=True,
            label_visibility="collapsed",
            key="tp_catalog_category",
        )

    active_category = selected_category or "Tümü"
    normalized_query = query.strip().lower()

    filtered: list[dict[str, Any]] = []
    for item in products:
        if active_category != "Tümü" and item.get("category") != active_category:
            continue
        if sort_option == "Sadece Stoktakiler" and not item.get("in_stock", True):
            continue
        if normalized_query:
            haystack = " ".join(
                [
                    str(item.get("name", "")),
                    str(item.get("category", "")),
                    str(item.get("specs", "")),
                    str(item.get("price", "")),
                ]
            ).lower()
            if normalized_query not in haystack:
                continue
        filtered.append(item)

    if sort_option == "Fiyat: Düşükten Yükseğe":
        filtered.sort(key=lambda p: int(p.get("price_value", 0)))
    elif sort_option == "Fiyat: Yüksekten Düşüğe":
        filtered.sort(key=lambda p: int(p.get("price_value", 0)), reverse=True)

    in_stock_count = sum(1 for item in filtered if item.get("in_stock", True))
    st.markdown(
        f"""
<div class="tp-catalog-meta">
  <span><strong>{len(filtered)}</strong> ürün listeleniyor &middot; {in_stock_count} ürün stokta</span>
  <span>Tüm ürünlerde <strong>2 yıl distribütör garantisi</strong></span>
</div>
""",
        unsafe_allow_html=True,
    )

    if not filtered:
        st.markdown(
            """
<div class="tp-empty-state">
  <strong>Aramanızla eşleşen ürün bulunamadı.</strong>
  Farklı bir anahtar kelime deneyebilir veya "Tümü" kategorisini seçebilirsiniz.
</div>
""",
            unsafe_allow_html=True,
        )
        return None

    selected_question: str | None = None
    for row_start in range(0, len(filtered), 3):
        row_items = filtered[row_start : row_start + 3]
        cols = st.columns(3, gap="medium")
        for col_idx, item in enumerate(row_items):
            with cols[col_idx]:
                name = str(item.get("name", ""))
                category = str(item.get("category", ""))
                price = str(item.get("price", ""))
                specs = str(item.get("specs", ""))
                in_stock = bool(item.get("in_stock", True))
                icon = str(item.get("icon", DEFAULT_CATEGORY_META["icon"]))
                free_shipping = bool(item.get("free_shipping", False))

                meta = CATEGORY_META.get(category, DEFAULT_CATEGORY_META)
                card_cls = "tp-product-card" if in_stock else "tp-product-card out-of-stock"
                stock_cls = "tp-stock-badge tp-stock-in" if in_stock else "tp-stock-badge tp-stock-out"
                stock_label = "Stokta Var" if in_stock else "Tükendi"
                ship_cls = "tp-ship-tag tp-ship-free" if free_shipping else "tp-ship-tag tp-ship-std"
                ship_label = "Ücretsiz Kargo" if free_shipping else "79 TL Kargo"

                st.markdown(
                    f"""
<div class="{card_cls}">
  <div>
    <div class="tp-card-visual" style="background:{meta['bg']};">
      <div class="tp-card-icon-wrap">
        <span class="tp-card-icon">{html.escape(icon)}</span>
        <span class="tp-cat-tag" style="color:{meta['accent']};">{html.escape(category)}</span>
      </div>
      <span class="{stock_cls}">{stock_label}</span>
    </div>
    <div class="tp-card-body">
      <div class="tp-card-title">{html.escape(name)}</div>
      <p class="tp-card-specs">{html.escape(specs)}</p>
    </div>
  </div>
  <div class="tp-card-footer">
    <span class="tp-card-price">{html.escape(price)}</span>
    <span class="{ship_cls}">{ship_label}</span>
  </div>
</div>
""",
                    unsafe_allow_html=True,
                )

                btn_slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
                if st.button(
                    "💬 Asistana Sor",
                    key=f"tp_ask_{row_start + col_idx}_{btn_slug}",
                    use_container_width=True,
                ):
                    selected_question = (
                        f"{name} hakkında detaylı bilgi, fiyat ve stok durumunu öğrenebilir miyim?"
                    )

    return selected_question


def _badge_class(status: str) -> str:
    lower = status.lower()
    if "teslim edildi" in lower or "tamamlandı" in lower:
        return "ok"
    if "gecikme" in lower or "iptal" in lower or "bulunamadı" in lower:
        return "err"
    if "iade" in lower or "hazırlan" in lower:
        return "warn"
    return ""


def _order_progress_state(status: str) -> tuple[int, bool, bool]:
    """Sipariş durumundan (adım 1..4 veya 0=özel durum, gecikmeli_mi, teslim_edildi_mi) döner."""
    lower = status.lower()
    if "iptal" in lower or "iade" in lower or "bulunamadı" in lower:
        return 0, False, False
    if "teslim edildi" in lower:
        return 4, False, True
    if "dağıtımda" in lower or "kargoda" in lower:
        return 3, "gecikme" in lower, False
    if "kargoya hazır" in lower:
        return 2, False, False
    if "hazırlan" in lower:
        return 1, False, False
    return 1, False, False


def build_order_cards(order_numbers: list[str]) -> list[dict[str, Any]]:
    """Verilen sipariş numaraları için UI kart verilerini oluşturur."""
    if not order_numbers:
        return []
    try:
        orders = load_orders()
    except OrderDataError:
        return []

    cards: list[dict[str, Any]] = []
    for number in order_numbers:
        record = orders.get(number)
        if record is None:
            cards.append({"siparis_no": number, "found": False})
        else:
            cards.append(
                {
                    "siparis_no": number,
                    "found": True,
                    "urun": record.get("urun"),
                    "durum": record.get("durum") or "Bilinmiyor",
                    "kargo_firmasi": record.get("kargo_firmasi"),
                    "tahmini_teslim": record.get("tahmini_teslim"),
                }
            )
    return cards


def _render_progress_html(step: int, is_delayed: bool, is_delivered: bool, status: str) -> str:
    step3_label = "Dağıtımda" if "dağıtımda" in status.lower() else "Kargoda"
    if is_delayed:
        step3_label = "Kargoda (Gecikme)"

    steps = [
        (1, "Hazırlanıyor"),
        (2, "Kargoya hazır"),
        (3, step3_label),
        (4, "Teslim edildi"),
    ]
    parts: list[str] = ['<div class="tp-progress">']
    for idx, label in steps:
        classes = ["tp-step"]
        dot_content = str(idx)
        if idx < step or (idx == 4 and is_delivered):
            classes.append("done")
            dot_content = "✓"
        if idx == step:
            classes.append("active")
            if is_delivered and idx == 4:
                classes.append("delivered")
                dot_content = "✓"
            elif is_delayed and idx == 3:
                classes.append("delayed")
                dot_content = "!"

        bar_html = '<div class="tp-step-bar"></div>' if idx > 1 else ""
        parts.append(
            f'<div class="{" ".join(classes)}">'
            f"{bar_html}"
            f'<div class="tp-step-dot">{dot_content}</div>'
            f'<div class="tp-step-label">{html.escape(label)}</div>'
            f"</div>"
        )
    parts.append("</div>")
    return "".join(parts)


def render_order_cards(cards: list[dict[str, Any]]) -> None:
    """Sipariş takip kartlarını 4 aşamalı ilerleme çubuğu veya hata/iptal/iade kartı ile render eder."""
    for card in cards:
        order_no = html.escape(str(card.get("siparis_no", "")))
        if not card.get("found"):
            st.markdown(
                f"""
<div class="tp-order-card tp-order-err">
  <div class="tp-order-head">
    <div class="tp-order-title-group">
      <span class="tp-order-id">📦 {order_no}</span>
    </div>
    <span class="tp-order-badge err">Kayıt Bulunamadı</span>
  </div>
  <div class="tp-order-notice">
    Bu numaraya ait bir sipariş kaydı bulunamadı. Lütfen sipariş numaranızı (SP-1001 – SP-2000) kontrol edin.
  </div>
</div>
""",
                unsafe_allow_html=True,
            )
            continue

        status = str(card.get("durum", "Bilinmiyor"))
        badge_cls = _badge_class(status)
        product_name = html.escape(str(card.get("urun") or "Ürün bilgisi bekleniyor"))
        step, is_delayed, is_delivered = _order_progress_state(status)

        lower = status.lower()
        is_cancelled = "iptal" in lower
        is_return = "iade" in lower

        if is_cancelled or is_return or is_delayed:
            card_cls = "tp-order-card tp-order-err"
        elif is_delivered:
            card_cls = "tp-order-card tp-order-ok"
        elif step == 1:
            card_cls = "tp-order-card tp-order-warn"
        else:
            card_cls = "tp-order-card"

        body_html = ""
        if is_cancelled:
            body_html = (
                '<div class="tp-order-notice">'
                "Bu sipariş iptal edilmiştir. Ödeme iadesi bankanıza bağlı olarak 3–5 iş günü içinde yansır."
                "</div>"
            )
        elif is_return:
            body_html = (
                '<div class="tp-order-notice">'
                f"İade süreci aktiftir ({html.escape(status)}). Depo incelemesi sonrası iade onaylanır."
                "</div>"
            )
        else:
            body_html = _render_progress_html(step, is_delayed, is_delivered, status)

        meta_items: list[str] = []
        carrier = card.get("kargo_firmasi")
        eta = card.get("tahmini_teslim")
        if carrier:
            meta_items.append(f"<span>🚚 <strong>Kargo:</strong> {html.escape(str(carrier))}</span>")
        elif not is_cancelled:
            meta_items.append("<span>🚚 <strong>Kargo:</strong> Atama bekleniyor</span>")

        if eta:
            eta_label = "Teslim Tarihi" if is_delivered else "Tahmini Teslim"
            meta_items.append(f"<span>📅 <strong>{eta_label}:</strong> {html.escape(str(eta))}</span>")

        meta_html = (
            f'<div class="tp-order-meta-grid">{"".join(meta_items)}</div>'
            if meta_items
            else ""
        )

        st.markdown(
            f"""
<div class="{card_cls}">
  <div class="tp-order-head">
    <div class="tp-order-title-group">
      <span class="tp-order-id">📦 {order_no}</span>
      <span class="tp-order-product">{product_name}</span>
    </div>
    <span class="tp-order-badge {badge_cls}">{html.escape(status)}</span>
  </div>
  {body_html}
  {meta_html}
</div>
""",
            unsafe_allow_html=True,
        )
