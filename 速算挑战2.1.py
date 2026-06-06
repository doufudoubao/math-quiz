import random
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 注册中文字体
try:
    pdfmetrics.registerFont(TTFont('SimSun', 'SimSun.ttc'))
    pdfmetrics.registerFont(TTFont('SimHei', 'SimHei.ttf'))
except:
    pass

# ========== 页面设置 ==========
page_width, page_height = landscape(A4)        # A4 横排 297×210mm
left_margin = 1.5 * cm
right_margin = 1.0 * cm
top_margin = 1.0 * cm
bottom_margin = 1.0 * cm

available_width = page_width - left_margin - right_margin
available_height = page_height - top_margin - bottom_margin

# 左右分区：题目 75% | 答案 25%
question_area_width = available_width * 0.75
answer_area_width = available_width * 0.25
table_height = available_height * 0.97


def generate_question():
    """生成一道 30 以内加减法题，返回 (题目文本, 答案文本)。"""
    include_zero = random.choice([False] * 19 + [True])

    if include_zero:
        zero_pos = random.randint(0, 2)
        if zero_pos == 0:
            a, b, op = 0, random.randint(1, 30), '+'
            result = b
        elif zero_pos == 1:
            a, b, op = random.randint(1, 30), 0, '+'
            result = a
        else:
            a, b, op = random.randint(1, 30), 0, '-'
            result = a
    else:
        op = random.choice(['+', '-'])
        if op == '+':
            c = random.randint(1, 30)
            a = random.randint(1, c)
            b = c - a
            if b == 0:
                b = 1
                a = c - b
        else:
            a = random.randint(2, 30)
            b = random.randint(1, a - 1)
            c = a - b
        result = c

    if result > 30 or result == 0:
        return generate_question()

    if random.choice([0, 1]) == 1:
        blank_pos = random.randint(0, 2)
        if blank_pos == 0:
            return f"(    ){op}{b}={result}", str(a)
        elif blank_pos == 1:
            return f"{a}{op}(    )={result}", str(b)
        else:
            return f"{a}{op}{b}=(    )", str(result)

    return f"{a}{op}{b}=", str(result)


def generate_all_questions(total=250):
    questions, answers = [], []
    for _ in range(total):
        q, a = generate_question()
        questions.append(q)
        answers.append(a)
    return questions, answers


def build_page(questions, answers, styles):
    """构建一页内容（50 题，5列×10行 + 右侧答案）。"""
    q_data = []
    for r in range(10):
        row = []
        for c in range(5):
            idx = r * 5 + c
            row.append(Paragraph(questions[idx], styles['question']))
        q_data.append(row)

    q_table = Table(
        q_data,
        colWidths=[question_area_width / 5] * 5,
        rowHeights=[table_height / 10] * 10
    )
    q_table.setStyle(TableStyle([
        ('VALIGN',   (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN',    (0, 0), (-1, -1), 'LEFT'),
        ('LEFTPADDING',   (0, 0), (-1, -1), 4),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 4),
        ('TOPPADDING',    (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))

    a_data = []
    for r in range(10):
        row = []
        for c in range(5):
            idx = r * 5 + c
            row.append(Paragraph(answers[idx], styles['answer']))
        a_data.append(row)

    a_table = Table(
        a_data,
        colWidths=[answer_area_width / 5] * 5,
        rowHeights=[table_height / 10] * 10
    )
    a_table.setStyle(TableStyle([
        ('VALIGN',   (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN',    (0, 0), (-1, -1), 'CENTER'),
        ('LEFTPADDING',   (0, 0), (-1, -1), 1),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 1),
        ('TOPPADDING',    (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    main_table = Table(
        [[q_table, a_table]],
        colWidths=[question_area_width, answer_area_width]
    )
    main_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING',  (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING',    (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    return main_table


def create_pdf():
    doc = SimpleDocTemplate(
        r"D:\Github\kaifa\速算挑战2.1.pdf",
        pagesize=landscape(A4),
        leftMargin=left_margin,
        rightMargin=right_margin,
        topMargin=top_margin,
        bottomMargin=bottom_margin
    )

    base_styles = getSampleStyleSheet()
    styles = {
        'question': ParagraphStyle(
            'QuestionStyle', parent=base_styles['Normal'],
            fontSize=14, fontName='SimHei', alignment=TA_LEFT, leading=18
        ),
        'answer': ParagraphStyle(
            'AnswerStyle', parent=base_styles['Normal'],
            fontSize=9, fontName='SimSun', alignment=TA_CENTER, leading=12
        ),
    }

    all_q, all_a = generate_all_questions(250)
    per_page = 50

    story = []
    for page_num in range(5):
        start = page_num * per_page
        end = start + per_page
        page = build_page(all_q[start:end], all_a[start:end], styles)
        story.append(page)
        if page_num < 4:
            story.append(PageBreak())

    doc.build(story)


if __name__ == "__main__":
    create_pdf()
    print("PDF 生成完成！")
