# ============================================================
# GOLD MIND V5.2 - Professional Gold Analysis Tool
# XAU/USD | Arabic | Streamlit
# Fixes V5.2: Score Explainable - Zones as Ranges - Neutral State
# Daily Plan Fix - Data Source Card - Stale Data Warning - OHLC Chart
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="GOLD MIND V5.2",
    page_icon="🥇",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- Style ----------------
st.markdown("""
<style>
    .main { direction: rtl; }
    .metric-card { background: #f8f9fa; padding: 15px; border-radius: 10px; border: 1px solid #e9ecef; }
    .zone-buy { background: #d4edda; padding: 12px; border-radius: 8px; border-right: 4px solid #28a745; }
    .zone-sell { background: #f8d7da; padding: 12px; border-radius: 8px; border-right: 4px solid #dc3545; }
</style>
""", unsafe_allow_html=True)

# ---------------- Sidebar ----------------
st.sidebar.title("🥇 GOLD MIND V5.2")
st.sidebar.markdown("**أداة تحليل مساعدة - وليست توصية تداول**")
st.sidebar.divider()

timeframe = st.sidebar.selectbox(
    "الفريم الزمني",
    ["M1", "M5", "M15", "H1", "H4", "Daily"],
    index=2,
    help="اختر الفريم يلي بدك تحللو"
)

pattern = st.sidebar.selectbox(
    "التشكل الفني",
    ["لا يوجد تشكل واضح", "قاع أعلى للشراء", "قمة أدنى للبيع"],
    help="أدخل التشكل يلي شايفو على الشارت"
)

strong_news = st.sidebar.checkbox(
    "⚠️ يوجد خبر قوي الآن؟",
    value=False,
    help="إذا في خبر قوي، التطبيق رح يلغي صلاحية السيناريو"
)

st.sidebar.divider()
st.sidebar.subheader("💰 الخطة اليومية")
capital = st.sidebar.number_input("رأس المال $", min_value=10, value=1000, step=50)
daily_target = st.sidebar.number_input("الهدف اليومي $", min_value=10, value=100, step=10)
max_loss = st.sidebar.number_input("حد الخسارة اليومي $", min_value=10, value=60, step=10)
daily_pnl = st.sidebar.number_input(
    "نتيجة اليوم الحالية $",
    value=0,
    step=5,
    help="اكتب سالب للخسارة، مثال: -60"
)

if st.sidebar.button("🔄 تحديث البيانات", use_container_width=True):
    st.rerun()

# ---------------- Header ----------------
st.title("GOLD MIND V5.2 | تحليل الذهب XAU/USD")
st.caption("تقرير فني ومنهجي | أداة تحليل مساعدة - القرار النهائي عندك")

# ---------------- 1. Data Source Card + Stale Check ----------------
# في النسخة الحقيقية، اربط هالقيم بمصدرك الحقيقي (Gold API / Yahoo / etc)
dubai_tz = ZoneInfo("Asia/Dubai")
fetched_at = datetime.now(dubai_tz)

# مثال بيانات - بدّلها ببياناتك الحقيقية
current_price = 3648.46
data_source = "Gold API"
candles_count = 200
data_age_minutes = 2  # احسبها: (الآن - وقت آخر شمعة مغلقة) بالدقائق

MAX_AGE_MINUTES = {
    "M1": 2, "M5": 6, "M15": 16, "H1": 61, "H4": 241, "Daily": 1441
}

st.subheader("📡 مصدر البيانات")

c1, c2, c3, c4 = st.columns(4)
c1.metric("السعر الحالي", f"{current_price:,.2f} $")
c2.metric("المصدر", data_source)
c3.metric("وقت الجلب", fetched_at.strftime("%H:%M:%S"))
c4.metric("عدد الشموع", f"{candles_count}")

st.caption(f"المنطقة الزمنية: Asia/Dubai | آخر شمعة مغلقة: {fetched_at.strftime('%Y-%m-%d %H:%M')} | الفريم: {timeframe}")

# تحذير البيانات القديمة
max_allowed = MAX_AGE_MINUTES[timeframe]
if data_age_minutes > max_allowed:
    st.error(f"⛔ بيانات قديمة! عمر البيانات {data_age_minutes} دقيقة، والحد المسموح لفريم {timeframe} هو {max_allowed} دقيقة. لا يتم إنشاء تحليل جديد على بيانات قديمة.")
    st.stop()
else:
    st.success(f"✅ بيانات حديثة - عمرها {data_age_minutes} دقيقة - صالحة للتحليل")

st.divider()

# ---------------- 2. Trend + Zones Logic (Example Logic) ----------------
# هون حط منطقك الحقيقي لحساب الاتجاه والمناطق
# هاي قيم مثال لتوضيح الفكرة

