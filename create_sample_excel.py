import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

# 创建工作簿
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Reviews"

# 设置表头
headers = ['星级', '内容', '内容翻译']
ws.append(headers)

# 设置表头样式
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF")
for cell in ws[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")

# 示例数据
sample_data = [
    [5, "Excellent product! Very satisfied with the quality.", "优秀的产品！对质量非常满意。"],
    [5, "Fast delivery and great packaging.", "送货速度快，包装很好。"],
    [5, "Works perfectly as described. Highly recommend!", "完全如描述所述。强烈推荐！"],
    [4, "Good product but a bit pricey.", "好产品，但有点贵。"],
    [4, "Nice quality, arrived on time.", "质量不错，按时到达。"],
    [3, "It's okay, meets basic expectations.", "还可以，满足基本期望。"],
    [3, "Average quality for the price.", "价格一般的质量。"],
    [2, "Not as described, disappointed.", "与描述不符，失望。"],
    [2, "Poor quality, broke after one week.", "质量差，一周后就坏了。"],
    [1, "Terrible! Don't waste your money.", "糟糕！不要浪费你的钱。"],
    [1, "Worst purchase ever, complete junk.", "有史以来最糟糕的购买，完全是垃圾。"],
    [5, "Amazing value! Better than expected.", "惊人的价值！比预期的好。"],
    [5, "Love it! My family is very happy with it.", "喜欢它！我的家人对它非常满意。"],
    [4, "Good but shipping took too long.", "好，但运输时间太长了。"],
    [2, "Broke within days of use.", "使用几天内就坏了。"],
]

# 添加数据
for row_data in sample_data:
    ws.append(row_data)

# 调整列宽
ws.column_dimensions['A'].width = 8
ws.column_dimensions['B'].width = 50
ws.column_dimensions['C'].width = 50

# 保存文件
wb.save('reviews-test.xlsx')
print("示例Excel文件创建成功：reviews-test.xlsx")
