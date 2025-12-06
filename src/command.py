# command_design.py
from loguru import logger as lg
import pygame
from typing import Dict, List, Any, Optional, Tuple, Union

class CommandSystem:
	"""命令系统 - 负责解析和执行文本中的命令符"""
	
	def __init__(self, game_instance):
		"""
		初始化命令系统
		
		Args:
			game_instance: 游戏实例，用于访问游戏资源和状态
		"""
		self.game = game_instance
		self.command_handlers = {}
		self.setup_commands()
		
		# 当前激活的命令状态
		self.active_commands: Dict[str, Any] = {}
		self.wait_until = 0  # 等待直到的时间戳（毫秒）
		self.current_bgm = None
		self.current_se = None
		
	def setup_commands(self):
		"""注册所有命令处理器"""
		# 音频命令
		self.register("se", self.handle_se)      # 音效
		self.register("bgm", self.handle_bgm)    # 背景音乐
		self.register("voice", self.handle_voice) # 语音
		
		# 视觉命令
		self.register("bg", self.handle_bg)      # 背景
		self.register("chr", self.handle_chr)    # 角色立绘
		self.register("del_chr", self.handle_del_chr) # 删除立绘
		self.register("vfx", self.handle_vfx)    # 视觉效果
		
		# 流程控制命令
		self.register("wait", self.handle_wait)  # 等待
		self.register("jump", self.handle_jump)  # 跳转
		
		# 游戏逻辑命令
		self.register("v", self.handle_variable) # 变量控制
		self.register("choice", self.handle_choice) # 分支选择
		self.register("flag", self.handle_flag)  # 标志设置
		
		# 文本显示命令
		self.register("color", self.handle_color) # 文字颜色
		self.register("speed", self.handle_speed) # 打字速度
		self.register("shake", self.handle_shake) # 文字抖动
		
	def register(self, command_name: str, handler):
		"""注册命令处理器"""
		self.command_handlers[command_name] = handler
		
	def parse_command(self, command_str: str) -> Tuple[str, List[str], Dict[str, str]]:
		"""
		解析命令字符串
		
		Args:
			command_str: 命令字符串，如 "se hit_story volume=80"
			
		Returns:
			tuple: (命令类型, 位置参数列表, 关键字参数字典)
		"""
		parts = command_str.strip().split()
		if not parts:
			return "", [], {}
			
		cmd_type = parts[0]
		pos_args = []
		kwargs = {}
		
		for part in parts[1:]:
			if '=' in part:
				key, value = part.split('=', 1)
				kwargs[key] = value
			else:
				pos_args.append(part)
				
		return cmd_type, pos_args, kwargs
	
	# ========== 音频命令处理器 ==========
	
	def handle_se(self, args: List[str], kwargs: Dict[str, str]):
		"""
		播放音效
		
		语法: <se 音效文件名 [volume=80] [loop=False]>
		示例: <se hit_story volume=80>
		"""
		if not args:
			lg.warning("se命令缺少音效文件名")
			return
			
		sound_file = args[0]
		volume = int(kwargs.get('volume', 100))
		loop = kwargs.get('loop', 'False').lower() == 'true'
		
		lg.info(f"播放音效: {sound_file}, 音量: {volume}%, 循环: {loop}")
		# 这里调用游戏实例的音频播放器
		# self.game.audio.play_sound(sound_file, volume/100.0, loop)
		
	def handle_bgm(self, args: List[str], kwargs: Dict[str, str]):
		"""
		播放背景音乐
		
		语法: <bgm 音乐文件名 [volume=70] [fade_in=1000]>
		示例: <bgm main_theme volume=70 fade_in=2000>
		"""
		if not args:
			lg.warning("bgm命令缺少音乐文件名")
			return
			
		music_file = args[0]
		volume = int(kwargs.get('volume', 70))
		fade_in = int(kwargs.get('fade_in', 0))
		
		lg.info(f"播放背景音乐: {music_file}, 音量: {volume}%, 淡入: {fade_in}ms")
		# self.game.audio.play_music(music_file, volume/100.0, fade_in)
		self.current_bgm = music_file
		
	def handle_voice(self, args: List[str], kwargs: Dict[str, str]):
		"""
		播放角色语音
		
		语法: <voice 角色名 语音文件名 [volume=100]>
		示例: <voice 主角 hello volume=90>
		"""
		if len(args) < 2:
			lg.warning("voice命令需要角色名和语音文件名")
			return
			
		character = args[0]
		voice_file = args[1]
		volume = int(kwargs.get('volume', 100))
		
		lg.info(f"播放角色语音: {character} - {voice_file}, 音量: {volume}%")
		# self.game.audio.play_voice(voice_file, volume/100.0)
		
	# ========== 视觉命令处理器 ==========
	
	def handle_bg(self, args: List[str], kwargs: Dict[str, str]):
		"""
		切换背景
		
		语法: <bg 背景文件名 [transition=fade] [duration=1000]>
		示例: <bg classroom transition=fade duration=1500>
		"""
		if not args:
			lg.warning("bg命令缺少背景文件名")
			return
			
		bg_file = args[0]
		transition = kwargs.get('transition', 'fade')
		duration = int(kwargs.get('duration', 1000))
		
		lg.info(f"切换背景: {bg_file}, 过渡: {transition}, 时长: {duration}ms")
		# self.game.graphics.set_background(bg_file, transition, duration)
		
	def handle_chr(self, args: List[str], kwargs: Dict[str, str]):
		"""
		显示角色立绘
		
		语法: <chr 角色名 [emotion=normal] [action=stand] [position=center] 
				[preset=1] [effect=none] [fade_in=500]>
		示例: <chr 主角 emotion=angry position=left fade_in=800>
		"""
		if not args:
			lg.warning("chr命令缺少角色名")
			return
			
		character = args[0]
		emotion = kwargs.get('emotion', 'normal')
		action = kwargs.get('action', 'stand')
		position = kwargs.get('position', 'center')
		preset = int(kwargs.get('preset', 1))
		effect = kwargs.get('effect', 'none')
		fade_in = int(kwargs.get('fade_in', 500))
		
		lg.info(f"显示角色立绘: {character}, 表情: {emotion}, 位置: {position}")
		# self.game.graphics.show_character(character, emotion, position, fade_in)
		
	def handle_del_chr(self, args: List[str], kwargs: Dict[str, str]):
		"""
		删除角色立绘
		
		语法: <del_chr 角色名 [fade_out=500]>
		示例: <del_chr 主角 fade_out=800>
		"""
		if not args:
			lg.warning("del_chr命令缺少角色名")
			return
			
		character = args[0]
		fade_out = int(kwargs.get('fade_out', 500))
		
		lg.info(f"删除角色立绘: {character}, 淡出: {fade_out}ms")
		# self.game.graphics.hide_character(character, fade_out)
		
	def handle_vfx(self, args: List[str], kwargs: Dict[str, str]):
		"""
		播放视觉效果
		
		语法: <vfx 特效编号 [target=screen] [duration=1000] [loop=False]>
		示例: <vfx 5 target=character:主角 duration=2000>
		"""
		if not args:
			lg.warning("vfx命令缺少特效编号")
			return
			
		effect_id = int(args[0])
		target = kwargs.get('target', 'screen')
		duration = int(kwargs.get('duration', 1000))
		loop = kwargs.get('loop', 'False').lower() == 'true'
		
		lg.info(f"播放视觉效果: ID={effect_id}, 目标: {target}, 时长: {duration}ms")
		# self.game.graphics.play_effect(effect_id, target, duration, loop)
		
	# ========== 流程控制命令处理器 ==========
	
	def handle_wait(self, args: List[str], kwargs: Dict[str, str]):
		"""
		等待指定时间
		
		语法: <wait 毫秒数>
		示例: <wait 2000>
		"""
		if not args:
			lg.warning("wait命令缺少等待时间")
			return
			
		try:
			wait_time = int(args[0])
			self.wait_until = pygame.time.get_ticks() + wait_time
			lg.info(f"开始等待: {wait_time}ms")
		except ValueError:
			lg.warning(f"wait命令参数无效: {args[0]}")
			
	def handle_jump(self, args: List[str], kwargs: Dict[str, str]):
		"""
		跳转到指定章节或标签
		
		语法: <jump 目标位置 [condition=flag_name]>
		示例: <jump chapter_2>
			  <jump label_end condition=good_end>
		"""
		if not args:
			lg.warning("jump命令缺少目标位置")
			return
			
		target = args[0]
		condition = kwargs.get('condition')
		
		if condition:
			# 检查条件是否满足
			# flag_value = self.game.flags.get(condition, False)
			# if not flag_value:
			#     lg.info(f"跳转条件不满足: {condition}")
			#     return
			pass
			
		lg.info(f"跳转到: {target}")
		# self.game.jump_to(target)
		
	# ========== 游戏逻辑命令处理器 ==========
	
	def handle_variable(self, args: List[str], kwargs: Dict[str, str]):
		"""
		控制游戏变量
		
		语法: <v 变量名 操作符 值>
		示例: <v money add 100>
			  <v hp set 50>
			  <v affection_主角 += 10>
		"""
		if len(args) < 3:
			lg.warning("v命令需要变量名、操作符和值")
			return
			
		var_name = args[0]
		operator = args[1]
		value = args[2]
		
		try:
			# 解析数值
			if '.' in value:
				num_value = float(value)
			else:
				num_value = int(value)
				
			# 执行操作
			# current = self.game.variables.get(var_name, 0)
			# if operator == 'set' or operator == '=':
			#     new_value = num_value
			# elif operator == 'add' or operator == '+':
			#     new_value = current + num_value
			# elif operator == 'sub' or operator == '-':
			#     new_value = current - num_value
			# else:
			#     lg.warning(f"未知的操作符: {operator}")
			#     return
				
			# self.game.variables[var_name] = new_value
			lg.info(f"修改变量: {var_name} {operator} {value}")
			
		except ValueError:
			lg.warning(f"v命令参数无效: {args}")
			
	def handle_choice(self, args: List[str], kwargs: Dict[str, str]):
		"""
		显示分支选择
		
		语法: <choice 选项1 选项2 [选项3] [选项4] [timeout=0] [default=1]>
		示例: <choice 去左边 去右边 留在原地>
		"""
		if len(args) < 2:
			lg.warning("choice命令至少需要2个选项")
			return
			
		options = args
		timeout = int(kwargs.get('timeout', 0))  # 0表示无超时
		default = int(kwargs.get('default', 1))  # 默认选项编号
		
		lg.info(f"显示分支选择: {options}")
		# 这里应该触发游戏显示选择界面
		# self.game.show_choice(options, timeout, default)
		
	def handle_flag(self, args: List[str], kwargs: Dict[str, str]):
		"""
		设置或检查标志
		
		语法: <flag set 标志名 [value=True]>
			  <flag check 标志名>
		示例: <flag set met_king>
			  <flag check good_ending>
		"""
		if len(args) < 2:
			lg.warning("flag命令需要操作类型和标志名")
			return
			
		operation = args[0]
		flag_name = args[1]
		
		if operation == 'set':
			value = kwargs.get('value', 'True').lower() == 'true'
			# self.game.flags[flag_name] = value
			lg.info(f"设置标志: {flag_name} = {value}")
		elif operation == 'check':
			# flag_value = self.game.flags.get(flag_name, False)
			lg.info(f"检查标志: {flag_name}")
		else:
			lg.warning(f"未知的flag操作: {operation}")
			
	# ========== 文本显示命令处理器 ==========
	
	def handle_color(self, args: List[str], kwargs: Dict[str, str]):
		"""
		改变文字颜色
		
		语法: <color 颜色值>文本</color>
		示例: <color #FF0000>重要！</color>
		"""
		if not args:
			lg.warning("color命令缺少颜色值")
			return
			
		color_str = args[0]
		# 这里应该将颜色应用到后续文本
		lg.info(f"设置文字颜色: {color_str}")
		
	def handle_speed(self, args: List[str], kwargs: Dict[str, str]):
		"""
		修改打字速度
		
		语法: <speed 速度值 [duration=永久]>
		示例: <speed 50>  # 每个字50ms
			  <speed 100 duration=5000>  # 5秒内使用100ms速度
		"""
		if not args:
			lg.warning("speed命令缺少速度值")
			return
			
		try:
			speed = int(args[0])
			duration = kwargs.get('duration', 'permanent')
			lg.info(f"设置打字速度: {speed}ms/字, 持续时间: {duration}")
			# self.game.text_speed = speed
		except ValueError:
			lg.warning(f"speed命令参数无效: {args[0]}")
			
	def handle_shake(self, args: List[str], kwargs: Dict[str, str]):
		"""
		文字抖动效果
		
		语法: <shake 强度>文本</shake>
		示例: <shake 5>危险！</shake>
		"""
		if not args:
			lg.warning("shake命令缺少强度值")
			return
			
		try:
			intensity = int(args[0])
			lg.info(f"应用抖动效果: 强度={intensity}")
		except ValueError:
			lg.warning(f"shake命令参数无效: {args[0]}")
			
	# ========== 命令执行接口 ==========
	
	def execute_command(self, command_str: str):
		"""执行单个命令字符串"""
		# 去掉尖括号
		if command_str.startswith('<') and command_str.endswith('>'):
			content = command_str[1:-1].strip()
		else:
			content = command_str.strip()
			
		cmd_type, pos_args, kwargs = self.parse_command(content)
		
		if cmd_type in self.command_handlers:
			try:
				self.command_handlers[cmd_type](pos_args, kwargs)
			except Exception as e:
				lg.error(f"执行命令出错: {command_str}, 错误: {e}")
		else:
			lg.warning(f"未知命令: {cmd_type}")
			
	def is_waiting(self) -> bool:
		"""检查是否处于等待状态"""
		if self.wait_until == 0:
			return False
		current_time = pygame.time.get_ticks()
		if current_time >= self.wait_until:
			self.wait_until = 0
			return False
		return True
		
	def update(self):
		"""每帧更新命令系统状态"""
		# 更新等待状态
		if self.is_waiting():
			# 可以在这里添加等待时的视觉效果，比如显示等待图标
			pass
			
	def reset(self):
		"""重置命令系统状态"""
		self.wait_until = 0
		# 保留BGM等需要持续的状态
		
	def stop_all_audio(self):
		"""停止所有音频"""
		lg.info("停止所有音频")
		if self.current_bgm:
			# self.game.audio.stop_music(fade_out=1000)
			self.current_bgm = None
		# self.game.audio.stop_all_sounds()