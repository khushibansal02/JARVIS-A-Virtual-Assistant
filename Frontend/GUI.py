from PyQt5.QtWidgets import QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QSizePolicy
from PyQt5.QtGui import QIcon, QPainter, QColor, QMovie, QTextCharFormat, QFont, QPixmap, QTextBlockFormat
from PyQt5.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values
import os
import sys

# Environment and Paths
env_vars = dotenv_values(".env")
Assistantname = env_vars.get("Assistantname")
current_dir = os.getcwd()
old_chat_messages = ""
TempDirPath = rf"{current_dir}\Frontend\Files"
GraphicsDirPath = rf"{current_dir}\Frontend\Graphics"

# Utility Functions
def AnswerModified(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer

def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["how", "what", "who", "where", "when", "why", "which", "whose", "what's", "can you", "how's"]

    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "."
        else:
            new_query += '.'
    return new_query.capitalize()

def SetMicrophoneStatus(Command):
    with open(rf'{TempDirPath}\Mic.data', "w", encoding='utf-8') as file:
        file.write(Command)

def GetMicrophoneStatus():
    with open(rf'{TempDirPath}\Mic.data', "r", encoding='utf-8') as file:
        return file.read()


def SetAssistantStatus(Status):
    with open(os.path.join(TempDirPath, "Status.data"), 'w', encoding='utf-8') as file:
        file.write(Status)


def GetAssistantStatus():
    with open(rf'{TempDirPath}\Status.data', "r", encoding='utf-8') as file:
        return file.read()

def GraphicsDirectoryPath(Filename):
    return rf'{GraphicsDirPath}\{Filename}'

def TempDirectoryPath(Filename):
    return rf'{TempDirPath}\{Filename}'

def ShowTextToScreen(Text):
    with open(rf'{TempDirPath}\Responses.data', "w", encoding='utf-8') as file:
        file.write(Text)

# Chat Section Class
class ChatSection(QWidget):
    def __init__(self):
        super(ChatSection, self).__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(-10, 40, 40, 100)
        layout.setSpacing(-100)

        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setTextInteractionFlags(Qt.NoTextInteraction)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        layout.addWidget(self.chat_text_edit)

        self.gif_label = QLabel()
        movie = QMovie(GraphicsDirectoryPath('Jarvis (1).gif'))
        movie.setScaledSize(QSize(480, 270))
        self.gif_label.setMovie(movie)
        self.gif_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        movie.start()
        layout.addWidget(self.gif_label)

        self.label = QLabel(" ")
        self.label.setStyleSheet("color : white; font-size : 18px; margin-right : 198px; border : None; margin-top : -30px;")
        self.label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.label)

        self.setStyleSheet("background-color : black;")
        font = QFont()
        font.setPointSize(13)
        self.chat_text_edit.setFont(font)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(5)

        self.setScrollBarStyles()

    def setScrollBarStyles(self):
        self.setStyleSheet("""
        QScrollBar:vertical {
            border: none;
            background: black;
            width: 10px;
            margin: 0px 0px 0px 0px;
        }
        QScrollBar::handle:vertical {
            background: white;
            min-height: 20px;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            background: black;
            height: 10px;
        }
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
            background: none;
        }
        """)

    def loadMessages(self):
        global old_chat_messages
        with open(TempDirectoryPath('Responses.data'), "r", encoding='utf-8') as file:
            messages = file.read()
            if not messages or messages == old_chat_messages:
                return
            self.addMessage(messages, 'white')
            old_chat_messages = messages

    def SpeechRecogText(self):
        with open(TempDirectoryPath('Status.data'), "r", encoding='utf-8') as file:
            messages = file.read()
            self.label.setText(messages)

    def addMessage(self, message, color):
        cursor = self.chat_text_edit.textCursor()
        format = QTextCharFormat()
        formatm = QTextBlockFormat()
        formatm.setTopMargin(10)
        formatm.setLeftMargin(10)
        format.setForeground(QColor(color))
        cursor.setCharFormat(format)
        cursor.setBlockFormat(formatm)
        cursor.insertText(message + "\n")
        self.chat_text_edit.setTextCursor(cursor)

