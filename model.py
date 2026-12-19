
import sympy as sp
import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor
)

# ==========================================
# 1. KHAI BAO BIEN VA CAC HAM TOAN HOC
# ==========================================

x = sp.Symbol('x')

LOCAL_DICT = {
    'x': x,
    'sin': sp.sin,
    'cos': sp.cos,
    'tan': sp.tan,
    'sqrt': sp.sqrt,
    'log': sp.log,
    'ln': sp.log,
    'exp': sp.exp,
    'pi': sp.pi
}

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor
)


# ==========================================
# 2. CHUAN HOA BIEU THUC
# ==========================================

def normalize_expression(expression):

    expression = str(expression).strip()

    expression = expression.replace('−', '-')
    expression = expression.replace('×', '*')
    expression = expression.replace('÷', '/')
    expression = expression.replace('π', 'pi')

    return expression


# ==========================================
# 3. DOC BIEU THUC TOAN HOC
# ==========================================

def parse_expression(expression):

    expression = normalize_expression(expression)

    return parse_expr(
        expression,
        local_dict=LOCAL_DICT,
        transformations=TRANSFORMATIONS,
        evaluate=True
    )


# ==========================================
# 4. DINH DANG KET QUA DE DOC
# ==========================================

def format_answer(expression):

    result = sp.sstr(expression)

    # Chuyen luy thua thanh ky hieu ^
    result = result.replace('**', '^')

    # Bo dau nhan de hien thi gon gang
    result = result.replace('*', '')

    return result


# ==========================================
# 5. TINH DAO HAM
# ==========================================

def calculate_derivative(expression):

    try:

        f = parse_expression(expression)

        result = sp.diff(f, x)

        return {
            'success': True,
            'derivative': result,
            'display': format_answer(result),
            'message': 'Tính đạo hàm thành công!'
        }

    except Exception as e:

        return {
            'success': False,
            'derivative': None,
            'display': None,
            'message': 'Không đọc được biểu thức: ' + str(e)
        }


# # ========================================================
# 6. NHAN DIEN LOI BANG RULE-BASED (NANG CAP)
# ========================================================

def detect_error(function, correct, student):
    # 1. Kiểm tra sai dấu toàn bộ biểu thức
    if sp.simplify(correct + student) == 0:
        return 'Sai dấu (Ngược dấu toàn bộ biểu thức)'

    # 2. Kiểm tra sai hệ số toàn bộ biểu thức
    try:
        if correct != 0:
            ratio = sp.simplify(student / correct)
            if not ratio.has(x) and ratio != 1:
                if ratio == -1:
                    return 'Sai dấu'
                return 'Sai hệ số (Thiếu hoặc thừa hệ số nhân)'
    except Exception:
        pass

    # 3. Tách từng số hạng để bắt lỗi chi tiết (VD: 12x^3 + 6x viết thành 12x^3 + 6)
    correct_terms = sp.Add.make_args(sp.expand(correct))
    student_terms = sp.Add.make_args(sp.expand(student))
    
    # Lọc ra các số hạng bị sai (có ở đáp án đúng nhưng không có ở bài làm và ngược lại)
    diff_correct = [t for t in correct_terms if t not in student_terms]
    diff_student = [t for t in student_terms if t not in correct_terms]

    if len(diff_correct) == 1 and len(diff_student) == 1:
        c_term = diff_correct[0]
        s_term = diff_student[0]
        
        # Trường hợp đúng có chứa x nhưng học sinh làm mất x (VD: 6x viết thành 6)
        if c_term.has(x) and not s_term.has(x):
            return 'Sai công thức đạo hàm đa thức (Quên giữ lại biến x hoặc hạ sai bậc số mũ)'
        
        # Trường hợp ngược dấu ở một số hạng
        if sp.simplify(c_term + s_term) == 0:
            return 'Sai dấu ở một số hạng trong biểu thức'
            
        # Trường hợp sai hệ số ở một số hạng (VD: 6x viết thành 3x)
        try:
            term_ratio = sp.simplify(s_term / c_term)
            if not term_ratio.has(x):
                return 'Sai hệ số ở một số hạng (Nhân sai hệ số khi hạ bậc)'
        except Exception:
            pass

    # 4. Kiểm tra lỗi quên nhân đạo hàm hàm hợp (u') với hàm lượng giác, căn, mũ
    if function.has(sp.sin, sp.cos, sp.tan, sp.sqrt, sp.exp, sp.log):
        return 'Sai công thức đạo hàm hoặc thiếu bước nhân đạo hàm hàm hợp (u\')'

    # 5. Trường hợp tổng quát
    return 'Sai công thức đạo hàm hoặc biến đổi đại số chưa chính xác'


