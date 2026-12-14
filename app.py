import streamlit as st
import requests
from datetime import datetime

st.set_page_config(page_title="GOLD MIND V4.2 | العقل المحلل", layout="wide", initial_sidebar_state="collapsed")

# ===== تصميم احترافي - أسود وذهبي =====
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
    .badge-buy { background:#0ECB81; color:white; padding:6px 14px; border-radius:20px; font-weight:700; }
    .badge-sell { background:#F6465D; color:white; padding:6px 14px; border-radius:20px; font-weight:700; }
    .badge-wait { background:#474D57; color:white; padding:6px 14px; border-radius:20px; font-weight:700; }
    div[data-testid="stButton"] > button { background:#F0B90B; color:black; font-weight:700; border-radius:10px; width:100%; height:45px; border:none; }
</style>
""", unsafe_allow_html=True)

# --- السعر اللحظي ---
def get_price():
    try:
        r = requests.get("https://data-asg.goldprice.org/db/XAUUSD.json", timeout=5)
        d = r.json()['items'][0]
        return float(d['curr']), float(d['chg']), float(d['open']), float(d['high']), float(d['low'])
    except:
        return None, 0, 0, 0, 0

price, chg, open_p, high_p, low_p = get_price()
if not price:
    price = st.number_input("السعر مو متوفر - دخله يدوياً", value=4330.0)
    chg, open_p, high_p, low_p = 0, price, price, price

last_digits = int(round(price)) % 100
chg_color = "green" if chg >= 0 else "red"
chg_sign = "+" if chg >= 0 else ""

# ===== TOP BAR =====
st.markdown(f"""
<div class="topbar">
    <div><h1>◆ GOLD MIND V4.2</h1><p>العقل المحلل | مبني على قواعد المحاضرات - 99% إدارة، 1% تنفيذ</p></div>
    <div style="text-align:left"><div style="font-size:12px;color:#B7BDC6">XAU/USD • {datetime.now().strftime('%H:%M:%S')} • LIVE</div>
    <div style="font-size:12px;color:#0ECB81">● متصل بالسوق</div></div>
</div>
""", unsafe_allow_html=True)

# ===== PRICE CARD =====
col_price, col_stats = st.columns([1.2, 2])
with col_price:
    st.markdown(f"""
    <div class="card">
        <h3>XAU/USD - GOLD SPOT</h3>
        <div class="big-price">${price:,.2f}</div>
        <div class="{chg_color}" style="font-size:18px;font-weight:700;margin-top:8px">{chg_sign}{chg:.2f} $ اليوم</div>
        <div style="color:#B7BDC6;font-size:13px;margin-top:10px">آخر رقمين: <b style="color:#F0B90B">{last_digits}</b> • هاد يلي بنقارنه مع الأرقام التاريخية</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🔄 تحديث السعر اللحظي"):
        st.rerun()

with col_stats:
    c1, c2, c3, c4 = st.columns(4)
    for label, val, col in [("الافتتاح", f"{open_p:,.2f}", c1), ("الأعلى", f"{high_p:,.2f}", c2), ("الأدنى", f"{low_p:,.2f}", c3), ("المدى", f"{high_p-low_p:.2f} $", c4)]:
        col.markdown(f"""<div class="card" style="text-align:center"><div style="color:#B7BDC6;font-size:12px">{label}</div><div style="font-size:20px;font-weight:700">{val}</div></div>""", unsafe_allow_html=True)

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
    html = '<div class="card"><h3>🔴 مناطق البيع - قمم تاريخية</h3>'
    for p,d in sell_rows:
        tag = '<span style="background:#F6465D;color:white;padding:2px 8px;border-radius:10px;font-size:11px">قريب!</span>' if abs(d)<5 else ''
        html += f'<div class="level-row"><span><b>{p:.0f}</b></span><span>{d:+.2f} $ {tag}</span></div>'
    html += '<div style="color:#B7BDC6;font-size:12px;margin-top:8px">بيع من العرض فقط، لا تبيع من القاع</div></div>'
    st.markdown(html, unsafe_allow_html=True)
with col_buy:
    html = '<div class="card"><h3>🟢 مناطق الشراء - قيعان تاريخية</h3>'
    for p,d in buy_rows:
        tag = '<span style="background:#0ECB81;color:white;padding:2px 8px;border-radius:10px;font-size:11px">قريب!</span>' if abs(d)<5 else ''
        html += f'<div class="level-row"><span><b>{p:.0f}</b></span><span>{d:+.2f} $ {tag}</span></div>'
    html += '<div style="color:#B7BDC6;font-size:12px;margin-top:8px">شراء من الطلب فقط، لا تشتري من القمة</div></div>'
    st.markdown(html, unsafe_allow_html=True)

# ===== PLAN + FORMATION =====
col_plan, col_form = st.columns(2)
with col_plan:
    st.markdown('<div class="card"><h3>💰 البلان اليومي - على قد لحافك</h3>', unsafe_allow_html=True)
    capital = st.number_input("رأس مالك $", value=3000, key="cap")
    daily_target = st.number_input("هدفك اليومي $", value=100, key="tgt")
    daily_max_loss = st.number_input("حد خسارتك اليومي $", value=50, key="loss")
    profit_today = st.number_input("ربح / خسارة اليوم $", value=0, key="prof")
    if profit_today >= daily_target:
        st.error("🛑 وقف! حققت هدفك، لا تطمع")
    elif profit_today <= -daily_max_loss:
        st.error("🛑 وقف! وصلت حد الخسارة")
    else:
        st.success(f"باقي للهدف: {daily_target-profit_today}$")
    st.markdown('</div>', unsafe_allow_html=True)

with col_form:
    st.markdown('<div class="card"><h3>📐 التشكل - لا اختراق إلا بعد التشكل</h3>', unsafe_allow_html=True)
    trend = st.selectbox("ترند 1H؟", ["هابط","صاعد","متذبذب"])
    formation = st.selectbox("التشكل؟", ["ما في تشكل واضح","قمة أدنى - للبيع","قاع أعلى - للشراء"])
    close_confirm = st.checkbox("الشمعة أغلقت فوق / تحت الذيل؟")
    is_news = st.checkbox("في خبر قوي هلأ؟")
    st.markdown('</div>', unsafe_allow_html=True)

# ===== DECISION =====
score = 0
if abs(sell_rows[0][1])<5 or abs(buy_rows[0][1])<5: score+=2
if formation != "ما في تشكل واضح": score+=2
if close_confirm: score+=2
if is_news: score-=3

st.markdown('<div class="card"><h3>🎯 قرار العقل V4.2</h3>', unsafe_allow_html=True)
st.write(f"**Score: {score} / 6** • الترند: {trend} • التشكل: {formation}")
if is_news:
    st.markdown('<span class="badge-wait">⏳ انتظار - خبر</span> &nbsp; خبر = ضخ سيولة مو اتجاه. لا تدخل على الدقيقة، استنى 15M و 1H', unsafe_allow_html=True)
elif score>=5 and "بيع" in formation:
    st.markdown('<span class="badge-sell">🔴 بيع قوي</span>', unsafe_allow_html=True)
    st.write(f"**دخول:** {price:.2f} | **ستوب:** {price+5:.2f} | **هدف سكالبينغ (2-3$):** {price-3:.2f} | **هدف سوينج (10-15$):** {price-12:.2f}")
    st.write(f"**يلتغي البيع إذا:** أغلقت شمعة 1H فوق {price+5:.2f}")
elif score>=5 and "شراء" in formation:
    st.markdown('<span class="badge-buy">🟢 شراء قوي</span>', unsafe_allow_html=True)
    st.write(f"**دخول:** {price:.2f} | **ستوب:** {price-5:.2f} | **هدف سكالبينغ:** {price+3:.2f} | **هدف سوينج:** {price+12:.2f}")
    st.write(f"**يلتغي الشراء إذا:** أغلقت شمعة 1H تحت {price-5:.2f}")
elif score>=3:
    st.markdown('<span class="badge-wait">🟡 متوسط - لوت صغير</span>', unsafe_allow_html=True)
else:
    st.markdown('<span class="badge-wait">⚪ لا تدخل</span> &nbsp; استنى السعر يوصل لمنطقة طلب أو عرض', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)
st.caption("GOLD MIND V4.2 | قرارك هلأ بيحدد حسابك بعدين. إذا وصلت هدفك، اسحب أرباحك فوراً.") 
