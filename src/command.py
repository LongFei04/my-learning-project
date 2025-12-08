#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
命令系统模块 - command.py
==========================

功能描述：
- 游戏脚本命令的解析和执行系统
- 支持音频、视觉、流程控制等多种命令类型
- 提供扩展性强的命令注册和处理机制

支持的命令类型：
- 音频命令：se（音效）、bgm（背景音乐）、voice（语音）
- 视觉命令：bg（背景）、chr（角色立绘）、del_chr（删除立绘）、vfx（特效）
- 流程控制：wait（等待）、jump（跳转）
- 游戏逻辑：v（变量控制）、choice（分支选择）、flag（标志设置）
- 文本显示：color（颜色）、speed（速度）、shake（抖动）

命令格式：<命令名 参数1 参数2 关键字参数=值>
示例：<se hit_story volume=80>
"""

from loguru import logger as lg    # 日志系统
import pygame                      # Pygame引擎（用于时间管理）
from typing import Dict, List, Any, Optional, Tuple, Union  # 类型提示


class CommandSystem:
    """
    命令系统类 - 游戏脚本命令的核心处理器
    
    主要功能：
    1. 命令的注册和管理
    2. 命令字符串的解析
    3. 各种类型命令的执行
    4. 命令执行状态的管理
    
    设计理念：
    - 模块化：每种命令类型有独立的处理器
    - 可扩展：支持动态注册新命令
    - 类型安全：完整的参数验证
    - 状态管理：支持异步执行和等待
    """
    
    def __init__(self, game_instance):
        """
        初始化命令系统
        
        Args:
            game_instance: 游戏主实例，用于访问游戏资源和状态
        """
        lg.info("正在初始化命令系统...")
        
        # ============================
        # 核心属性初始化
        # ============================
        self.game = game_instance              # 游戏实例引用
        self.command_handlers = {}             # 命令处理器字典
        
        # ============================
        # 命令执行状态管理
        # ============================
        self.active_commands: Dict[str, Any] = {}  # 当前激活的命令状态
        self.wait_until = 0                    # 等待结束的时间戳（毫秒）
        
        # ============================
        # 音频状态跟踪
        # ============================
        self.current_bgm = None               # 当前播放的背景音乐
        self.current_se = None                # 当前播放的音效
        
        # ============================
        # 注册所有内置命令
        # ============================
        self.setup_commands()
        lg.info("命令系统初始化完成")
        
    def setup_commands(self):
        """
        注册所有内置命令处理器
        
        功能：
        - 注册各种类型的命令处理函数
        - 建立命令名到处理器的映射关系
        """
        lg.info("正在注册命令处理器...")
        
        # ============================
        # 音频相关命令
        # ============================
        self.register("se", self.handle_se)          # 音效播放
        self.register("bgm", self.handle_bgm)        # 背景音乐
        self.register("voice", self.handle_voice)    # 角色语音
        
        # ============================
        # 视觉效果命令
        # ============================
        self.register("bg", self.handle_bg)          # 背景切换
        self.register("chr", self.handle_chr)        # 显示角色立绘
        self.register("del_chr", self.handle_del_chr) # 删除角色立绘
        self.register("vfx", self.handle_vfx)        # 视觉特效
        
        # ============================
        # 流程控制命令
        # ============================
        self.register("wait", self.handle_wait)      # 等待延时
        self.register("jump", self.handle_jump)      # 脚本跳转
        
        # ============================
        # 游戏逻辑命令
        # ============================
        self.register("v", self.handle_variable)     # 变量控制
        self.register("choice", self.handle_choice)  # 分支选择
        self.register("flag", self.handle_flag)      # 标志设置
        
        # ============================
        # 文本显示效果命令
        # ============================
        self.register("color", self.handle_color)    # 文字颜色
        self.register("speed", self.handle_speed)    # 打字速度
        self.register("shake", self.handle_shake)    # 文字抖动
        
        lg.info(f"已注册 {len(self.command_handlers)} 个命令处理器")
		
    # ============================
    # 命令系统核心方法
    # ============================
    
    def register(self, command_name: str, handler):
        """
        注册命令处理器
        
        功能：
        - 将命令名与处理函数绑定
        - 支持动态添加新命令
        
        Args:
            command_name (str): 命令名称
            handler (callable): 命令处理函数
        """
        self.command_handlers[command_name] = handler
        lg.debug(f"已注册命令处理器: {command_name}")
        
    def parse_command(self, command_str: str) -> Tuple[str, List[str], Dict[str, str]]:
        """
        解析命令字符串为结构化数据
        
        功能：
        - 分离命令名、位置参数和关键字参数
        - 支持复杂的参数格式
        
        Args:
            command_str (str): 命令字符串，如 "se hit_story volume=80"
            
        Returns:
            tuple: (命令类型, 位置参数列表, 关键字参数字典)
            
        示例：
            输入: "se hit_story volume=80 loop=True"
            输出: ("se", ["hit_story"], {"volume": "80", "loop": "True"})
        """
        # 按空格分割命令字符串
        parts = command_str.strip().split()
        if not parts:
            return "", [], {}
            
        # 第一部分是命令类型
        cmd_type = parts[0]
        pos_args = []      # 位置参数列表
        kwargs = {}        # 关键字参数字典
        
        # 处理剩余参数
        for part in parts[1:]:
            if '=' in part:
                # 包含等号的是关键字参数
                key, value = part.split('=', 1)
                kwargs[key] = value
            else:
                # 不包含等号的是位置参数
                pos_args.append(part)
                
        return cmd_type, pos_args, kwargs
	
    # ============================
    # 音频命令处理器组
    # ============================
    
    def handle_se(self, args: List[str], kwargs: Dict[str, str]):
        """
        播放音效命令处理器
        
        功能：
        - 播放指定的音效文件
        - 支持音量和循环播放控制
        
        语法格式：
            <se 音效文件名 [volume=音量值] [loop=是否循环]>
            
        参数说明：
            - 音效文件名：必需，音效文件路径或名称
            - volume：可选，音量值(0-100)，默认100
            - loop：可选，是否循环播放(True/False)，默认False
            
        使用示例：
            <se hit_story volume=80>          # 播放hit_story音效，音量80%
            <se explosion volume=90 loop=False> # 播放explosion音效，不循环
        """
        if not args:
            lg.warning("se命令缺少音效文件名参数")
            return
            
        sound_file = args[0]                              # 音效文件名
        volume = int(kwargs.get('volume', 100))          # 音量值
        loop = kwargs.get('loop', 'False').lower() == 'true'  # 循环播放
        
        lg.info(f"执行音效播放命令 - 文件: {sound_file}, 音量: {volume}%, 循环: {loop}")
        
        # TODO: 实际的音频播放实现
        # self.game.audio_manager.play_sound(sound_file, volume/100.0, loop)
        
    def handle_bgm(self, args: List[str], kwargs: Dict[str, str]):
        """
        播放背景音乐命令处理器
        
        功能：
        - 播放或切换背景音乐
        - 支持音量控制和淡入效果
        
        语法格式：
            <bgm 音乐文件名 [volume=音量值] [fade_in=淡入时间]>
            
        参数说明：
            - 音乐文件名：必需，音乐文件路径或名称
            - volume：可选，音量值(0-100)，默认70
            - fade_in：可选，淡入时间(毫秒)，默认0(立即播放)
            
        使用示例：
            <bgm main_theme volume=70>              # 播放主题音乐，音量70%
            <bgm battle_music volume=80 fade_in=2000> # 播放战斗音乐，2秒淡入
        """
        if not args:
            lg.warning("bgm命令缺少音乐文件名参数")
            return
            
        music_file = args[0]                           # 音乐文件名
        volume = int(kwargs.get('volume', 70))         # 音量值（背景音乐默认较低）
        fade_in = int(kwargs.get('fade_in', 0))        # 淡入时间
        
        lg.info(f"执行背景音乐播放命令 - 文件: {music_file}, 音量: {volume}%, 淡入: {fade_in}ms")
        
        # TODO: 实际的背景音乐播放实现
        # self.game.audio_manager.play_music(music_file, volume/100.0, fade_in)
        
        # 记录当前播放的背景音乐
        self.current_bgm = music_file
        
    def handle_voice(self, args: List[str], kwargs: Dict[str, str]):
        """
        播放角色语音命令处理器
        
        功能：
        - 播放指定角色的语音
        - 支持语音音量控制
        
        语法格式：
            <voice 角色名 语音文件名 [volume=音量值]>
            
        参数说明：
            - 角色名：必需，说话的角色名称
            - 语音文件名：必需，语音文件路径或名称
            - volume：可选，音量值(0-100)，默认100
            
        使用示例：
            <voice 主角 hello volume=90>         # 主角说hello，音量90%
            <voice 女主 greeting>                # 女主说greeting，默认音量
        """
        if len(args) < 2:
            lg.warning("voice命令需要角色名和语音文件名两个参数")
            return
            
        character = args[0]                        # 角色名
        voice_file = args[1]                      # 语音文件名
        volume = int(kwargs.get('volume', 100))   # 音量值
        
        lg.info(f"执行角色语音播放命令 - 角色: {character}, 文件: {voice_file}, 音量: {volume}%")
        
    # ============================
    # 视觉效果命令处理器组
    # ============================
    
    def handle_bg(self, args: List[str], kwargs: Dict[str, str]):
        """
        切换背景命令处理器
        
        功能：
        - 切换游戏背景图片
        - 支持过渡效果和时长控制
        
        语法格式：
            <bg 背景文件名 [transition=过渡效果] [duration=持续时间]>
            
        参数说明：
            - 背景文件名：必需，背景图片文件路径或名称
            - transition：可选，过渡效果类型(fade/slide等)，默认fade
            - duration：可选，过渡持续时间(毫秒)，默认1000
            
        使用示例：
            <bg classroom>                        # 切换到教室背景
            <bg sunset transition=fade duration=1500> # 淡入切换到日落背景，1.5秒
        """
        if not args:
            lg.warning("bg命令缺少背景文件名参数")
            return
            
        bg_file = args[0]                               # 背景文件名
        transition = kwargs.get('transition', 'fade')  # 过渡效果
        duration = int(kwargs.get('duration', 1000))   # 过渡时长
        
        lg.info(f"执行背景切换命令 - 背景: {bg_file}, 过渡: {transition}, 时长: {duration}ms")
        
        # TODO: 实际的背景切换实现
        # self.game.graphics_manager.set_background(bg_file, transition, duration)    def handle_chr(self, args: List[str], kwargs: Dict[str, str]):
        """
        显示角色立绘命令处理器
        
        功能：
        - 显示或更新角色立绘
        - 支持表情、动作、位置等多种属性控制
        
        语法格式：
            <chr 角色名 [emotion=表情] [action=动作] [position=位置] 
                [preset=预设编号] [effect=特效] [fade_in=淡入时间]>
                
        参数说明：
            - 角色名：必需，要显示的角色名称
            - emotion：可选，表情名称，默认normal
            - action：可选，动作名称，默认stand
            - position：可选，显示位置(left/center/right)，默认center
            - preset：可选，预设动作编号，默认1
            - effect：可选，显示特效，默认none
            - fade_in：可选，淡入时间(毫秒)，默认500
            
        使用示例：
            <chr 主角>                               # 显示主角，默认设置
            <chr 女主 emotion=angry position=left>    # 左侧显示愤怒的女主
            <chr 配角 emotion=smile fade_in=800>     # 带微笑表情，800ms淡入
        """
        if not args:
            lg.warning("chr命令缺少角色名参数")
            return
            
        character = args[0]                           # 角色名
        emotion = kwargs.get('emotion', 'normal')     # 表情
        action = kwargs.get('action', 'stand')       # 动作
        position = kwargs.get('position', 'center')  # 位置
        preset = int(kwargs.get('preset', 1))        # 预设编号
        effect = kwargs.get('effect', 'none')        # 特效
        fade_in = int(kwargs.get('fade_in', 500))    # 淡入时间
        
        lg.info(f"执行角色立绘显示命令 - 角色: {character}, 表情: {emotion}, 位置: {position}, 淡入: {fade_in}ms")
        
        # TODO: 实际的角色立绘显示实现
        # self.game.graphics_manager.show_character(character, emotion, action, position, fade_in)
        
    def handle_del_chr(self, args: List[str], kwargs: Dict[str, str]):
        """
        删除角色立绘命令处理器
        
        功能：
        - 隐藏指定角色的立绘
        - 支持淡出效果
        
        语法格式：
            <del_chr 角色名 [fade_out=淡出时间]>
            
        参数说明：
            - 角色名：必需，要删除立绘的角色名称
            - fade_out：可选，淡出时间(毫秒)，默认500
            
        使用示例：
            <del_chr 主角>                    # 删除主角立绘，默认淡出
            <del_chr 女主 fade_out=800>      # 删除女主立绘，800ms淡出
        """
        if not args:
            lg.warning("del_chr命令缺少角色名参数")
            return
            
        character = args[0]                          # 角色名
        fade_out = int(kwargs.get('fade_out', 500)) # 淡出时间
        
        lg.info(f"执行角色立绘删除命令 - 角色: {character}, 淡出: {fade_out}ms")
        
        # TODO: 实际的角色立绘隐藏实现
        
    def handle_vfx(self, args: List[str], kwargs: Dict[str, str]):
        """
        播放视觉效果命令处理器
        
        功能：
        - 播放指定的视觉特效
        - 支持目标选择、持续时间和循环播放
        
        语法格式：
            <vfx 特效编号 [target=目标] [duration=持续时间] [loop=是否循环]>
            
        参数说明：
            - 特效编号：必需，要播放的特效ID
            - target：可选，特效目标(screen/character:角色名)，默认screen
            - duration：可选，持续时间(毫秒)，默认1000
            - loop：可选，是否循环播放(True/False)，默认False
            
        使用示例：
            <vfx 5>                                # 播放5号特效，默认设置
            <vfx 3 target=character:主角>           # 对主角播放3号特效
            <vfx 7 duration=2000 loop=True>        # 播放7号特效，2秒，循环
        """
        if not args:
            lg.warning("vfx命令缺少特效编号参数")
            return
            
        effect_id = int(args[0])                        # 特效编号
        target = kwargs.get('target', 'screen')        # 目标
        duration = int(kwargs.get('duration', 1000))   # 持续时间
        loop = kwargs.get('loop', 'False').lower() == 'true'  # 循环播放
        
        lg.info(f"执行视觉特效命令 - ID: {effect_id}, 目标: {target}, 时长: {duration}ms, 循环: {loop}")
        
        # TODO: 实际的视觉特效播放实现
        # self.game.graphics_manager.play_effect(effect_id, target, duration, loop)
        
    # ============================
    # 流程控制命令处理器组
    # ============================
    
    def handle_wait(self, args: List[str], kwargs: Dict[str, str]):
        """
        等待指定时间命令处理器
        
        功能：
        - 暂停游戏执行指定的时间
        - 用于控制剧情节奏
        
        语法格式：
            <wait 毫秒数>
            
        参数说明：
            - 毫秒数：必需，等待的时间长度（毫秒）
            
        使用示例：
            <wait 2000>    # 等待2秒
            <wait 500>     # 等待0.5秒
        """
        if not args:
            lg.warning("wait命令缺少等待时间参数")
            return
            
        try:
            wait_time = int(args[0])                                # 等待时间
            self.wait_until = pygame.time.get_ticks() + wait_time  # 设置等待结束时间
            lg.info(f"开始等待: {wait_time}ms")
        except ValueError:
            lg.warning(f"wait命令参数无效: {args[0]}")
            
    def handle_jump(self, args: List[str], kwargs: Dict[str, str]):
        """
        跳转到指定章节或标签命令处理器
        
        功能：
        - 跳转到脚本的其他部分
        - 支持条件跳转
        
        语法格式：
            <jump 目标位置 [condition=条件标志]>
            
        参数说明：
            - 目标位置：必需，跳转的章节名或标签名
            - condition：可选，跳转条件，只有满足条件才跳转
            
        使用示例：
            <jump chapter_2>                     # 无条件跳转到第2章
            <jump ending_good condition=love>    # 如果love标志为true则跳转
        """
        if not args:
            lg.warning("jump命令缺少目标位置参数")
            return
            
        target = args[0]                        # 跳转目标
        condition = kwargs.get('condition')    # 跳转条件
        
        if condition:
            # 检查跳转条件是否满足
            # TODO: 实际的条件检查实现
            # flag_value = self.game.flags.get(condition, False)
            # if not flag_value:
            #     lg.info(f"跳转条件不满足: {condition}")
            #     return
            lg.info(f"检查跳转条件: {condition}")
            
        lg.info(f"执行跳转命令 - 目标: {target}")
        
        # TODO: 实际的跳转实现
        # self.game.script_manager.jump_to(target)
        
    # ============================
    # 游戏逻辑命令处理器组
    # ============================
    
    def handle_variable(self, args: List[str], kwargs: Dict[str, str]):
        """
        控制游戏变量命令处理器
        
        功能：
        - 设置、修改游戏变量值
        - 支持多种数学操作
        
        语法格式：
            <v 变量名 操作符 值>
            
        参数说明：
            - 变量名：必需，要操作的变量名称
            - 操作符：必需，操作类型(set/add/sub/=/+/-)
            - 值：必需，操作的数值
            
        使用示例：
            <v money set 1000>      # 设置金钱为1000
            <v hp add 50>           # 增加50点生命值
            <v affection_主角 + 10>  # 主角好感度+10
        """
        if len(args) < 3:
            lg.warning("v命令需要变量名、操作符和值三个参数")
            return
            
        var_name = args[0]          # 变量名
        operator = args[1]          # 操作符
        value = args[2]             # 操作值
        
        try:
            # 解析数值（支持整数和浮点数）
            if '.' in value:
                num_value = float(value)
            else:
                num_value = int(value)
                
            lg.info(f"执行变量操作命令 - 变量: {var_name}, 操作: {operator}, 值: {num_value}")
            
            # TODO: 实际的变量操作实现
            # current = self.game.variable_manager.get(var_name, 0)
            # if operator in ('set', '='):
            #     new_value = num_value
            # elif operator in ('add', '+'):
            #     new_value = current + num_value
            # elif operator in ('sub', '-'):
            #     new_value = current - num_value
            # else:
            #     lg.warning(f"未知的操作符: {operator}")
            #     return
            # self.game.variable_manager.set(var_name, new_value)
            
        except ValueError:
            lg.warning(f"v命令数值参数无效: {value}")
            
    def handle_choice(self, args: List[str], kwargs: Dict[str, str]):
        """
        显示分支选择命令处理器
        
        功能：
        - 显示选择分支界面
        - 支持超时和默认选项
        
        语法格式：
            <choice 选项1 选项2 [选项3] [选项4] [timeout=超时时间] [default=默认选项]>
            
        参数说明：
            - 选项1-4：必需至少2个，选择分支的文本
            - timeout：可选，自动选择的超时时间(秒)，0表示无超时
            - default：可选，超时时默认选项编号(1-4)
            
        使用示例：
            <choice 去左边 去右边>                    # 简单二选一
            <choice 攻击 防御 逃跑 timeout=10>       # 三选一，10秒超时
            <choice 同意 拒绝 default=2>             # 二选一，默认选择"拒绝"
        """
        if len(args) < 2:
            lg.warning("choice命令至少需要2个选项")
            return
            
        options = args                                      # 选项列表
        timeout = int(kwargs.get('timeout', 0))           # 超时时间(0表示无超时)
        default = int(kwargs.get('default', 1))           # 默认选项编号
        
        lg.info(f"显示分支选择命令 - 选项: {options}, 超时: {timeout}s, 默认: 选项{default}")
        
        # TODO: 实际的分支选择界面实现
        # self.game.ui_manager.show_choice(options, timeout, default)
        
    def handle_flag(self, args: List[str], kwargs: Dict[str, str]):
        """
        设置或检查标志命令处理器
        
        功能：
        - 设置游戏标志状态
        - 检查标志状态
        
        语法格式：
            <flag set 标志名 [value=True/False]>
            <flag check 标志名>
            
        参数说明：
            - set/check：必需，操作类型
            - 标志名：必需，标志的名称
            - value：可选，设置时的值(True/False)，默认True
            
        使用示例：
            <flag set met_king>              # 设置"遇见国王"标志为true
            <flag set bad_ending value=False> # 设置"坏结局"标志为false
            <flag check good_ending>         # 检查"好结局"标志状态
        """
        if len(args) < 2:
            lg.warning("flag命令需要操作类型和标志名")
            return
            
        operation = args[0]             # 操作类型
        flag_name = args[1]             # 标志名
        
        if operation == 'set':
            # 设置标志
            value = kwargs.get('value', 'True').lower() == 'true'
            lg.info(f"设置标志: {flag_name} = {value}")
            # TODO: 实际的标志设置实现
            # self.game.flag_manager.set(flag_name, value)
        elif operation == 'check':
            # 检查标志
            lg.info(f"检查标志: {flag_name}")
            # TODO: 实际的标志检查实现
            # flag_value = self.game.flag_manager.get(flag_name, False)
            # lg.info(f"标志 {flag_name} 的值: {flag_value}")
        else:
            lg.warning(f"未知的flag操作: {operation}")
            
    # ============================
    # 文本显示效果命令处理器组
    # ============================
    
    def handle_color(self, args: List[str], kwargs: Dict[str, str]):
        """
        改变文字颜色命令处理器
        
        功能：
        - 设置后续文字的显示颜色
        - 支持多种颜色格式
        
        语法格式：
            <color 颜色值>
            
        参数说明：
            - 颜色值：必需，颜色值(#RRGGBB, red, blue等)
            
        使用示例：
            <color #FF0000>    # 设置为红色
            <color blue>       # 设置为蓝色
        """
        if not args:
            lg.warning("color命令缺少颜色值参数")
            return
            
        color_str = args[0]     # 颜色值
        lg.info(f"设置文字颜色: {color_str}")
        
        # TODO: 实际的文字颜色设置实现
        # self.game.text_renderer.set_color(color_str)
        
    def handle_speed(self, args: List[str], kwargs: Dict[str, str]):
        """
        修改打字速度命令处理器
        
        功能：
        - 调整文字显示的速度
        - 支持临时和永久调整
        
        语法格式：
            <speed 速度值 [duration=持续时间]>
            
        参数说明：
            - 速度值：必需，每个字符的显示间隔(毫秒)
            - duration：可选，持续时间(毫秒)，默认为永久
            
        使用示例：
            <speed 50>                    # 设置打字速度为50ms/字，永久
            <speed 100 duration=5000>     # 临时设置5秒内100ms/字
        """
        if not args:
            lg.warning("speed命令缺少速度值参数")
            return
            
        try:
            speed = int(args[0])                        # 速度值
            duration = kwargs.get('duration', 'permanent')  # 持续时间
            
            lg.info(f"设置打字速度: {speed}ms/字, 持续时间: {duration}")
            
            # TODO: 实际的打字速度设置实现
            # if duration == 'permanent':
            #     self.game.text_renderer.set_speed(speed)
            # else:
            #     self.game.text_renderer.set_speed_temporary(speed, int(duration))
            
        except ValueError:
            lg.warning(f"speed命令速度值无效: {args[0]}")
            
    def handle_shake(self, args: List[str], kwargs: Dict[str, str]):
        """
        文字抖动效果命令处理器
        
        功能：
        - 为文字添加抖动效果
        - 用于表现强烈情感或重要信息
        
        语法格式：
            <shake 强度值>
            
        参数说明：
            - 强度值：必需，抖动强度(像素)
            
        使用示例：
            <shake 5>     # 应用5像素的抖动效果
            <shake 10>    # 应用10像素的强烈抖动
        """
        if not args:
            lg.warning("shake命令缺少强度值参数")
            return
            
        try:
            intensity = int(args[0])     # 抖动强度
            lg.info(f"应用抖动效果: 强度={intensity}像素")
            
            # TODO: 实际的文字抖动效果实现
            # self.game.text_renderer.set_shake_effect(intensity)
            
        except ValueError:
            lg.warning(f"shake命令强度值无效: {args[0]}")
			
    # ============================
    # 命令执行核心接口
    # ============================
    
    def execute_command(self, command_str: str):
        """
        执行单个命令字符串
        
        功能：
        - 解析命令字符串
        - 查找对应的处理器
        - 执行命令并处理异常
        
        Args:
            command_str (str): 完整的命令字符串，包含或不包含尖括号
            
        示例：
            execute_command("<se hit_story volume=80>")
            execute_command("bgm main_theme")
        """
        lg.debug(f"准备执行命令: {command_str}")
        
        # 去除尖括号（如果有的话）
        if command_str.startswith('<') and command_str.endswith('>'):
            content = command_str[1:-1].strip()
        else:
            content = command_str.strip()
            
        # 解析命令
        cmd_type, pos_args, kwargs = self.parse_command(content)
        
        # 执行命令
        if cmd_type in self.command_handlers:
            try:
                lg.debug(f"执行命令处理器: {cmd_type}")
                self.command_handlers[cmd_type](pos_args, kwargs)
            except Exception as e:
                lg.error(f"命令执行失败: {command_str}")
                lg.error(f"错误详情: {e}")
        else:
            lg.warning(f"未找到命令处理器: {cmd_type}")
            lg.warning(f"已注册的命令: {list(self.command_handlers.keys())}")
    
    # ============================
    # 命令系统状态管理
    # ============================
    
    def is_waiting(self) -> bool:
        """
        检查命令系统是否处于等待状态
        
        功能：
        - 检查wait命令设置的等待时间是否结束
        - 用于暂停游戏其他更新逻辑
        
        Returns:
            bool: True表示仍在等待，False表示等待结束
        """
        if self.wait_until == 0:
            return False  # 没有等待任务
            
        current_time = pygame.time.get_ticks()
        if current_time >= self.wait_until:
            # 等待时间已结束
            self.wait_until = 0
            lg.debug("等待时间结束")
            return False
            
        return True  # 仍在等待中
        
    def update(self):
        """
        每帧更新命令系统状态
        
        功能：
        - 更新等待状态
        - 处理持续性命令的状态
        - 可扩展其他需要每帧更新的命令逻辑
        """
        # 更新等待状态（在is_waiting中自动处理）
        if self.is_waiting():
            # 等待期间可以显示等待指示器或执行其他逻辑
            pass
            
        # TODO: 其他需要每帧更新的命令逻辑
        # 例如：动画效果、渐变效果等
            
    def reset(self):
        """
        重置命令系统状态
        
        功能：
        - 清除等待状态
        - 保留需要持续的状态（如BGM）
        - 准备新的命令序列执行
        """
        lg.info("重置命令系统状态")
        
        # 清除等待状态
        self.wait_until = 0
        
        # 注意：这里故意保留current_bgm等需要持续的状态
        # 如果需要完全重置，可以调用stop_all_audio()
        
    def stop_all_audio(self):
        """
        停止所有音频播放
        
        功能：
        - 停止背景音乐
        - 停止所有音效
        - 清除音频状态记录
        """
        lg.info("停止所有音频播放")
        
        if self.current_bgm:
            lg.info(f"停止背景音乐: {self.current_bgm}")
            # TODO: 实际的音乐停止实现
            # self.game.audio_manager.stop_music(fade_out=1000)
            self.current_bgm = None
            
        # TODO: 停止所有音效的实现
        # self.game.audio_manager.stop_all_sounds()
        
        lg.info("所有音频已停止")