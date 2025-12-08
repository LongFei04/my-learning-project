#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
文本框模块 - textbox.py
==========================

功能描述：
- 实现游戏中的对话文本框显示功能
- 支持打字机效果的逐字显示
- 自动换行和多行文本处理
- 可配置的文本框样式和布局

主要特性：
- 实时文本换行算法
- 打字机效果动画
- 多行文本显示
- 自适应文本框大小
"""

import pygame     # Pygame游戏引擎
import config     # 游戏配置模块
from loguru import logger as lg  # 日志系统


class TextBox:
    """
    文本框类 - 负责文本的显示、换行和动画效果
    
    主要功能：
    1. 文本框的绘制和布局
    2. 文本的自动换行处理
    3. 打字机效果的实现
    4. 多行文本的管理
    """
    
    def __init__(self, screen_width, screen_height):
        """
        初始化文本框
        
        Args:
            screen_width (int): 屏幕宽度，用于计算文本框居中位置
            screen_height (int): 屏幕高度，用于计算文本框底部位置
        """
        # ============================
        # 文本框尺寸和位置设置
        # ============================
        self.width = config.TEXTBOX_WIDTH    # 文本框宽度
        self.height = config.TEXTBOX_HEIGHT  # 文本框高度
        
        # 计算文本框位置（水平居中，底部对齐）
        self.x = (screen_width - self.width) // 2  # 水平居中
        self.y = screen_height - self.height - config.TEXTBOX_MARGIN_BOTTOM  # 底部对齐
        
        # ============================
        # 文本显示区域设置
        # ============================
        # 文本起始位置（考虑内边距）
        self.text_x = self.x + config.TEXTBOX_PADDING_X
        self.text_y = self.y + config.TEXTBOX_PADDING_Y
        
        # 计算文本可用显示宽度（减去左右内边距）
        self.text_area_width = self.width - 2 * config.TEXTBOX_PADDING_X
        lg.info(f"文本框可用显示宽度: {self.text_area_width}px")
        
        # ============================
        # 装饰线条位置
        # ============================
        self.line_start = (self.x + config.LINE_PADDING, self.y + config.LINE_Y_OFFSET)
        self.line_end = (self.x + self.width - config.LINE_PADDING, self.y + config.LINE_Y_OFFSET)
        
        # ============================
        # 打字机效果相关属性
        # ============================
        self.all_text = ""              # 完整的文本内容
        self.display_lines = []         # 当前显示的文本行列表
        self.current_char_index = 0     # 当前已显示的字符索引
        self.last_text_time = 0         # 上次显示字符的时间戳
        self.is_done = False           # 文本是否显示完毕
        self.font = None               # 字体对象
        
        # ============================
        # 多行文本布局设置
        # ============================
        self.line_spacing = 5          # 行间距（像素）
        self.max_lines = 4             # 最大显示行数
        self.line_height = 0           # 单行高度（根据字体动态计算）


    # ============================
    # 文本换行处理算法
    # ============================
    
    def wrap_text(self, text_to_wrap, is_complete=False):
        """
        文本自动换行算法 - 核心换行处理函数
        
        功能：
        - 根据文本框宽度自动换行
        - 处理长单词的强制换行
        - 支持实时换行和完整换行两种模式
        
        Args:
            text_to_wrap (str): 需要换行的文本
            is_complete (bool): 是否为完整文本换行
                - True: 完整文本换行，会限制最大行数并添加省略号
                - False: 实时换行，用于打字机效果
        
        Returns:
            list: 换行后的文本行列表
        """
        if not self.font:
            # 如果没有字体对象，返回原文本（不换行）
            return [text_to_wrap] if text_to_wrap else ['']
        
        lines = []                    # 存储换行结果
        words = text_to_wrap.split(' ') if text_to_wrap else []  # 按空格分割单词
        current_line = ''             # 当前正在构建的行
        
        for word in words:
            # 测试添加当前单词后是否超过文本框宽度
            test_line = f"{current_line} {word}" if current_line else word
            test_width = self.font.size(test_line)[0]  # 获取文本像素宽度
            
            if test_width <= self.text_area_width:
                # 不超宽，继续在当前行添加单词
                current_line = test_line
            else:
                # 超宽，需要处理换行
                
                # 检查单个单词是否本身就超宽
                if self.font.size(word)[0] > self.text_area_width:
                    # 处理超长单词（强制换行）
                    if current_line:
                        lines.append(current_line)  # 保存当前行
                        current_line = ''
                    
                    # 将超长单词分割成多行
                    temp_word = word
                    while temp_word:
                        # 寻找能放在一行的最大字符数
                        for i in range(len(temp_word), 0, -1):
                            chunk = temp_word[:i]
                            if self.font.size(chunk)[0] <= self.text_area_width:
                                lines.append(chunk)
                                temp_word = temp_word[i:]
                                break
                        else:
                            # 极端情况：单个字符就超宽（理论上不应该发生）
                            lines.append(temp_word[0])
                            temp_word = temp_word[1:]
                else:
                    # 单词正常，但加上会超宽，换行处理
                    if current_line:
                        lines.append(current_line)  # 保存当前行
                    current_line = word              # 单词作为新行的开始
        
        # 处理最后一行
        if current_line:
            lines.append(current_line)
        
        # 处理空文本情况
        if not lines and not current_line:
            lines = ['']
        
        # 完整文本模式：限制最大行数并处理省略号
        if is_complete and len(lines) > self.max_lines:
            lines = lines[:self.max_lines]  # 截取到最大行数
            
            # 为最后一行添加省略号（如果空间足够）
            last_line = lines[-1]
            while (self.font.size(last_line + "...")[0] > self.text_area_width and 
                   len(last_line) > 1):
                last_line = last_line[:-1]  # 逐字符缩短直到能放下省略号
            lines[-1] = last_line + "..."
        
        return lines



    # ============================
    # 文本设置和初始化
    # ============================
    
    def set_text(self, text, font=None):
        """
        设置要显示的文本内容
        
        功能：
        - 设置文本内容和字体
        - 计算行高和布局参数
        - 初始化打字机效果状态
        
        Args:
            text (str): 要显示的文本内容
            font (pygame.font.Font, optional): 字体对象
        """
        self.all_text = text
        
        # 配置字体和行高
        if font:
            self.font = font
            self.line_height = font.get_height() + self.line_spacing
            lg.info(f"字体高度: {font.get_height()}px, 计算行高: {self.line_height}px")
        else:
            # 没有字体的警告
            lg.warning("未提供字体对象，文本换行功能可能无法正常工作")
        
        # 初始化显示状态
        self.display_lines = [''] * self.max_lines  # 创建空的显示行
        
        # 记录文本设置信息
        lg.info(f"文本设置完成 - 长度: {len(text)} 字符")
        lg.info(f"文本框布局 - 位置: ({self.x}, {self.y}), 尺寸: {self.width}×{self.height}")
        lg.info(f"文本区域 - 起始: ({self.text_x}, {self.text_y}), 可用宽度: {self.text_area_width}px")
        
        # 重置打字机效果状态
        self.current_char_index = 0   # 从第一个字符开始
        self.is_done = False         # 标记为未完成
        self.last_text_time = 0      # 重置时间计数


    # ============================
    # 打字机效果更新逻辑
    # ============================
    
    def update(self, current_time):
        """
        更新打字机效果 - 实现逐字显示动画
        
        功能：
        - 根据时间间隔逐字显示文本
        - 实时计算文本换行
        - 更新显示行内容
        
        Args:
            current_time (int): 当前时间戳（毫秒）
        """
        if self.is_done:
            return  # 如果已经显示完毕，不需要更新
        
        # 检查是否到了显示下一个字符的时间
        if current_time - self.last_text_time > config.TEXT_WAIT_TIME:
            self.last_text_time = current_time
            
            # 检查是否还有字符需要显示
            if self.current_char_index < len(self.all_text):
                # 显示下一个字符
                self.current_char_index += 1
                
                # 获取当前应该显示的文本片段
                current_display_text = self.all_text[:self.current_char_index]
                
                # 对当前文本进行实时换行处理
                wrapped_lines = self.wrap_text(current_display_text)
                
                # 更新显示行（先清空再填充）
                self.display_lines = [''] * self.max_lines
                
                # 将换行结果复制到显示行（不超过最大行数）
                lines_to_copy = min(len(wrapped_lines), self.max_lines)
                for i in range(lines_to_copy):
                    self.display_lines[i] = wrapped_lines[i]
                
                # 检查是否所有字符都已显示
                if self.current_char_index >= len(self.all_text):
                    self._finish_text_display()
            else:
                # 所有字符已显示完毕
                self.is_done = True
    
    def _finish_text_display(self):
        """
        完成文本显示的内部方法
        
        功能：
        - 标记文本显示完成
        - 使用完整换行算法重新处理文本（确保格式一致性）
        """
        self.is_done = True
        
        # 使用完整换行算法重新计算（确保格式的一致性）
        final_lines = self.wrap_text(self.all_text, is_complete=True)
        
        # 更新最终显示内容
        self.display_lines = [''] * self.max_lines
        final_lines_count = min(len(final_lines), self.max_lines)
        for i in range(final_lines_count):
            self.display_lines[i] = final_lines[i]
        
        lg.info("打字机效果完成，文本显示完毕")


    # ============================
    # 文本框绘制和渲染
    # ============================
    
    def draw(self, screen, font=None):
        """
        绘制文本框和文本内容
        
        功能：
        - 绘制文本框背景和边框
        - 绘制装饰线条
        - 渲染多行文本
        - 处理文本溢出检查
        
        Args:
            screen (pygame.Surface): 游戏屏幕对象
            font (pygame.font.Font, optional): 字体对象（如果未设置）
        """
        # 选择字体对象（优先使用实例字体）
        render_font = self.font if self.font else font
        if not render_font:
            lg.error("无可用字体对象，无法绘制文本")
            return
        
        # ============================
        # 绘制文本框外观
        # ============================
        
        # 绘制文本框主体背景
        pygame.draw.rect(screen, config.TEXTBOX_COLOR, 
                        (self.x, self.y, self.width, self.height))
        
        # 绘制文本框边框
        pygame.draw.rect(screen, config.TEXTBOX_SIDE_COLOR, 
                        (self.x, self.y, self.width, self.height), 2)
        
        # 绘制装饰横线
        pygame.draw.line(screen, config.LINE_COLOR, 
                        self.line_start, self.line_end)
        
        # ============================
        # 渲染多行文本内容
        # ============================
        
        for line_index, line_text in enumerate(self.display_lines):
            if not line_text:
                continue  # 跳过空行
            
            try:
                # 渲染当前行文本
                text_surface = render_font.render(line_text, True, config.WHITE)
                
                # 计算当前行的Y坐标
                y_position = self.text_y + line_index * self.line_height
                
                # 检查文本是否超出文本框边界
                if y_position + render_font.get_height() <= self.y + self.height:
                    # 在屏幕上绘制文本
                    screen.blit(text_surface, (self.text_x, y_position))
                else:
                    # 文本位置超出文本框，记录警告
                    lg.warning(f"第{line_index + 1}行文本超出显示区域: y={y_position}, "
                             f"文本框底部: {self.y + self.height}")
                    
            except Exception as e:
                # 渲染失败，记录错误信息
                lg.error(f"渲染第{line_index + 1}行文本时发生错误: {e}")
                lg.error(f"问题文本内容: '{line_text}'")
    
    # ============================
    # 状态查询和控制方法
    # ============================
    
    def is_text_done(self):
        """
        检查文本是否已完全显示
        
        Returns:
            bool: True表示文本已显示完毕，False表示仍在显示中
        """
        return self.is_done
    
    def done_text(self):
        """
        立即显示所有文本（跳过打字机效果）
        
        功能：
        - 跳过动画，立即显示完整文本
        - 使用完整换行算法确保格式正确
        - 更新显示状态
        """
        # 使用完整换行算法处理所有文本
        complete_lines = self.wrap_text(self.all_text, is_complete=True)
        
        # 清空显示行并填充完整内容
        self.display_lines = [''] * self.max_lines
        lines_to_show = min(len(complete_lines), self.max_lines)
        for i in range(lines_to_show):
            self.display_lines[i] = complete_lines[i]
        
        # 更新状态
        self.is_done = True
        self.current_char_index = len(self.all_text)
        
        lg.info("已跳过打字机效果，立即显示完整文本")
    
    # ============================
    # 工具和接口方法
    # ============================
    
    def get_display_text(self):
        """
        获取当前显示的文本内容
        
        功能：
        - 将多行显示文本合并为单个字符串
        - 便于外部模块处理或调试
        
        Returns:
            str: 当前显示的完整文本（多行用换行符连接）
        """
        return "\n".join(self.display_lines)
    
    def clear(self):
        """
        清空文本框内容
        
        功能：
        - 清除所有文本内容
        - 重置显示状态
        - 准备显示新内容
        """
        self.all_text = ""                              # 清空源文本
        self.display_lines = [''] * self.max_lines     # 清空显示行
        self.current_char_index = 0                     # 重置字符索引
        self.is_done = True                             # 设为完成状态
        
        lg.info("文本框内容已清空")