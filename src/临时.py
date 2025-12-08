#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
临时测试文件 - 临时.py
========================

功能描述：
- 这是一个临时的测试和实验文件
- 包含游戏类的命令系统使用示例
- 用于测试文本解析和命令执行功能

注意：
- 这个文件主要用于开发阶段的测试
- 代码可能不完整或仅为示例用途
- 生产环境中可能不需要这个文件
"""

# 游戏类中命令系统的使用示例
class Game:
    """
    游戏类示例 - 展示命令系统的集成方式
    
    这里展示了如何在游戏主类中集成和使用命令系统
    """
    
    def __init__(self):
        """
        游戏类初始化示例
        
        功能：
        - 创建命令系统实例
        - 建立游戏与命令系统的关联
        """
        # ... 其他初始化代码 ...
        # 这里省略了其他游戏初始化逻辑
        
        # 创建命令系统实例，传入当前游戏实例作为参数
        # 这样命令系统就可以调用游戏的各种功能
        self.command_system = CommandSystem(self)
        
    def parse_text_with_commands(self, text: str):
        """
        解析包含命令的文本 - 示例方法
        
        功能：
        - 将文本中的命令标记和普通文本分离
        - 识别 <命令> 格式的标记
        - 返回结构化的解析结果
        
        Args:
            text (str): 包含命令的原始文本
            
        Returns:
            list: 解析结果列表，每个元素为 (类型, 内容) 的元组
            
        示例：
            输入: "你好<se:hello.wav>世界"
            输出: [('text', '你好'), ('command', '<se:hello.wav>'), ('text', '世界')]
        """
        result = []  # 存储解析结果
        i = 0       # 字符索引位置
        
        while i < len(text):
            # 寻找命令开始标记
            if text[i] == '<':
                # 寻找对应的命令结束标记
                end = text.find('>', i)
                if end != -1:
                    # 找到了完整的命令标记
                    
                    # 如果命令前有普通文本，先添加文本部分
                    if i > 0:
                        result.append(('text', text[:i]))
                    
                    # 添加命令部分
                    command = text[i:end+1]
                    result.append(('command', command))
                    
                    # 更新文本和索引位置
                    text = text[end+1:]
                    i = 0
                else:
                    # 没有找到结束标记，当作普通文本处理
                    break
            else:
                i += 1
                
        # 添加剩余的普通文本
        if text:
            result.append(('text', text))
            
        return result
        
    def process_text(self, parsed_text):
        """
        处理解析后的文本 - 示例方法
        
        功能：
        - 处理parse_text_with_commands返回的解析结果
        - 分别处理文本显示和命令执行
        
        Args:
            parsed_text (list): 解析后的文本列表
        """
        for token_type, content in parsed_text:
            if token_type == 'text':
                # 处理普通文本（显示文本，支持打字机效果）
                self.display_text(content)
            elif token_type == 'command':
                # 处理命令（通过命令系统执行）
                self.command_system.execute_command(content)
                
    def update(self):
        """
        游戏更新循环示例
        
        功能：
        - 展示如何在游戏主循环中更新命令系统
        - 处理命令系统的等待状态
        - 确保命令系统的状态得到及时更新
        """
        # 更新命令系统状态（如等待时间、动画效果等）
        self.command_system.update()
        
        # 检查命令系统是否处于等待状态
        if self.command_system.is_waiting():
            # 如果命令系统在等待（如执行wait命令），暂停其他更新
            return
            
        # 命令系统未等待时，继续正常的游戏更新逻辑
        # ... 其他游戏更新逻辑 ...
        # 这里会包含其他游戏组件的更新代码


# ============================
# 文件结尾标记
# ============================
# 这是一个临时文件，用于开发和测试阶段
# 在实际项目中，这些功能应该被整合到主要的游戏类中