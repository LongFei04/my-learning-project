# game.py - 游戏主类，负责游戏逻辑和主循环
import pygame
import sys
import config
from loguru import logger as lg
from textbox import TextBox
import command

class Game:
	def __init__(self):
		lg.info("成功跳转到game.py")
		pygame.init()
		lg.info("pygame初始化成功")
		# 创建游戏窗口
		self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
		lg.info("设置窗口大小成功")
		pygame.display.set_caption("模块化文本显示测试")
		
		# 游戏时钟，用于控制帧率
		self.clock = pygame.time.Clock()
		
		# 游戏运行状态
		self.running = True
		lg.info("Pygame主程序开关已是开启状态")
		
		# 创建字体对象
		self.font = pygame.font.SysFont(None, config.FONT_SIZE)
		lg.info("已创建字体对象")
		
		# 创建文本框对象
		self.textbox = TextBox(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
		lg.info("已创建文本框对象")
		
		self.test_text = """测试文字，\n在文本框锟斤拷烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫烫"""
		lg.info("已创建测试文本")
		try:
			self.textbox.set_text(self.test_text,self.font)  # 修正：使用test_text而不是self.test_text
		except:
			lg.error("调用set text的方法出错")
		self.command_system = command.CommandSystem(self)
	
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
		
	def handle_events(self):
		"""处理游戏事件"""
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				self.running = False
			"""elif event.type == pygame.KEYDOWN:
				# 按空格键可以立即完成文本显示
				if event.key == pygame.K_SPACE:
					self.textbox.done_text() """ # 修正：使用done_text而不是complete_text
	
	def update(self):
		"""更新游戏状态"""
		# 更新命令系统
		self.command_system.update()
		
		# 如果处于等待状态，暂停文本显示
		if self.command_system.is_waiting():
			return
		# 获取当前时间(毫秒)
		current_time = pygame.time.get_ticks()
		
		# 更新文本框的打字机效果
		self.textbox.update(current_time)
	
	def render(self):
		"""渲染游戏画面"""
		# 填充背景色
		self.screen.fill(config.BLACK)
		lg.info("已将背景填为黑色")
		
		#pygame.draw.polygon(self.screen,(180,180,200,200))
		
		# 绘制文本框和文本
		self.textbox.draw(self.screen, self.font)  # 修正：去掉text参数
		lg.info("已绘制文本框和文本")
		pygame.display.flip()
	
	def run(self):
		"""运行游戏主循环"""
		lg.info("进入游戏主循环")
		try:
			while self.running:
				self.handle_events()
				
				self.update()
				self.render()
				self.clock.tick(config.FPS)
		except Exception as e:
			lg.error(f"游戏主循环出错   内容：{e}")
		
		#pygame.quit()  # 直接退出，不使用quit方法
		#sys.exit(0)