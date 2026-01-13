from flask import Flask, render_template, request, jsonify, send_file
import os
import openpyxl
from datetime import datetime
import json
import requests

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 限制上传文件大小为16MB

# 确保上传文件夹存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('output', exist_ok=True)

# 大模型API配置（可以根据需要修改）
AI_API_CONFIG = {
    'api_url': 'https://api.deepseek.com/v1/chat/completions',  # 可替换为其他API地址
    'api_key': 'sk-89a2ab41326948e6a7fdaebfed149a96',  # 请设置你的API密钥
    'model': 'deepseek-chat'  # 可修改为其他模型
}

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """处理Excel文件上传"""
    if 'file' not in request.files:
        return jsonify({'error': '没有文件上传'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        return jsonify({'error': '只支持Excel文件(.xlsx, .xls)'}), 400
    
    try:
        # 保存上传的文件
        filename = f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # 解析Excel
        data = parse_excel(filepath)
        
        # 生成Markdown
        markdown_path = generate_markdown(data)
        
        return jsonify({
            'success': True,
            'data': data,
            'markdown_path': markdown_path,
            'total_reviews': len(data)
        })
    
    except Exception as e:
        return jsonify({'error': f'处理文件时出错: {str(e)}'}), 500

def parse_excel(filepath):
    """解析Excel文件，提取星级、内容、翻译"""
    wb = openpyxl.load_workbook(filepath)
    ws = wb.active
    
    data = []
    headers = []
    
    # 读取表头
    for cell in ws[1]:
        headers.append(cell.value)
    
    # 查找需要的列索引
    rating_col = None
    content_col = None
    translation_col = None
    
    for idx, header in enumerate(headers):
        if header and '星' in str(header).lower() or 'rating' in str(header).lower() or 'star' in str(header).lower():
            rating_col = idx
        elif header and ('内容' in str(header) or 'content' in str(header).lower() or 'review' in str(header).lower()) and '翻译' not in str(header):
            content_col = idx
        elif header and ('翻译' in str(header) or 'translation' in str(header).lower()):
            translation_col = idx
    
    # 读取数据行
    for row in ws.iter_rows(min_row=2, values_only=True):
        review = {}
        
        if rating_col is not None:
            rating = row[rating_col]
            # 处理星级数据（可能是数字或文本）
            if isinstance(rating, str):
                # 提取数字
                import re
                numbers = re.findall(r'\d+', rating)
                review['rating'] = int(numbers[0]) if numbers else 0
            elif isinstance(rating, (int, float)):
                review['rating'] = int(rating)
            else:
                review['rating'] = 0
        else:
            review['rating'] = 0
        
        if content_col is not None:
            review['content'] = str(row[content_col]) if row[content_col] else ''
        else:
            review['content'] = ''
        
        if translation_col is not None:
            review['translation'] = str(row[translation_col]) if row[translation_col] else ''
        else:
            review['translation'] = ''
        
        # 只添加有内容的评论
        if review['content'] or review['translation']:
            data.append(review)
    
    return data

def generate_markdown(data):
    """生成Markdown文件"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    markdown_filename = f'reviews_{timestamp}.md'
    markdown_path = os.path.join('output', markdown_filename)
    
    with open(markdown_path, 'w', encoding='utf-8') as f:
        f.write('# 产品评论分析\n\n')
        f.write(f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n\n')
        f.write(f'总评论数: {len(data)}\n\n')
        f.write('---\n\n')
        
        # 按星级分组
        for rating in [5, 4, 3, 2, 1]:
            reviews = [r for r in data if r['rating'] == rating]
            if reviews:
                f.write(f'## {rating}星评论 ({len(reviews)}条)\n\n')
                for idx, review in enumerate(reviews, 1):
                    f.write(f'### 评论 {idx}\n\n')
                    if review['content']:
                        f.write(f'**原文:** {review["content"]}\n\n')
                    if review['translation']:
                        f.write(f'**翻译:** {review["translation"]}\n\n')
                    f.write('---\n\n')
    
    return markdown_path

@app.route('/analyze', methods=['POST'])
def analyze_reviews():
    """调用大模型分析评论"""
    try:
        data = request.json
        reviews = data.get('reviews', [])
        
        if not reviews:
            return jsonify({'error': '没有评论数据'}), 400
        
        # 分析5星好评
        five_star_reviews = [r for r in reviews if r['rating'] == 5]
        five_star_summary = analyze_with_ai(five_star_reviews, '5星好评')
        
        # 分析1-2星差评
        low_star_reviews = [r for r in reviews if r['rating'] in [1, 2]]
        low_star_summary = analyze_with_ai(low_star_reviews, '1-2星差评')
        
        # 分析产品痛点
        pain_points = analyze_pain_points(five_star_summary, low_star_summary)
        
        return jsonify({
            'success': True,
            'five_star_summary': five_star_summary,
            'low_star_summary': low_star_summary,
            'pain_points': pain_points
        })
    
    except Exception as e:
        return jsonify({'error': f'分析时出错: {str(e)}'}), 500

def analyze_with_ai(reviews, review_type):
    """使用AI分析评论"""
    if not reviews:
        return f"暂无{review_type}数据"
    
    # 准备评论文本
    review_texts = []
    for review in reviews[:50]:  # 限制数量避免超出token限制
        text = review.get('translation') or review.get('content', '')
        if text:
            review_texts.append(text)
    
    if not review_texts:
        return f"暂无{review_type}有效内容"
    
    prompt = f"""请分析以下{review_type}的主要内容，总结用户最关心的几个方面：

{chr(10).join([f"{i+1}. {text}" for i, text in enumerate(review_texts)])}

请用简洁的要点形式总结，列出3-5个主要方面。"""
    
    try:
        # 调用AI API
        response = requests.post(
            AI_API_CONFIG['api_url'],
            headers={
                'Authorization': f"Bearer {AI_API_CONFIG['api_key']}",
                'Content-Type': 'application/json'
            },
            json={
                'model': AI_API_CONFIG['model'],
                'messages': [
                    {'role': 'system', 'content': '你是一个专业的产品评论分析师。'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.7,
                'max_tokens': 800
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"API调用失败（状态码: {response.status_code}）。如果尚未配置API密钥，请在app.py中设置AI_API_CONFIG。"
    
    except Exception as e:
        return f"AI分析出错: {str(e)}\n\n提示：请检查API配置是否正确。"

def analyze_pain_points(five_star_summary, low_star_summary):
    """基于好评和差评分析产品痛点"""
    prompt = f"""基于以下产品评论分析：

5星好评总结：
{five_star_summary}

1-2星差评总结：
{low_star_summary}

请分析产品的主要痛点问题，并给出改进建议。请用以下格式回答：
1. 痛点1：[描述]
2. 痛点2：[描述]
...

每个痛点后面简要说明改进建议。"""
    
    try:
        response = requests.post(
            AI_API_CONFIG['api_url'],
            headers={
                'Authorization': f"Bearer {AI_API_CONFIG['api_key']}",
                'Content-Type': 'application/json'
            },
            json={
                'model': AI_API_CONFIG['model'],
                'messages': [
                    {'role': 'system', 'content': '你是一个专业的产品分析师，擅长从用户评论中发现产品问题和改进机会。'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.7,
                'max_tokens': 1000
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"API调用失败（状态码: {response.status_code}）"
    
    except Exception as e:
        return f"痛点分析出错: {str(e)}"

@app.route('/config', methods=['GET', 'POST'])
def config():
    """API配置页面"""
    if request.method == 'POST':
        data = request.json
        AI_API_CONFIG['api_url'] = data.get('api_url', AI_API_CONFIG['api_url'])
        AI_API_CONFIG['api_key'] = data.get('api_key', AI_API_CONFIG['api_key'])
        AI_API_CONFIG['model'] = data.get('model', AI_API_CONFIG['model'])
        return jsonify({'success': True, 'message': 'API配置已更新'})
    else:
        return jsonify({
            'api_url': AI_API_CONFIG['api_url'],
            'api_key': '***' if AI_API_CONFIG['api_key'] != 'your-api-key-here' else '',
            'model': AI_API_CONFIG['model']
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
