import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="العقل المحلل V4 - الذهب", layout="wide")
st.title("🧠 العقل المحلل V4 - الذهب")
st.caption("مبني على قواعد المحاضرات: 99% إدارة والتزام، 1% تنفيذ")

# --- 1. الحارس النفسي + إدارة رأس المال ---
st.header("1️⃣ البلان اليومي - على قد لحافك")
col1, col2, col3 = st.columns(3)
capital = col1.number_input("رأس مالك $", value=3000)
daily_target = col2.number_input("هدفك اليومي $", value=100)
daily_max_loss = col3.number_input("حد خسارتك اليومي $", value=50)

profit_today = st.number_input("كم ربحت / خسرت اليوم؟ $ (+ ربح / - خسارة)", value=0)

if profit_today >= daily_target:
    st.error("🛑 وقف فوراً! حققت هدفك. لا تطمع - احذف التطبيق واطلع تمشى. الطمع = مرحلة الدعاء والتمني")
elif profit_today <= -daily_max_loss:
    st.error("🛑 وقف! وصلت حد الخسارة اليومي. بكرا يوم جديد. تقبّل الستوب هو صمام الأمان.")
else:
    st.success(f"✅ لسه في مجال. باقي للهدف: {daily_target - profit_today}$ | باقي لحد الخسارة: {daily_max_loss + profit_today}$")

# حساب اللوت: مخاطرة 1% من رأس المال، ستوب 5$
risk = capital * 0.01
lot = round(risk / 50, 2)  # 5$ ستوب = 50$ لكل 0.01 لوت تقريباً
st.info(f"💰 اللوت المقترح لحسابك: {lot} لوت | مخاطرة 1% = {risk}$ | لا تخاطر من رأس مالك، خاطر من الأرباح فقط")

# --- 2. السعر الحي + الأرقام التاريخية ---
st.header("2️⃣ قراءة الذهب الحية")
try:
    data = yf.download("GC=F", period="1d", interval="15m", progress=False)
    price = float(data['Close'].iloc[-1])
    st.metric("سعر الذهب الآن", f"{price:.2f} $")
except:
    price = st.number_input("دخل السعر يدوياً", value=2650.0)

# نأخذ آخر رقمين من السعر (الوحدات) لمقارنته مع الأرقام التاريخية
last_digits = int(round(price)) % 100
st.write(f"آخر رقمين من السعر: **{last_digits}**")

sell_levels = [72,58,59,28,30,33,80,60,64,65,73,78,85,98]
buy_levels = [45,21,19,13,95]

near_sell = [x for x in sell_levels if abs(x - last_digits) <= 3]
near_buy = [x for x in buy_levels if abs(x - last_digits) <= 3]

score = 0
reasons = []

if near_sell:
    score += 2
    reasons.append(f"📍 قريب من رقم بيع تاريخي: {near_sell}")
if near_buy:
    score += 2
    reasons.append(f"📍 قريب من رقم شراء تاريخي: {near_buy}")

# --- 3. إدخال التشكل يدوياً (لأن العين بتشوفه أحسن من الكود) ---
st.header("3️⃣ التشكل - لا اختراق إلا بعد التشكل")
trend = st.selectbox("شو الترند على 1H؟", ["هابط", "صاعد", "متذبذب"])
formation = st.selectbox("شو التشكل؟", ["ما في تشكل واضح", "قمة أدنى - للبيع", "قاع أعلى - للشراء"])
close_confirm = st.checkbox("الشمعة أغلقت فوق / تحت الذيل؟ (مو بس لمسته)")
is_news = st.checkbox("في خبر قوي هلأ؟")

if formation == "قمة أدنى - للبيع":
    score += 2
    reasons.append("✅ تشكل قمة أدنى = سيناريو بيع")
if formation == "قاع أعلى - للشراء":
    score += 2
    reasons.append("✅ تشكل قاع أعلى = سيناريو شراء")
if close_confirm:
    score += 2
    reasons.append("✅ إغلاق مؤكد فوق / تحت الذيل")