trend_by_tf = {
    "M1": ("صاعد", 0.12),
    "M5": ("صاعد", 0.18),
    "M15": ("صاعد", 0.22),
    "H1": ("صاعد", 0.71),
    "H4": ("هابط", -0.45),
    "Daily": ("هابط", -2.08),
}

tf_trend, tf_change = trend_by_tf[timeframe]
daily_trend, daily_change = trend_by_tf["Daily"]

# مناطق كنطاقات - V5.2 Fix
demand_low, demand_high = 3643.00, 3647.00
supply_low, supply_high = 3658.00, 3662.00

# ---------------- 3. Score - Explainable - V5.2 Fix ----------------
st.subheader("🎯 السكور - مع شرح كل عامل")

# 6 عوامل معلنة
is_near_demand = abs(current_price - demand_high) <= 10
is_pattern_buy = pattern == "قاع أعلى للشراء"
is_pattern_sell = pattern == "قمة أدنى للبيع"
has_pattern = pattern != "لا يوجد تشكل واضح"

factors = [
    ("1. اتجاه الفريم", tf_trend == "صاعد", f"{timeframe} {tf_trend} ({tf_change:+.2f}%) - {'يدعم الشراء' if tf_trend == 'صاعد' else 'يعارض الشراء'}"),
    ("2. اتجاه Daily", daily_trend == "صاعد", f"Daily {daily_trend} ({daily_change:+.2f}%) - {'منسجم مع السيناريو' if daily_trend == 'صاعد' else 'يعارض السيناريو - ارتداد قصير'}"),
    ("3. القرب من منطقة", is_near_demand, f"السعر {current_price} قريب من منطقة طلب {demand_low}-{demand_high}" if is_near_demand else f"السعر {current_price} بعيد عن المناطق المهمة"),
    ("4. التشكل الفني", has_pattern, f"التشكل: {pattern}" if has_pattern else "لا يوجد تشكل واضح"),
    ("5. إغلاق الشمعة", True, f"آخر شمعة {timeframe} أغلقت بتأكيد"),
    ("6. عدم وجود خبر عالي التأثير", not strong_news, "لا يوجد خبر قوي" if not strong_news else "يوجد خبر قوي - يلغي صلاحية القراءة"),
]

score = sum(1 for _, passed, _ in factors if passed)

for name, passed, explain in factors:
    icon = "✅" if passed else "❌"
    st.write(f"{icon} **{name}:** {explain}")

st.progress(score / 6)
st.markdown(f"### السكور: **{score} / 6**")

# ---------------- 4. Zones as Ranges ----------------
st.divider()
st.subheader("📍 المناطق السعرية - نطاقات")

col_z1, col_z2 = st.columns(2)
with col_z1:
    st.markdown(f"""
    <div class="zone-buy">
    <b>🟢 منطقة الطلب (شراء)</b><br>
    <b>{demand_low:.0f} - {demand_high:.0f}</b><br>
    المصدر: قاع سابق | الفريم: M15<br>
    القوة: قوية | تم الإنشاء: اليوم 09:00
    </div>
    """, unsafe_allow_html=True)
