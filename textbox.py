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
		#第2行文本位置
		self.line2 = self.text_y + 50
		#第三行文本位置
		self.line3 = self.text_y + 100
		self.line4 = self.text_y + 150
		
		# 线条位置
		self.line_start = (self.x + config.LINE_PADDING, self.y + config.LINE_Y_OFFSET)
		self.line_end = (self.x + self.width - config.LINE_PADDING, self.y + config.LINE_Y_OFFSET)
		
		#打字机效果参数
		self.all_text = "" #所有文字
		self.now_text = "" #当前显示到哪个字
		self.now_text_index = 0 #当前字的索引
		self.last_text_time = 0 #上次弹字的时间
		self.is_done = False #完成状态
		
	def set_text(self, text):
		self.all_text = text  # 修正：设置all_text为传入的文本
		lg.info(f"设置要显示的全部文字为{self.all_text}")
		self.now_text = "" #重置文字
		self.now_text_index = 0 #重置索引
		self.is_done = False #重置完成状态
		
	def update(self, current_time):
		#更新打字机效果
		if self.is_done:
			#如果已显示完毕，不需要更新
			return
			
		#检查是否到了该弹下一个字的时间
		if current_time - self.last_text_time > config.TEXT_WAIT_TIME:
			#更新上次字符更新时间为当前时间
			lg.info(f"当前参数current{current_time}last time{self.last_text_time}")
			self.last_text_time = current_time
			
			#如果还有字没弹
			if self.now_text_index < len(self.all_text):
				#获取要弹的字
				next_text = self.all_text[self.now_text_index]
				lg.info(f"接下来要弹的字{next_text}")
				#添加到已显示的字
				self.now_text += next_text
				#索引加1
				self.now_text_index += 1
				
				#检查是否弹完字儿了
				try:
					if self.now_text_index >= len(self.all_text):  # 修正：比较索引和文本长度
						self.is_done = True
				except:
					lg.error("检查是否弹完字出错")
				lg.info(f"检查完是否弹完字儿了,结果{self.is_done}")
	
	def draw(self, screen, font):  # 修正：去掉text参数
		"""绘制文本框和文本"""
		# 绘制文本框背景
		pygame.draw.rect(screen, config.TEXTBOX_COLOR, (self.x, self.y, self.width, self.height))
		lg.info("绘制文本框背景成功")
		
		# 绘制文本框边框
		pygame.draw.rect(screen, config.TEXTBOX_SIDE_COLOR, (self.x, self.y, self.width, self.height))
		lg.info("绘制文本框边框成功")
		
		# 绘制横线
		pygame.draw.line(screen, config.LINE_COLOR, self.line_start, self.line_end)
		lg.info("绘制文本框装饰线成功")
		
		# 绘制已弹出文本
		if self.now_text:
			text_surface = font.render(self.now_text, True, config.WHITE)
			screen.blit(text_surface, (self.text_x, self.text_y))
			lg.info("绘制完成已弹出的文本")
			
	def is_text_done(self):
		#检查字是否显示完了
		return self.is_done
		
	def done_text(self):
		#立即弹出所有文字
		self.now_text = self.all_text
		self.now_text_index = len(self.all_text)
		self.is_done = True