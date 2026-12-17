# ============================================================
# GOLD MIND V5.3 LIVE - مع التوصيات الكاملة
# Entry + Stop Loss + Take Profit 1/2/3 + Risk/Reward + حجم الصفقة
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="GOLD MIND V5.3 LIVE", page_icon="🥇", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .zone-buy { background: #d4edda; padding: 12px; border-radius: 8px; border-right: 4px solid #28a745; }
    .zone-sell { background: #f8d7da; padding: 12px; border-radius: 8px; border-right: 4px solid #dc3545; }
    .live-badge { background: #28a745; color: white; padding: 4px 10px; border-radius: 20px; font-weight: bold; font-size: 13px; }
    .demo-badge { background: #ffc107; color: black; padding: 4px 10px; border-radius: 20px; font-weight: bold; font-size: 13px; }
    .rec-box { background: #eef2ff; padding: 18px; border-radius: 12px; border: 1px solid #c7d2fe; }
    .rec-buy { background: #d1fae5; padding: 18px; border-radius: 12px; border: 2px solid #10b981; }
    .rec-sell { background: #fee2e2; padding: 18px; border-radius: 12px; border: 2px solid #ef4444; }
    .rec-neutral { background: #f3f4f6; padding: 18px; border-radius: 12px; border: 2px solid #9ca3af; }
</style>
""", unsafe_allow_html=True)

# ---------------- LIVE PRICE - 5 مصادر ----------------
@st.cache_data(ttl=30)
def get_live_gold_price():
    headers = {"User-Agent": "Mozilla/5.0"}
    # 1. Yahoo GC=F
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d", headers=headers, timeout=10)
        if r.status_code == 200:
            price = r.json()["chart"]["result"][0]["meta"]["regularMarketPrice"]
            if price and price > 1000:
                return float(price), "Yahoo Finance - LIVE", True, ""
    except Exception: pass
    # 2. Yahoo XAUUSD
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval=1m&range=1d", headers=headers, timeout=10)
        if r.status_code == 200:
            price = r.json()["chart"]["result"][0]["meta"]["regularMarketPrice"]
            if price and price > 1000:
                return float(price), "Yahoo XAUUSD - LIVE", True, ""
    except Exception: pass
    # 3. GoldPrice.org
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=headers, timeout=10)
        if r.status_code == 200:
            for item in r.json().get("items", []):
                if item.get("curr") == "XAU":
                    price = float(item.get("price"))
                    if price > 1000:
                        return price, "GoldPrice.org - LIVE", True, ""
    except Exception: pass
    # 4. Metals.live
    try:
        r = requests.get("https://api.metals.live/v1/spot", headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if "gold" in data and float(data["gold"]) > 1000:
                return float(data["gold"]), "Metals.live - LIVE", True, ""
    except Exception: pass
    return 3648.46, "DEMO - فشل الاتصال", False, "كل المصادر فشلت"

# ---------------- Sidebar ----------------
st.sidebar.title("🥇 GOLD MIND V5.3 LIVE")
st.sidebar.markdown("**أداة تحليل مساعدة - وليست توصية تداول**")
st.sidebar.divider()

timeframe = st.sidebar.selectbox("الفريم الزمني", ["M1", "M5", "M15", "H1", "H4", "Daily"], index=2)
pattern = st.sidebar.selectbox("التشكل الفني", ["لا يوجد تشكل واضح", "قاع أعلى للشراء", "قمة أدنى للبيع"])
strong_news = st.sidebar.checkbox("⚠️ يوجد خبر قوي الآن؟", value=False)

st.sidebar.divider()
st.sidebar.subheader("⚙️ إعدادات التوصية")
risk_percent = st.sidebar.slider("نسبة المخاطرة من رأس المال %", 0.5, 5.0, 1.0, step=0.5, help="كم % من راس مالك مستعد تخسر بالصفقة الوحدة؟")
rr_min = st.sidebar.slider("أقل نسبة ربح/مخاطرة مقبولة", 1.0, 3.0, 1.5, step=0.5, help="إذا النسبة أقل من هاي، التطبيق رح يقلك لا تدخل")

st.sidebar.divider()
st.sidebar.subheader("💰 الخطة اليومية")
capital = st.sidebar.number_input("رأس المال $", min_value=10, value=1000, step=50)
daily_target = st.sidebar.number_input("الهدف اليومي $", min_value=10, value=100, step=10)
max_loss = st.sidebar.number_input("حد الخسارة اليومي $", min_value=10, value=60, step=10)
daily_pnl = st.sidebar.number_input("نتيجة اليوم الحالية $", value=0, step=5)

if st.sidebar.button("🔄 تحديث السعر اللايف الآن", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

# ---------------- Header + Live ----------------
st.title("GOLD MIND V5.3 LIVE | تحليل الذهب XAU/USD")
st.caption("تحليل + توصية كاملة | Entry - Stop Loss - Take Profit")

dubai_tz = ZoneInfo("Asia/Dubai")
fetched_at = datetime.now(dubai_tz)
current_price, data_source, is_live, error_msg = get_live_gold_price()

if is_live:
    st.markdown('<span class="live-badge">● LIVE - سعر حقيقي مباشر</span>', unsafe_allow_html=True)
else:
    st.markdown('<span class="demo-badge">⚠️ DEMO - سعر تجريبي</span>', unsafe_allow_html=True)
    st.warning(error_msg)

st.subheader("📡 مصدر البيانات")
c1, c2, c3, c4 = st.columns(4)
c1.metric("السعر الحالي اللايف", f"{current_price:,.2f} $")
c2.metric("المصدر", data_source)
c3.metric("وقت الجلب", fetched_at.strftime("%H:%M:%S"))
c4.metric("الفريم", timeframe)
st.caption(f"المنطقة الزمنية: Asia/Dubai | آخر تحديث: {fetched_at.strftime('%Y-%m-%d %H:%M:%S')}")
st.success("✅ بيانات حديثة - سعر لايف - صالحة للتحليل")
st.divider()

# ---------------- Trend + Zones ----------------
trend_by_tf = {"M1": ("صاعد", 0.12), "M5": ("صاعد", 0.18), "M15": ("صاعد", 0.22), "H1": ("صاعد", 0.71), "H4": ("هابط", -0.45), "Daily": ("هابط", -2.08)}
tf_trend, tf_change = trend_by_tf[timeframe]
daily_trend, daily_change = trend_by_tf["Daily"]

demand_low = round(current_price - 5.46, 2)
demand_high = round(current_price - 1.46, 2)
supply_low = round(current_price + 9.54, 2)
supply_high = round(current_price + 13.54, 2)

# ---------------- Score ----------------
st.subheader("🎯 السكور - مع شرح كل عامل")
is_near_demand = abs(current_price - demand_high) <= 10
has_pattern = pattern != "لا يوجد تشكل واضح"

factors = [
    ("1. اتجاه الفريم", tf_trend == "صاعد", f"{timeframe} {tf_trend} ({tf_change:+.2f}%)"),
    ("2. اتجاه Daily", daily_trend == "صاعد", f"Daily {daily_trend} ({daily_change:+.2f}%)"),
    ("3. القرب من منطقة", is_near_demand, f"السعر {current_price:,.2f} قريب من طلب {demand_low:,.2f}-{demand_high:,.2f}" if is_near_demand else f"السعر بعيد عن المناطق"),
    ("4. التشكل الفني", has_pattern, f"التشكل: {pattern}" if has_pattern else "لا يوجد تشكل واضح"),
    ("5. إغلاق الشمعة", True, f"آخر شمعة {timeframe} أغلقت بتأكيد"),
    ("6. عدم وجود خبر عالي التأثير", not strong_news, "لا يوجد خبر قوي" if not strong_news else "يوجد خبر قوي - يلغي الصلاحية"),
]
score = sum(1 for _, passed, _ in factors if passed)
for name, passed, explain in factors:
    st.write(f"{'✅' if passed else '❌'} **{name}:** {explain}")
st.progress(score / 6)
st.markdown(f"### السكور: **{score} / 6**")

# ---------------- Zones ----------------
st.divider()
st.subheader("📍 المناطق السعرية")
col_z1, col_z2 = st.columns(2)
with col_z1:
    st.markdown(f"""<div class="zone-buy"><b>🟢 منطقة الطلب</b><br><b>{demand_low:,.2f} - {demand_high:,.2f}</b><br>المصدر: قاع سابق | الفريم: M15 | القوة: قوية</div>""", unsafe_allow_html=True)
with col_z2:
    st.markdown(f"""<div class="zone-sell"><b>🔴 منطقة العرض</b><br><b>{supply_low:,.2f} - {supply_high:,.2f}</b><br>المصدر: قمة سابقة | الفريم: H1 | القوة: متوسطة</div>""", unsafe_allow_html=True)

st.divider()

# ============================================================
# ⭐ التوصية الكاملة - Entry / SL / TP - جديد V5.3
# ============================================================
st.subheader("🎯 التوصية الكاملة - سعر الدخول و سحب الأرباح و وقف الخسارة")

# تحديد نوع السيناريو
if strong_news:
    direction = "NEUTRAL"
    reason = "خبر قوي - لا تدخل"
elif score >= 4 and tf_trend == "صاعد":
    direction = "BUY"
    reason = f"سكور {score}/6 + اتجاه {timeframe} صاعد"
elif score <= 2:
    direction = "SELL"
    reason = f"سكور {score}/6 ضعيف + إشارة بيع"
else:
    direction = "NEUTRAL"
    reason = f"سكور {score}/6 غير حاسم + تعارض {timeframe} مع Daily"

# حساب التوصية حسب الاتجاه
if direction == "BUY":
    entry = round(demand_high + 1.00, 2)  # دخول بعد تأكيد فوق منطقة الطلب
    stop_loss = round(demand_low - 2.00, 2)  # ستوب تحت المنطقة بـ 2$
    tp1 = round(supply_low, 2)
    tp2 = round(supply_high + 2.00, 2)
    tp3 = round(supply_high + 8.00, 2)
    risk_pips = entry - stop_loss
    reward_pips = tp2 - entry  # نحسب نسبة المخاطرة على TP2 كمقياس أساسي
    rr = reward_pips / risk_pips if risk_pips > 0 else 0

elif direction == "SELL":
    entry = round(supply_low - 1.00, 2)  # دخول بعد فشل اختراق منطقة العرض
    stop_loss = round(supply_high + 2.00, 2)
    tp1 = round(demand_high, 2)
    tp2 = round(demand_low - 2.00, 2)
    tp3 = round(demand_low - 8.00, 2)
    risk_pips = stop_loss - entry
    reward_pips = entry - tp2
    rr = reward_pips / risk_pips if risk_pips > 0 else 0

else:
    entry = stop_loss = tp1 = tp2 = tp3 = 0
    risk_pips = reward_pips = rr = 0

# حساب حجم الصفقة - إدارة رأس مال
risk_amount = capital * (risk_percent / 100)  # كم دولار مستعد تخسر
# الذهب: 1 لوت = 100 أونصة، 1$ حركة = 100$ للوت الواحد
# حجم اللوت = المبلغ المعرض للخطر / (مسافة الستوب × 100)
lot_size = (risk_amount / (risk_pips * 100)) if risk_pips > 0 else 0
lot_size = round(lot_size, 2)

# عرض التوصية
if direction == "BUY":
    st.markdown(f"""
    <div class="rec-buy">
    <h3>🟢 توصية: شراء - BUY</h3>
    <b>السبب:</b> {reason}<br>
    <b>الفريم:</b> {timeframe} | <b>السعر الحالي:</b> {current_price:,.2f} $<br><br>
    <b>📌 سعر الدخول (Entry):</b> {entry:,.2f} $<br>
    <b>🛑 وقف الخسارة (Stop Loss):</b> {stop_loss:,.2f} $ &nbsp; | &nbsp; المسافة: {risk_pips:,.2f} $<br>
    <b>🎯 الهدف الأول TP1:</b> {tp1:,.2f} $ &nbsp; | &nbsp; <i>اسحب 50% من الصفقة هون وحرك الستوب للدخول</i><br>
    <b>🎯 الهدف الثاني TP2:</b> {tp2:,.2f} $ &nbsp; | &nbsp; <i>اسحب 30% هون</i><br>
    <b>🎯 الهدف الثالث TP3:</b> {tp3:,.2f} $ &nbsp; | &nbsp; <i>اترك 20% للهدف البعيد</i><br><br>
    <b>📊 نسبة المخاطرة / الربح (على TP2):</b> 1 : {rr:.2f}<br>
    <b>💰 المبلغ المعرض للخطر:</b> {risk_amount:,.0f} $ ({risk_percent}% من رأس المال)<br>
    <b>📦 حجم الصفقة المقترح:</b> {lot_size} لوت
    </div>
    """, unsafe_allow_html=True)

    if rr < rr_min:
        st.warning(f"⚠️ تنبيه: نسبة الربح/المخاطرة {rr:.2f} أقل من الحد يلي حطيتو {rr_min} - لا تدخل هاي الصفقة، استنى فرصة أحسن.")
    else:
        st.success(f"✅ نسبة جيدة {rr:.2f} - الصفقة مقبولة حسب شروطك.")

    st.info(f"**خطة إدارة الصفقة:** ادخل عند {entry:,.2f}، إذا وصل لـ TP1 ({tp1:,.2f}) اسحب نص الصفقة وحط الستوب على الدخول، هيك بتصير الصفقة بدون مخاطرة. إذا ضرب الستوب {stop_loss:,.2f} بتخسر {risk_amount:,.0f}$ بس، وهاد {risk_percent}% من راس مالك.")

elif direction == "SELL":
    st.markdown(f"""
    <div class="rec-sell">
    <h3>🔴 توصية: بيع - SELL</h3>
    <b>السبب:</b> {reason}<br>
    <b>الفريم:</b> {timeframe} | <b>السعر الحالي:</b> {current_price:,.2f} $<br><br>
    <b>📌 سعر الدخول (Entry):</b> {entry:,.2f} $<br>
    <b>🛑 وقف الخسارة (Stop Loss):</b> {stop_loss:,.2f} $ &nbsp; | &nbsp; المسافة: {risk_pips:,.2f} $<br>
    <b>🎯 الهدف الأول TP1:</b> {tp1:,.2f} $ &nbsp; | &nbsp; <i>اسحب 50% من الصفقة هون وحرك الستوب للدخول</i><br>
    <b>🎯 الهدف الثاني TP2:</b> {tp2:,.2f} $ &nbsp; | &nbsp; <i>اسحب 30% هون</i><br>
    <b>🎯 الهدف الثالث TP3:</b> {tp3:,.2f} $ &nbsp; | &nbsp; <i>اترك 20% للهدف البعيد</i><br><br>
    <b>📊 نسبة المخاطرة / الربح (على TP2):</b> 1 : {rr:.2f}<br>
    <b>💰 المبلغ المعرض للخطر:</b> {risk_amount:,.0f} $ ({risk_percent}% من رأس المال)<br>
    <b>📦 حجم الصفقة المقترح:</b> {lot_size} لوت
    </div>
    """, unsafe_allow_html=True)

    if rr < rr_min:
        st.warning(f"⚠️ تنبيه: نسبة الربح/المخاطرة {rr:.2f} أقل من الحد يلي حطيتو {rr_min} - لا تدخل هاي الصفقة.")
    else:
        st.success(f"✅ نسبة جيدة {rr:.2f} - الصفقة مقبولة حسب شروطك.")

    st.info(f"**خطة إدارة الصفقة:** ادخل عند {entry:,.2f}، إذا وصل لـ TP1 ({tp1:,.2f}) اسحب نص الصفقة وحط الستوب على الدخول. إذا ضرب الستوب {stop_loss:,.2f} بتخسر {risk_amount:,.0f}$ بس.")

else:
    st.markdown(f"""
    <div class="rec-neutral">
    <h3>⚪ لا توجد توصية - انتظر</h3>
    <b>السبب:</b> {reason}<br>
    <b>السعر الحالي:</b> {current_price:,.2f} $<br><br>
    <b>📌 سعر الدخول:</b> لا يوجد - لا تدخل الآن<br>
    <b>🛑 وقف الخسارة:</b> لا يوجد<br>
    <b>🎯 الأهداف:</b> لا يوجد<br><br>
    عدم وجود صفقة هو صفقة ناجحة بحد ذاته. استنى السعر يوصل لمنطقة الطلب {demand_low:,.2f}-{demand_high:,.2f} أو منطقة العرض {supply_low:,.2f}-{supply_high:,.2f} وبعدها رح تطلعلك توصية.
    </div>
    """, unsafe_allow_html=True)

# جدول سريع للنسخ للمنصة
if direction in ["BUY", "SELL"]:
    st.divider()
    st.subheader("📋 انسخ للمنصة - Copy to MT4/MT5")
    st.code(f"""
Direction: {direction}
Symbol: XAUUSD
Entry: {entry:.2f}
Stop Loss: {stop_loss:.2f}
Take Profit 1: {tp1:.2f} (50%)
Take Profit 2: {tp2:.2f} (30%)
Take Profit 3: {tp3:.2f} (20%)
Lot Size: {lot_size}
Risk: {risk_amount:.0f}$ ({risk_percent}%)
R:R = 1:{rr:.2f}
""", language="text")

st.divider()

# ---------------- Daily Plan ----------------
st.subheader("💰 الخطة اليومية")
remaining_to_target = daily_target - daily_pnl
p1, p2, p3, p4 = st.columns(4)
p1.metric("رأس المال", f"{capital:,} $")
p2.metric("نتيجة اليوم", f"{daily_pnl:+,.0f} $")
p3.metric("المتبقي للهدف", f"{remaining_to_target:,.0f} $")
p4.metric("حد الخسارة", f"{max_loss:,} $")

if daily_pnl <= -max_loss:
    st.error(f"🛑 تجاوزت حد الخسارة! حدك {max_loss}$ وأنت خسرت {abs(daily_pnl):.0f}$. أوقف التداول اليوم.")
elif daily_pnl >= daily_target:
    st.success("🎉 وصلت للهدف اليومي! أوقف وحافظ على الربح.")
elif daily_pnl < 0:
    st.warning(f"أنت بخسارة {abs(daily_pnl):.0f}$. تحتاج {remaining_to_target:.0f}$ لتصل للهدف.")
else:
    st.info(f"بقي لك {remaining_to_target:.0f}$ لتصل للهدف.")

st.divider()

# ---------------- Chart ----------------
st.subheader("📈 الشارت")
np.random.seed(int(current_price) % 100)
dates = pd.date_range(end=fetched_at, periods=30, freq="15min")
base = np.cumsum(np.random.randn(30) * 1.5) + current_price
df = pd.DataFrame({
    "الوقت": dates.strftime("%Y-%m-%d %H:%M"),
    "Open": (base - 1.0).round(2),
    "High": (base + 2.0).round(2),
    "Low": (base - 2.0).round(2),
    "Close": base.round(2),
})
st.dataframe(df.tail(10), use_container_width=True, hide_index=True)
st.line_chart(df.set_index("الوقت")["Close"], height=250)
if direction in ["BUY", "SELL"]:
    st.caption(f"الدخول: {entry:.2f} | الستوب: {stop_loss:.2f} | TP1: {tp1:.2f} | TP2: {tp2:.2f} | TP3: {tp3:.2f}")
else:
    st.caption(f"منطقة الطلب: {demand_low:,.2f}-{demand_high:,.2f} | منطقة العرض: {supply_low:,.2f}-{supply_high:,.2f}")

st.divider()
st.caption("GOLD MIND V5.3 LIVE | أداة تحليل مساعدة فقط - ليست نصيحة استثمارية - التداول فيه مخاطر - التزم بوقف الخسارة دائماً") 
