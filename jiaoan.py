import dashscope
from dashscope import MultiModalConversation
from dotenv import load_dotenv
import os
content="" 
def image_to_text(image_path):
    
    load_dotenv()

    dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")

    url_image = image_path  # 替换为你的图片URL

    messages = [
        {
            "role": "user",
            "content": [
                {"image": url_image},
                {"text": "提取图片中的所有文字，一字不差地呈现"}
            ]
        }
    ]

    try:
        response = MultiModalConversation.call(
            model="qwen-vl-max",  # 或 qwen-vl-plus
            messages=messages,
        )
        
        if response.status_code == 200:
            content = response.output.choices[0].message.content[0]["text"]
            return content
        else:
            err = f"DashScope 错误码: {response.status_code}, 信息: {response.message}"
            print(err)
            raise Exception(err)

    except Exception as e:
        raise Exception(f"图片文字提取失败: {e}")


from openai import OpenAI
from dotenv import load_dotenv
import os
import re


load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

# 初始化客户端
client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

# 你的原始内容（从图片中提取的教参）
original_content = """
    根据我给你的文字给我总结教案内容,不要有markdown格式，直接输出教案内容，用1.2.3.4格式
"""

# 构建提示词
prompt = f"""
请将以下编程教参内容，按照教案格式重新组织输出：

{original_content}

要求输出格式如下：
要求：
1. 不要使用任何 Markdown 格式
2. 不要使用 #、*、-、>、`，- 等符号
3. 用 ===== 作为分隔线
4. 用 1. 2. 3. 作为列表标记
5.注意换行不要挤成一行

输出格式如下：

===== 活动目标 =====
1. 目标一
2. 目标二
3. 目标三

##课程主题

## 活动目标
（列出3-4个目标）

## 活动重点
（核心要掌握的内容）

## 活动难点
（学生可能觉得困难的地方）

## 用学生能懂的语言描述活动难点
（用学生能懂的语言描述活动难点）

## 活动准备
（老师需要准备什么：电脑、Scratch软件、示例项目等）

## 知识点
（本节课要学的代码块和概念）

## 会碰到的问题及解决方法
（学生常见问题及解决方案）

## 导入+联系
- 活动内容：（需要很详细）...
- 活动目标：...

## 建构
- 活动内容：（需要很详细）...
- 活动目标：...

## 反思+ 延续
- 活动内容：...
- 活动目标：...

## 效果评价
- 活动内容：...
- 活动目标：...
"""

# 从 original_content 中提取标题的函数
def extract_title(content):
    """
    从内容中提取标题
    可以自定义提取规则，例如：
    1. 取第一行作为标题
    2. 或者查找特定的标记如 "标题："、"主题：" 等
    3. 或者取前20个字作为标题
    """
    # 方法1：取非空的第一行
    lines = content.strip().split('\n')
    for line in lines:
        line = line.strip()
        if line and len(line) > 0:
            # 如果第一行太长，截取前30个字符
            if len(line) > 30:
                return line[:30] + "..."
            return line
    
    # 方法2：如果上面的方法没提取到，使用默认标题
    return "教案"

# 清理文件名（移除不合法的文件名字符）
def sanitize_filename(filename):
    """
    移除Windows/Linux/macOS中文件名不允许的字符
    """
    # Windows中文件名不能包含的字符：\ / : * ? " < > |
    invalid_chars = r'[\\/*?:"<>|]'
    filename = re.sub(invalid_chars, '_', filename)
    # 移除首尾空格和点
    filename = filename.strip('. ')
    # 限制文件名长度（避免过长）
    if len(filename) > 200:
        filename = filename[:200]
    return filename

def get_jiaoan_content(image_url):
    # 第一步：提取图片文字（失败会抛异常）
    content = image_to_text(image_url)
    if not content or not content.strip():
        raise Exception("图片文字提取结果为空，请检查图片是否包含文字")

    # 提取标题
    title = extract_title(content)
    print(f"📝 提取的标题: {title}")

    # 清理标题，用作文件名
    safe_title = sanitize_filename(title)
    print(f"📁 清理后的文件名: {safe_title}")

    # 第二步：调用 DeepSeek 生成教案
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一个专业的编程教育专家，擅长将技术内容转化为学生易懂的语言。需要以第一视角编写教案，不需要家长的配合，只用考虑学生"},
                {"role": "user", "content": content + "\n\n" + prompt}
            ],
            temperature=0.7,
        )

        result = response.choices[0].message.content
        if not result:
            raise Exception("DeepSeek 返回了空结果")

        print(result)

        # 保存到文件
        filename = f"{safe_title}.txt"
        with open(filename, 'w', encoding='utf-8', newline='\n') as f:
            f.write(result)
        print(f"\n✅ 教案已保存到 {filename}")

        return result

    except Exception as e:
        print(f"请求失败: {e}")
        raise Exception(f"教案生成失败: {e}")

