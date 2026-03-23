import sys
from PyQt6.QtWidgets import QApplication
from views.login import LoginWindow
from views.main_window import MainWindow

def run_app():
    app = QApplication(sys.argv)
    
    # 启动登录验证流程
    login_dialog = LoginWindow()
    if login_dialog.exec():
        # 验证通过后进入主框架
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
    else:
        sys.exit(0)

if __name__ == "__main__":
    run_app()