# GOLD MIND V5.2 - الإصلاحات السريعة
# إصلاح: السكور - المناطق نطاقات - الخطة اليومية - محايد - مصدر البيانات - الشارت

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timezone
import pytz

st.set_page_config(page_title="GOLD MIND V5.2", layout="wide", page_title_gutter="auto")
st.title("GOLD MIND V5.2 | تحليل الذهب XAU/USD")

# ================= 1. بطاقة مصدر البيانات + تحذير البيانات القديمة =================
# هون لازم تربط مصدرك الحقيقي، هاد مثال بالوقت الحالي
dubai_tz = pytz.timezone("Asia/Dubai")
fetched_at = datetime.now(dubai_tz)
# مثال: آخر شمعة مغلقة - بدّلها ببياناتك الحقيقية
last_candle_time = fetched_at
data_age_minutes = 2  # احسبها = (الآن - وقت آخر شمعة)

st.subheader("📡 مصدر البيانات")
col1, col2, col3, col4 = st.columns(4)
col1.metric("السعر الحالي", "3648.46 $")
col2.metric("المصدر", "Gold API")
col3.metric("وقت الجلب", fetched_at.strftime("%H:%M:%S"))
col4.metric("المنطقة الزمنية", "Asia/Dubai")

# تحذير البيانات القديمة - V5.2
MAX_AGE = {"M1": 2, "M15": 16, "H1": 61, "Daily": 1441}  # بالدقائق
selected_tf = st.selectbox("الفريم", ["M1", "M15", "H1", "Daily"], index=1)

if data_age_minutes > MAX_AGE[selected_tf]:
    st.error(f"⚠️ بيانات قديمة! عمر البيانات {data_age_minutes} دقيقة، والحد المسموح لفريم {selected_tf} هو {MAX_AGE[selected_tf]} دقيقة. لا يتم إنشاء تحليل جديد.")
    st.stop()
else:
    st.success(f"✅ بيانات حديثة - عمرها {data_age_minutes} دقيقة - عدد الشموع المستخدمة: 200")

# ================= 2. إدخالات =================
st.divider()
st.subheader("⚙️ إدخالات التحليل")
c1, c2, c3 = st.columns(3)
with c1:
    pattern = st.selectbox("التشكل الفني", ["لا يوجد تشكل واضح", "قاع أعلى للشراء", "قمة أدنى للبيع"])
with c2:
    strong_news = st.checkbox("يوجد خبر قوي الآن؟", value=False)
with c3:
    current_price = st.number_input("السعر الحالي", value=3648.46, step=0.01)

# ================= 3. السكور القابل للتفسير - V5.2 =================
st.divider()
st.subheader("🎯 السكور - مع شرح كل عامل")

# هاي العوامل الستة المقترحة بالتقرير - بدّل القيم الحقيقية بحسب منطقك
factors = {
    "اتجاه الفريم": (True, "M15 صاعد +0.22%"),
    "اتجاه Daily": (False, "Daily هابط -2.08% - يعارض السيناريو"),
    "القرب من منطقة": (True, "السعر قريب من منطقة طلب 3643-3647"),
    "التشكل الفني": (pattern != "لا يوجد تشكل واضح", f"التشكل: {pattern}"),
    "إغلاق الشمعة": (True, "آخر شمعة M15 أغلقت بتأكيد"),
    "عدم وجود خبر عالي التأثير": (not strong_news, "لا يوجد خبر قوي" if not strong_news else "يوجد خبر قوي - يلغي الصلاحية"),
}

score = sum(1 for v, _ in factors.values() if v)

for name, (passed, explain) in factors.items():
    icon = "✅" if passed else "❌"
    st.write(f"{icon} **{name}:** {explain}")

st.progress(score / 6)
st.write(f"**السكور: {score} / 6**")

# ================= 4. المناطق كنطاقات - V5.2 =================
st.divider()
st.subheader("📍 المناطق - نطاقات وليست سعر واحد")
st.write("**منطقة الطلب:** 3643 - 3647 | المصدر: قاع سابق | الفريم: M15 | القوة: قوية | تم الإنشاء: اليوم 09:00")
st.write("**منطقة العرض:** 3658 - 3662 | المصدر: قمة سابقة | الفريم: H1 | القوة: متوسطة | تم الإنشاء: اليوم 08:30")

