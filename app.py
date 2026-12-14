import streamlit as st
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

st.set_page_config(page_title="GOLD MIND V4.3", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .stApp { background-color: #0B0E11; color: white; }
    .topbar { background: linear-gradient(90deg, #1A1D24, #2A2110); padding: 15px 20px; border-radius: 12px; border: 1px solid #F0B90B; margin-bottom: 15px; display:flex; justify-content: space-between; align-items:center; }
    .topbar h1 { color: #F0B90B; font-size: 24px; margin:0; }
    .topbar p { color: #B7BDC6; margin:0; font-size: 13px; }
    .card { background: #1E2329; border: 1px solid #2B3139; border-radius: 12px; padding: 16px; margin-bottom: 12px; }
    .card h3 { color: #F0B90B; font-size: 15px; margin:0 0 8px 0; }
    .big-price { font-size: 42px; font-weight: 800; color: white; line-height: 1; }
    .green { color: #0ECB81; } .red { color: #F6465D; } .gold { color: #F0B90B; }
    .level-row { display:flex; justify-content:space-between; padding: 8px 0; border-bottom: 1px solid #2B3139; font-size: 14px; }
    .trade-card { background: #1E2329; border-radius: 12px; padding: 14px; border-top: 4px solid #F0B90B; }
    .news-item { padding: 8px 0; border-bottom: 1px solid #2B3139; font-size: 13px; }
    div[data-testid="stButton"] > button { background:#F0B90B; color:black; font-weight:700; border-radius:10px; width:100%; height:45px; border:none; }
</style>
""", unsafe_allow_html=True)

# ===== 1. السعر اللحظي - 3 مصادر =====
def get_live_price():
    headers = {"User-Agent": "Mozilla/5.0"}
    # مصدر 1: Gold-API - الأصدق حالياً
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=headers, timeout=6)
        d = r.json()
        if 'price' in d:
            return float(d['price']), float(d.get('change24h', 0)), "Gold-API LIVE"
    except: pass
    # مصدر 2: Yahoo Finance
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F", headers=headers, timeout=6)
        d = r.json()['chart']['result'][0]['meta']
        return float(d['regularMarketPrice']), float(d.get('chartPreviousClose', 0)), "Yahoo LIVE"
    except: pass
    # مصدر 3: GoldPrice.org
    try:
        r = requests.get("https://data-asg.goldprice.org/db/XAUUSD.json", timeout=5)
        d = r.json()['items'][0]
        return float(d['curr']), float(d['chg']), "GoldPrice LIVE"
    except: pass
    return None, 0, "OFFLINE"

price, chg, source = get_live_price()
if not price:
    st.error("⚠️ السعر اللحظي غير متوفر هلأ - تأكد من النت واضغط تحديث")
    price = st.number_input("دخل السعر يدوياً", value=4330.0)
    chg, source = 0, "MANUAL"

last_digits = int(round(price)) % 100

# ===== 2. الفريمات - ترند كل فريم =====
def get_tf_trend(symbol, interval):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=5d&interval={interval}", headers=headers, timeout=6)
        res = r.json()['chart']['result'][0]
        closes = res['indicators']['quote'][0]['close']
        closes = [c for c in closes if c is not None]
        if len(closes) < 5: return "—", 0
        last, prev = closes[-1], closes[-5]
        pct = (last-prev)/prev*100
        trend = "🟢 صاعد" if pct > 0.1 else "🔴 هابط" if pct < -0.1 else "⚪ متذبذب"
        return trend, pct
    except:
        return "—", 0

tf_15m, pct_15 = get_tf_trend("GC=F", "15m")
tf_1h, pct_1h = get_tf_trend("GC=F", "60m")
tf_4h, pct_4h = get_tf_trend("GC=F", "4h")
tf_d, pct_d = get_tf_trend("GC=F", "1d")

# ===== TOPBAR - بدون ذكر المحاضرات =====
st.markdown(f"""
<div class="topbar">
    <div><h1>◆ GOLD MIND V4.3</h1><p>تحليل الذهب - سكالبينغ | سوينج | أخبار</p></div>
    <div style="text-align:left"><div style="font-size:12px;color:#B7BDC6">XAU/USD • {datetime.now().strftime('%H:%M:%S')} • {source}</div>
    <div style="font-size:12px;color:#0ECB81">● متصل بالسوق</div></div>
</div>
""", unsafe_allow_html=True)

# ===== PRICE =====
c_price, c_tf = st.columns([1, 1.5])
with c_price:
    chg_color = "green" if chg >= 0 else "red"
    st.markdown(f"""
    <div class="card">
        <h3>XAU/USD - GOLD SPOT</h3>
        <div class="big-price">${price:,.2f}</div>
        <div class="{chg_color}" style="font-size:16px;font-weight:700;margin-top:8px">{chg:+.2f} $</div>
        <div style="color:#B7BDC6;font-size:13px;margin-top:8px">آخر رقمين: <b style="color:#F0B90B">{last_digits}</b> • المصدر: {source}</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🔄 تحديث السعر والفريمات"):
        st.rerun()

with c_tf:
    st.markdown('<div class="card"><h3>⏱️ الفريمات - Top Down</h3>', unsafe_allow_html=True)
    t1, t2, t3, t4 = st.columns(4)
    for label, tf, pct, col in [("15M", tf_15m, pct_15, t1), ("1H", tf_1h, pct_1h, t2), ("4H", tf_4h, pct_4h, t3), ("Daily", tf_d, pct_d, t4)]:
        col.markdown(f"""<div style="text-align:center"><div style="color:#B7BDC6;font-size:12px">{label}</div><div style="font-size:14px;font-weight:700">{tf}</div><div style="font-size:12px;color:#B7BDC6">{pct:+.2f}%</div></div>""", unsafe_allow_html=True)
    st.markdown(f'<div style="color:#B7BDC6;font-size:12px;margin-top:10px">القراءة: Daily هو الاتجاه الكبير، 15M هو الدخول. إذا Daily هابط و 15M صاعد = ارتداد فقط، مو عكس اتجاه.</div></div>', unsafe_allow_html=True)

# ===== LEVELS =====
sell_levels = [72,58,59,28,30,33,80,60,64,65,73,78,85,98]
buy_levels = [45,21,19,13,95]
def nearest(levels):
    rows=[]
    base=(int(price)//100)*100
    for lv in levels:
        for cand in [base+lv, base+100+lv, base-100+lv]:
            rows.append((cand, cand-price))
    return sorted(rows, key=lambda x: abs(x[1]))[:4]
sell_rows = nearest(sell_levels)
buy_rows = nearest(buy_levels)

col_sell, col_buy = st.columns(2)
with col_sell:
    html = '<div class="card"><h3>🔴 مناطق البيع</h3>'
    for p,d in sell_rows:
        tag = '<span style="background:#F6465D;color:white;padding:2px 8px;border-radius:10px;font-size:11px">قريب!</span>' if abs(d)<5 else ''
        html += f'<div class="level-row"><span><b>{p:.0f}</b></span><span>{d:+.2f} $ {tag}</span></div>'
    html += '</div>'; st.markdown(html, unsafe_allow_html=True)
with col_buy:
    html = '<div class="card"><h3>🟢 مناطق الشراء</h3>'
    for p,d in buy_rows:
        tag = '<span style="background:#0ECB81;color:white;padding:2px 8px;border-radius:10px;font-size:11px">قريب!</span>' if abs(d)<5 else ''
        html += f'<div class="level-row"><span><b>{p:.0f}</b></span><span>{d:+.2f} $ {tag}</span></div>'
    html += '</div>'; st.markdown(html, unsafe_allow_html=True)

# ===== PLAN + FORMATION =====
col_plan, col_form = st.columns(2)
with col_plan:
    st.markdown('<div class="card"><h3>💰 البلان اليومي</h3>', unsafe_allow_html=True)
    capital = st.number_input("رأس مالك $", value=3000)
    daily_target = st.number_input("هدفك اليومي $", value=100)
    daily_max_loss = st.number_input("حد خسارتك اليومي $", value=50)
    profit_today = st.number_input("ربح / خسارة اليوم $", value=0)
    if profit_today >= daily_target: st.error("🛑 وقف! حققت هدفك")
    elif profit_today <= -daily_max_loss: st.error("🛑 وقف! وصلت حد الخسارة")
    else: st.success(f"باقي للهدف: {daily_target-profit_today}$")
    st.markdown('</div>', unsafe_allow_html=True)
with col_form:
    st.markdown('<div class="card"><h3>📐 التشكل</h3>', unsafe_allow_html=True)
    formation = st.selectbox("التشكل؟", ["ما في تشكل واضح","قمة أدنى - للبيع","قاع أعلى - للشراء"])
    close_confirm = st.checkbox("الشمعة أغلقت فوق / تحت الذيل؟")
    is_news = st.checkbox("في خبر قوي هلأ؟")
    st.markdown('</div>', unsafe_allow_html=True)

# ===== توصيات صفقات - 3 بطاقات =====
st.header("🎯 توصيات الصفقات")
score = 0
if abs(sell_rows[0][1])<5 or abs(buy_rows[0][1])<5: score+=2
if formation != "ما في تشكل واضح": score+=2
if close_confirm: score+=2
if is_news: score-=3

# نحسب أقرب بيع وشراء كتوصية
best_sell = sell_rows[0][0]
best_buy = buy_rows[0][0]

c1, c2, c3 = st.columns(3)
with c1:
    # سكالبينغ بيع
    st.markdown(f"""<div class="trade-card" style="border-top-color:#F6465D">
    <h3 style="color:#F6465D">🔴 سكالبينغ - بيع</h3>
    <div>دخول: <b>{best_sell:.0f}</b></div><div>ستوب: <b>{best_sell+5:.0f}</b></div><div>هدف: <b>{best_sell-3:.0f}</b> (2-3$)</div>
    <div style="color:#B7BDC6;font-size:12px;margin-top:6px">من أقرب قمة تاريخية • Score: {score}/6</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="trade-card" style="border-top-color:#0ECB81">
    <h3 style="color:#0ECB81">🟢 سكالبينغ - شراء</h3>
    <div>دخول: <b>{best_buy:.0f}</b></div><div>ستوب: <b>{best_buy-5:.0f}</b></div><div>هدف: <b>{best_buy+3:.0f}</b> (2-3$)</div>
    <div style="color:#B7BDC6;font-size:12px;margin-top:6px">من أقرب قاع تاريخي • Score: {score}/6</div>
    </div>""", unsafe_allow_html=True)
with c3:
    # سوينج حسب ترند Daily
    if "هابط" in tf_d:
        st.markdown(f"""<div class="trade-card"><h3 style="color:#F0B90B">📈 سوينج - مع الترند</h3><div>الاتجاه الكبير: <b>هابط</b></div><div>بيع من: <b>{best_sell:.0f}</b></div><div>هدف سوينج: <b>{best_sell-12:.0f}</b> (10-15$)</div><div style="color:#B7BDC6;font-size:12px;margin-top:6px">فريم كبير = هدف أكبر</div></div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""<div class="trade-card"><h3 style="color:#F0B90B">📈 سوينج - مع الترند</h3><div>الاتجاه الكبير: <b>صاعد / متذبذب</b></div><div>شراء من: <b>{best_buy:.0f}</b></div><div>هدف سوينج: <b>{best_buy+12:.0f}</b> (10-15$)</div><div style="color:#B7BDC6;font-size:12px;margin-top:6px">فريم كبير = هدف أكبر</div></div>""", unsafe_allow_html=True)

if is_news:
    st.warning("⏳ خبر قوي: لا تدخل هلأ، الخبر ضخ سيولة، استنى 15M و 1H")
elif score>=5:
    st.success(f"✅ إشارة قوية Score {score}/6 - {formation} - التزم بالستوب")
elif score>=3:
    st.warning(f"🟡 إشارة متوسطة Score {score}/6 - لوت صغير أو استنى تأكيد")
else:
    st.info(f"⚪ لا تدخل Score {score}/6 - استنى السعر يوصل لمنطقة طلب أو عرض")

# ===== أخبار السوق =====
st.header("📰 أهم أخبار الذهب")
try:
    r = requests.get("https://news.google.com/rss/search?q=gold%20XAUUSD%20price&hl=en-US&gl=US&ceid=US:en", timeout=8)
    root = ET.fromstring(r.content)
    items = root.findall('.//item')[:6]
    if items:
        for it in items:
            title = it.find('title').text
            link = it.find('link').text
            st.markdown(f'<div class="news-item">• <a href="{link}" target="_blank" style="color:white;text-decoration:none">{title}</a></div>', unsafe_allow_html=True)
    else:
        st.write("لا يوجد أخبار هلأ")
except Exception as e:
    st.write("الأخبار غير متوفرة هلأ، جرب تحديث الصفحة")
    st.caption("مصدر الأخبار: Google News - الذهب")

st.caption("GOLD MIND V4.3 | التداول فيه مخاطرة، التزم بالستوب والبلان اليومي.")
