import ctypes

# ============ Windows API 配置 ============

# 加载user32.dll
user32 = ctypes.windll.user32

# INPUT 类型常量
INPUT_MOUSE = 0
INPUT_KEYBOARD = 1
INPUT_HARDWARE = 2

# 键盘事件标志
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008
KEYEVENTF_UNICODE = 0x0004

# 定义键盘输入结构体
class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
    ]

# 定义鼠标输入结构体
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
    ]

# 定义硬件输入结构体
class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.c_ulong),
        ("wParamL", ctypes.c_short),
        ("wParamH", ctypes.c_ushort)
    ]

# 定义INPUT联合体
class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT)
    ]

# 定义INPUT结构体
class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("union", _INPUT_UNION)
    ]

# 定义GetMessageExtraInfo函数
get_message_extra_info = user32.GetMessageExtraInfo
get_message_extra_info.restype = ctypes.c_ulong

# 发送键盘输入的函数
def send_keyboard_input(scan_code, flags):
    """发送键盘输入事件"""
    # 创建键盘输入结构体
    keyboard_input = KEYBDINPUT()
    keyboard_input.wVk = 0  # 虚拟键码，Unicode输入时为0
    keyboard_input.wScan = scan_code  # 扫描码或Unicode字符
    keyboard_input.dwFlags = flags  # 事件标志
    keyboard_input.time = 0  # 时间戳，由系统填充
    
    # 获取额外信息
    extra_info = get_message_extra_info()
    keyboard_input.dwExtraInfo = ctypes.cast(
        ctypes.pointer(ctypes.c_ulong(extra_info)),
        ctypes.POINTER(ctypes.c_ulong)
    )
    
    # 创建INPUT结构体
    input_event = INPUT()
    input_event.type = INPUT_KEYBOARD  # 输入类型为键盘
    input_event.union.ki = keyboard_input  # 设置键盘输入信息
    
    # 发送输入事件
    input_array = (INPUT * 1)(input_event)
    return user32.SendInput(
        1,  # 输入事件数量
        ctypes.byref(input_array),  # 输入事件数组
        ctypes.sizeof(INPUT)  # 每个输入事件的大小
    )

# 输入Unicode字符的函数
def press_unicode_char(char):
    """使用 WinAPI 输入任意 Unicode 字符（中文完美支持）"""
    try:
        # 发送按键按下事件
        send_keyboard_input(ord(char), KEYEVENTF_UNICODE)
        
        # 发送按键松开事件
        send_keyboard_input(ord(char), KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)
        
        return True
    except Exception as e:
        print(f"按键输入错误: {str(e)}")
        return False
