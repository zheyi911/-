import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
from typing_logic import start_typing_thread, stop_typing
from ai_handler import ai_handler
import config

# ============ GUI 界面 ============

root = tk.Tk()

# 全局配置变量
config_vars = {
    'PPT_DATABASE_PATH': tk.StringVar(value=config.PPT_DATABASE_PATH),
    'AI_MODEL': tk.StringVar(value=config.AI_MODEL),
    'API_KEY': tk.StringVar(value=config.API_KEY),
    'API_BASE_URL': tk.StringVar(value=config.API_BASE_URL),
    'API_MODEL': tk.StringVar(value=config.API_MODEL),
    'SCREENSHOT_DELAY': tk.StringVar(value=str(config.SCREENSHOT_DELAY)),
    'EXTRA_SUBMIT_TEXT': tk.StringVar(value=config.EXTRA_SUBMIT_TEXT)
}
root.title("真正中文逐字录入工具（AI增强版）")
root.geometry("800x600")

# 主框架
main_frame = tk.Frame(root)
main_frame.pack(fill="both", expand=True, padx=8, pady=6)

# 录入内容区域
input_frame = tk.LabelFrame(main_frame, text="录入内容")
input_frame.pack(fill="both", expand=True, pady=5)

label = tk.Label(input_frame, text="请把要录入的内容粘贴到下面，或使用AI功能生成答案：")
label.pack(anchor="w", padx=8, pady=6)

text_area = scrolledtext.ScrolledText(input_frame, wrap=tk.WORD, height=12)
text_area.pack(fill="both", expand=True, padx=8, pady=8)

# 控制按钮区域
control_frame = tk.Frame(main_frame)
control_frame.pack(fill="x", pady=5)

# 录入控制按钮
btn_frame = tk.Frame(control_frame)
btn_frame.pack(side="left")

# 使用lambda将text_area和root传递给start_typing_thread函数
btn_start = tk.Button(btn_frame, text="开始中文打字录入", width=18, command=lambda: start_typing_thread(text_area, root))
btn_start.pack(side="left", padx=5)

btn_stop = tk.Button(btn_frame, text="停止录入", width=18, command=stop_typing)
btn_stop.pack(side="left", padx=5)

# AI功能区域
ai_frame = tk.LabelFrame(main_frame, text="AI功能")
ai_frame.pack(fill="both", expand=True, pady=5)

# AI控制按钮
ai_btn_frame = tk.Frame(ai_frame)
ai_btn_frame.pack(fill="x", pady=5)

def open_config_window():
    """打开配置窗口"""
    config_window = tk.Toplevel(root)
    config_window.title("配置设置")
    config_window.geometry("600x500")
    config_window.resizable(True, True)
    
    # 创建滚动框架
    canvas = tk.Canvas(config_window)
    scrollbar = tk.Scrollbar(config_window, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)
    
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )
    
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    # 配置项列表
    config_items = [
        ("PPT资料库路径", "PPT_DATABASE_PATH", "file"),
        ("AI模型类型", "AI_MODEL", "text"),
        ("API密钥", "API_KEY", "text"),
        ("API基础URL", "API_BASE_URL", "text"),
        ("API模型", "API_MODEL", "text"),
        ("截图延迟时间（秒）", "SCREENSHOT_DELAY", "text"),
        ("额外提交文本", "EXTRA_SUBMIT_TEXT", "text")
    ]
    
    # 创建配置项输入框
    config_entries = {}
    row = 0
    for label_text, var_name, input_type in config_items:
        # 创建标签
        label = tk.Label(scrollable_frame, text=label_text, anchor="w")
        label.grid(row=row, column=0, padx=10, pady=5, sticky="w")
        
        # 创建输入框框架
        entry_frame = tk.Frame(scrollable_frame)
        entry_frame.grid(row=row, column=1, padx=10, pady=5, sticky="ew")
        
        # 创建输入框
        entry = tk.Entry(entry_frame, textvariable=config_vars[var_name], width=50)
        entry.pack(side="left", fill="x", expand=True)
        config_entries[var_name] = entry
        
        # 如果是文件选择类型，添加浏览按钮
        if input_type == "file":
            def browse_file(var):
                file_path = filedialog.askopenfilename()
                if file_path:
                    var.set(file_path)
            browse_btn = tk.Button(entry_frame, text="浏览", command=lambda v=config_vars[var_name]: browse_file(v))
            browse_btn.pack(side="right", padx=5)
        
        row += 1
    
    def save_config():
        """保存配置"""
        try:
            # 更新全局配置
            config.PPT_DATABASE_PATH = config_vars['PPT_DATABASE_PATH'].get()
            config.AI_MODEL = config_vars['AI_MODEL'].get()
            config.API_KEY = config_vars['API_KEY'].get()
            config.API_BASE_URL = config_vars['API_BASE_URL'].get()
            config.API_MODEL = config_vars['API_MODEL'].get()
            config.SCREENSHOT_DELAY = float(config_vars['SCREENSHOT_DELAY'].get())
            config.EXTRA_SUBMIT_TEXT = config_vars['EXTRA_SUBMIT_TEXT'].get()
            
            # 更新PPT状态
            update_ppt_status()
            
            messagebox.showinfo("成功", "配置已保存！")
            config_window.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败：{str(e)}")
    
    # 保存按钮
    save_btn = tk.Button(scrollable_frame, text="保存配置", command=save_config, bg="green", fg="white")
    save_btn.grid(row=row, column=0, columnspan=2, pady=20)
    
    config_window.transient(root)
    config_window.grab_set()
    root.wait_window(config_window)

