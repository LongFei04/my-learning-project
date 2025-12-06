# 在游戏类中使用命令系统
class Game:
	def __init__(self):
		# ... 其他初始化代码 ...
		self.command_system = CommandSystem(self)
		
	def parse_text_with_commands(self, text: str):
		"""解析包含命令的文本"""
		result = []
		i = 0
		while i < len(text):
			# 查找命令开始符
			if text[i] == '<':
				# 找到命令结束符
				end = text.find('>', i)
				if end != -1:
					# 如果之前有文本，添加到结果
					if i > 0:
						result.append(('text', text[:i]))
					# 添加命令
					command = text[i:end+1]
					result.append(('command', command))
					# 移动索引
					text = text[end+1:]
					i = 0
				else:
					# 没有找到结束符，按文本处理
					break
			else:
				i += 1
				
		# 添加剩余的文本
		if text:
			result.append(('text', text))
			
		return result
		
	def process_text(self, parsed_text):
		"""处理解析后的文本"""
		for token_type, content in parsed_text:
			if token_type == 'text':
				# 显示文本（支持打字机效果）
				self.display_text(content)
			elif token_type == 'command':
				# 执行命令
				self.command_system.execute_command(content)
				
	def update(self):
		"""游戏更新循环"""
		# 更新命令系统
		self.command_system.update()
		
		# 如果处于等待状态，暂停文本显示
		if self.command_system.is_waiting():
			return
			
		# 否则继续显示文本
		# ... 其他更新逻辑 ...