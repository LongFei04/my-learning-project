#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
游戏主控制器 - game.py
==========================

功能描述：
- 游戏的核心逻辑控制器
- 管理游戏主循环和状态
- 协调各个模块（文本框、命令系统等）
- 处理用户输入和事件

主要职责：
- 游戏初始化和资源管理
- 事件处理和用户交互
- 游戏状态更新和渲染
- 文本解析和命令执行
"""

import pygame    # Pygame游戏引擎
import sys      # 系统功能模块
import config   # 游戏配置
from loguru import logger as lg  # 日志系统
from textbox import TextBox      # 文本框模块
import command  # 命令系统模块


class Game:
    """
    游戏主控制类
    
    功能：
    - 管理游戏的整个生命周期
    - 协调各个子系统的工作
    - 处理游戏逻辑和渲染
    """
    
    def __init__(self):
        """
        初始化游戏系统
        
        功能：
        - 初始化Pygame
        - 创建游戏窗口和资源
        - 设置游戏状态和组件
        """
        lg.info("开始初始化游戏系统")
        
        # ============================
        # Pygame系统初始化
        # ============================
        pygame.init()
        lg.info("Pygame初始化完成")
        
        # ============================
        # 创建游戏窗口
        # ============================
        # 根据配置创建游戏窗口
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        lg.info(f"游戏窗口创建完成 - 尺寸: {config.SCREEN_WIDTH}×{config.SCREEN_HEIGHT}")
        
        # 设置窗口标题
        pygame.display.set_caption("模块化文本显示测试")
        
        # ============================
        # 游戏时钟和状态
        # ============================
        # 创建时钟对象，用于控制游戏帧率
        self.clock = pygame.time.Clock()
        
        # 游戏运行状态标志
        self.running = True
        lg.info("游戏运行状态初始化为：运行中")
        
        # ============================
        # 字体系统初始化
        # ============================
        # 创建字体对象（用于文本渲染）
        self.font = pygame.font.SysFont(None, config.FONT_SIZE)
        lg.info(f"字体对象创建完成 - 字体大小: {config.FONT_SIZE}")
        
        # ============================
        # 文本框系统初始化
        # ============================
        # 创建文本框对象
        self.textbox = TextBox(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        lg.info("文本框对象创建完成")
        
        # ============================
        # 测试文本设置
        # ============================
        # 创建测试文本（注意：原代码中含有乱码，这里保持原样用于测试）
        self.test_text = """测试文字，\n在文本框锟斤拷烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫"""
        lg.info("测试文本创建完成")
        
        # 设置文本到文本框
        try:
            self.textbox.set_text(self.test_text, self.font)
            lg.info("文本设置到文本框成功")
        except Exception as e:
            lg.error(f"设置文本时发生错误: {e}")
        
        # ============================
        # 命令系统初始化
        # ============================
        # 创建命令系统实例
        self.command_system = command.CommandSystem(self)
        lg.info("命令系统初始化完成")
        
        lg.info("游戏系统初始化完成")
    
    # ============================
    # 文本解析系统
    # ============================
    
    def parse_text_with_commands(self, text: str):
        """
        解析包含命令的文本
        
        功能：
        - 将文本中的命令符号和普通文本分离
        - 识别 <命令> 格式的命令标记
        - 返回解析结果供后续处理
        
        Args:
            text (str): 包含命令标记的原始文本
            
        Returns:
            list: 解析结果，每个元素为 (类型, 内容) 的元组
                  类型可以是 'text' 或 'command'
                  
        示例：
            输入: "你好<se:hello.wav>世界"
            输出: [('text', '你好'), ('command', '<se:hello.wav>'), ('text', '世界')]
        """
        result = []  # 存储解析结果
        i = 0       # 字符索引
        
        while i < len(text):
            # 寻找命令开始标记 '<'
            if text[i] == '<':
                # 寻找命令结束标记 '>'
                end = text.find('>', i)
                
                if end != -1:
                    # 找到了完整的命令标记
                    
                    # 如果命令前有普通文本，先添加文本部分
                    if i > 0:
                        result.append(('text', text[:i]))
                    
                    # 添加命令部分
                    command_text = text[i:end+1]
                    result.append(('command', command_text))
                    
                    # 更新处理位置
                    text = text[end+1:]  # 从命令结束后继续
                    i = 0                # 重置索引
                else:
                    # 没有找到结束标记，当作普通文本处理
                    break
            else:
                # 当前字符不是命令开始标记，继续下一个字符
                i += 1
        
        # 处理剩余的文本
        if text:
            result.append(('text', text))
        
        return result
		
    # ============================
    # 事件处理系统
    # ============================
    
    def handle_events(self):
        """
        处理游戏事件和用户输入
        
        功能：
        - 处理窗口关闭事件
        - 处理键盘输入（如快进文本显示）
        - 其他用户交互事件
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # 用户点击窗口关闭按钮
                lg.info("用户请求退出游戏")
                self.running = False
                
            # 注释掉的键盘事件处理（可根据需要启用）
            """elif event.type == pygame.KEYDOWN:
                # 处理按键事件
                if event.key == pygame.K_SPACE:
                    # 按空格键快速完成文本显示
                    self.textbox.done_text()
                    lg.info("用户按下空格键，跳过文本动画")"""
    
    # ============================
    # 游戏状态更新系统
    # ============================
    
    def update(self):
        """
        更新游戏状态
        
        功能：
        - 更新命令系统状态
        - 更新文本框动画
        - 处理游戏逻辑
        """
        # 更新命令系统
        self.command_system.update()
        
        # 检查命令系统是否处于等待状态
        if self.command_system.is_waiting():
            # 如果在等待，暂停其他更新
            return
            
        # 获取当前时间戳（毫秒）
        current_time = pygame.time.get_ticks()
        
        # 更新文本框的打字机效果
        self.textbox.update(current_time)
    
    # ============================
    # 游戏渲染系统
    # ============================
    
    def render(self):
        """
        渲染游戏画面
        
        功能：
        - 清除屏幕
        - 绘制背景
        - 绘制文本框和其他UI元素
        - 刷新显示
        """
        # 使用黑色填充背景
        self.screen.fill(config.BLACK)
        lg.debug("背景已清除并填充为黑色")
        
        # 注释掉的多边形绘制（测试用）
        # pygame.draw.polygon(self.screen,(180,180,200,200))
        
        # 绘制文本框和文本内容
        self.textbox.draw(self.screen, self.font)
        lg.debug("文本框和文本已绘制")
        
        # 刷新屏幕显示
        pygame.display.flip()
    
    # ============================
    # 游戏主循环
    # ============================
    
    def run(self):
        """
        运行游戏主循环
        
        功能：
        - 管理游戏的主要执行流程
        - 按固定帧率运行游戏
        - 处理异常和错误
        """
        lg.info("游戏主循环开始运行")
        
        try:
            while self.running:
                # 处理用户事件
                self.handle_events()
                
                # 更新游戏状态
                self.update()
                
                # 渲染游戏画面
                self.render()
                
                # 控制游戏帧率
                self.clock.tick(config.FPS)
                
        except Exception as e:
            # 捕获并记录游戏主循环中的异常
            lg.error(f"游戏主循环发生错误: {e}")
            lg.error("游戏将尝试安全退出")
            self.running = False
        
        lg.info("游戏主循环已结束")
        
        # 注释：这里不直接调用pygame.quit()和sys.exit()
        # 因为这些操作由Main.py统一处理，确保程序安全退出