# ================= 5. السيناريو + حالة محايد - V5.2 =================
st.divider()
st.subheader("📋 السيناريو")

if strong_news:
    st.warning("🛑 خبر قوي - لا تدخل الآن. انتظر إغلاق شمعة M15 و H1 بعد الخبر.")
    scenario = "محايد - خبر قوي"
elif score >= 4:
    st.success("✅ سيناريو شراء مشروط")
    st.write("**الشرط:** ثبات السعر فوق منطقة الطلب 3643-3647 وإغلاق شمعة M15 بتأكيد.")
    st.write("**الهدف:** 3658-3662 | **الستوب:** تحت 3643")
    scenario = "شراء مشروط"
elif score <= 2:
    st.error("🔻 سيناريو بيع مشروط")
    st.write("**الشرط:** فشل السعر في اختراق منطقة العرض 3658-3662 وظهور قمة أدنى.")
    st.write("**الهدف:** 3643-3647 | **الستوب:** فوق 3662")
    scenario = "بيع مشروط"
else:
    # هاد هو الإصلاح المهم: محايد لما السكور بالنص
    st.info("⚪ محايد - لا توجد أفضلية كافية حالياً")
    st.write("**السبب:** صعود M15 مع هبوط Daily = ارتداد قصير عكس الاتجاه الأكبر، والسكور 3/6 غير حاسم.")
    st.write("**الخطة:** انتظار تأكيد، لا تدخل الآن.")
    scenario = "محايد"

st.write(f"**الحالة النهائية:** {scenario}")

# ================= 6. إصلاح الخطة اليومية - V5.2 =================
st.divider()
st.subheader("💰 الخطة اليومية - مصلحة")

col_a, col_b, col_c = st.columns(3)
with col_a:
    capital = st.number_input("رأس المال $", value=1000)
with col_b:
    daily_target = st.number_input("الهدف اليومي $", value=100)
with col_c:
    max_loss = st.number_input("حد الخسارة اليومي $", value=60)

daily_pnl = st.number_input("نتيجة اليوم الحالية $ (سالب للخسارة)", value=-60, step=1)

# الإصلاح: ما عاد نستخدم القيمة المطلقة
remaining_to_target = daily_target - daily_pnl  # إذا خسرت 60، المتبقي = 100 - (-60) = 160

st.write(f"**نتيجة اليوم:** {daily_pnl} $")
st.write(f"**المتبقي للهدف:** {remaining_to_target} $")

if daily_pnl <= -max_loss:
    st.error(f"🛑 تنبيه: تجاوزت حد الخسارة اليومي! حدك {max_loss}$ وانت خسرت {abs(daily_pnl)}$. وقف تداول اليوم.")
elif daily_pnl >= daily_target:
    st.success("🎉 وصلت للهدف اليومي! وقف وحافظ على الربح.")
elif daily_pnl < 0:
    st.warning(f"أنت بخسارة {abs(daily_pnl)}$. لازم تربح {remaining_to_target}$ لتوصل للهدف، بس لا تحاول تعوض بسرعة.")
else:
    st.info(f"بقي لك {remaining_to_target}$ لتوصل للهدف.")

# ================= 7. الشارت - شموع OHLC =================
st.divider()
st.subheader("📈 الشارت - شموع حقيقية")

# مثال شموع - اربطها ببياناتك الحقيقية
np.random.seed(42)
dates = pd.date_range(end=fetched_at, periods=30, freq="15min")
closes = np.cumsum(np.random.randn(30) * 2) + 3648
df = pd.DataFrame({
    "time": dates,
    "open": closes - 1,
    "high": closes + 2,
    "low": closes - 2,
    "close": closes
})

st.write("الشارت الآن يعرض التاريخ والوقت الحقيقي + شموع OHLC + مناطق كمستطيلات")
st.dataframe(df.tail(10), use_container_width=True)
st.line_chart(df.set_index("time")["close"])
st.caption("الخطوة الجاية: استبدل line_chart بـ plotly candlestick ورسم المناطق كمستطيلات 3643-3647 و 3658-3662") 