if is_news:
    score -= 3
    reasons.append("⚠️ خبر = ضخ سيولة، مو اتجاه - لا تدخل على الدقيقة، استنى 15M و 1H")

# --- 4. القرار + 3 سيناريوهات ---
st.header("4️⃣ قرار العقل V4")
for r in reasons:
    st.write(r)

if is_news:
    st.warning("⏳ سيناريو الانتظار: في خبر، لا تدخل هلأ. استنى يكتمل التشكل على 15M و 1H.")
elif score >= 5 and formation == "قمة أدنى - للبيع":
    st.error(f"🔴 بيع قوي - Score: {score}/6")
    st.write(f"**الأساسي:** بيع من {price:.2f} | ستوب: {price+5:.2f} | هدف سكالبينغ: {price-3:.2f} | هدف سوينج: {price-12:.2f}")
    st.write(f"**البديل:** إذا أغلقت شمعة 1H فوق {price+5:.2f} يلتغي البيع ويصير شراء")
    st.write("**الانتظار:** إذا ما أغلقت الشمعة، لا تدخل")
elif score >= 5 and formation == "قاع أعلى - للشراء":
    st.success(f"🟢 شراء قوي - Score: {score}/6")
    st.write(f"**الأساسي:** شراء من {price:.2f} | ستوب: {price-5:.2f} | هدف سكالبينغ: {price+3:.2f} | هدف سوينج: {price+12:.2f}")
    st.write(f"**البديل:** إذا أغلقت شمعة 1H تحت {price-5:.2f} يلتغي الشراء ويصير بيع")
    st.write("**الانتظار:** إذا ما أغلقت الشمعة، لا تدخل")
elif score >= 3:
    st.warning(f"🟡 إشارة متوسطة - Score: {score}/6 - ادخل بلوت صغير فقط، أو استنى تأكيد")
else:
    st.info(f"⚪ لا تدخل - Score: {score}/6 - لا تشتري من القمة، لا تبيع من القاع. استنى السعر يوصل لمنطقة طلب أو عرض.")

st.caption("تذكير روكفلر: قرارك هلأ بيحدد حسابك بعدين. لا تطمع، اسحب أرباحك عند الهدف النهائي.")
# --- 5. شرح Gemini بالعربي - مجاناً ---
st.header("5️⃣ شرح العقل بالعربي - Gemini")

import requests
import json

def ask_gemini(prompt):
    try:
        key = st.secrets["GEMINI_API_KEY"]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        r = requests.post(url, json=data, timeout=20)
        return r.json()['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        return f"العقل شغال بدون AI هلأ. السبب: {e}"

if st.button("🔮 اشرحلي التحليل بالعربي"):
    prompt = f"""
    انت محلل ذهب محترف، بتحكي بالعربي السوري البسيط.
    قواعدك:
    - الذهب يحترم الأرقام التاريخية
    - لا اختراق إلا بعد التشكل: قمة أدنى للبيع، قاع أعلى للشراء
    - الشمعة لازم تغلق فوق/تحت الذيل، مو بس تلمسه
    - لا تشتري من القمة، لا تبيع من القاع
    - الخبر = ضخ سيولة مو اتجاه
    - 99% إدارة والتزام، 1% تنفيذ
    - إذا حقق الهدف اليومي، قله يوقف فوراً ولا يطمع

    الوضع الحالي:
    السعر: {price}
    الترند على 1H: {trend}
    التشكل: {formation}
    إغلاق مؤكد؟ {close_confirm}
    في خبر؟ {is_news}
    Score: {score}/6
    رأس المال: {capital}$، الهدف اليومي: {daily_target}$، الربح اليوم: {profit_today}$

    اشرح بجملة قصيرة وواضحة: شو أعمل هلأ؟ ادخل ولا استنى؟ وليش؟ ومتى بيلتغي التحليل؟
    لا تعطي وعود بالربح، وخليك حذر.
    """
    with st.spinner("العقل عم يفكر..."):
        answer = ask_gemini(prompt)
        st.success(answer)

# --- تعديل ملف requirements.txt ---
# لازم تضيف سطر requests فيه
