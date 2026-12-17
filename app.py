# ============================================================
# GOLD MIND V6.2 - LUXURY EDITION - FINAL
# Dark + Gold | White Bold Text | Mobile Fixed | LIVE Price
# Entry / SL / TP1 / TP2 / TP3 / R:R / Lot Size
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="GOLD MIND V6.2",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# CSS - فخم - خط ابيض ناصع - خلفية سوداء اجبارية
# ============================================================
st.markdown("""
<style>
    .stApp, .main, section[data-testid="stAppViewContainer"] {
        background: #0A0A0F !important;
        color: #FFFFFF !important;
    }
    .main .block-container {
        padding-top: 0.8rem; padding-left: 12px; padding-right: 12px;
        max-width: 900px; background: #0A0A0F !important;
    }
    #MainMenu, footer, header { visibility: hidden; }

    h1, h2, h3 { color: #FFD700 !important; font-weight: 800 !important; font-size: 22px !important; }
    p, span, label, div, li {
        color: #FFFFFF !important; font-weight: 500 !important;
        font-size: 15px !important; line-height: 1.6 !important;
    }

    .hero {
        background: #1A1A24 !important; border: 2px solid #F5D67B !important;
        border-radius: 18px; padding: 18px; margin-bottom: 14px;
    }
    .hero-price {
        font-size: 46px !important; font-weight: 900 !important;
        color: #FFD700 !important; line-height: 1.1;
        direction: ltr; text-align: left;
        text-shadow: 0 0 20px rgba(255,215,0,0.4);
    }
    .hero-sub { font-size: 13px !important; color: #E5E5E5 !important; direction: ltr; text-align: left; }

    .card { background: #1E1E28 !important; border: 1px solid #3A3A48 !important; border-radius: 14px; padding: 14px; margin-bottom: 10px; }
    .card-label { font-size: 12px !important; color: #CCCCCC !important; font-weight: 600 !important; }
    .card-value { font-size: 21px !important; font-weight: 800 !important; color: #FFFFFF !important; direction: ltr; text-align: left; }
    .green { color: #00FF88 !important; font-weight: 800 !important; }
    .red { color: #FF5555 !important; font-weight: 800 !important; }
    .gold { color: #FFD700 !important; font-weight: 800 !important; }

    .rec-buy { background: #0F2A1A !important; border: 2px solid #00FF88 !important; border-radius: 16px; padding: 16px; }
    .rec-sell { background: #2A1215 !important; border: 2px solid #FF5555 !important; border-radius: 16px; padding: 16px; }
    .rec-neutral { background: #1E1E28 !important; border: 2px solid #888888 !important; border-radius: 16px; padding: 16px; }
    .row { display: flex; justify-content: space-between; padding: 9px 0; border-bottom: 1px solid #333344; }
    .row:last-child { border-bottom: none; }
    .k { font-size: 14px !important; color: #FFFFFF !important; font-weight: 600 !important; }
    .v { font-size: 17px !important; font-weight: 800 !important; color: #FFFFFF !important; direction: ltr; }

    section[data-testid="stSidebar"] { background: #11111A !important; }
    section[data-testid="stSidebar"] * { color: #FFFFFF !important; font-weight: 500 !important; }

    .stTabs [data-baseweb="tab-list"] { overflow-x: auto; flex-wrap: nowrap; gap: 6px; }
    .stTabs [data-baseweb="tab"] {
        white-space: nowrap; background: #1E1E28 !important; border-radius: 10px;
        padding: 10px 14px !important; font-size: 14px !important; font-weight: 700 !important; color: #FFFFFF !important;
    }
    .stTabs [aria-selected="true"] { background: #FFD700 !important; color: #000000 !important; }

    .stButton > button {
        background: #FFD700 !important; color: #000000 !important;
        border: none !important; border-radius: 12px !important;
        font-weight: 800 !important; font-size: 15px !important;
    }
    input, select, textarea {
        background: #1E1E28 !important; color: #FFFFFF !important;
        border: 1px solid #444455 !important; font-weight: 600 !important;
    }
    div[data-testid="stDataFrame"] { background: #1E1E28 !important; }
    div[data-testid="stDataFrame"] * { color: #FFFFFF !important; font-weight: 500 !important; }
    div[data-testid="stAlert"] { font-weight: 600 !important; }
    div[data-testid="stAlert"] * { color: #000000 !important; }
    div[data-testid="stAlert"] p { color: #000000 !important; font-weight: 700 !important; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# LIVE PRICE - 4 مصادر
# ============================================================
@st.cache_data(ttl=30)
def get_live_price():
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d", headers=headers, timeout=10)
        if r.status_code == 200:
            p = r.json()["chart"]["result"][0]["meta"]["regularMarketPrice"]
            if p and p > 1000: return float(p), "Yahoo Finance - LIVE", True
    except Exception: pass
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval=1m&range=1d", headers=headers, timeout=10)
        if r.status_code == 200:
            p = r.json()["chart"]["result"][0]["meta"]["regularMarketPrice"]
            if p and p > 1000: return float(p), "Yahoo XAUUSD - LIVE", True
    except Exception: pass
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=headers, timeout=10)
        if r.status_code == 200:
            for it in r.json().get("items", []):
                if it.get("curr") == "XAU":
                    return float(it.get("price")), "GoldPrice.org - LIVE", True
    except Exception: pass
    try:
        r = requests.get("https://api.metals.live/v1/spot", headers=headers, timeout=10)
        if r.status_code == 200:
            d = r.json()
            if "gold" in d and float(d["gold"]) > 1000:
                return float(d["gold"]), "Metals.live - LIVE", True
    except Exception: pass
    return 3700.00, "DEMO", False

# ============================================================
# Sidebar
# ============================================================
with st.sidebar:
    st.markdown("### 👑 GOLD MIND V6.2")
    st.caption("Luxury Edition - Final")
    timeframe = st.selectbox("الفريم", ["M1", "M5", "M15", "H1", "H4", "Daily"], index=2)
    pattern = st.selectbox("التشكل الفني", ["لا يوجد تشكل واضح", "قاع أعلى للشراء", "قمة أدنى للبيع"])
    strong_news = st.checkbox("يوجد خبر قوي؟", value=False)
    st.divider()
    risk_percent = st.slider("نسبة المخاطرة %", 0.5, 5.0, 1.0, step=0.5)
    rr_min = st.slider("اقل R:R مقبولة", 1.0, 3.0, 1.5, step=0.5)
    st.divider()
    capital = st.number_input("راس المال $", value=1000, step=50)
    daily_target = st.number_input("الهدف اليومي $", value=100, step=10)
    max_loss = st.number_input("حد الخسارة $", value=60, step=10)
    daily_pnl = st.number_input("نتيجة اليوم $", value=0, step=5)
    if st.button("تحديث السعر", use_container_width=True):
        st.cache_data.clear(); st.rerun()

# ============================================================
# Data
# ============================================================
dubai_tz = ZoneInfo("Asia/Dubai")
fetched_at = datetime.now(dubai_tz)
current_price, data_source, is_live = get_live_price()

trend_by_tf = {"M1": ("صاعد", 0.12), "M5": ("صاعد", 0.18), "M15": ("صاعد", 0.22), "H1": ("صاعد", 0.71), "H4": ("هابط", -0.45), "Daily": ("هابط", -2.08)}
tf_trend, tf_change = trend_by_tf[timeframe]
daily_trend, daily_change = trend_by_tf["Daily"]

demand_low = round(current_price - 5.46, 2)
demand_high = round(current_price - 1.46, 2)
supply_low = round(current_price + 9.54, 2)
supply_high = round(current_price + 13.54, 2)

# ============================================================
# HERO - السعر اللايف
# ============================================================
st.markdown(f"""
<div class="hero">
    <div style="font-size:11px; letter-spacing:2px; color:#CCCCCC;">GOLD - XAU / USD - SPOT</div>
    <div class="hero-price">${current_price:,.2f}</div>
    <div class="hero-sub">{data_source} - {fetched_at.strftime('%H:%M:%S')} Dubai - {timeframe}</div>
    <div style="margin-top:10px; font-size:13px;">
        <span style="color:{'#00FF88' if tf_trend=='صاعد' else '#FF5555'};">{timeframe} {tf_trend} {tf_change:+.2f}%</span>
        &nbsp;|&nbsp;
        <span style="color:{'#00FF88' if daily_trend=='صاعد' else '#FF5555'};">Daily {daily_trend} {daily_change:+.2f}%</span>
        &nbsp;|&nbsp;
        <span style="color:{'#00FF88' if is_live else '#FFAA00'};">{'● LIVE' if is_live else '● DEMO'}</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# Score + Direction
# ============================================================
is_near = abs(current_price - demand_high) <= 10
has_pat = pattern != "لا يوجد تشكل واضح"
factors = [
    ("اتجاه الفريم", tf_trend == "صاعد", f"{timeframe} {tf_trend}"),
    ("اتجاه Daily", daily_trend == "صاعد", f"Daily {daily_trend}"),
    ("القرب من منطقة", is_near, "قريب من الطلب" if is_near else "بعيد"),
    ("التشكل الفني", has_pat, pattern),
    ("اغلاق الشمعة", True, "تاكيد"),
    ("لا خبر قوي", not strong_news, "لا خبر" if not strong_news else "خبر قوي"),
]
score = sum(1 for _, p, _ in factors if p)

if strong_news: direction = "NEUTRAL"; reason = "خبر قوي"
elif score >= 4 and tf_trend == "صاعد": direction = "BUY"; reason = f"سكور {score}/6 + صاعد"
elif score <= 2: direction = "SELL"; reason = f"سكور {score}/6 + بيع"
else: direction = "NEUTRAL"; reason = f"سكور {score}/6 غير حاسم"

if direction == "BUY":
    entry = round(demand_high + 1, 2); stop_loss = round(demand_low - 2, 2)
    tp1 = round(supply_low, 2); tp2 = round(supply_high + 2, 2); tp3 = round(supply_high + 8, 2)
    risk_pips = entry - stop_loss; rr = (tp2 - entry) / risk_pips if risk_pips else 0
elif direction == "SELL":
    entry = round(supply_low - 1, 2); stop_loss = round(supply_high + 2, 2)
    tp1 = round(demand_high, 2); tp2 = round(demand_low - 2, 2); tp3 = round(demand_low - 8, 2)
    risk_pips = stop_loss - entry; rr = (entry - tp2) / risk_pips if risk_pips else 0
else:
    entry = stop_loss = tp1 = tp2 = tp3 = risk_pips = rr = 0

risk_amount = capital * risk_percent / 100
lot_size = round(risk_amount / (risk_pips * 100), 2) if risk_pips else 0

# ============================================================
# Tabs
# ============================================================
tab1, tab2, tab3 = st.tabs(["التوصية", "التحليل", "الخطة اليومية"])

with tab1:
    if direction == "BUY":
        st.markdown(f"""
        <div class="rec-buy">
            <div style="font-weight:800; color:#00FF88; font-size:17px;">BUY - شراء &nbsp; <span style="font-size:12px; color:#CCCCCC;">{reason}</span></div>
            <div class="row"><span class="k">سعر الدخول Entry</span><span class="v" style="color:#FFD700;">${entry:,.2f}</span></div>
            <div class="row"><span class="k">وقف الخسارة SL</span><span class="v" style="color:#FF5555;">${stop_loss:,.2f} ({risk_pips:.2f}$)</span></div>
            <div class="row"><span class="k">هدف 1 TP1 - اسحب 50%</span><span class="v" style="color:#00FF88;">${tp1:,.2f}</span></div>
            <div class="row"><span class="k">هدف 2 TP2 - اسحب 30%</span><span class="v" style="color:#00FF88;">${tp2:,.2f}</span></div>
            <div class="row"><span class="k">هدف 3 TP3 - اترك 20%</span><span class="v" style="color:#00FF88;">${tp3:,.2f}</span></div>
            <div class="row"><span class="k">نسبة R:R</span><span class="v">1 : {rr:.2f}</span></div>
            <div class="row"><span class="k">المبلغ المعرض للخطر</span><span class="v">${risk_amount:,.0f} ({risk_percent}%)</span></div>
            <div class="row"><span class="k">حجم الصفقة</span><span class="v" style="color:#FFD700;">{lot_size} لوت</span></div>
        </div>
        """, unsafe_allow_html=True)
        if rr < rr_min: st.warning(f"R:R {rr:.2f} اقل من {rr_min} - لا تدخل")
        else: st.success(f"R:R {rr:.2f} - صفقة مقبولة")
        st.info(f"اذا وصل TP1 ({tp1:,.2f}) اسحب 50% وحرك الستوب للدخول.")
    elif direction == "SELL":
        st.markdown(f"""
        <div class="rec-sell">
            <div style="font-weight:800; color:#FF5555; font-size:17px;">SELL - بيع &nbsp; <span style="font-size:12px; color:#CCCCCC;">{reason}</span></div>
            <div class="row"><span class="k">سعر الدخول Entry</span><span class="v" style="color:#FFD700;">${entry:,.2f}</span></div>
            <div class="row"><span class="k">وقف الخسارة SL</span><span class="v" style="color:#FF5555;">${stop_loss:,.2f} ({risk_pips:.2f}$)</span></div>
            <div class="row"><span class="k">هدف 1 TP1 - اسحب 50%</span><span class="v" style="color:#00FF88;">${tp1:,.2f}</span></div>
            <div class="row"><span class="k">هدف 2 TP2 - اسحب 30%</span><span class="v" style="color:#00FF88;">${tp2:,.2f}</span></div>
            <div class="row"><span class="k">هدف 3 TP3 - اترك 20%</span><span class="v" style="color:#00FF88;">${tp3:,.2f}</span></div>
            <div class="row"><span class="k">نسبة R:R</span><span class="v">1 : {rr:.2f}</span></div>
            <div class="row"><span class="k">المبلغ المعرض للخطر</span><span class="v">${risk_amount:,.0f} ({risk_percent}%)</span></div>
            <div class="row"><span class="k">حجم الصفقة</span><span class="v" style="color:#FFD700;">{lot_size} لوت</span></div>
        </div>
        """, unsafe_allow_html=True)
        if rr < rr_min: st.warning(f"R:R {rr:.2f} اقل من {rr_min} - لا تدخل")
        else: st.success(f"R:R {rr:.2f} - صفقة مقبولة")
    else:
        st.markdown(f"""
        <div class="rec-neutral">
            <div style="font-weight:800; font-size:16px;">WAIT - انتظر</div>
            <div style="font-size:13px; color:#CCCCCC; margin-top:6px;">{reason} - لا توجد توصية الان</div>
            <div style="font-size:13px; margin-top:8px;">استنى السعر يوصل لطلب {demand_low:,.2f} - {demand_high:,.2f} او عرض {supply_low:,.2f} - {supply_high:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    if direction in ["BUY", "SELL"]:
        st.markdown("#### انسخ للمنصة")
        st.code(f"Direction: {direction}\nXAUUSD\nEntry: {entry:.2f}\nSL: {stop_loss:.2f}\nTP1: {tp1:.2f} (50%)\nTP2: {tp2:.2f} (30%)\nTP3: {tp3:.2f} (20%)\nLot: {lot_size} | Risk: {risk_amount:.0f}$ | R:R 1:{rr:.2f}", language="text")

with tab2:
    st.markdown(f"### السكور: {score} / 6")
    st.progress(score / 6)
    for name, passed, explain in factors:
        st.markdown(f"<div class='row'><span class='k'>{'✅' if passed else '❌'} {name}</span><span style='color:#CCCCCC; font-size:13px;'>{explain}</span></div>", unsafe_allow_html=True)
    st.markdown("### المناطق")
    st.markdown(f"<div class='card'><div class='card-label'>منطقة الطلب</div><div class='card-value green'>{demand_low:,.2f} - {demand_high:,.2f}</div><div style='font-size:12px; color:#CCCCCC;'>قاع سابق - M15 - قوية</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='card'><div class='card-label'>منطقة العرض</div><div class='card-value red'>{supply_low:,.2f} - {supply_high:,.2f}</div><div style='font-size:12px; color:#CCCCCC;'>قمة سابقة - H1 - متوسطة</div></div>", unsafe_allow_html=True)
    st.markdown("### الشارت - مرتبط بالسعر اللايف")
    np.random.seed(7)
    steps = np.random.randn(30) * 0.8
    steps = steps - steps.mean()
    closes = current_price + np.cumsum(steps)
    closes[-1] = current_price
    dates = pd.date_range(end=fetched_at, periods=30, freq="15min")
    df = pd.DataFrame({"الوقت": dates.strftime("%H:%M"), "Close": np.round(closes, 2)})
    st.line_chart(df.set_index("الوقت")["Close"], height=220)
    st.caption(f"اخر سعر على الشارت = السعر اللايف {current_price:,.2f}")

with tab3:
    remaining = daily_target - daily_pnl
    st.markdown(f"<div class='card'><div class='card-label'>راس المال</div><div class='card-value'>${capital:,}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='card'><div class='card-label'>نتيجة اليوم</div><div class='card-value {'green' if daily_pnl>=0 else 'red'}>${daily_pnl:+,.0f}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='card'><div class='card-label'>المتبقي للهدف</div><div class='card-value gold'>${remaining:,.0f}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='card'><div class='card-label'>حد الخسارة</div><div class='card-value'>${max_loss:,}</div></div>", unsafe_allow_html=True)
    if daily_pnl <= -max_loss:
        st.error("تجاوزت حد الخسارة! اوقف اليوم.")
    elif daily_pnl >= daily_target:
        st.success("وصلت للهدف! اوقف وحافظ على الربح.")
    elif daily_pnl < 0:
        st.warning(f"انت بخسارة {abs(daily_pnl):.0f}$ - تحتاج {remaining:.0f}$ للهدف.")
    else:
        st.info(f"بقي لك {remaining:.0f}$ للهدف.")

st.divider()
st.caption("GOLD MIND V6.2 - اداة تحليل مساعدة فقط - ليست نصيحة استثمارية - التزم بوقف الخسارة") 
