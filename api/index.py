from flask import Flask, render_template, request, jsonify
import openpyxl
from datetime import datetime
import json
import requests
import io
import os

app = Flask(__name__, template_folder='../templates')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# 大模型API配置（使用环境变量）
AI_API_CONFIG = {
    'api_url': os.getenv('AI_API_URL', 'https://api.openai.com/v1/chat/completions'),
    'api_key': os.getenv('AI_API_KEY', 'your-api-key-here'),
    'model': os.getenv('AI_MODEL', 'gpt-3.5-turbo')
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
        # 直接从内存解析Excel（不保存到磁盘）
        data = parse_excel_from_stream(file)
        
        # 生成Markdown内容（返回字符串而不是保存文件）
        markdown_content = generate_markdown_content(data)
        
        return jsonify({
            'success': True,
            'data': data,
            'markdown_content': markdown_content,
            'total_reviews': len(data)
        })
    
    except Exception as e:
        return jsonify({'error': f'处理文件时出错: {str(e)}'}), 500

def parse_excel_from_stream(file_stream):
    """从文件流解析Excel"""
    wb = openpyxl.load_workbook(file_stream)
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
        if header and ('星' in str(header).lower() or 'rating' in str(header).lower() or 'star' in str(header).lower()):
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
            # 处理星级数据
            if isinstance(rating, str):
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

def generate_markdown_content(data):
    """生成Markdown内容（返回字符串）"""
    lines = []
    lines.append('# 产品评论分析\n\n')
    lines.append(f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n\n')
    lines.append(f'总评论数: {len(data)}\n\n')
    lines.append('---\n\n')
    
    # 按星级分组
    for rating in [5, 4, 3, 2, 1]:
        reviews = [r for r in data if r['rating'] == rating]
        if reviews:
            lines.append(f'## {rating}星评论 ({len(reviews)}条)\n\n')
            for idx, review in enumerate(reviews, 1):
                lines.append(f'### 评论 {idx}\n\n')
                if review['content']:
                    lines.append(f'**原文:** {review["content"]}\n\n')
                if review['translation']:
                    lines.append(f'**翻译:** {review["translation"]}\n\n')
                lines.append('---\n\n')
    
    return ''.join(lines)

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
    for review in reviews[:50]:
        text = review.get('translation') or review.get('content', '')
        if text:
            review_texts.append(text)
    
    if not review_texts:
        return f"暂无{review_type}有效内容"
    
    prompt = f"""请分析以下{review_type}的主要内容，总结用户最关心的几个方面：

{chr(10).join([f"{i+1}. {text}" for i, text in enumerate(review_texts)])}

请用简洁的要点形式总结，列出3-5个主要方面。"""
    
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
            return f"API调用失败（状态码: {response.status_code}）。请在Vercel环境变量中配置AI_API_KEY。"
    
    except Exception as e:
        return f"AI分析出错: {str(e)}"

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
                    {'role': 'system', 'content': '你是一个专业的产品分析师。'},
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
    """API配置"""
    if request.method == 'POST':
        # Vercel上通过环境变量配置，运行时不可修改
        return jsonify({
            'success': False, 
            'message': 'Vercel部署时请在项目设置中配置环境变量：AI_API_URL, AI_API_KEY, AI_MODEL'
        })
    else:
        return jsonify({
            'api_url': AI_API_CONFIG['api_url'],
            'api_key': '***' if AI_API_CONFIG['api_key'] != 'your-api-key-here' else '',
            'model': AI_API_CONFIG['model'],
            'using_env': os.getenv('AI_API_KEY') is not None
        })

# Vercel serverless函数入口
app = app
