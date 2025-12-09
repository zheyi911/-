# 项目配置文件

# PPT资料库路径（默认为空，需要用户配置）
PPT_DATABASE_PATH = ""  # 请设置为你的PPT文件路径，例如："C:/path/to/your/database.pptx"



# AI模型配置
AI_MODEL = "api"  # local 或 api

# API配置（如果使用API模式）
API_KEY = ""  # 请设置你的API密钥
API_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"  # 智谱清言API地址
API_MODEL = "glm-4v-flash"  # 支持图片的智谱清言模型，例如：glm-4v-flash, glm-4v

# 截图配置
SCREENSHOT_DELAY = 2  # 截图延迟时间（秒）

# 额外提交文本配置
EXTRA_SUBMIT_TEXT = ""  # 在提交时额外添加的文本，例如："以上是我的回答，谢谢！"
