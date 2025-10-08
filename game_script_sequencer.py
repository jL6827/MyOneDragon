import subprocess
import sys
import os
import time
import datetime
import json
import psutil  # 新增：导入进程管理库

# 配置文件路径
CONFIG_FILE = "E:\\Python_where\\Python\\PythonProject\\GameOneDragon\\game_scripts_config.json"


def log_message(message, level="INFO"):
    """记录日志信息，包含时间戳"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [{level}] {message}"
    print(log_entry)
    # 同时写入日志文件
    with open("E:\\Python_where\\Python\\PythonProject\\GameOneDragon\\script_execution.log", "a", encoding="utf-8") as f:
        f.write(log_entry + "\n")


def load_config():
    """加载保存的配置文件"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            log_message(f"加载配置文件失败: {str(e)}", "ERROR")
    # 默认配置
    return [
        {
            "path": "E:\\ZZZ_OD\\OneDragon-Launcher.exe",
            "args": ['-o', '-c'],
            "delay": 5,
            "max_retries": 0
        },
        {
            "path": "E:\\Program Files\\BetterGI\\BetterGI.exe",
            "args": ['startOneDragon'],
            "delay": 5,
            "max_retries": 0
        },
        {
            "path": "E:\\WW_OD\\ok-ww\\ok-ww.exe",
            "args": ['-t', '1', '-e'],
            "delay": 5,
            "max_retries": 0

        },
        {
            "path": "E:\\Program Files\\MAA-v5.26.0-win-x64\\MAA.exe",
            "args": [],
            "delay": 5,
            "max_retries": 0
        }
    ]


def save_config(scripts_config):
    """保存配置到文件"""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(scripts_config, f, indent=2, ensure_ascii=False)
        log_message("配置已保存，下次运行将自动加载")
    except Exception as e:
        log_message(f"保存配置文件失败: {str(e)}", "ERROR")

def run_script(script_info):
    """运行单个脚本，实时显示输出并等待主进程完全结束"""
    script_path = script_info["path"]
    args = script_info["args"]
    delay = script_info["delay"]

    try:
        if not os.path.exists(script_path):
            error_msg = f"脚本文件 '{script_path}' 不存在"
            log_message(error_msg, "ERROR")
            return False, error_msg

        if delay > 0:
            log_message(f"等待 {delay} 秒后启动脚本...")
            time.sleep(delay)

        command = [script_path] + args
        if sys.platform.startswith('win32'):
            if script_path.endswith('.py'):
                command = ['python'] + command
            elif script_path.endswith('.js'):
                command = ['node'] + command

        start_time = time.time()
        log_message(f"开始执行脚本: {script_path}")

        # 关键修改：实时读取输出并强制等待主进程
        with subprocess.Popen(
            command,
            stdout=subprocess.PIPE,  # 捕获标准输出到管道
            stderr=subprocess.STDOUT,  # 错误输出合并到标准输出
            text=True,
            bufsize=1,  # 行缓冲，确保实时输出
            universal_newlines=True
        ) as process:
            # 实时打印子进程输出
            for line in process.stdout:
                print(line, end='')  # 直接打印到当前窗口
                # 同时写入日志文件（保持与log_message格式一致）
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open("E:\\Python_where\\Python\\PythonProject\\GameOneDragon\\script_execution.log", "a", encoding="utf-8") as f:
                    f.write(f"[{timestamp}] [SUBPROCESS] {line}")

            # 等待主进程完全退出
            process.wait()

            # 检查返回码
            if process.returncode != 0:
                raise subprocess.CalledProcessError(
                    returncode=process.returncode,
                    cmd=command
                )

        execution_time = time.time() - start_time
        execution_time_str = time.strftime("%H:%M:%S", time.gmtime(execution_time))
        success_msg = f"执行成功，耗时: {execution_time_str}"
        log_message(success_msg)
        return True, success_msg

    except subprocess.CalledProcessError as e:
        error_msg = f"执行失败，返回代码: {e.returncode}"
        log_message(error_msg, "ERROR")
        return False, error_msg
    except Exception as e:
        error_msg = f"发生异常: {str(e)}"
        log_message(error_msg, "ERROR")
        return False, error_msg

# def run_script(script_info):
#     """运行单个脚本并返回其执行结果"""
#     script_path = script_info["path"]
#     args = script_info["args"]
#     delay = script_info["delay"]
#
#     try:
#         # 检查脚本文件是否存在
#         if not os.path.exists(script_path):
#             error_msg = f"脚本文件 '{script_path}' 不存在"
#             log_message(error_msg, "ERROR")
#             return False, error_msg
#
#         # 启动前延迟，给游戏足够的加载时间
#         if delay > 0:
#             log_message(f"等待 {delay} 秒后启动脚本...")
#             time.sleep(delay)
#
#         # 构建完整的命令
#         command = [script_path] + args
#
#         # 根据操作系统和脚本类型添加解释器
#         if sys.platform.startswith('win32'):
#             if script_path.endswith('.py'):
#                 command = ['python'] + command
#             elif script_path.endswith('.js'):
#                 command = ['node'] + command
#
#         # 记录开始时间
#         start_time = time.time()
#         log_message(f"开始执行脚本: {script_path}")
#
#         # 执行脚本并等待完成
#         result = subprocess.run(command, check=True, capture_output=True, text=True)
#
#         # 计算执行时间
#         execution_time = time.time() - start_time
#         execution_time_str = time.strftime("%H:%M:%S", time.gmtime(execution_time))
#
#         success_msg = f"执行成功，耗时: {execution_time_str}"
#         log_message(success_msg)
#         return True, success_msg
#
#     except subprocess.CalledProcessError as e:
#         error_msg = f"执行失败，返回代码: {e.returncode}\n错误输出: {e.stderr}"
#         log_message(error_msg, "ERROR")
#         return False, error_msg
#     except Exception as e:
#         error_msg = f"发生异常: {str(e)}"
#         log_message(error_msg, "ERROR")
#         return False, error_msg


