import streamlit as st
import google.generativeai as genai
import os

# ==========================================
# CẤU HÌNH GIAO DIỆN
# ==========================================
st.set_page_config(page_title="CODESYS AI Expert", page_icon="⚙️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* Gradient Main Title */
    .main-title {
        background: linear-gradient(90deg, #d10000, #ff4b4b);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3rem;
        margin-bottom: 0rem;
    }

    /* Subtitle styling */
    .subtitle {
        color: #555555;
        font-size: 1.1rem;
        margin-bottom: 1.5rem;
    }

    /* Enhance text area */
    .stTextArea textarea {
        font-size: 1.1rem;
        line-height: 1.5;
        border-radius: 8px;
        border: 1px solid #cccccc;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.05);
        transition: all 0.2s ease-in-out;
    }
    .stTextArea textarea:focus {
        border-color: #d10000;
        box-shadow: 0 0 5px rgba(209,0,0,0.3);
    }

    /* Custom button styling */
    .stButton > button {
        border-radius: 8px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton > button[data-baseweb="button"] {
        background-color: #d10000;
        color: white;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(209,0,0,0.3);
    }

    /* Output Card */
    .output-card {
        background-color: #ffffff;
        padding: 25px;
        border-radius: 12px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-top: 10px;
    }

    /* Header Container */
    .header-container {
        padding-bottom: 1.5rem;
        border-bottom: 2px solid #f0f2f6;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header-container">
    <h1 class='main-title'>⚙️ CODESYS AI Expert & Tutor</h1>
    <p class='subtitle'>Trợ lý AI chuyên sâu thiết kế phần mềm, viết code <b>Structured Text (ST)</b> và hướng dẫn thao tác trực tiếp trên nền tảng <b>CODESYS V3.5</b>.</p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# LẤY API KEY NGẦM TỪ STREAMLIT SECRETS
# ==========================================
try:
    default_api_key = st.secrets["GEMINI_API_KEY"]
except KeyError:
    default_api_key = ""

# ==========================================
# SIDEBAR: CẤU HÌNH
# ==========================================
with st.sidebar:
    if os.path.exists("images/rkv_logo.png"):
        st.image("images/rkv_logo.png", use_container_width=True)
    
    st.markdown("### 🔑 API Key Configuration")
    if default_api_key:
        api_key = default_api_key
        st.success("✅ API Key configured securely from secrets.")
    else:
        st.warning("⚠️ API Key not found in secrets.toml.")
        api_key = st.text_input("Enter your Gemini API Key:", type="password")
        if not api_key:
            st.info("Get a free API key at [Google AI Studio](https://aistudio.google.com/).")

    st.markdown("---")

    st.markdown("### 🛠️ Architecture Options")
    pou_type = st.selectbox(
        "Which block should AI prioritize?",
        ["Tự động quyết định (Khuyên dùng)", "Function Block (FB)", "Function (FC)", "Program (PRG)"],
        help="Select the structural element in CODESYS for your logic."
    )
    
    st.markdown("---")
    st.markdown("### ℹ️ How to use")
    st.markdown("""
    1. Enter a detailed prompt describing your PLC logic.
    2. Click **PHÂN TÍCH & XUẤT CODE**.
    3. Follow the AI's step-by-step guidance in CODESYS.
    """)

    st.markdown("<div style='text-align: center; color: #888888; font-size: 13px; margin-top: 50px;'>© Bản quyền thuộc về Riken Việt</div>", unsafe_allow_html=True)

# ==========================================
# MAIN AREA
# ==========================================
col1, col2 = st.columns([1.2, 1.8], gap="large")

with col1:
    st.subheader("📝 Yêu cầu bài toán")
    user_prompt = st.text_area(
        "Mô tả chi tiết chức năng bạn muốn lập trình:",
        height=300,
        placeholder="Ví dụ:\nHãy hướng dẫn tôi lập trình một bộ đếm sản phẩm chạy trên băng tải.\n- Sensor: X_Product.\n- Yêu cầu: Đếm số lượng, đếm đến 10 thì bật đèn Y_Full trong 3 giây rồi tự reset bộ đếm."
    )
    
    generate_btn = st.button("🚀 PHÂN TÍCH & XUẤT CODE", type="primary", use_container_width=True)

with col2:
    st.subheader("💡 Giải pháp & Hướng dẫn (CODESYS V3.5)")
    
    if generate_btn:
        if not api_key:
            st.error("⚠️ Hệ thống chưa được cấu hình API Key. Vui lòng thiết lập key ở thanh Sidebar!")
        elif not user_prompt:
            st.warning("⚠️ Vui lòng nhập mô tả bài toán!")
        else:
            with st.status("🧠 Đang thiết kế giải pháp...", expanded=True) as status:
                try:
                    st.write("Đang kết nối tới AI Model...")
                    # Dùng flash để đảm bảo tốc độ cao
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    
                    st.write("Đang trích xuất tài liệu hướng dẫn CODESYS...")
                    # Prompt Engineering CẤP ĐỘ GIA SƯ (TUTOR) CHO CODESYS
                    system_prompt = f"""
                    Bạn là một Chuyên gia Kỹ thuật Phần mềm Tự động hóa (Senior Automation Architect) và là Giảng viên đào tạo CODESYS V3.5.
                    
                    Người dùng muốn giải quyết bài toán sau: '{user_prompt}'
                    Loại POU ưu tiên: {pou_type}.
                    
                    Hãy xuất kết quả theo ĐÚNG 5 PHẦN sau, trình bày cực kỳ dễ hiểu, từng bước một:
                    
                    ### 1. 🖱️ Hướng dẫn thao tác trên phần mềm (GUI Step-by-step)
                    - Hướng dẫn người dùng MỞ PHẦN MỀM CODESYS và click chuột vào đâu để tạo khối code này.
                    - Cụ thể: Click chuột phải vào 'Application' -> Chọn 'Add Object' -> 'POU'...
                    - Đặt tên khối là gì? Chọn Type là gì (Program/FB/FC)? Chọn Implementation Language là gì (Structured Text - ST)?
                    
                    ### 2. 🧠 Phân tích Thuật toán
                    - Giải thích ngắn gọn cách tiếp cận bài toán.
                    - Cần dùng các block chuẩn nào (như TON, CTU, R_TRIG từ Standard.lib)?
                    
                    ### 3. 📋 Khai báo biến (Declaration Part)
                    - Cung cấp đoạn text khai báo biến để người dùng COPY và PASTE thẳng vào KHUNG PHÍA TRÊN của POU trong CODESYS.
                    - Dùng đúng chuẩn: VAR_INPUT, VAR_OUTPUT, VAR...
                    
                    ### 4. 💻 Mã nguồn ST (Implementation Part)
                    - Cung cấp mã nguồn Structured Text để COPY và PASTE vào KHUNG PHÍA DƯỚI của POU.
                    - Chú ý: Cú pháp CODESYS yêu cầu gọi biến instance của Timer/Counter đúng chuẩn (VD: T1(IN:= , PT:= ); ).
                    - Comment giải thích chi tiết trong code.
                    
                    ### 5. ⚙️ Cấu hình chạy thực tế (Calling & Task Configuration)
                    - Hướng dẫn cách gọi khối này trong chương trình chính (thường là PLC_PRG).
                    - Nhắc nhở người dùng kiểm tra 'Task Configuration' -> 'MainTask' xem đã có PLC_PRG trong đó chưa để code được quét (Cyclic).
                    """
                    
                    response = model.generate_content(system_prompt)
                    status.update(label="✅ Đã hoàn tất bản thiết kế và hướng dẫn!", state="complete", expanded=False)

                    # Wrap output securely
                    st.markdown('<div class="output-card">', unsafe_allow_html=True)
                    st.markdown(response.text)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                except Exception as e:
                    status.update(label="❌ Lỗi hệ thống", state="error", expanded=True)
                    st.error(f"Đã xảy ra lỗi: {e}")
    else:
        st.info("👈 Nhập yêu cầu bên trái và nhấn nút **PHÂN TÍCH & XUẤT CODE**.")
        st.markdown("""
        <div style="padding: 20px; background-color: #f9f9f9; border-radius: 8px; border: 1px dashed #cccccc;">
            <h4 style="color: #555555; text-align: center;">Chưa có dữ liệu</h4>
            <p style="color: #777777; text-align: center;">Hệ thống sẽ hướng dẫn bạn từng cú click chuột trên CODESYS và xuất mã nguồn chuẩn tại đây.</p>
        </div>
        """, unsafe_allow_html=True)
