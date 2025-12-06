# textbox.py
import pygame
import config
from loguru import logger as lg



class TextBox:
	def __init__(self, screen_width, screen_height):
		self.width = config.TEXTBOX_WIDTH
		self.height = config.TEXTBOX_HEIGHT
		self.x = (screen_width - self.width) // 2
		self.y = screen_height - self.height - config.TEXTBOX_MARGIN_BOTTOM
		
		# 文本位置
		self.text_x = self.x + config.TEXTBOX_PADDING_X
		self.text_y = self.y + config.TEXTBOX_PADDING_Y
		
		# 计算文本框内部可用宽度
		self.text_area_width = self.width - 2 * config.TEXTBOX_PADDING_X
		lg.info(f"文本框可用宽度: {self.text_area_width}px")
		
		# 线条位置
		self.line_start = (self.x + config.LINE_PADDING, self.y + config.LINE_Y_OFFSET)
		self.line_end = (self.x + self.width - config.LINE_PADDING, self.y + config.LINE_Y_OFFSET)
		
		# 打字机效果参数
		self.all_text = ""  # 所有文字
		self.display_lines = []  # 存储当前显示的行
		self.current_char_index = 0  # 当前已显示的字符索引
		self.last_text_time = 0  # 上次弹字的时间
		self.is_done = False  # 完成状态
		self.font = None  # 存储字体对象
		
		# 多行文本参数
		self.line_spacing = 5  # 行间距
		self.max_lines = 4  # 最大显示行数
		self.line_height = 0  # 行高（根据字体计算）


	# ----------------------------------------------------------------------------------
	# 自动换行相关方法开始
	# ----------------------------------------------------------------------------------

	def wrap_text(self, text_to_wrap, is_complete=False):
		"""文本换行算法 - 统一使用这个函数"""
		if not self.font:
			return [text_to_wrap] if text_to_wrap else ['']
		
		lines = []
		words = text_to_wrap.split(' ') if text_to_wrap else []
		current_line = ''
		
		for word in words:
			# 测试添加单词后是否超过宽度
			test_line = f"{current_line} {word}" if current_line else word
			test_width = self.font.size(test_line)[0]
			
			if test_width <= self.text_area_width:
				current_line = test_line
			else:
				# 如果当前单词本身就超过一行
				if self.font.size(word)[0] > self.text_area_width:
					# 处理长单词（如无空格的长字符串）
					if current_line:
						lines.append(current_line)
						current_line = ''
					
					# 将长单词分割成多行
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
							# 如果单个字符就超宽（不太可能），至少放一个字符
							lines.append(temp_word[0])
							temp_word = temp_word[1:]
				else:
					# 保存当前行，开始新行
					if current_line:
						lines.append(current_line)
					current_line = word
		
		# 添加最后一行
		if current_line:
			lines.append(current_line)
		
		# 处理空文本
		if not lines and not current_line:
			lines = ['']
		
		# 限制最大行数（只在显示完整文本时）
		if is_complete and len(lines) > self.max_lines:
			lines = lines[:self.max_lines]
			# 如果最后一行太长，截断并添加省略号
			last_line = lines[-1]
			while self.font.size(last_line + "...")[0] > self.text_area_width and len(last_line) > 1:
				last_line = last_line[:-1]
			lines[-1] = last_line + "..."
		
		return lines

	# ----------------------------------------------------------------------------------
	# 自动换行相关方法结束
	# ----------------------------------------------------------------------------------



	def set_text(self, text, font=None):
		"""设置要显示的文本，如果有字体则进行自动换行"""
		self.all_text = text
		
		# 如果有字体，进行自动换行处理
		if font:
			self.font = font
			self.line_height = font.get_height() + self.line_spacing
			lg.info(f"字体高度: {font.get_height()}px, 行高: {self.line_height}px")
		else:
			# 如果没有字体，保持原有逻辑
			lg.warning("没有传入字体对象，文本可能无法正确换行")
		
		# 初始化显示行（开始时空的）
		self.display_lines = [''] * self.max_lines
		
		lg.info(f"设置文本成功，文本长度: {len(text)}")
		lg.info(f"文本框位置: x={self.x}, y={self.y}, 宽度={self.width}, 高度={self.height}")
		lg.info(f"文本起始位置: x={self.text_x}, y={self.text_y}")
		
		self.current_char_index = 0
		self.is_done = False
		self.last_text_time = 0


	def update(self, current_time):
		"""更新打字机效果（支持多行实时换行）- 简化版本"""
		if self.is_done:
			return
		
		# 检查是否到了该弹下一个字的时间
		if current_time - self.last_text_time > config.TEXT_WAIT_TIME:
			self.last_text_time = current_time
			
			# 如果还有字符没显示
			if self.current_char_index < len(self.all_text):
				# 显示下一个字符
				self.current_char_index += 1
				
				# 获取当前已显示的文本
				text_to_show = self.all_text[:self.current_char_index]
				
				# 对当前已显示的文本进行实时换行
				temp_lines = self.wrap_text(text_to_show)
				
				# 清空所有显示行
				self.display_lines = [''] * self.max_lines
				
				# 将实时换行的结果复制到显示行，确保不超过最大行数
				for i in range(min(len(temp_lines), self.max_lines)):
					self.display_lines[i] = temp_lines[i]
				
				# 检查是否所有字符都已显示
				if self.current_char_index >= len(self.all_text):
					self.is_done = True
					# 当文本显示完成后，使用完整换行算法重新计算一次（确保格式一致）
					final_lines = self.wrap_text(self.all_text, is_complete=True)
					self.display_lines = [''] * self.max_lines
					for i in range(min(len(final_lines), self.max_lines)):
						self.display_lines[i] = final_lines[i]
					lg.info("文本显示完成")
			else:
				self.is_done = True


	def draw(self, screen, font=None):
		"""绘制文本框和多行文本"""
		# 使用存储的字体或传入的字体
		draw_font = self.font if self.font else font
		if not draw_font:
			lg.error("没有可用的字体对象")
			return
		
		# 绘制文本框背景
		pygame.draw.rect(screen, config.TEXTBOX_COLOR, (self.x, self.y, self.width, self.height))
		
		# 绘制文本框边框
		pygame.draw.rect(screen, config.TEXTBOX_SIDE_COLOR, (self.x, self.y, self.width, self.height), 2)
		
		# 绘制横线
		pygame.draw.line(screen, config.LINE_COLOR, self.line_start, self.line_end)
		
		# 绘制多行文本
		for i, line_text in enumerate(self.display_lines):
			if line_text:  # 只绘制有内容的行
				try:
					text_surface = draw_font.render(line_text, True, config.WHITE)
					y_pos = self.text_y + i * self.line_height
					# 检查是否超出文本框
					if y_pos + draw_font.get_height() <= self.y + self.height:
						screen.blit(text_surface, (self.text_x, y_pos))
					else:
						lg.warning(f"第{i+1}行文本位置超出文本框: y={y_pos}")
				except Exception as e:
					lg.error(f"绘制第{i+1}行时出错: {e}, 文本内容: '{line_text}'")


	def is_text_done(self):
		"""检查文本是否显示完毕"""
		return self.is_done


	def done_text(self):
		"""立即显示所有文本"""
		# 使用完整换行算法
		final_lines = self.wrap_text(self.all_text, is_complete=True)
		self.display_lines = [''] * self.max_lines
		for i in range(min(len(final_lines), self.max_lines)):
			self.display_lines[i] = final_lines[i]
		self.is_done = True
		self.current_char_index = len(self.all_text)


	# ----------------------------------------------------------------------------------
	# 外部接口方法
	# ----------------------------------------------------------------------------------

	def get_display_text(self):
		"""获取当前显示的文本（可用于外部处理）"""
		return "\n".join(self.display_lines)


	def clear(self):
		"""清空文本框"""
		self.all_text = ""
		self.display_lines = [''] * self.max_lines
		self.current_char_index = 0
		self.is_done = True