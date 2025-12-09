import os
import time
from PIL import ImageGrab, Image
from pptx import Presentation
import config


class AIHandler:
    def __init__(self):
        self.ppt_content = self.load_ppt_database()
        
    def load_ppt_database(self):
        """加载PPT资料库内容"""
        if not config.PPT_DATABASE_PATH or not os.path.exists(config.PPT_DATABASE_PATH):
            return ""
        
        try:
            prs = Presentation(config.PPT_DATABASE_PATH)
            content = []
            
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        content.append(shape.text.strip())
            
            return "\n".join(content)
        except Exception as e:
            print(f"加载PPT资料库失败: {str(e)}")
            return ""
    
    def capture_screen(self, delay=None):
        """捕获屏幕截图"""
        if delay is None:
            delay = config.SCREENSHOT_DELAY
            
        if delay > 0:
            print(f"将在{delay}秒后截图...")
            time.sleep(delay)
        
        # 捕获整个屏幕
        screenshot = ImageGrab.grab()
        # 保存截图（可选）
        screenshot_path = "screenshot.png"
        screenshot.save(screenshot_path)
        print(f"截图已保存到: {screenshot_path}")
        
        return screenshot
    
    def generate_answer(self, question):
        """根据问题和PPT资料库生成答案"""
        if config.AI_MODEL == "api":
            return self.generate_answer_api(question)
        else:
            return self.generate_answer_local(question)
    
    def generate_answer_local(self, question):
        """本地生成答案（简单实现，可替换为本地AI模型）"""
        if not self.ppt_content:
            # 当没有PPT内容时，直接返回基于问题的简单回答
            return f"基于问题生成的答案:\n\n问题: {question}\n\n提示: 未配置PPT资料库，无法提供基于PPT的详细答案。建议配置PPT资料库以获得更准确的结果。"
        
        # 将问题和PPT内容结合
        context = f"问题: {question}\n\nPPT资料库内容:\n{self.ppt_content}\n\n请根据PPT资料库内容回答上述问题:"
        
        # 简单的关键词匹配
        answer_lines = []
        question_keywords = question.split()
        
        for line in self.ppt_content.split('\n'):
            if any(keyword in line for keyword in question_keywords):
                answer_lines.append(line)
        
        if answer_lines:
            return f"根据PPT资料库，相关答案如下:\n\n" + '\n'.join(answer_lines)
        else:
            return f"未在PPT资料库中找到与问题相关的内容。\n\n问题: {question}"
    
    def generate_answer_api(self, question):
        """使用API生成答案（支持智谱清言API）"""
        if not config.API_KEY:
            return "未配置API密钥，请检查配置。"
        
        try:
            import requests
            
            # 构建提示词
            if self.ppt_content:
                prompt = f"问题: {question}\n\nPPT资料库内容:\n{self.ppt_content}\n\n请根据PPT资料库内容回答上述问题，要求答案准确、简洁:"
                system_prompt = "你是一个智能助手，根据提供的PPT资料库内容回答问题。"
            else:
                # 当没有PPT内容时，直接基于问题生成答案
                prompt = f"问题: {question}\n\n请直接回答上述问题，要求答案准确、简洁:"
                system_prompt = "你是一个智能的答题老师，帮助用户回答问题，直接回答用户提出的问题。"
            
            # 智谱清言API请求数据
            data = {
                "model": config.API_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 500,
                "temperature": 0.3
            }
            
            # 发送请求
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {config.API_KEY}"
            }
            
            response = requests.post(
                f"{config.API_BASE_URL}/chat/completions",
                headers=headers,
                json=data
            )
            
            response.raise_for_status()  # 检查请求是否成功
            
            # 解析响应
            result = response.json()
            answer = result["choices"][0]["message"]["content"].strip()
            
            # 添加额外提交文本
            if config.EXTRA_SUBMIT_TEXT:
                answer += f"\n\n{config.EXTRA_SUBMIT_TEXT}"
                
            return answer
        except ImportError:
            return "未安装requests库，请使用pip install requests安装"
        except Exception as e:
            print(f"API调用失败: {str(e)}")
            return f"API调用失败: {str(e)}"
    
    def process_question(self):
        """完整处理流程：截图 -> AI识别题目 -> 生成答案"""
        # 1. 捕获屏幕截图
        screenshot = self.capture_screen()
        screenshot_path = "screenshot.png"
        
        # 2. 直接将截图传递给AI，让AI识别题目并生成答案
        answer = self.generate_answer_with_image(screenshot_path)
        print(f"生成的答案:\n{answer}\n")
        
        return answer
    
    def generate_answer_with_image(self, image_path):
        """使用图片和文字生成答案（支持智谱清言多模态API）"""
        if not config.API_KEY:
            return "未配置API密钥，请检查配置。"
        
        try:
            import requests
            import base64
            
            # 读取并编码图片
            with open(image_path, "rb") as f:
                image_data = f.read()
            base64_image = base64.b64encode(image_data).decode("utf-8")
            
            # 构建提示词
            if self.ppt_content:
                prompt = f"请识别图片中的题目，并根据提供的PPT资料库内容回答问题。要求答案准确、简洁。\n\nPPT资料库内容:\n{self.ppt_content}"
                system_prompt = "你是一个智能助手，能够识别图片中的题目，并根据提供的PPT资料库内容回答问题。"
            else:
                prompt = "请识别图片中的题目，并直接回答问题。要求答案准确、简洁。"
                system_prompt = "你是一个智能助手，能够识别图片中的题目并直接回答。"
            
            # 智谱清言API请求数据（支持图片）
            data = {
                "model": config.API_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 500,
                "temperature": 0.3
            }
            
            # 发送请求
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {config.API_KEY}"
            }
            
            response = requests.post(
                f"{config.API_BASE_URL}/chat/completions",
                headers=headers,
                json=data
            )
            
            response.raise_for_status()  # 检查请求是否成功
            
            # 解析响应
            result = response.json()
            answer = result["choices"][0]["message"]["content"].strip()
            
            # 添加额外提交文本
            if config.EXTRA_SUBMIT_TEXT:
                answer += f"\n\n{config.EXTRA_SUBMIT_TEXT}"
                
            return answer
        except ImportError as e:
            return f"缺少必要库: {str(e)}" 
        except Exception as e:
            print(f"API调用失败: {str(e)}")
            return f"API调用失败: {str(e)}"


# 创建全局AI处理器实例
ai_handler = AIHandler()
