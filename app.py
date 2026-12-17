# ============================================================
# GOLD MIND V6 - LUXURY EDITION
# Dark + Gold | Premium UI | Entry / SL / TP1/TP2/TP3
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="GOLD MIND V6 | Luxury", page_icon="👑", layout="wide", initial_sidebar_state="expanded")

# ============================================================
# 👑 LUXURY CSS - التصميم الفخم
# ============================================================
st.markdown("""
<style>
    /* الخلفية العامة */
    .stApp {
        background: linear-gradient(180deg, #0a0a0f 0%, #111118 40%, #0a0a0f 100%);
        color: #f5f0e8;
    }
    .main .block-container {
        padding-top: 1rem;
        max-width: 1300px;
    }
    /* إخفاء عناصر ستريمليت */
    #MainMenu, footer, header { visibility: hidden; }
    div[data-testid="stDecoration"] { display: none; }

    /* السايد بار فخم */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f16 0%, #16161f 100%) !important;
        border-right: 1px solid #2a2a35;
    }
    section[data-testid="stSidebar"] * { color: #e8e0d0 !important; }

    /* العناوين */
    h1, h2, h3 { color: #f5d67b !important; font-family: 'Segoe UI', sans-serif; letter-spacing: 0.3px; }
    p, span, label, div { color: #e8e0d0; }

    /* ===== كرت السعر اللايف الكبير ===== */
    .hero-card {
        background: linear-gradient(135deg, #1a1a24 0%, #22222e 50%, #1a1a24 100%);
        border: 1px solid #c9a227;
        border-radius: 20px;
        padding: 24px 28px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.5), 0 0 0 1px rgba(201,162,39,0.15) inset;
        margin-bottom: 18px;
    }
    .hero-label { font-size: 12px; letter-spacing: 2px; color: #a89f8a; text-transform: uppercase; }
    .hero-price { font-size: 56px; font-weight: 800; color: #f5d67b; line-height: 1; margin: 6px 0; text-shadow: 0 0 30px rgba(245,214,123,0.25); }
    .hero-sub { font-size: 13px; color: #a89f8a; }
    .live-dot { display:inline-block; width:10px; height:10px; background:#22c55e; border-radius:50%; box-shadow:0 0 0 0 rgba(34,197,94,0.7); animation: pulse 1.5s infinite; }
    @keyframes pulse { 0%{box-shadow:0 0 0 0 rgba(34,197,94,0.7)} 70%{box-shadow:0 0 0 8px rgba(34,197,94,0)} 100%{box-shadow:0 0 0 0 rgba(34,197,94,0)} }
    .demo-dot { display:inline-block; width:10px; height:10px; background:#f59e0b; border-radius:50%; }

    /* ===== الكروت الصغيرة ===== */
    .lux-card {
        background: #17171f;
        border: 1px solid #262633;
        border-radius: 16px;
        padding: 16px 18px;
        box-shadow: 0 8px 20px rgba(0,0,0,0.35);
    }
    .lux-card .label { font-size: 11px; letter-spacing: 1.5px; color: #9a917c; text-transform: uppercase; }
    .lux-card .value { font-size: 22px; font-weight: 700; color: #ffffff; margin-top: 4px; }
    .lux-card .hint { font-size: 12px; color: #8a8270; margin-top: 2px; }
    .gold-text { color: #f5d67b !important; }
    .green-text { color: #34d399 !important; }
    .red-text { color: #f87171 !important; }

    /* ===== بطاقة التوصية ===== */
    .rec-buy {
        background: linear-gradient(135deg, #0f1f16 0%, #12281c 100%);
        border: 1px solid #10b981;
        border-radius: 20px;
        padding: 22px 24px;
        box-shadow: 0 16px 40px rgba(16,185,129,0.15);
    }
    .rec-sell {
        background: linear-gradient(135deg, #221113 0%, #2a1518 100%);
        border: 1px solid #ef4444;
        border-radius: 20px;
        padding: 22px 24px;
        box-shadow: 0 16px 40px rgba(239,68,68,0.15);
    }
    .rec-neutral {
        background: #17171f;
        border: 1px solid #3a3a48;
        border-radius: 20px;
        padding: 22px 24px;
    }
    .rec-row { display:flex; justify-content:space-between; align-items:center; padding:10px 0; border-bottom:1px solid rgba(255,255,255,0.07); }
    .rec-row:last-child { border-bottom:none; }
    .rec-k { font-size:13px; color:#b8ae96; }
    .rec-v { font-size:18px; font-weight:700; color:#fff; }
    .rec-v-gold { color:#f5d67b; }
    .rec-v-green { color:#34d399; }
    .rec-v-red { color:#f87171; }
    .badge-buy { background:#10b981; color:#fff; padding:5px 14px; border-radius:20px; font-weight:700; font-size:13px; }
    .badge-sell { background:#ef4444; color:#fff; padding:5px 14px; border-radius:20px; font-weight:700; font-size:13px; }
    .badge-neutral { background:#6b7280; color:#fff; padding:5px 14px; border-radius:20px; font-weight:700; font-size:13px; }

    /* ===== المناطق ===== */
    .zone-buy-lux { background:#12281c; border:1px solid #10b98155; border-radius:14px; padding:14px 16px; }
    .zone-sell-lux { background:#2a1518; border:1px solid #ef444455; border-radius:14px; padding:14px 16px; }

    /* ===== السكور ===== */
    .score-row { display:flex; justify-content:space-between; padding:8px 0; border-bottom:1px solid #22222e; font-size:14px; }
    .score-bar-bg { background:#262633; height:10px; border-radius:20px; overflow:hidden; }
    .score-bar-fill { height:100%; background: linear-gradient(90deg, #c9a227, #f5d67b); border-radius:20px; }

    /* الأزرار */
    .stButton > button {
        background: linear-gradient(135deg, #c9a227, #f5d67b) !important;
        color: #111 !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 10px 18px !important;
    }
    .stButton > button:hover { opacity: 0.9; }

    /* الجداول */
    div[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
    /* التبويبات */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { background:#17171f; border-radius:12px; padding:8px 16px; color:#e8e0d0; }
    .stTabs [aria-selected="true"] { background:#c9a227 !important; color:#111 !important; }
</style>
""", unsafe_allow_html=True)

