import streamlit as st
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

st.set_page_config(page_title="GOLD MIND V5.0", layout="wide", initial_sidebar_state="collapsed")

# ================= CSS احترافي - أسود وذهبي =================
st.markdown("""
<style>
    .stApp { background-color: #0B0E11; color: white; }
    .topbar { background: linear-gradient(90deg, #1A1D24, #2A2110); padding: 16px 20px; border-radius: 12px; border: 1px solid #F0B90B; margin-bottom: 15px; display:flex; justify-content: space-between; align-items:center; }
    .topbar h1 { color: #F0B90B; font-size: 26px; margin:0; letter-spacing: 1px; }
    .topbar p { color: #B7BDC6; margin:0; font-size: 13px; }
    .card { background: #1E2329; border: 1px solid #2B3139; border-radius: 12px; padding: 16px; margin-bottom: 12px; }
    .card h3 { color: #F0B90B; font-size: 15px; margin:0 0 10px 0; }
    .big-price { font-size: 44px; font-weight: 800; color: white; line-height: 1; }
    .green { color: #0ECB81; } .red { color: #F6465D; }
    .level-row { display:flex; justify-content:space-between; padding: 9px 0; border-bottom: 1px solid #2B3139; font-size: 14px; }
    .trade-card { background: #1E2329; border-radius: 12px; padding: 16px; border-top: 4px solid #F0B90B; height: 100%; }
    .tf-active { background:#F0B90B; color:black; padding:9px 10px; border-radius:20px; font-weight:800; text-align:center; font-size: 13px; }
    .tf-inactive { background:#2B3139; color:white; padding:9px 10px; border-radius:20px; text-align:center; font-size: 13px; }
    .news-item { padding: 9px 0; border-bottom: 1px solid #2B3139; font-size: 13px; }
    .news-item a { color: white; text-decoration: none; }
    div[data-testid="stButton"] > button { background:#F0B90B; color:black; font-weight:700; border-radius:10px; width:100%; height:46px; border:none; font-size: 15px; }
    .stSelectbox label, .stNumberInput label, .stSlider label { color: #B7BDC6 !important; }
</style>
""", unsafe_allow_html=True)

# ================= 1. السعر اللحظي - 3 مصادر =================
@st.cache_data(ttl=30)
def get_live_price():
    headers = {"User-Agent": "Mozilla/5.0"}
    # 1. Gold-API
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=headers, timeout=6)
        d = r.json()
        if 'price' in d:
            return float(d['price']), float(d.get('change24h', 0)), "Gold-API LIVE"
    except: pass
    # 2. Yahoo Finance - العقود الآجلة
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F", headers=headers, timeout=6)
        meta = r.json()['chart']['result'][0]['meta']
        return float(meta['regularMarketPrice']), 0, "Yahoo LIVE"
    except: pass
    # 3. GoldPrice.org
    try:
        r = requests.get("https://data-asg.goldprice.org/db/XAUUSD.json", timeout=5)
        d = r.json()['items'][0]
        return float(d['curr']), float(d['chg']), "GoldPrice LIVE"
    except: pass
    return None, 0, "OFFLINE"

price, chg, source = get_live_price()
if not price:
    st.error("⚠️ السعر اللحظي غير متوفر - تأكد من النت واضغط تحديث")
    price = st.number_input("دخل السعر يدوياً", value=3663.0)
    chg, source = 0, "MANUAL"

last_digits = int(round(price)) % 100
chg_color = "green" if chg >= 0 else "red"
chg_sign = "+" if chg >= 0 else ""

