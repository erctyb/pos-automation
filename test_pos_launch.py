from pywinauto.application import Application

APP_PATH = r"C:\Program Files (x86)\Alberta Payments LLC\AlbertaPOS\alberta.exe"

def launch_pos():
    app = Application(backend="uia").start(APP_PATH)
    return app

if __name__ == "__main__":
    launch_pos()