def run_scripts_in_sequence(scripts_config, auto_continue=True):
    """按顺序执行所有脚本，支持自动继续和重试"""
    for i, script_info in enumerate(scripts_config, 1):
        script_path = script_info["path"]
        max_retries = script_info["max_retries"]
        retry_count = 0
        success = False

        # 带重试机制执行脚本
        while retry_count <= max_retries and not success:
            if retry_count > 0:
                log_message(f"第 {retry_count} 次重试执行第 {i} 个脚本")

            success, message = run_script(script_info)

            if not success:
                retry_count += 1
                if retry_count <= max_retries:
                    log_message(f"{retry_count * 5}秒后将重试...")
                    time.sleep(retry_count * 5)  # 重试间隔逐渐增加

        if not success:
            log_message(f"第 {i} 个脚本 '{script_path}' 经过 {max_retries + 1} 次尝试后仍执行失败", "ERROR")

            # 如果不是自动模式，询问用户是否继续
            if not auto_continue:
                while True:
                    response = input("是否继续执行下一个脚本? (y/n) ").strip().lower()
                    if response in ['y', 'n']:
                        break
                    print("请输入 'y' 或 'n'")

                if response != 'y':
                    log_message("用户选择终止执行")
                    return False

        log_message(f"第 {i} 个脚本执行流程完成")

    log_message("===== 所有游戏脚本已执行完毕 =====")
    return True


def modify_script_config(scripts_config):
    """允许用户修改脚本配置"""
    for i in range(len(scripts_config)):
        print(f"\n----- 配置第 {i + 1} 个脚本 -----")
        current = scripts_config[i]

        # 修改脚本路径
        new_path = input(f"请输入脚本路径 (当前: {current['path']}): ").strip()
        if new_path:
            scripts_config[i]["path"] = new_path

        # 修改启动参数
        print(f"当前参数: {current['args']}")
        new_args = input("请输入新的启动参数（用空格分隔，直接回车保持当前参数）: ").strip()
        if new_args:
            scripts_config[i]["args"] = new_args.split()

        # 修改启动延迟
        try:
            new_delay = input(f"启动前延迟时间(秒) (当前: {current['delay']}): ").strip()
            if new_delay:
                scripts_config[i]["delay"] = int(new_delay)
        except ValueError:
            log_message("无效的延迟时间，保持当前值", "WARNING")

        # 修改最大重试次数
        try:
            new_retries = input(f"最大重试次数 (当前: {current['max_retries']}): ").strip()
            if new_retries:
                scripts_config[i]["max_retries"] = int(new_retries)
        except ValueError:
            log_message("无效的重试次数，保持当前值", "WARNING")

    return scripts_config


def display_config(scripts_config):
    """显示当前配置"""
    print("\n当前脚本配置:")
    for i, script_info in enumerate(scripts_config, 1):
        print(f"第 {i} 个脚本: {script_info['path']}")
        print(f"  参数: {script_info['args']}")
        print(f"  启动延迟: {script_info['delay']}秒")
        print(f"  最大重试: {script_info['max_retries']}次")


def main():
    # 加载配置
    scripts_config = load_config()

    print("===== 游戏脚本自动执行器 =====")
    print("专为游戏挂机脚本设计，支持自动顺序执行和错误处理")

    # 显示当前配置
    display_config(scripts_config)

    # 询问用户是否修改配置
    while True:
        response = input("\n是否需要修改脚本配置? (y/n) ").strip().lower()
        if response in ['y', 'n']:
            break
        print("请输入 'y' 或 'n'")

    if response == 'y':
        scripts_config = modify_script_config(scripts_config)
        print("\n更新后的脚本配置:")
        display_config(scripts_config)

        # 保存配置
        while True:
            save_resp = input("\n是否保存当前配置以便下次使用? (y/n) ").strip().lower()
            if save_resp in ['y', 'n']:
                break
            print("请输入 'y' 或 'n'")

        if save_resp == 'y':
            save_config(scripts_config)

    # 确认执行
    while True:
        start_resp = input("\n是否开始按顺序执行脚本? (y/n) ").strip().lower()
        if start_resp in ['y', 'n']:
            break
        print("请输入 'y' 或 'n'")

    if start_resp == 'y':
        log_message("===== 开始执行脚本序列 =====")
        run_scripts_in_sequence(scripts_config)
    else:
        log_message("已取消执行")

    log_message("所有任务完成，程序将在10秒后自动关闭...")
    time.sleep(10)  # 给用户足够时间查看结果


if __name__ == "__main__":
    main()