# ================= TOPBAR =================
st.markdown(f"""
<div class="topbar">
    <div><h1>◆ GOLD MIND V5.0</h1><p>تحليل الذهب - سكالبينغ | سوينج | أخبار</p></div>
    <div style="text-align:left">
        <div style="font-size:12px;color:#B7BDC6">XAU/USD • {datetime.now().strftime('%H:%M:%S')} • {source}</div>
        <div style="font-size:12px;color:#0ECB81">● متصل بالسوق</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ================= 2. تحكم الفريمات =================
st.markdown('<div class="card"><h3>⏱️ تحكم بالفريمات</h3>', unsafe_allow_html=True)

TF_OPTIONS = ["1M", "5M", "15M", "30M", "1H", "4H", "Daily"]
TF_MAP = {
    "1M": ("1m", "1d", 2, 3, "سكالبينغ لحظي"),
    "5M": ("5m", "1d", 2, 3, "سكالبينغ"),
    "15M": ("15m", "2d", 3, 5, "سكالبينغ سريع"),
    "30M": ("30m", "5d", 5, 5, "سكالبينغ متوسط"),
    "1H": ("60m", "5d", 8, 6, "متوسط"),
    "4H": ("4h", "1mo", 12, 8, "سوينج"),
    "Daily": ("1d", "6mo", 15, 10, "استثمار"),
}

col_sel, col_num = st.columns([2, 1])
with col_sel:
    selected_tf = st.selectbox("اختار الفريم الأساسي:", TF_OPTIONS, index=2)
with col_num:
    num_candles = st.slider("عدد الشموع بالشارت:", 20, 100, 50)

interval, rng, TP, SL, tf_desc = TF_MAP[selected_tf]

# أزرار الفريمات
cols = st.columns(len(TF_OPTIONS))
for i, lbl in enumerate(TF_OPTIONS):
    active = (lbl == selected_tf)
    cols[i].markdown(f'<div class="{"tf-active" if active else "tf-inactive"}">{lbl}</div>', unsafe_allow_html=True)

# جلب بيانات الشارت
def get_chart(interval, rng):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range={rng}&interval={interval}", headers=headers, timeout=8)
        res = r.json()['chart']['result'][0]
        closes = res['indicators']['quote'][0]['close']
        return [c for c in closes if c is not None]
    except:
        return []

closes = get_chart(interval, rng)
if len(closes) >= 5:
    pct_tf = (closes[-1] - closes[-5]) / closes[-5] * 100
    trend_tf = "🟢 صاعد" if pct_tf > 0.1 else "🔴 هابط" if pct_tf < -0.1 else "⚪ متذبذب"
else:
    pct_tf, trend_tf = 0, "—"

st.write(f"**الفريم النشط: {selected_tf}** • {tf_desc} • الترند: **{trend_tf}** ({pct_tf:+.2f}%) • هدف الفريم: {TP}$ • ستوب: {SL}$")
if closes:
    st.line_chart(closes[-num_candles:], height=230)
    st.caption(f"شارت الذهب - فريم {selected_tf} - كل نقطة هي إغلاق شمعة.")
else:
    st.info("الشارت غير متوفر هلأ، جرب تحديث الصفحة")
st.markdown('</div>', unsafe_allow_html=True)

# ================= 3. السعر + كل الفريمات =================
c_price, c_tf = st.columns([1, 1.6])
with c_price:
    st.markdown(f"""
    <div class="card">
        <h3>XAU/USD - GOLD SPOT</h3>
        <div class="big-price">${price:,.2f}</div>
        <div class="{chg_color}" style="font-size:16px;font-weight:700;margin-top:8px">{chg_sign}{chg:.2f} $</div>
        <div style="color:#B7BDC6;font-size:13px;margin-top:8px">آخر رقمين: <b style="color:#F0B90B">{last_digits}</b> • {source}</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🔄 تحديث الكل"):
        st.rerun()

with c_tf:
    st.markdown('<div class="card"><h3>📊 كل الفريمات - Top Down</h3>', unsafe_allow_html=True)
    tcols = st.columns(4)
    for lbl, inter, rg, col in [("15M", "15m", "2d", tcols[0]), ("1H", "60m", "5d", tcols[1]), ("4H", "4h", "1mo", tcols[2]), ("Daily", "1d", "6mo", tcols[3])]:
        try:
            headers = {"User-Agent": "Mozilla/5.0"}
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range={rg}&interval={inter}", headers=headers, timeout=6)
            res = r.json()['chart']['result'][0]
            cl = [c for c in res['indicators']['quote'][0]['close'] if c is not None]
            p = (cl[-1]-cl[-5])/cl[-5]*100 if len(cl) >= 5 else 0
            tr = "🟢 صاعد" if p > 0.1 else "🔴 هابط" if p < -0.1 else "⚪ متذبذب"
        except:
            tr, p = "—", 0
        col.markdown(f"""<div style="text-align:center"><div style="color:#B7BDC6;font-size:12px">{lbl}</div><div style="font-size:14px;font-weight:700">{tr}</div><div style="font-size:12px">{p:+.2f}%</div></div>""", unsafe_allow_html=True)
    st.markdown('<div style="color:#B7BDC6;font-size:12px;margin-top:10px">القاعدة: لا تدخل عكس Daily. إذا Daily هابط و 15M صاعد = ارتداد فقط، مو عكس اتجاه.</div></div>', unsafe_allow_html=True)

# ================= 4. الأرقام التاريخية =================
sell_levels = [72, 58, 59, 28, 30, 33, 80, 60, 64, 65, 73, 78, 85, 98]
buy_levels = [45, 21, 19, 13, 95]

def nearest(levels):
    rows = []
    base = (int(price)//100)*100
    for lv in levels:
        for cand in [base+lv, base+100+lv, base-100+lv]:
            rows.append((cand, cand-price))
    return sorted(rows, key=lambda x: abs(x[1]))[:4]

sell_rows = nearest(sell_levels)
buy_rows = nearest(buy_levels)

col_sell, col_buy = st.columns(2)
with col_sell:
    html = '<div class="card"><h3>🔴 مناطق البيع</h3>'
    for p, d in sell_rows:
        tag = '<span style="background:#F6465D;color:white;padding:2px 8px;border-radius:10px;font-size:11px">قريب!</span>' if abs(d) < 5 else ''
        html += f'<div class="level-row"><span><b>{p:.0f}</b></span><span>{d:+.2f} $ {tag}</span></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
with col_buy:
    html = '<div class="card"><h3>🟢 مناطق الشراء</h3>'
    for p, d in buy_rows:
        tag = '<span style="background:#0ECB81;color:white;padding:2px 8px;border-radius:10px;font-size:11px">قريب!</span>' if abs(d) < 5 else ''
        html += f'<div class="level-row"><span><b>{p:.0f}</b></span><span>{d:+.2f} $ {tag}</span></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

# ================= 5. البلان + التشكل =================
col_plan, col_form = st.columns(2)
with col_plan:
    st.markdown('<div class="card"><h3>💰 البلان اليومي</h3>', unsafe_allow_html=True)
    capital = st.number_input("رأس مالك $", value=3000)
    daily_target = st.number_input("هدفك اليومي $", value=100)
    daily_max_loss = st.number_input("حد خسارتك اليومي $", value=50)
    profit_today = st.number_input("ربح / خسارة اليوم $", value=0)
    if profit_today >= daily_target:
        st.error("🛑 وقف! حققت هدفك")
    elif profit_today <= -daily_max_loss:
        st.error("🛑 وقف! وصلت حد الخسارة")
    else:
        st.success(f"باقي للهدف: {daily_target-profit_today}$")
    st.markdown('</div>', unsafe_allow_html=True)

with col_form:
    st.markdown('<div class="card"><h3>📐 التشكل</h3>', unsafe_allow_html=True)
    formation = st.selectbox("التشكل؟", ["ما في تشكل واضح", "قمة أدنى - للبيع", "قاع أعلى - للشراء"])
    close_confirm = st.checkbox("الشمعة أغلقت فوق / تحت الذيل؟")
    is_news = st.checkbox("في خبر قوي هلأ؟")
    st.markdown('</div>', unsafe_allow_html=True)

# ================= 6. توصيات الصفقات =================
st.header(f"🎯 توصيات الصفقات - فريم {selected_tf}")
score = 0
if abs(sell_rows[0][1]) < 5 or abs(buy_rows[0][1]) < 5:
    score += 2
if formation != "ما في تشكل واضح":
    score += 2
if close_confirm:
    score += 2
if is_news:
    score -= 3

best_sell = sell_rows[0][0]
best_buy = buy_rows[0][0]

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""<div class="trade-card" style="border-top-color:#F6465D">
    <h3 style="color:#F6465D">🔴 بيع - {selected_tf}</h3>
    <div>دخول: <b>{best_sell:.0f}</b></div>
    <div>ستوب: <b>{best_sell+SL:.0f}</b></div>
    <div>هدف: <b>{best_sell-TP:.0f}</b> ({TP}$)</div>
    <div style="color:#B7BDC6;font-size:12px;margin-top:6px">Score: {score}/6 • ترند: {trend_tf}</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="trade-card" style="border-top-color:#0ECB81">
    <h3 style="color:#0ECB81">🟢 شراء - {selected_tf}</h3>
    <div>دخول: <b>{best_buy:.0f}</b></div>
    <div>ستوب: <b>{best_buy-SL:.0f}</b></div>
    <div>هدف: <b>{best_buy+TP:.0f}</b> ({TP}$)</div>
    <div style="color:#B7BDC6;font-size:12px;margin-top:6px">Score: {score}/6 • ترند: {trend_tf}</div>
    </div>""", unsafe_allow_html=True)
with c3:
    if "هابط" in trend_tf:
        main_text = f"بيع مع الترند من <b>{best_sell:.0f}</b> - هدف <b>{best_sell-TP:.0f}</b>"
    elif "صاعد" in trend_tf:
        main_text = f"شراء مع الترند من <b>{best_buy:.0f}</b> - هدف <b>{best_buy+TP:.0f}</b>"
    else:
        main_text = "انتظار - متذبذب، لا تدخل"
    st.markdown(f"""<div class="trade-card">
    <h3 style="color:#F0B90B">📈 السيناريو الأقوى - {selected_tf}</h3>
    <div>ترند الفريم: <b>{trend_tf}</b></div>
    <div style="margin-top:6px">{main_text}</div>
    <div style="color:#B7BDC6;font-size:12px;margin-top:6px">لا تدخل عكس ترند الفريم يلي اخترته</div>
    </div>""", unsafe_allow_html=True)

if is_news:
    st.warning("⏳ خبر قوي: لا تدخل هلأ، استنى 15M و 1H")
elif score >= 5:
    st.success(f"✅ إشارة قوية Score {score}/6 على فريم {selected_tf} - {formation}")
elif score >= 3:
    st.warning(f"🟡 إشارة متوسطة Score {score}/6 - لوت صغير أو استنى تأكيد")
else:
    st.info(f"⚪ لا تدخل Score {score}/6 - استنى السعر يوصل لمنطقة طلب أو عرض")

# ================= 7. أخبار السوق =================
st.header("📰 أهم أخبار الذهب")
try:
    r = requests.get("https://news.google.com/rss/search?q=gold%20XAUUSD%20price&hl=en-US&gl=US&ceid=US:en", timeout=8)
    root = ET.fromstring(r.content)
    items = root.findall('.//item')[:6]
    if items:
        for it in items:
            title = it.find('title').text
            link = it.find('link').text
            st.markdown(f'<div class="news-item">• <a href="{link}" target="_blank">{title}</a></div>', unsafe_allow_html=True)
    else:
        st.write("لا يوجد أخبار هلأ")
except:
    st.write("الأخبار غير متوفرة هلأ، جرب تحديث الصفحة")

st.caption("GOLD MIND V5.0 | التداول فيه مخاطرة، التزم بالستوب والبلان اليومي.") 
