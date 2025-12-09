import time
import threading
from tkinter import messagebox
from winapi_handler import press_unicode_char
import config

# 全局停止标志
stop_flag = False


def start_typing_thread(text_area, root):
    """启动录入线程"""
    t = threading.Thread(target=start_typing, args=(text_area, root))
    t.daemon = True
    t.start()


def start_typing(text_area, root):
    """开始录入文本"""
    global stop_flag
    stop_flag = False

    # 获取文本内容
    text = text_area.get("1.0", "end").strip()
    if not text:
        messagebox.showinfo("提示", "输入框为空。")
        return

    # 显示开始提示
    messagebox.showinfo("提示", "请在3秒内切换到目标输入框！")
    
    # 倒计时3秒，每秒更新一次状态
    for i in range(3, 0, -1):
        if stop_flag:
            messagebox.showinfo("提示", "录入已停止。")
            return
        root.title(f"真正中文逐字录入工具（WinAPI驱动） - {i}秒后开始")
        root.update()
        time.sleep(1)
    
    root.title("真正中文逐字录入工具（WinAPI驱动） - 正在录入...")
    root.update()

    try:
        # 开始正式输入
        char_count = 0
        # 拼接完整文本（原文本 + 额外提交文本）
        full_text = text
        if config.EXTRA_SUBMIT_TEXT:
            full_text = f"{text}\n{config.EXTRA_SUBMIT_TEXT}"
        
        for ch in full_text:
            if stop_flag:
                messagebox.showinfo("提示", "录入已停止。")
                root.title("真正中文逐字录入工具（WinAPI驱动）")
                return

            press_unicode_char(ch)
            char_count += 1
            
            # 每输入10个字符，更新一次标题栏
            if char_count % 10 == 0:
                root.title(f"真正中文逐字录入工具（WinAPI驱动） - 已录入 {char_count}/{len(full_text)} 个字符")
                root.update()
            
            time.sleep(0.05)  # 调整为稍慢的速度，提高可靠性

        root.title("真正中文逐字录入工具（WinAPI驱动）")
        messagebox.showinfo("完成", f"录入完成！共录入 {char_count} 个字符。")

    except Exception as e:
        root.title("真正中文逐字录入工具（WinAPI驱动）")
        messagebox.showerror("错误", f"录入失败：{str(e)}\n请以管理员权限运行程序\n\n错误详情：{repr(e)}")


def stop_typing():
    """停止录入"""
    global stop_flag
    stop_flag = True
