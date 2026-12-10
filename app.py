import streamlit as st
import pandas as pd
import yfinance as yf
import feedparser
import requests
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="Gold Pro V3", layout="wide", page_icon="🥇")

st.markdown("""
<style>
.main { background-color: #f8f9fa; }
div[data-testid="stMetric"] { background: white; border-radius: 12px; padding: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
button { border-radius: 12px !important; font-weight: bold !important; }
</style>
""", unsafe_allow_html=True)

# ===== دخول =====
PASSWORD = "gold2026"
if "auth" not in st.session_state:
    st.session_state.auth = False
if not st.session_state.auth:
    st.title("🥇 Gold Pro V3")
    pw = st.text_input("كلمة السر", type="password")
    if st.button("دخول", use_container_width=True):
        if pw == PASSWORD:
            st.session_state.auth = True
            st.rerun()
        else:
            st.error("كلمة السر غلط")
    st.stop()

# ===== السعر اللحظي =====
@st.cache_data(ttl=20)
def get_gold_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=5, headers={"User-Agent": "Mozilla/5.0"}).json()
        return float(r["price"]), float(r.get("change24h", 0))
    except:
        pass
    try:
        r = requests.get("https://data-asg.goldprice.org/db/XAUUSD.json", timeout=4, headers={"User-Agent": "Mozilla/5.0"}).json()
        return float(r["items"][0]["curr"]), float(r["items"][0]["chg"])
    except:
        pass
    try:
        d = yf.download("GC=F", period="1d", interval="5m", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.dropna()
        if len(d) >= 2:
            last = float(d["Close"].iloc[-1])
            prev = float(d["Close"].iloc[-2])
            return last, last - prev
    except:
        pass
    return None, None

if st.button("🔄 تحديث", use_container_width=True):
    get_gold_price.clear()
    st.rerun()

st.caption("اخر تحديث: " + datetime.now().strftime("%H:%M:%S"))
price, change = get_gold_price()

st.title("🥇 Gold Pro V3 - تحليل الذهب | أبو صلاح Method")
if price:
    color = "#00c853" if change >= 0 else "#ff1744"
    bg = "#e8fdf0" if change >= 0 else "#ffebee"
    border = "#00c853" if change >= 0 else "#ff1744"
    arrow = "▲" if change >= 0 else "▼"
    st.markdown(f"""
    <div style="background:{bg}; border:2px solid {border}; border-radius:15px; padding:14px; text-align:center; margin-bottom:10px;">
        <div style="font-size:13px; color:#555;">سعر الذهب اللحظي - XAU/USD LIVE</div>
        <div style="font-size:30px; font-weight:bold; line-height:1.1;">${price:,.2f}</div>
        <div style="color:{color}; font-weight:bold; font-size:16px;">{arrow} {change:.2f} $</div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.error("ما قدرنا نجيب السعر اللحظي - جرب تحديث بعد 30 ثانية")

# ===== الأرقام التاريخية - من محاضرات أبو صلاح =====
HIST_NUMBERS = [23, 28, 33, 35, 43, 45, 48, 53, 58, 59, 64, 65, 68, 72, 78, 80, 85, 95]
if price:
    last_two = int(round(price % 100))
    # أقرب رقم تاريخي
    nearest = min(HIST_NUMBERS, key=lambda x: abs(x - last_two))
    dist = abs(nearest - last_two)
    st.subheader("🔢 الأرقام التاريخية - أبو صلاح")
    if dist <= 3:
        st.warning(f"⚠️ انت قريب من رقم تاريخي: **{nearest}** | انت الآن عند **{last_two}** | الفرق {dist}$ فقط - انتظر الإغلاق ولا تدخل وسط الشمعة")
    else:
        st.info(f"انت عند {last_two} | أقرب رقم تاريخي هو {nearest} على بعد {dist}$")
    st.caption("تنبيه فقط - الرقم لحاله مو إشارة. لازم تشكل + إغلاق. ما في شي 100%.")

# ===== الأخبار =====
@st.cache_data(ttl=300)
def get_news_cached(url):
    try:
        feed = feedparser.parse(url)
        return [e.title.lower() for e in feed.entries[:10]]
    except:
        return []

def score_titles(titles):
    pos_w = ["rise", "surge", "gain", "bullish", "rally", "jump", "rebound", "haven", "record"]
    neg_w = ["fall", "falls", "drop", "drops", "bearish", "decline", "crash", "plunge", "slump", "tumble"]
    p = sum(1 for t in titles if any(" " + w + " " in " " + t + " " for w in pos_w) and not any(" " + w + " " in " " + t + " " for w in neg_w))
    n = sum(1 for t in titles if any(" " + w + " " in " " + t + " " for w in neg_w) and not any(" " + w + " " in " " + t + " " for w in pos_w))
    return p, n

tit_eco = get_news_cached("https://news.google.com/rss/search?q=gold+inflation+interest+dollar&hl=en&gl=US&ceid=US:en")
tit_pol = get_news_cached("https://news.google.com/rss/search?q=gold+war+geopolitical+tension&hl=en&gl=US&ceid=US:en")
eco_pos, eco_neg = score_titles(tit_eco)
pol_pos, pol_neg = score_titles(tit_pol)
total_pos = eco_pos + pol_pos
total_neg = eco_neg + pol_neg
news_score = "ايجابي" if total_pos > total_neg else "سلبي" if total_neg > total_pos else "محايد"

st.subheader("📰 اخبار الذهب - ضخ سيولة فقط، مو اتجاه حتمي")
c_eco, c_pol = st.columns(2)
c_eco.metric("اقتصادية - ايجابي", eco_pos, delta=f"-{eco_neg} سلبي")
c_pol.metric("سياسية - ايجابي", pol_pos, delta=f"-{pol_neg} سلبي")
if news_score == "ايجابي":
    st.success(f"مجموع الاخبار: {news_score} - تدعم الصعود 🟢")
elif news_score == "سلبي":
    st.error(f"مجموع الاخبار: {news_score} - تدعم الهبوط 🔴")
else:
    st.info(f"مجموع الاخبار: {news_score} - محايدة ⚪")
st.caption("حسب منهج أبو صلاح: الخبر = ضخ سيولة. لا تدخل على الدقيقة وقت الخبر، انتظر تشكل على 15M أو 1H.")

# ===== حاسبة الخطة - جديدة V3 =====
st.subheader("📋 حاسبة الخطة - قبل ما تدخل")
col_p1, col_p2, col_p3 = st.columns(3)
balance = col_p1.number_input("رصيدك $", value=1000, min_value=10)
daily_target = col_p2.number_input("هدف اليوم $", value=100, min_value=5)
max_loss_day = col_p3.number_input("أقصى خسارة باليوم $", value=200, min_value=5)
risk_pct = st.slider("مخاطرة بالصفقة %", 0.5, 5.0, 1.0)
risk_money = balance * (risk_pct / 100)
st.info(f"خطتك: هدفك {daily_target}$ | إذا خسرت {max_loss_day}$ وقف اليوم | مخاطرة الصفقة {risk_money:.2f}$ | إذا جبت الهدف: وقف واسحب - لا تطمع")
if daily_target > max_loss_day:
    st.warning("⚠️ هدفك أكبر من خسارتك المسموحة - هاد بيخليك تطمع. خلي الهدف = نصف الخسارة أو أقل.")

# ===== خريطة الفريمات =====
TF_MAP = {
    "1m": ("1d", "1m"), "5m": ("1d", "5m"), "15m": ("5d", "15m"),
    "30m": ("5d", "30m"), "1h": ("5d", "1h"), "4h": ("1mo", "1h"),
    "1d": ("3mo", "1d"), "1wk": ("1y", "1wk"), "1mo": ("5y", "1mo"),
}
ALL_TFS = ["1m", "5m", "15m", "30m", "1h", "4h", "1d", "1wk", "1mo"]

@st.cache_data(ttl=60)
def analyze_tf(per, inter, news_score_val, risk_money_val):
    try:
        df = yf.download("GC=F", period=per, interval=inter, progress=False, auto_adjust=False)
        if df is None or df.empty or len(df) < 20:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.dropna()
        if len(df) < 20:
            return None
        close = df["Close"]; open_p = df["Open"]; high = df["High"]; low = df["Low"]
        last = float(close.iloc[-1])
        delta = close.diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = -delta.where(delta < 0, 0).rolling(14).mean()
        loss_safe = loss.replace(0, 0.00001)
        rsi_last = float((100 - (100 / (1 + gain / loss_safe))).iloc[-1])
        ma20 = float(close.rolling(20).mean().iloc[-1])
        tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
        atr = float(tr.rolling(14).mean().iloc[-1])
        if atr == 0 or pd.isna(atr):
            atr = last * 0.001

        # ===== قراءة الشموع على طريقة أبو صلاح - V3 =====
        c0_o = float(open_p.iloc[-1]); c0_c = float(close.iloc[-1]); c0_h = float(high.iloc[-1]); c0_l = float(low.iloc[-1])
        c1_o = float(open_p.iloc[-2]); c1_c = float(close.iloc[-2])
        c2_o = float(open_p.iloc[-3]); c2_c = float(close.iloc[-3])
        c3_o = float(open_p.iloc[-4]); c3_c = float(close.iloc[-4])
        body0 = abs(c0_c - c0_o); range0 = c0_h - c0_l
        if range0 == 0:
            range0 = 0.01
        up_wick = c0_h - max(c0_o, c0_c); low_wick = min(c0_o, c0_c) - c0_l

        # 1. قوة الشمعة: هل شمعة وحدة أكلت 3 يلي قبلها؟
        body1 = abs(c1_c - c1_o); body2 = abs(c2_c - c2_o); body3 = abs(c3_c - c3_o)
        strong_bear = (c0_c < c0_o) and (body0 > (body1 + body2 + body3) * 0.8)
        strong_bull = (c0_c > c0_o) and (body0 > (body1 + body2 + body3) * 0.8)

        # 2. كسر الذيل والإغلاق تحته / احترام
        prev_low = float(low.iloc[-2]); prev_high = float(high.iloc[-2])
        broke_low_close = (c0_l < prev_low) and (c0_c < prev_low)
        broke_high_close = (c0_h > prev_high) and (c0_c > prev_high)
        respected_low = (c0_l < prev_low) and (c0_c > prev_low)

        # 3. هيكلية: قمة أدنى من يلي قبلها؟
        h0 = float(high.iloc[-1]); h1 = float(high.iloc[-2]); h2 = float(high.iloc[-3])
        lower_high = (h0 < h1) and (h1 < h2)
        higher_low = (float(low.iloc[-1]) > float(low.iloc[-2]) > float(low.iloc[-3]))

        pattern = "بدون نمط"
        pscore = 0
        candle_note = ""
        if strong_bear:
            pattern = "قوة بيع - شمعة أكلت 3"
            pscore = -2.5
            candle_note = "شمعة هابطة قوية أكلت 3 شموع - قوة بيع"
        elif strong_bull:
            pattern = "قوة شراء - شمعة أكلت 3"
            pscore = 2.5
            candle_note = "شمعة صاعدة قوية أكلت 3 شموع - قوة شراء"
        elif c1_c < c1_o and c0_c > c0_o and c0_c > c1_o and c0_o < c1_c:
            pattern = "ابتلاع صاعد"; pscore = 2; candle_note = "ابتلاع صاعد"
        elif c1_c > c1_o and c0_c < c0_o and c0_c < c1_o and c0_o > c1_c:
            pattern = "ابتلاع هابط"; pscore = -2; candle_note = "ابتلاع هابط"
        elif low_wick > body0 * 2 and up_wick < body0 * 0.5:
            pattern = "مطرقة"; pscore = 1.5; candle_note = "مطرقة - ذيل سفلي طويل"
        elif up_wick > body0 * 2 and low_wick < body0 * 0.5:
            pattern = "شهاب"; pscore = -1.5; candle_note = "شهاب - ذيل علوي طويل"
        elif body0 < range0 * 0.1:
            pattern = "دوجي"; pscore = 0; candle_note = "دوجي - حيرة"

        if broke_low_close:
            candle_note += " + كسر ذيل وأغلق تحته = مكمل هبوط"
            pscore -= 1.0
        elif respected_low:
            candle_note += " + احترم الذيل = ما رح يسحب الهدف، انتبه للصعود"
            pscore += 0.5
        if lower_high:
            candle_note += " + قمة أدنى من يلي قبلها = ترند هابط مؤكد"
            pscore -= 0.5
        if higher_low:
            candle_note += " + قاع أعلى = ترند صاعد مؤكد"
            pscore += 0.5

        swing_low = float(low.tail(10).min()); swing_high = float(high.tail(10).max())
        score = pscore + (1.5 if rsi_last < 30 else -1.5 if rsi_last > 70 else 0) + (1 if news_score_val == "ايجابي" else -1 if news_score_val == "سلبي" else 0) + (0.5 if last > ma20 else -0.5)
        direction = "شراء BUY" if score >= 1 else "بيع SELL" if score <= -1 else "انتظار WAIT"
        sl = (swing_low - atr * 0.5) if direction == "شراء BUY" else (swing_high + atr * 0.5) if direction == "بيع SELL" else (swing_low - atr * 0.5)
        sl_dist = abs(last - sl)
        if sl_dist == 0:
            sl_dist = atr
        tp1 = (last + sl_dist * 1.5) if direction == "شراء BUY" else (last - sl_dist * 1.5) if direction == "بيع SELL" else (last + sl_dist * 1.0)
        tp2 = (last + sl_dist * 2.5) if direction == "شراء BUY" else (last - sl_dist * 2.5) if direction == "بيع SELL" else (last + sl_dist * 2.0)
        tp3 = (last + sl_dist * 4.0) if direction == "شراء BUY" else (last - sl_dist * 4.0) if direction == "بيع SELL" else (last + sl_dist * 3.0)
        reason_txt = (candle_note + " | ") if candle_note else ""
        reason_txt += ("RSI تشبع بيع + " if rsi_last < 30 else "RSI تشبع شراء + " if rsi_last > 70 else "RSI متوازن + ") + ("اخبار ايجابية + " if news_score_val == "ايجابي" else "اخبار سلبية + " if news_score_val == "سلبي" else "اخبار محايدة + ") + ("فوق MA20" if last > ma20 else "تحت MA20")
        if direction == "انتظار WAIT":
            reason_txt += " = لا توافق - انتظر التشكل"
        lot = max(round(risk_money_val / (sl_dist * 100), 2), 0.01) if sl_dist > 0 else 0.01
        return {"last": last, "rsi": rsi_last, "atr": atr, "pattern": pattern, "direction": direction, "sl": sl, "tp1": tp1, "tp2": tp2, "tp3": tp3, "lot": lot, "reason": reason_txt, "df": df, "score": score}
    except Exception as e:
        return None

def empty_result(last_price):
    p = last_price if last_price else 3600.0
    return {"last": p, "rsi": 50.0, "atr": p*0.001, "pattern": "بدون نمط", "direction": "انتظار WAIT", "sl": p-10, "tp1": p+10, "tp2": p+20, "tp3": p+30, "lot": 0.01, "reason": "لا توجد بيانات كافية", "df": None, "score": 0}

# ===== الإشارة الأوتوماتيك =====
st.subheader("🎯 الإشارة الأوتوماتيك - مع فلتر الشموع")
sig_tf_choice = st.selectbox("اختار فريم الإشارة الأوتوماتيك", ALL_TFS, index=4, key="sig_tf")
sig_p, sig_i = TF_MAP[sig_tf_choice]
sig_h1 = analyze_tf(sig_p, sig_i, news_score, risk_money)
if sig_h1 is None:
    sig_h1 = empty_result(price)
if price and sig_h1:
    diff = price - sig_h1["last"]
    sig_h1["last"] = float(price)
    sig_h1["sl"] = float(sig_h1["sl"] + diff)
    sig_h1["tp1"] = float(sig_h1["tp1"] + diff)
    sig_h1["tp2"] = float(sig_h1["tp2"] + diff)
    sig_h1["tp3"] = float(sig_h1["tp3"] + diff)

if sig_h1["direction"] != "انتظار WAIT":
    is_buy = sig_h1["direction"] == "شراء BUY"
    bg = "#e8fdf0" if is_buy else "#ffebee"
    border = "#00c853" if is_buy else "#ff1744"
    label = "شراء BUY ▲" if is_buy else "بيع SELL ▼"
    st.markdown(f"""
    <div style="background:{bg}; border:2px solid {border}; border-radius:15px; padding:15px;">
        <div style="display:flex; justify-content:space-between; align-items:center;"><b style="font-size:20px;">{label}</b><b>فريم {sig_tf_choice} • لوت {sig_h1['lot']}</b></div>
        <div style="margin-top:10px; font-size:14px;">🕯️ {sig_h1['pattern']} | 📰 أخبار {news_score} | RSI {sig_h1['rsi']:.0f}<br>{sig_h1['reason']}</div>
        <div style="display:flex; gap:8px; margin-top:12px; text-align:center; flex-wrap:wrap;">
            <div style="flex:1; min-width:70px; background:white; border-radius:10px; padding:8px;"><div style="font-size:11px;">دخول</div><b>{sig_h1['last']:,.2f}</b></div>
            <div style="flex:1; min-width:70px; background:white; border-radius:10px; padding:8px;"><div style="font-size:11px; color:red;">وقف</div><b>{sig_h1['sl']:,.2f}</b></div>
            <div style="flex:1; min-width:70px; background:white; border-radius:10px; padding:8px;"><div style="font-size:11px; color:green;">هدف 1</div><b>{sig_h1['tp1']:,.2f}</b></div>
            <div style="flex:1; min-width:70px; background:white; border-radius:10px; padding:8px;"><div style="font-size:11px; color:green;">هدف 2</div><b>{sig_h1['tp2']:,.2f}</b></div>
            <div style="flex:1; min-width:70px; background:white; border-radius:10px; padding:8px;"><div style="font-size:11px; color:green;">هدف 3</div><b>{sig_h1['tp3']:,.2f}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.info(f"⏳ لا توجد صفقة الآن على {sig_tf_choice} - {sig_h1['pattern']} | أخبار {news_score} | {sig_h1['reason']}")

# ===== الجداول =====
st.subheader("📊 الجداول")
def build_rows(tf_list):
    rows = []
    for n, p, i in tf_list:
        r = analyze_tf(p, i, news_score, risk_money)
        if r is None:
            r = empty_result(price)
        rows.append({"الفريم": n, "الاتجاه": r["direction"], "السعر": round(r["last"], 2), "الستوب": round(r["sl"], 2), "هدف 1": round(r["tp1"], 2), "هدف 2": round(r["tp2"], 2), "هدف 3": round(r["tp3"], 2), "اللوت": r["lot"], "RSI": round(r["rsi"], 0), "سبب الدخول": r["reason"]})
    return pd.DataFrame(rows)

if st.button("حساب جدول السكالبينج", use_container_width=True):
    st.session_state.show1 = True
if st.session_state.get("show1", False):
    st.markdown("**جدول 1 - سكالبينج**")
    st.dataframe(build_rows([("1m", "1d", "1m"), ("5m", "1d", "5m"), ("15m", "5d", "15m")]), use_container_width=True, hide_index=True)
if st.button("حساب جدول اليومي", use_container_width=True):
    st.session_state.show2 = True
if st.session_state.get("show2", False):
    st.markdown("**جدول 2 - يومي**")
    st.dataframe(build_rows([("30m", "5d", "30m"), ("1h", "5d", "1h"), ("4h", "1mo", "1h")]), use_container_width=True, hide_index=True)
if st.button("حساب جدول الطويل", use_container_width=True):
    st.session_state.show3 = True
if st.session_state.get("show3", False):
    st.markdown("**جدول 3 - طويل**")
    st.dataframe(build_rows([("1d", "3mo", "1d"), ("1wk", "1y", "1wk"), ("1mo", "5y", "1mo")]), use_container_width=True, hide_index=True)

# ===== الشارت =====
st.subheader("📈 الشارت - الشموع اليابانية")
tf_choice = st.selectbox("اختار فريم الشارت", ALL_TFS, index=4, key="chart_tf")
tf_p, tf_i = TF_MAP[tf_choice]
chart_res = analyze_tf(tf_p, tf_i, news_score, risk_money)
if chart_res is None:
    chart_res = empty_result(price)
if chart_res["df"] is not None:
    chart_data = chart_res["df"]
    close_c = chart_data["Close"].astype(float)
    delta_c = close_c.diff()
    gain_c = delta_c.where(delta_c > 0, 0).rolling(14).mean()
    loss_c = -delta_c.where(delta_c < 0, 0).rolling(14).mean()
    rs_c = gain_c / loss_c.replace(0, 0.00001)
    rsi_v = float(100 - (100 / (1 + rs_c.iloc[-1])))
    ema12_c = close_c.ewm(span=12).mean()
    ema26_c = close_c.ewm(span=26).mean()
    macd_v = float(ema12_c.iloc[-1] - ema26_c.iloc[-1])
    sig_v = float((ema12_c - ema26_c).ewm(span=9).mean().iloc[-1])
    rsi_txt = "مشبع شراء - لا تشتري" if rsi_v > 70 else "مشبع بيع - فرصة شراء" if rsi_v < 30 else "عادي"
    macd_txt = "صاعد" if macd_v > sig_v else "هابط"
    st.warning(f"RSI: {rsi_v:.1f} - {rsi_txt} | MACD: {macd_v:.2f} - {macd_txt} | اتجاه {tf_choice}: {chart_res['direction']}")
    fig = go.Figure(data=[go.Candlestick(x=chart_data.index, open=chart_data["Open"], high=chart_data["High"], low=chart_data["Low"], close=chart_data["Close"], name="ذهب")])
    fig.add_hline(y=chart_res["last"], line_color="blue", line_width=2, line_dash="dash", annotation_text="دخول " + str(round(chart_res["last"], 2)), annotation_position="top left")
    fig.add_hline(y=chart_res["sl"], line_color="red", line_width=2, line_dash="dash", annotation_text="ستوب " + str(round(chart_res["sl"], 2)), annotation_position="bottom left")
    fig.add_hline(y=chart_res["tp1"], line_color="green", line_width=2, line_dash="dash", annotation_text="هدف 1 " + str(round(chart_res["tp1"], 2)), annotation_position="top left")
    fig.add_hline(y=chart_res["tp2"], line_color="green", line_width=2, line_dash="dash", annotation_text="هدف 2 " + str(round(chart_res["tp2"], 2)), annotation_position="bottom left")
    fig.add_hline(y=chart_res["tp3"], line_color="green", line_width=2, line_dash="dash", annotation_text="هدف 3 " + str(round(chart_res["tp3"], 2)), annotation_position="top left")
    y_low = min(chart_res["sl"], chart_res["tp1"], chart_res["tp2"], chart_res["tp3"], chart_res["last"]) - chart_res["atr"]
    y_high = max(chart_res["sl"], chart_res["tp1"], chart_res["tp2"], chart_res["tp3"], chart_res["last"]) + chart_res["atr"]
    fig.update_layout(title="الذهب - " + tf_choice, yaxis_title="السعر", height=600, yaxis=dict(range=[y_low, y_high]), xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("الشارت غير متوفر هلأ - جرب فريم ثاني أو حدّث الصفحة")

# ===== حاسبة الربح =====
st.subheader("💰 حاسبة الربح والخسارة")
c1, c2, c3, c4 = st.columns(4)
calc_entry = c1.number_input("سعر الدخول:", value=float(chart_res["last"]))
calc_sl = c2.number_input("الستوب:", value=float(chart_res["sl"]))
calc_tp = c3.number_input("الهدف:", value=float(chart_res["tp1"]))
calc_lot = c4.number_input("اللوت:", value=0.10)
calc_profit = abs(calc_tp - calc_entry) * 100 * calc_lot
calc_loss = abs(calc_entry - calc_sl) * 100 * calc_lot
st.success(f"ربح الهدف: {round(calc_profit, 2)} $ | خسارة الستوب: {round(calc_loss, 2)} $ | نسبة ربح/خسارة: {round(calc_profit/max(calc_loss,0.01),2)}")

# ===== Checklist أبو صلاح =====
st.subheader("✅ Checklist أبو صلاح - قبل ما تدخل")
st.markdown("""
- [ ] حددت هدف اليوم وحد الخسارة؟ إذا جبت الهدف وقف.
- [ ] شفت Daily أولاً؟ مو بلشت من الدقيقة.
- [ ] السعر قريب من رقم تاريخي؟ إذا ايه، استنى إغلاق.
- [ ] الشمعة أغلقت أسفل / أعلى الذيل؟ ولا بس لمسته؟
- [ ] هل شكلنا قمة أدنى (للبيع) أو قاع أعلى (للشراء)؟
- [ ] هل في خبر قوي هلأ؟ إذا ايه، لا تدخل على الدقيقة.
- [ ] هل بتبيع من الأعلى / بتشتري من الأسفل؟ مو العكس.
- [ ] هل اللوت من المربح مو من رأس المال؟
""")

st.caption("⚠️ تنبيه: هاد التطبيق للمساعدة بالتحليل فقط، مو نصيحة مالية. الأرقام التاريخية وقراءة الشموع هي منهج المتداول في المحاضرات، مو ضمان نجاح. دايماً التزم بإدارة رأس المال.")
