import gzip
import os
import sqlite3
import streamlit as st

# 1. فك ضغط قاعدة البيانات تلقائياً على السيرفر عند أول تشغيل
if not os.path.exists("database.db") and os.path.exists("database.db.gz"):
  with gzip.open("database.db.gz", "rb") as f_in:
    with open("database.db", "wb") as f_out:
      f_out.write(f_in.read())

# 2. إعدادات الصفحة
st.set_page_config(
    page_title="نتيجة الثانوية العامة 2026",
    page_icon="🎓",
    layout="centered",
)

# 3. تنسيق التصميم بالألوان والخطوط (Custom CSS)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

    /* خلفية الصفحة العامة */
    html, body, [class*="css"], .stApp {
        font-family: 'Cairo', sans-serif !important;
        direction: rtl;
        text-align: right;
        background: linear-gradient(135deg, #f5ece1 0%, #e5d7c3 100%) !important;
        background-attachment: fixed !important;
    }

    /* إخفاء عناصر استريمليت الافتراضية */
    #MainMenu, footer, header {visibility: hidden;}

    /* ضبط العرض الرئيسي */
    .main .block-container {
        max-width: 850px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* مربع الهيدر الكحلي */
    .header-box {
        background-color: #1d2b3a;
        color: #ffffff;
        padding: 30px 20px;
        border-radius: 20px 20px 0 0;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .header-title {
        font-size: 32px;
        font-weight: 800;
        margin-bottom: 5px;
        color: #ffffff;
    }
    .header-sub {
        font-size: 14px;
        color: #cbd5e1;
        margin-bottom: 15px;
    }

    /* حقول الإدخال */
    div[data-baseweb="input"] {
        border-radius: 12px !important;
        border: 1px solid #e2e8f0 !important;
        background-color: #ffffff !important;
    }

    /* الأزرار العنابية */
    .stButton > button {
        width: 100%;
        background-color: #800f13 !important;
        color: white !important;
        font-weight: 700 !important;
        font-size: 16px !important;
        border-radius: 10px !important;
        padding: 10px 0 !important;
        border: none !important;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background-color: #5c0a0d !important;
        box-shadow: 0 4px 12px rgba(128, 15, 19, 0.3);
    }

    /* بانر التليجرام */
    .telegram-banner {
        background-color: #f7eedd;
        border: 1px dashed #c2a886;
        color: #1d2b3a;
        padding: 12px 20px;
        border-radius: 12px;
        text-align: center;
        font-size: 15px;
        font-weight: 700;
        margin: 20px 0 10px 0;
    }
    .telegram-banner a {
        color: #800f13 !important;
        text-decoration: underline;
        font-weight: 800;
        margin-right: 5px;
    }

    /* كروت النتيجة */
    .result-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 15px;
        padding: 18px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    .result-title {
        color: #64748b;
        font-size: 13px;
        font-weight: 600;
    }
    .result-val {
        color: #1e293b;
        font-size: 22px;
        font-weight: 800;
        margin-top: 4px;
    }
    .student-name-box {
        background-color: #ffffff;
        border-right: 5px solid #800f13;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        font-size: 20px;
        font-weight: 700;
        color: #1e293b;
        margin: 20px 0 15px 0;
    }
    </style>
""",
    unsafe_allow_html=True,
)

# 4. الهيدر الكحلي
st.markdown(
    """
    <div class="header-box">
        <div class="header-title">نتيجة الثانوية العامة 2026</div>
        <div class="header-sub">ابحث برقم الجلوس أو بالاسم للحصول على النتيجة فوراً</div>
    </div>
""",
    unsafe_allow_html=True,
)


# 5. دوال الاستعلام من قاعدة بيانات SQLite بوضع القراءة فقط
@st.cache_data(ttl=3600)
def search_by_seat(seat_num):
  conn = sqlite3.connect("file:database.db?mode=ro", uri=True)
  conn.row_factory = sqlite3.Row
  cursor = conn.cursor()
  cursor.execute(
      "SELECT * FROM students WHERE seating_no = ?", (str(seat_num),)
  )
  results = cursor.fetchall()
  conn.close()
  return [dict(row) for row in results]


@st.cache_data(ttl=3600)
def search_by_name(name):
  conn = sqlite3.connect("file:database.db?mode=ro", uri=True)
  conn.row_factory = sqlite3.Row
  cursor = conn.cursor()
  cursor.execute(
      "SELECT * FROM students WHERE arabic_name LIKE ? LIMIT 50",
      (f"%{name}%",),
  )
  results = cursor.fetchall()
  conn.close()
  return [dict(row) for row in results]


try:
  # 6. خيارات البحث (برقم الجلوس / بالاسم)
  col_seat, col_name = st.columns(2)

  with col_seat:
    st.markdown("##### 📍 البحث برقم الجلوس")
    with st.form("seat_form"):
      seat_num = st.text_input("رقم الجلوس:", placeholder="مثال: 2001974")
      btn_seat = st.form_submit_button("عرض النتيجة 🔍")

  with col_name:
    st.markdown("##### 👤 البحث بالاسم")
    with st.form("name_form"):
      student_name = st.text_input("الاسم:", placeholder="مثال: محمد عصام")
      btn_name = st.form_submit_button("بحث بالاسم 🔍")

  # 7. بانر قناة التليجرام
  st.markdown(
      """
        <div class="telegram-banner">
            📢 تابعنا على التليجرام لمعرفة جديد النتائج والخدمات: 
            <a href="https://t.me/Highschool0000" target="_blank">t.me/Highschool0000 ↗</a>
        </div>
    """,
      unsafe_allow_html=True,
  )

  # 8. منطق البحث والعرض
  results = None

  if btn_seat and seat_num.strip():
    results = search_by_seat(seat_num.strip())
  elif btn_name and student_name.strip():
    results = search_by_name(student_name.strip())

  if results is not None:
    if len(results) > 0:
      for row in results:
        st.markdown(
            f'<div class="student-name-box">👤 الطالب/ة:'
            f' {row.get("arabic_name", "")}</div>',
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns(3)
        with c1:
          st.markdown(
              f"""
                        <div class="result-card">
                            <div class="result-title">رقم الجلوس</div>
                            <div class="result-val">{row.get("seating_no", "-")}</div>
                        </div>
                    """,
              unsafe_allow_html=True,
          )
        with c2:
          st.markdown(
              f"""
                        <div class="result-card">
                            <div class="result-title">المجموع الكلي</div>
                            <div class="result-val">{row.get("total_degree", "-")}</div>
                        </div>
                    """,
              unsafe_allow_html=True,
          )
        with c3:
          st.markdown(
              f"""
                        <div class="result-card">
                            <div class="result-title">حالة الطالب</div>
                            <div class="result-val">{row.get("student_case_desc", "-")}</div>
                        </div>
                    """,
              unsafe_allow_html=True,
          )
        st.markdown("<br>", unsafe_allow_html=True)
    else:
      st.error("❌ لم يتم العثور على أي نتائج طابقت البيانات المكتوبة.")

except Exception as e:
  st.error(f"حدث خطأ أثناء البحث: {e}")