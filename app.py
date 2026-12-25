import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from model import check_derivative

# Hàm kiểm tra tính hợp lệ cho cả đề bài f(x) và bài làm f'(x)
def kiem_tra_bieu_thuc(input_str, ten_o="Đề bài"):
    # 1. Bắt lỗi viết hoa chữ X (VD: 3x^2+6X hoặc 6X+6)
    if "X" in input_str:
        return False, f"⚠️ {ten_o} có chứa chữ 'X' viết hoa. Hệ thống chỉ nhận biến 'x' viết thường, vui lòng kiểm tra lại!"

    clean_str = input_str.replace("^", "**")
    transformations = standard_transformations + (implicit_multiplication_application,)

    # 2. Bắt lỗi sai cú pháp toán học (dư dấu, thiếu ngoặc...)
    try:
        expr = parse_expr(clean_str, transformations=transformations)
    except Exception:
        return False, f"⚠️ {ten_o} sai cú pháp toán học (dư dấu phép tính hoặc thiếu ngoặc). Vui lòng kiểm tra lại!"

    # 3. Bắt lỗi nhập biến lạ (chỉ cho phép biến x hoặc hằng số)
    x = sp.Symbol('x')
    cac_bien = expr.free_symbols
    if not cac_bien.issubset({x}):
        bien_la = [str(b) for b in cac_bien if b != x]
        return False, f"⚠️ {ten_o} chứa ký tự/biến không hợp lệ ({', '.join(bien_la)}). Vui lòng kiểm tra lại với biến x!"

    # 4. Bắt lỗi gõ sai tên hàm (VD: sinn(x), coss(x))
    ham_cho_phep = {sp.sin, sp.cos, sp.tan, sp.cot, sp.log, sp.exp, sp.sqrt, sp.asin, sp.acos, sp.atan}
    for func in expr.atoms(sp.Function):
        if type(func) not in ham_cho_phep:
            return False, f"⚠️ {ten_o} có tên hàm '{func.func}' không đúng cú pháp. Vui lòng kiểm tra lại!"

    return True, expr

# Chuyển biểu thức SymPy sang LaTeX đẹp, giữ dạng tự nhiên giống học sinh viết
def sang_latex(expr):
    return sp.latex(expr, ln_notation=True)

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
    * **Logarit:** `ln(x)` hoặc `log(x, 6)` (cơ số `6`)
    * **Hàm mũ:** `exp(x)` hoặc `3^(2x+1)`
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
        # 1. Kiểm tra cú pháp ô đề bài f(x)
        de_hop_le, expr_de = kiem_tra_bieu_thuc(expression, "Đề bài hàm số f(x)")
        if not de_hop_le:
            st.warning(expr_de)
            st.stop()

        # 2. Kiểm tra cú pháp ô bài làm f'(x)
        bai_hop_le, expr_bai = kiem_tra_bieu_thuc(student_answer, "Bài làm đạo hàm f'(x)")
        if not bai_hop_le:
            st.warning(expr_bai)
            st.stop()

        # 3. Cả hai ô đều đúng cú pháp -> Tiến hành chấm bài và phân loại lỗi
        result = check_derivative(expression, student_answer)
        x = sp.Symbol('x')
        # Giữ nguyên dạng đạo hàm trực tiếp (không simplify) để khớp cách viết của học sinh
        expr_dung = sp.diff(expr_de, x)

        st.markdown("---")
        st.write("### 2. Kết quả phân tích và phản hồi")

        # Trường hợp 1: Đáp án đúng
        if result['correct']:
            st.success(f"✅ **{result['message']}**")
            st.write("**Đáp án của em:**")
            st.latex(sang_latex(expr_bai))
            st.write("**Đáp án tham chiếu:**")
            st.latex(sang_latex(expr_dung))
            st.balloons() # Hiệu ứng chúc mừng nhẹ

        # Trường hợp 2: Đáp án sai
        else:
            st.error(f"❌ **{result['message']}**")

            # Hiển thị thông tin phân loại lỗi nổi bật
            st.warning(f"🔎 **Phân loại lỗi phát hiện được:** {result['error_type']}")

            # So sánh bài làm và đáp án đúng
            res_col1, res_col2 = st.columns(2)
            with res_col1:
                st.info("**Bài làm của em:**")
                st.latex(sang_latex(expr_bai))
            with res_col2:
                if result['correct_answer'] is not None:
                    st.success("**Đáp án đúng tham chiếu:**")
                    st.latex(sang_latex(expr_dung))
                else:
                    st.error("**Đáp án đúng tham chiếu:**\n\nKhông thể tính do lỗi cú pháp")