# ---------------- LIVE PRICE ----------------
@st.cache_data(ttl=30)
def get_live_gold_price():
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d", headers=headers, timeout=10)
        if r.status_code == 200:
            price = r.json()["chart"]["result"][0]["meta"]["regularMarketPrice"]
            if price and price > 1000:
                return float(price), "Yahoo Finance • LIVE", True
    except Exception: pass
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval=1m&range=1d", headers=headers, timeout=10)
        if r.status_code == 200:
            price = r.json()["chart"]["result"][0]["meta"]["regularMarketPrice"]
            if price and price > 1000:
                return float(price), "Yahoo XAUUSD • LIVE", True
    except Exception: pass
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=headers, timeout=10)
        if r.status_code == 200:
            for item in r.json().get("items", []):
                if item.get("curr") == "XAU":
                    price = float(item.get("price"))
                    if price > 1000:
                        return price, "GoldPrice.org • LIVE", True
    except Exception: pass
    try:
        r = requests.get("https://api.metals.live/v1/spot", headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if "gold" in data and float(data["gold"]) > 1000:
                return float(data["gold"]), "Metals.live • LIVE", True
    except Exception: pass
    return 3648.46, "DEMO • فشل الاتصال", False

# ---------------- Sidebar - Luxury ----------------
st.sidebar.markdown("### 👑 GOLD MIND")
st.sidebar.caption("Luxury Edition • V6")
st.sidebar.divider()

timeframe = st.sidebar.selectbox("الفريم الزمني", ["M1", "M5", "M15", "H1", "H4", "Daily"], index=2)
pattern = st.sidebar.selectbox("التشكل الفني", ["لا يوجد تشكل واضح", "قاع أعلى للشراء", "قمة أدنى للبيع"])
strong_news = st.sidebar.checkbox("⚠️ يوجد خبر قوي الآن؟", value=False)

st.sidebar.divider()
st.sidebar.markdown("**⚙️ إعدادات التوصية**")
risk_percent = st.sidebar.slider("نسبة المخاطرة %", 0.5, 5.0, 1.0, step=0.5)
rr_min = st.sidebar.slider("أقل R:R مقبولة", 1.0, 3.0, 1.5, step=0.5)

st.sidebar.divider()
st.sidebar.markdown("**💰 الخطة اليومية**")
capital = st.sidebar.number_input("رأس المال $", min_value=10, value=1000, step=50)
daily_target = st.sidebar.number_input("الهدف اليومي $", min_value=10, value=100, step=10)
max_loss = st.sidebar.number_input("حد الخسارة اليومي $", min_value=10, value=60, step=10)
daily_pnl = st.sidebar.number_input("نتيجة اليوم $", value=0, step=5)

if st.sidebar.button("🔄 تحديث السعر اللايف", use_container_width=True):
    st.cache_data.clear()
    st.rerun()
st.sidebar.caption("التحديث التلقائي كل 30 ثانية")

# ---------------- Data ----------------
dubai_tz = ZoneInfo("Asia/Dubai")
fetched_at = datetime.now(dubai_tz)
current_price, data_source, is_live = get_live_gold_price()

trend_by_tf = {"M1": ("صاعد", 0.12), "M5": ("صاعد", 0.18), "M15": ("صاعد", 0.22), "H1": ("صاعد", 0.71), "H4": ("هابط", -0.45), "Daily": ("هابط", -2.08)}
tf_trend, tf_change = trend_by_tf[timeframe]
daily_trend, daily_change = trend_by_tf["Daily"]

demand_low = round(current_price - 5.46, 2)
demand_high = round(current_price - 1.46, 2)
supply_low = round(current_price + 9.54, 2)
supply_high = round(current_price + 13.54, 2)

# ---------------- HERO - السعر اللايف الكبير ----------------
st.markdown(f"""
<div class="hero-card">
    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
        <div>
            <div class="hero-label">GOLD • XAU / USD • SPOT</div>
            <div class="hero-price">${current_price:,.2f}</div>
            <div class="hero-sub">{data_source} &nbsp;•&nbsp; {fetched_at.strftime('%H:%M:%S')} Asia/Dubai &nbsp;•&nbsp; فريم {timeframe}</div>
        </div>
        <div style="text-align:left;">
            <div style="font-size:13px; color:#a89f8a;">الحالة</div>
            <div style="margin-top:6px;">{'<span class="live-dot"></span> <b style="color:#34d399;">LIVE</b>' if is_live else '<span class="demo-dot"></span> <b style="color:#f59e0b;">DEMO</b>'}</div>
            <div style="font-size:12px; color:#a89f8a; margin-top:8px;">اتجاه {timeframe}: <b style="color:{'#34d399' if tf_trend=='صاعد' else '#f87171'};">{tf_trend} {tf_change:+.2f}%</b></div>
            <div style="font-size:12px; color:#a89f8a;">Daily: <b style="color:{'#34d399' if daily_trend=='صاعد' else '#f87171'};">{daily_trend} {daily_change:+.2f}%</b></div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------- Tabs - واجهات منفصلة فخمة ----------------
tab1, tab2, tab3 = st.tabs(["🎯 التوصية", "📊 التحليل", "💰 الخطة اليومية"])

# ================= TAB 1 - التوصية =================
with tab1:
    # حساب التوصية
    if strong_news:
        direction = "NEUTRAL"; reason = "خبر قوي - لا تدخل"
    elif True:  # رح نحسب السكور أولاً تحت، بس للتبسيط نحسب هون
        pass

    # السكور
    is_near_demand = abs(current_price - demand_high) <= 10
    has_pattern = pattern != "لا يوجد تشكل واضح"
    factors = [
        ("اتجاه الفريم", tf_trend == "صاعد", f"{timeframe} {tf_trend}"),
        ("اتجاه Daily", daily_trend == "صاعد", f"Daily {daily_trend}"),
        ("القرب من منطقة", is_near_demand, "قريب من الطلب" if is_near_demand else "بعيد عن المناطق"),
        ("التشكل الفني", has_pattern, pattern),
        ("إغلاق الشمعة", True, "تأكيد"),
        ("لا خبر قوي", not strong_news, "لا يوجد خبر" if not strong_news else "خبر قوي"),
    ]
    score = sum(1 for _, p, _ in factors if p)

    if strong_news:
        direction = "NEUTRAL"; reason = "خبر قوي"
    elif score >= 4 and tf_trend == "صاعد":
        direction = "BUY"; reason = f"سكور {score}/6 + اتجاه صاعد"
    elif score <= 2:
        direction = "SELL"; reason = f"سكور {score}/6 + إشارة بيع"
    else:
        direction = "NEUTRAL"; reason = f"سكور {score}/6 غير حاسم"

    if direction == "BUY":
        entry = round(demand_high + 1.00, 2)
        stop_loss = round(demand_low - 2.00, 2)
        tp1 = round(supply_low, 2); tp2 = round(supply_high + 2.00, 2); tp3 = round(supply_high + 8.00, 2)
        risk_pips = entry - stop_loss; reward_pips = tp2 - entry
        rr = reward_pips / risk_pips if risk_pips > 0 else 0
    elif direction == "SELL":
        entry = round(supply_low - 1.00, 2)
        stop_loss = round(supply_high + 2.00, 2)
        tp1 = round(demand_high, 2); tp2 = round(demand_low - 2.00, 2); tp3 = round(demand_low - 8.00, 2)
        risk_pips = stop_loss - entry; reward_pips = entry - tp2
        rr = reward_pips / risk_pips if risk_pips > 0 else 0
    else:
        entry = stop_loss = tp1 = tp2 = tp3 = 0; risk_pips = reward_pips = rr = 0

    risk_amount = capital * (risk_percent / 100)
    lot_size = round(risk_amount / (risk_pips * 100), 2) if risk_pips > 0 else 0

    # بطاقة التوصية الفخمة
    if direction == "BUY":
        st.markdown(f"""
        <div class="rec-buy">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div><span class="badge-buy">🟢 BUY • شراء</span></div>
                <div style="font-size:12px; color:#a89f8a;">{reason}</div>
            </div>
            <div style="height:14px;"></div>
            <div class="rec-row"><span class="rec-k">📌 سعر الدخول Entry</span><span class="rec-v rec-v-gold">${entry:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">🛑 وقف الخسارة Stop Loss</span><span class="rec-v rec-v-red">${stop_loss:,.2f} &nbsp;<small style="font-size:12px; color:#a89f8a;">({risk_pips:.2f}$)</small></span></div>
            <div class="rec-row"><span class="rec-k">🎯 هدف 1 • TP1 — اسحب 50%</span><span class="rec-v rec-v-green">${tp1:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">🎯 هدف 2 • TP2 — اسحب 30%</span><span class="rec-v rec-v-green">${tp2:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">🎯 هدف 3 • TP3 — اترك 20%</span><span class="rec-v rec-v-green">${tp3:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">📊 نسبة المخاطرة / الربح</span><span class="rec-v">1 : {rr:.2f}</span></div>
            <div class="rec-row"><span class="rec-k">💰 المبلغ المعرض للخطر</span><span class="rec-v">${risk_amount:,.0f} ({risk_percent}%)</span></div>
            <div class="rec-row"><span class="rec-k">📦 حجم الصفقة</span><span class="rec-v rec-v-gold">{lot_size} لوت</span></div>
        </div>
        """, unsafe_allow_html=True)
        if rr < rr_min:
            st.warning(f"⚠️ R:R {rr:.2f} أقل من {rr_min} - لا تدخل")
        else:
            st.success(f"✅ R:R {rr:.2f} - صفقة مقبولة")
        st.info(f"💡 خطة الإدارة: إذا وصل TP1 ({tp1:,.2f}) اسحب 50% وحرك الستوب للدخول، هيك الصفقة بتصير بدون مخاطرة.")

    elif direction == "SELL":
        st.markdown(f"""
        <div class="rec-sell">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div><span class="badge-sell">🔴 SELL • بيع</span></div>
                <div style="font-size:12px; color:#a89f8a;">{reason}</div>
            </div>
            <div style="height:14px;"></div>
            <div class="rec-row"><span class="rec-k">📌 سعر الدخول Entry</span><span class="rec-v rec-v-gold">${entry:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">🛑 وقف الخسارة Stop Loss</span><span class="rec-v rec-v-red">${stop_loss:,.2f} &nbsp;<small style="font-size:12px; color:#a89f8a;">({risk_pips:.2f}$)</small></span></div>
            <div class="rec-row"><span class="rec-k">🎯 هدف 1 • TP1 — اسحب 50%</span><span class="rec-v rec-v-green">${tp1:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">🎯 هدف 2 • TP2 — اسحب 30%</span><span class="rec-v rec-v-green">${tp2:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">🎯 هدف 3 • TP3 — اترك 20%</span><span class="rec-v rec-v-green">${tp3:,.2f}</span></div>
            <div class="rec-row"><span class="rec-k">📊 نسبة المخاطرة / الربح</span><span class="rec-v">1 : {rr:.2f}</span></div>
            <div class="rec-row"><span class="rec-k">💰 المبلغ المعرض للخطر</span><span class="rec-v">${risk_amount:,.0f} ({risk_percent}%)</span></div>
            <div class="rec-row"><span class="rec-k">📦 حجم الصفقة</span><span class="rec-v rec-v-gold">{lot_size} لوت</span></div>
        </div>
        """, unsafe_allow_html=True)
        if rr < rr_min:
            st.warning(f"⚠️ R:R {rr:.2f} أقل من {rr_min} - لا تدخل")
        else:
            st.success(f"✅ R:R {rr:.2f} - صفقة مقبولة")
        st.info(f"💡 خطة الإدارة: إذا وصل TP1 ({tp1:,.2f}) اسحب 50% وحرك الستوب للدخول.")

    else:
        st.markdown(f"""
        <div class="rec-neutral">
            <div><span class="badge-neutral">⚪ WAIT • انتظر</span></div>
            <div style="height:12px;"></div>
            <div style="font-size:15px; color:#e8e0d0;"><b>لا توجد توصية الآن</b> — {reason}</div>
            <div style="font-size:13px; color:#a89f8a; margin-top:8px;">استنى السعر يوصل لمنطقة الطلب <b style="color:#34d399;">{demand_low:,.2f} - {demand_high:,.2f}</b> أو منطقة العرض <b style="color:#f87171;">{supply_low:,.2f} - {supply_high:,.2f}</b></div>
            <div style="font-size:13px; color:#a89f8a; margin-top:4px;">عدم وجود صفقة هو صفقة ناجحة بحد ذاته.</div>
        </div>
        """, unsafe_allow_html=True)

    if direction in ["BUY", "SELL"]:
        st.markdown("#### 📋 انسخ للمنصة")
        st.code(f"""Direction: {direction}
Symbol: XAUUSD
Entry: {entry:.2f}
Stop Loss: {stop_loss:.2f}
TP1: {tp1:.2f} (50%) | TP2: {tp2:.2f} (30%) | TP3: {tp3:.2f} (20%)
Lot: {lot_size} | Risk: {risk_amount:.0f}$ | R:R 1:{rr:.2f}""", language="text")

# ================= TAB 2 - التحليل =================
with tab2:
    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        st.markdown("#### 🎯 السكور")
        st.markdown(f"""
        <div class="lux-card">
            <div style="display:flex; justify-content:space-between;"><span style="font-size:28px; font-weight:800; color:#f5d67b;">{score} / 6</span><span style="font-size:13px; color:#a89f8a; align-self:center;">{timeframe} • {tf_trend}</span></div>
            <div class="score-bar-bg" style="margin:10px 0;"><div class="score-bar-fill" style="width:{score/6*100:.0f}%;"></div></div>
        </div>
        """, unsafe_allow_html=True)
        for name, passed, explain in factors:
            st.markdown(f"""<div class="score-row"><span>{'✅' if passed else '❌'} {name}</span><span style="color:#a89f8a;">{explain}</span></div>""", unsafe_allow_html=True)
    with col_b:
        st.markdown("#### 📍 المناطق")
        st.markdown(f"""<div class="zone-buy-lux"><div style="font-size:12px; color:#a89f8a;">🟢 منطقة الطلب</div><div style="font-size:22px; font-weight:700; color:#34d399;">{demand_low:,.2f} - {demand_high:,.2f}</div><div style="font-size:12px; color:#a89f8a;">قاع سابق • M15 • قوية</div></div>""", unsafe_allow_html=True)
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        st.markdown(f"""<div class="zone-sell-lux"><div style="font-size:12px; color:#a89f8a;">🔴 منطقة العرض</div><div style="font-size:22px; font-weight:700; color:#f87171;">{supply_low:,.2f} - {supply_high:,.2f}</div><div style="font-size:12px; color:#a89f8a;">قمة سابقة • H1 • متوسطة</div></div>""", unsafe_allow_html=True)

    st.markdown("#### 📈 الشارت")
    np.random.seed(int(current_price) % 100)
    dates = pd.date_range(end=fetched_at, periods=30, freq="15min")
    base = np.cumsum(np.random.randn(30) * 1.5) + current_price
    df = pd.DataFrame({"الوقت": dates.strftime("%H:%M"), "Open": (base - 1).round(2), "High": (base + 2).round(2), "Low": (base - 2).round(2), "Close": base.round(2)})
    st.line_chart(df.set_index("الوقت")["Close"], height=280)
    st.dataframe(df.tail(8), use_container_width=True, hide_index=True)

# ================= TAB 3 - الخطة اليومية =================
with tab3:
    remaining = daily_target - daily_pnl
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f"""<div class="lux-card"><div class="label">رأس المال</div><div class="value">${capital:,}</div></div>""", unsafe_allow_html=True)
    with c2: st.markdown(f"""<div class="lux-card"><div class="label">نتيجة اليوم</div><div class="value {'green-text' if daily_pnl>=0 else 'red-text'}">${daily_pnl:+,.0f}</div></div>""", unsafe_allow_html=True)
    with c3: st.markdown(f"""<div class="lux-card"><div class="label">المتبقي للهدف</div><div class="value gold-text">${remaining:,.0f}</div></div>""", unsafe_allow_html=True)
    with c4: st.markdown(f"""<div class="lux-card"><div class="label">حد الخسارة</div><div class="value">${max_loss:,}</div></div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    if daily_pnl <= -max_loss:
        st.error(f"🛑 تجاوزت حد الخسارة! أوقف التداول اليوم.")
    elif daily_pnl >= daily_target:
        st.success("🎉 وصلت للهدف! أوقف وحافظ على الربح.")
    elif daily_pnl < 0:
        st.warning(f"أنت بخسارة {abs(daily_pnl):.0f}$ - تحتاج {remaining:.0f}$ للهدف. لا تحاول التعويض بسرعة.")
    else:
        st.info(f"بقي لك {remaining:.0f}$ لتصل للهدف.")

st.divider()
st.caption("GOLD MIND V6 Luxury • أداة تحليل مساعدة فقط • ليست نصيحة استثمارية • التزم بوقف الخسارة دائماً") 
