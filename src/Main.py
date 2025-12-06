# main.py - 程序入口点
import pygame
import sys
import config
import loguru as lg
import game
import os

os.remove("main.log")

lg.logger.add("main.log")
lg.logger.info("开始运行")
def main():
	# 初始化pygame

	
	try:
		# 创建游戏实例
		game_instance = game.Game()
		lg.logger.info("创建game实例成功")
		# 运行游戏主循环
		game_instance.run()
	except Exception as e:
		lg.logger.error(f"Error: {e}")
	finally:
		# 确保pygame正确退出
		pygame.quit()
		# 使用更兼容的方式退出
		if 'pydroid' in sys.modules:
			# 在Pydroid环境中，使用os._exit而不是sys.exit
			import os
			os._exit(0)
		else:
			# 在标准Python环境中使用sys.exit
			sys.exit(0)

if __name__ == "__main__":
	main()