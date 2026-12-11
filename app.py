import streamlit as st
from model import check_derivative

# Cấu hình tiêu đề và biểu tượng trang web
st.set_page_config(
    page_title="Hệ thống AI Hỗ trợ Giải Toán",
    page_icon="🧮",
    layout="centered"
)

# Phần tiêu đề chính
st.title("🧮 HỆ THỐNG AI HỖ TRỢ HỌC TOÁN")
st.subheader("Chủ đề: Kiểm tra đạo hàm và nhận diện lỗi sai")
st.markdown("---")

# Thanh hướng dẫn nhập cú pháp bên trái (Sidebar)
with st.sidebar:
    st.header("📌 Hướng dẫn nhập cú pháp")
    st.markdown("""
    * **Lũy thừa:** Dùng `^` hoặc `**` (VD: `2x^5 + 3x^2`)
    * **Nhân:** Viết liền hoặc dùng `*` (VD: `4x` hoặc `4*x`)
    * **Hàm lượng giác:** `sin(x)`, `cos(x)`, `tan(x)`
    * **Căn bậc hai:** `sqrt(x)`
    * **Logarit:** `ln(x)` hoặc `log(x)`
    * **Hàm mũ:** `exp(x)`
    """)
    st.info("💡 **Ví dụ thử nghiệm:**\n\nHàm số: `2sin(2x) + 4x`\n\nĐáp án sai: `4cos(x) + 4`")

# Khu vực nhập liệu chính
st.write("### 1. Nhập đề bài và bài làm của em")
col1, col2 = st.columns(2)

with col1:
    expression = st.text_input(
        "Nhập hàm số f(x):", 
        placeholder="Ví dụ: 2sin(2x) + 4x"
    )

with col2:
    student_answer = st.text_input(
        "Nhập đạo hàm f'(x) của em:", 
        placeholder="Ví dụ: 4cos(2x) + 4"
    )

# Nút bấm kiểm tra
if st.button("🔍 Kiểm tra kết quả", type="primary", use_container_width=True):
    if not expression.strip() or not student_answer.strip():
        st.warning("⚠️ Vui lòng nhập đầy đủ cả hàm số f(x) và đáp án đạo hàm f'(x)!")
    else:
        # Gọi hàm xử lý từ file model.py của bạn
        result = check_derivative(expression, student_answer)
        
        st.markdown("---")
        st.write("### 2. Kết quả phân tích và phản hồi")
        
        # Trường hợp 1: Đáp án đúng
        if result['correct']:
            st.success(f"✅ **{result['message']}**")
            st.write(f"**Đáp án của em:** `{result['student_answer']}`")
            st.write(f"**Đáp án tham chiếu:** `{result['correct_answer']}`")
            st.balloons() # Hiệu ứng chúc mừng nhẹ
            
        # Trường hợp 2: Đáp án sai hoặc lỗi cú pháp
        else:
            st.error(f"❌ **{result['message']}**")
            
            # Hiển thị thông tin phân loại lỗi nổi bật
            st.warning(f"🔎 **Phân loại lỗi phát hiện được:** {result['error_type']}")
            
            # So sánh bài làm và đáp án đúng
            res_col1, res_col2 = st.columns(2)
            with res_col1:
                st.info(f"**Bài làm của em:**\n\n`{result['student_answer']}`")
            with res_col2:
                if result['correct_answer'] is not None:
                    st.success(f"**Đáp án đúng tham chiếu:**\n\n`{result['correct_answer']}`")
                else:
                    st.error("**Đáp án đúng tham chiếu:**\n\nKhông thể tính do lỗi cú pháp đề bài")