# ==========================================
# 7. KIEM TRA DAP AN HOC SINH
# ==========================================

def check_derivative(expression, student_answer):

    try:

        # Doc ham so cua de bai
        f = parse_expression(expression)

        # Tinh dao ham chinh xac
        correct_answer = sp.diff(f, x)

        # Doc dap an hoc sinh
        student_result = parse_expression(student_answer)

        # So sanh hai bieu thuc
        difference = sp.trigsimp(
            sp.simplify(correct_answer - student_result)
        )

        # Dinh dang dap an
        correct_display = format_answer(correct_answer)

        student_display = format_answer(student_result)

        # Neu dap an dung
        if difference == 0:

            return {
                'correct': True,
                'error_type': None,
                'student_answer': student_display,
                'correct_answer': correct_display,
                'message': 'Chính xác! Em đã tính đúng đạo hàm.'
            }

        # Neu dap an sai
        error_type = detect_error(
            f,
            correct_answer,
            student_result
        )

        return {
            'correct': False,
            'error_type': error_type,
            'student_answer': student_display,
            'correct_answer': correct_display,
            'message': 'Đáp án chưa chính xác. Hãy kiểm tra lại!'
        }

    except Exception as e:

        return {
            'correct': False,
            'error_type': 'Sai cú pháp',
            'student_answer': student_answer,
            'correct_answer': None,
            'message': 'Biểu thức không hợp lệ: ' + str(e)
        }


# ==========================================
# 8. CHUONG TRINH KIEM TRA NHIEU BAI TOAN
# ==========================================

if __name__ == '__main__':

    print("=" * 50)
    print("HE THONG AI HO TRO HOC SINH HOC TOAN")
    print("CHU DE: KIEM TRA DAO HAM")
    print("=" * 50)

    while True:

        print("\nNHAP BAI TOAN MOI")
        print("(Nhap q de ket thuc chuong trinh)")

        # Giao vien nhap de bai
        expression = input("\nNhap ham so f(x) = ").strip()

        if expression.lower() == 'q':
            print("Da ket thuc chuong trinh!")
            break

        # Kiem tra ham so
        calculation = calculate_derivative(expression)

        if not calculation['success']:
            print("Khong doc duoc ham so!")
            print(calculation['message'])
            continue

        # Hien thi de bai
        print("\nDE BAI: Tinh dao ham cua:")
        print("f(x) =", format_answer(parse_expression(expression)))

        # Hoc sinh nhap dap an
        student_answer = input("\nHoc sinh nhap f'(x) = ").strip()

        # Kiem tra dap an
        result = check_derivative(
            expression,
            student_answer
        )

        print("\n========== KET QUA ==========")

        print("Dap an hoc sinh:", result['student_answer'])

        if result['correct']:

            print("KET QUA: DUNG")
            print(result['message'])

        else:

            print("KET QUA: SAI")
            print("Loai loi:", result['error_type'])
            print("Dap an dung:", result['correct_answer'])
            print(result['message'])

        print("=" * 50)
        print("San sang kiem tra bai toan tiep  theo!")