def update_ppt_status():
    """更新PPT资料库状态"""
    ppt_path = config_vars['PPT_DATABASE_PATH'].get()
    ppt_status_var.set(f"PPT资料库状态: {'已配置' if ppt_path else '未配置'}")
    ppt_status_label.config(fg="green" if ppt_path else "red")
    
    # 更新配置变量
    config.PPT_DATABASE_PATH = ppt_path
    
    if ppt_path and tk.filedialog.askyesno("确认", "PPT资料库路径已配置，是否重新加载？"):
        ai_handler.ppt_content = ai_handler.load_ppt_database()
        messagebox.showinfo("提示", "PPT资料库已重新加载！")
    elif not ppt_path:
        messagebox.showinfo("提示", "请先配置PPT_DATABASE_PATH！")

def capture_and_recognize():
    """截图并识别题目"""
    # 更新配置
    config.PPT_DATABASE_PATH = config_vars['PPT_DATABASE_PATH'].get()
    config.API_KEY = config_vars['API_KEY'].get()
    config.SCREENSHOT_DELAY = float(config_vars['SCREENSHOT_DELAY'].get())
    
    # 调用AI处理器的完整处理流程
    answer = ai_handler.process_question()
    # 将生成的答案显示到文本框
    text_area.delete("1.0", tk.END)
    text_area.insert(tk.END, answer)
    # 更新状态栏
    status_var.set("AI答案已生成")

# PPT状态标签
ppt_status_var = tk.StringVar()
ppt_status_var.set(f"PPT资料库状态: {'已配置' if config_vars['PPT_DATABASE_PATH'].get() else '未配置'}")
ppt_status_label = tk.Label(ai_btn_frame, textvariable=ppt_status_var, fg="green" if config_vars['PPT_DATABASE_PATH'].get() else "red")
ppt_status_label.pack(side="left", padx=5)

# AI功能按钮
btn_update_ppt = tk.Button(ai_btn_frame, text="重新加载PPT资料库", command=update_ppt_status)
btn_update_ppt.pack(side="right", padx=5)

btn_capture = tk.Button(ai_btn_frame, text="截图识别题目并生成答案", command=capture_and_recognize)
btn_capture.pack(side="right", padx=5)

# 控制按钮区域添加配置按钮
btn_config = tk.Button(control_frame, text="配置设置", width=18, command=open_config_window)
btn_config.pack(side="right", padx=5)

# 状态信息
status_var = tk.StringVar()
status_var.set("就绪")
status_bar = tk.Label(root, textvariable=status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W)
status_bar.pack(side=tk.BOTTOM, fill=tk.X)

root.mainloop()