with col_z2:
    st.markdown(f"""
    <div class="zone-sell">
    <b>🔴 منطقة العرض (بيع)</b><br>
    <b>{supply_low:.0f} - {supply_high:.0f}</b><br>
    المصدر: قمة سابقة | الفريم: H1<br>
    القوة: متوسطة | تم الإنشاء: اليوم 08:30
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ---------------- 5. Scenario + Neutral State ----------------
st.subheader("📋 السيناريو النهائي")

if strong_news:
    st.warning("🛑 **خبر قوي - لا تدخل الآن**")
    st.write("انتظر إغلاق شمعة M15 و H1 بعد الخبر، ثم أعد التحليل.")
    scenario = "محايد - خبر قوي"
    target_text = "-"
    stop_text = "-"

elif score >= 4 and tf_trend == "صاعد":
    st.success("✅ **سيناريو شراء مشروط**")
    st.write(f"**الشرط:** ثبات السعر فوق منطقة الطلب {demand_low:.0f}-{demand_high:.0f} وإغلاق شمعة {timeframe} بتأكيد.")
    st.write(f"**الهدف:** {supply_low:.0f}-{supply_high:.0f} | **الستوب:** تحت {demand_low:.0f}")
    st.write(f"**ملاحظة:** اتجاه Daily {daily_trend} - انتبه أن هذا قد يكون ارتداد قصير عكس الاتجاه الأكبر.")
    scenario = "شراء مشروط"
    target_text = f"{supply_low:.0f}-{supply_high:.0f}"
    stop_text = f"تحت {demand_low:.0f}"

elif score <= 2:
    st.error("🔻 **سيناريو بيع مشروط**")
    st.write(f"**الشرط:** فشل السعر في اختراق منطقة العرض {supply_low:.0f}-{supply_high:.0f} وظهور قمة أدنى.")
    st.write(f"**الهدف:** {demand_low:.0f}-{demand_high:.0f} | **الستوب:** فوق {supply_high:.0f}")
    scenario = "بيع مشروط"
    target_text = f"{demand_low:.0f}-{demand_high:.0f}"
    stop_text = f"فوق {supply_high:.0f}"

else:
    st.info("⚪ **محايد - لا توجد أفضلية كافية حالياً**")
    st.write(f"**السبب:** صعود {timeframe} مع هبوط Daily = ارتداد قصير عكس الاتجاه الأكبر، والسكور {score}/6 غير حاسم.")
    st.write("**الخطة:** انتظار تأكيد. لا تدخل الآن. عدم وجود سيناريو صالح هو نتيجة تحليلية مهمة.")
    scenario = "محايد"
    target_text = "-"
    stop_text = "-"

# ملخص سريع
st.markdown(f"""
| العنصر | القيمة |
| :--- | :--- |
| **الفريم** | {timeframe} |
| **السعر الحالي** | {current_price:,.2f} |
| **الاتجاه** | {tf_trend} |
| **اتجاه Daily** | {daily_trend} |
| **السكور** | {score} / 6 |
| **الحالة** | {scenario} |
| **الهدف** | {target_text} |
| **الستوب** | {stop_text} |
""")

st.divider()

# ---------------- 6. Daily Plan - FIXED ----------------
st.subheader("💰 الخطة اليومية")

# الإصلاح: لا نستخدم القيمة المطلقة - نحسب المتبقي بشكل صحيح
remaining_to_target = daily_target - daily_pnl

p1, p2, p3, p4 = st.columns(4)
p1.metric("رأس المال", f"{capital:,} $")
p2.metric("نتيجة اليوم", f"{daily_pnl:+,.0f} $")
p3.metric("المتبقي للهدف", f"{remaining_to_target:,.0f} $")
p4.metric("حد الخسارة", f"{max_loss:,} $")

if daily_pnl <= -max_loss:
    st.error(f"🛑 **تجاوزت حد الخسارة!** حدك {max_loss}$ وأنت خسرت {abs(daily_pnl):.0f}$. أوقف التداول اليوم وحافظ على رأس مالك.")
elif daily_pnl >= daily_target:
    st.success("🎉 **وصلت للهدف اليومي!** أوقف وحافظ على الربح.")
elif daily_pnl < 0:
    st.warning(f"أنت بخسارة {abs(daily_pnl):.0f}$. تحتاج {remaining_to_target:.0f}$ لتصل للهدف. لا تحاول التعويض بسرعة.")
elif daily_pnl == 0:
    st.info(f"لم تبدأ بعد. هدفك اليوم {daily_target}$، وحد خسارتك {max_loss}$.")
else:
    st.info(f"ممتاز، بقي لك {remaining_to_target:.0f}$ لتصل للهدف.")

st.divider()

# ---------------- 7. Chart - OHLC Table + Line ----------------
st.subheader("📈 الشارت - شموع OHLC")

# بيانات مثال - اربطها ببياناتك الحقيقية
np.random.seed(42)
dates = pd.date_range(end=fetched_at, periods=30, freq="15min")
base = np.cumsum(np.random.randn(30) * 1.5) + current_price
df = pd.DataFrame({
    "الوقت": dates.strftime("%Y-%m-%d %H:%M"),
    "Open": base - 1.0,
    "High": base + 2.0,
    "Low": base - 2.0,
    "Close": base,
})
df["Open"] = df["Open"].round(2)
df["High"] = df["High"].round(2)
df["Low"] = df["Low"].round(2)
df["Close"] = df["Close"].round(2)

st.write("آخر 10 شموع - مع التاريخ والوقت الحقيقي:")
st.dataframe(df.tail(10), use_container_width=True, hide_index=True)
st.line_chart(df.set_index("الوقت")["Close"], height=250)
st.caption(f"منطقة الطلب: {demand_low:.0f}-{demand_high:.0f} | منطقة العرض: {supply_low:.0f}-{supply_high:.0f} | الخطوة الجاية V5.3: شموع Plotly + رسم المناطق كمستطيلات")

st.divider()
st.caption("GOLD MIND V5.2 | أداة تحليل مساعدة فقط - ليست نصيحة استثمارية - التداول فيه مخاطر - القرار النهائي عندك")
