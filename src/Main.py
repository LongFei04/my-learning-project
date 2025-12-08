#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
游戏主程序入口文件 - Main.py
======================================

功能描述：
- 程序主入口点，负责初始化和启动游戏
- 配置日志系统，记录程序运行状态
- 异常处理和程序安全退出
- 兼容不同Python环境（如Pydroid）

作者：[项目作者]
创建日期：[创建日期]
最后更新：[更新日期]
"""

# 导入必要的系统模块
import pygame      # Pygame游戏开发框架
import sys        # 系统相关功能
import os         # 操作系统接口
import config     # 游戏配置模块
import loguru as lg  # 日志记录库
import game       # 游戏主逻辑模块

# 清理之前的日志文件（如果存在）
# 这样确保每次运行程序时都有一个干净的日志文件
try:
    os.remove("main.log")
except FileNotFoundError:
    pass  # 如果文件不存在，忽略错误

# 配置日志系统
lg.logger.add("main.log")  # 添加文件日志输出
lg.logger.info("程序开始运行")

def main():
    """
    主函数 - 程序入口点
    
    功能：
    1. 创建游戏实例
    2. 启动游戏主循环
    3. 处理异常和程序退出
    """
    lg.logger.info("进入main()函数")
    
    try:
        # 创建游戏实例
        # Game类负责管理游戏的整个生命周期
        lg.logger.info("正在创建游戏实例...")
        game_instance = game.Game()
        lg.logger.info("游戏实例创建成功")
        
        # 运行游戏主循环
        # 这将启动游戏的事件处理、更新和渲染循环
        lg.logger.info("启动游戏主循环")
        game_instance.run()
        
    except ImportError as e:
        # 处理模块导入错误
        lg.logger.error(f"模块导入错误: {e}")
        lg.logger.error("请检查是否已安装所有必要的依赖库")
    except pygame.error as e:
        # 处理Pygame相关错误
        lg.logger.error(f"Pygame错误: {e}")
        lg.logger.error("请检查显示设备或音频设备是否正常")
    except Exception as e:
        # 处理其他未预期的错误
        lg.logger.error(f"程序运行时发生未知错误: {e}")
        lg.logger.error("详细错误信息请查看日志文件")
    finally:
        # 确保程序安全退出
        # 无论程序是否发生异常，都要进行清理工作
        lg.logger.info("开始程序清理工作")
        
        # 确保Pygame正确退出
        # 这会关闭所有Pygame模块并释放系统资源
        pygame.quit()
        lg.logger.info("Pygame已安全退出")
        
        # 根据运行环境选择合适的退出方式
        # Pydroid是Android平台上的Python IDE，需要特殊处理
        if 'pydroid' in sys.modules:
            # 在Pydroid环境中，使用os._exit而不是sys.exit
            # 这是因为Pydroid的特殊运行环境
            lg.logger.info("检测到Pydroid环境，使用os._exit退出")
            import os
            os._exit(0)
        else:
            # 在标准Python环境中使用sys.exit
            lg.logger.info("使用sys.exit正常退出程序")
            sys.exit(0)


if __name__ == "__main__":
    """
    程序入口点检查
    
    当这个文件被直接执行时（而不是被导入时），
    __name__ 变量的值会是 "__main__"
    这确保只有在直接运行此文件时才会执行main()函数
    """
    lg.logger.info("程序作为主模块运行")
    main()
    lg.logger.info("程序执行完毕")