# Initial Screen Class
class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)

        gif_label = QLabel(" ")
        movie = QMovie(GraphicsDirectoryPath('Jarvis (1).gif'))
        max_gif_size_H = int(screen_width / 16 * 9)
        movie.setScaledSize(QSize(screen_width, max_gif_size_H))
        gif_label.setMovie(movie)
        gif_label.setAlignment(Qt.AlignCenter)
        movie.start()

        self.icon_label = QLabel()
        self.load_icon(GraphicsDirectoryPath('Mic_On.png'))
        self.toggled = True
        self.icon_label.mousePressEvent = self.toggle_icon

        self.label = QLabel(" ")
        self.label.setStyleSheet("color:white; font-size:16px;")

        content_layout.addWidget(gif_label)
        content_layout.addWidget(self.label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)
        content_layout.setContentsMargins(0, 0, 0, 150)

        self.setLayout(content_layout)
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)
        self.setStyleSheet("background-color : black;")

        self.timer = QTimer()
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(5)

    def SpeechRecogText(self):
        with open(TempDirectoryPath('Status.data'), "r", encoding='utf-8') as file:
            messages = file.read()
            self.label.setText(messages)

    def load_icon(self, path):
        pixmap = QPixmap(path)
        new_pixmap = pixmap.scaled(60, 60)
        self.icon_label.setPixmap(new_pixmap)

    def toggle_icon(self, event=None):
        if self.toggled:
            self.load_icon(GraphicsDirectoryPath('Mic_Off.png'))
            SetAssistantStatus("False")
        else:
            self.load_icon(GraphicsDirectoryPath('Mic_On.png'))
            SetAssistantStatus("True")
        self.toggled = not self.toggled

# Message Screen Class
class MessageScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()

        layout = QVBoxLayout()
        layout.addWidget(QLabel(" "))
        layout.addWidget(ChatSection())

        self.setLayout(layout)
        self.setStyleSheet("background-color : black;")
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)


class CustomTopBar(QWidget):
    def __init__(self, parent, stacked_widget):
        super().__init__(parent)
        self.parent_window = parent
        self.stacked_widget = stacked_widget
        self.maximized = False
        self.initUI()

    def initUI(self):
        self.setFixedHeight(40)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 0, 5, 0)

        title_label = QLabel(f"{Assistantname} AI")
        title_label.setStyleSheet("color: black; font-size: 16px;")
        layout.addWidget(title_label)
        layout.addStretch(1)

        home_button = QPushButton("Home")
        home_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        layout.addWidget(home_button)

        chat_button = QPushButton("Chat")
        chat_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        layout.addWidget(chat_button)

        minimize_button = QPushButton("_")
        minimize_button.clicked.connect(self.parent_window.showMinimized)
        layout.addWidget(minimize_button)

        maximize_button = QPushButton("[ ]")
        maximize_button.clicked.connect(self.toggleMaximize)
        layout.addWidget(maximize_button)

        close_button = QPushButton("X")
        close_button.clicked.connect(self.parent_window.close)
        layout.addWidget(close_button)

        self.setStyleSheet("background-color: white;")

    def toggleMaximize(self):
        if self.maximized:
            self.parent_window.showNormal()
        else:
            self.parent_window.showMaximized()
        self.maximized = not self.maximized


# Main Window
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.initUI()

    def initUI(self):
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()

        self.stacked_widget = QStackedWidget(self)
        self.initial_screen = InitialScreen()
        self.message_screen = MessageScreen()

        self.stacked_widget.addWidget(self.initial_screen)
        self.stacked_widget.addWidget(self.message_screen)

        central_widget = QWidget()
        central_layout = QVBoxLayout(central_widget)

        self.top_bar = CustomTopBar(self, self.stacked_widget)
        central_layout.addWidget(self.top_bar)
        central_layout.addWidget(self.stacked_widget)
        central_layout.setContentsMargins(0, 0, 0, 0)
        central_layout.setSpacing(0)

        self.setCentralWidget(central_widget)
        self.setGeometry(0, 0, screen_width, screen_height)
        self.setStyleSheet("background-color : black;")
    
def GraphicalUserInterface():

     app = QApplication(sys.argv)
     window = MainWindow()
     window.show()
     sys.exit(app.exec_())


# Main Execution
if __name__ == "__main__":
     
   GraphicalUserInterface()

