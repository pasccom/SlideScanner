# Copyright 2026 Pascal COMBES <pascom@orange.fr>
#
# This file is part of SlideScanner.
#
# SlideScanner is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# SlideScanner is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with SlideScanner. If not, see <http://www.gnu.org/licenses/>

import os
import re
import sys
import threading
import subprocess

from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QPointF, QRect, QSize, QStandardPaths
from PyQt6.QtWidgets import QApplication, QWidget, QPlainTextEdit, QToolBar, QVBoxLayout, QGridLayout, QSizePolicy
from PyQt6.QtGui import QAction, QColor, QFont, QIcon, QImage, QPen, QPainter, QTransform


class PictureWidget(QWidget):
    def __init__(self, n, srcPath):
        super().__init__()

        self.destFilePath = None
        self.__number = n
        self.__src = srcPath
        self.__slide = None
        self.__zoom = 1.0
        self.__center = None
        self.__baseCenter = None
        self.__basePosition = None

        self.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.MinimumExpanding)

    def clearPicture(self):
        self.__slide = None
        self.__zoom = 1.0
        self.__center = None
        self.__baseCenter = None
        self.__basePosition = None
        self.update()

    def loadPicture(self):
        if os.path.exists(os.path.join(self.__src, f'diapo{self.__number - 1:04d}.png')):
            self.__slide = QImage()
            if not self.__slide.load(os.path.join(self.__src, f'diapo{self.__number - 1:04d}.png')):
                self.__slide = None
                print(f"Failed to load image for slide {self.__number}: {os.path.join(self.__src, f'diapo{self.__number - 1:04d}.png')}")
            else:
                self.__zoom = 1.0
                self.__center = QPointF(self.__slide.rect().center())
            self.update()
        else:
            print(f"No image for slide {self.__number}: {os.path.join(self.__src, f'diapo{self.__number - 1:04d}.png')}")

    def rotate(self, angle):
        if self.__slide is None:
            return
        transform = QTransform()
        transform.rotate(-angle)
        self.__slide = self.__slide.transformed(transform)
        self.__center = QPointF(self.__slide.rect().center())
        self.update()

    def zoomIn(self):
        if self.__slide is None:
            return
        self.__zoom *= 1.1
        self.update()

    def zoomFit(self):
        if self.__slide is None:
            return
        self.__zoom = 1.0
        self.update()

    def fullScreen(self):
        if self.__slide is None:
            return

    def save(self):
        if (self.__slide is None) or (self.destFilePath is None):
            return
        if not self.__slide.save(self.destFilePath):
            print(f"Failed to save image for slide {self.__number}: {self.destFilePath}")

    def sizeHint(self):
        if self.__slide is not None:
            r = min(400 / slide.width(), 300 / slide.height())
            print(f"{int(slide.width() * r)}, {int(slide.height() * r)}")
            return QSize(22 + int(slide.width() * r), int(slide.height() * r))
        else:
            return QSize(422, 300)

    def mousePressEvent(self, event):
        if self.__slide is None:
            return
        # TODO print(f"press: {event.position()}")
        #if (event.position().x() >= 24):
        #    self.__basePosition = event.position()
        #    self.__baseCenter = self.__center

    def mouseMoveEvent(self, event):
        if self.__basePosition is None:
            return
        # TODO print(f"move: {event.position()}")
        #r = min((self.width() - 24) / self.__slide.width(), self.height() / self.__slide.height()) * self.__zoom
        #self.__center = self.__baseCenter - (event.position() -  self.__basePosition) / r
        #self.update()

    def mouseReleaseEvent(self, event):
        self.__baseCenter = None
        self.__basePosition = None
        if self.__slide is not None:
            if event.position().x() < 22:
                if event.position().y() < 22:
                    self.rotate(90)
                elif event.position().y() < 44:
                    self.rotate(-90)
                elif event.position().y() < 66:
                    self.zoomIn()
                elif event.position().y() < 88:
                    self.zoomFit()
                elif event.position().y() < 110:
                    self.fullScreen()
                elif event.position().y() < 132:
                    self.save()
            else:
                print(f'Clicked on slide {self.__number} at ({event.position().x()}, {event.position().y()})')


    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), self.palette().window())
        if self.__slide is None:
            painter.setPen(QPen(self.palette().text().color()))
            painter.setFont(QFont('Arial', self.height() // 2))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, str(self.__number))
        else:
            rotateLeftIcon = QIcon.fromTheme(QIcon.ThemeIcon.ObjectRotateLeft)
            rotateLeftIcon.paint(painter, 0, 0, 22, 22)
            rotateRightIcon = QIcon.fromTheme(QIcon.ThemeIcon.ObjectRotateRight)
            rotateRightIcon.paint(painter, 0, 22, 22, 22)
            zoomInIcon = QIcon.fromTheme(QIcon.ThemeIcon.ZoomIn)
            zoomInIcon.paint(painter, 0, 44, 22, 22)
            zoomFitIcon = QIcon.fromTheme(QIcon.ThemeIcon.ZoomFitBest)
            zoomFitIcon.paint(painter, 0, 66, 22, 22)
            fullScreenIcon = QIcon.fromTheme(QIcon.ThemeIcon.ViewFullscreen)
            fullScreenIcon.paint(painter, 0, 88, 22, 22)
            saveIcon = QIcon.fromTheme(QIcon.ThemeIcon.DocumentSave)
            saveIcon.paint(painter, 0, 110, 22, 22)

            r = min((self.width() - 24) / self.__slide.width(), self.height() / self.__slide.height()) * self.__zoom
            #print(f'{self.width() - 24}, {self.__slide.width()}, {self.height()}, {self.__slide.height()}, {r}')

            w = min(self.width() - 24, int(self.__slide.width() * r))
            h = min(self.height(), int(self.__slide.height() * r))
            x = int(24 + (self.width() - 24 - w) / 2)
            y = int((self.height() - h) / 2)

            #print(f"w h: {w} {h}")

            pw = int(w / r)
            ph = int(h / r)
            px = int(self.__center.x() - pw / 2)
            py = int(self.__center.y() - ph / 2)

            #print(f"pw ph: {pw} {ph}")

            painter.drawImage(QRect(x, y, w, h), self.__slide, QRect(px, py, pw, ph))


class MainWindow(QWidget):
    processStdout = pyqtSignal(str)
    processStderr = pyqtSignal(str)
    processFinished = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.__process = None
        self.__thread = None

        self.__src = os.path.join(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.TempLocation), 'SlideScanner')
        if not os.path.exists(self.__src):
            os.mkdir(self.__src)

        self.__dest = os.path.join(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.PicturesLocation), 'Diapos')

        self.setWindowTitle("Slide Scanner")

        self.__scanAction = QAction("Scan", self)
        self.__scanAction.setIcon(QIcon.fromTheme(QIcon.ThemeIcon.MediaPlaybackStart))
        self.__scanAction.setShortcut(int(Qt.Key.Key_Control) | int(Qt.Key.Key_S))
        self.__scanAction.setStatusTip("Scanner")

        self.__updateAction = QAction("Update", self)
        self.__updateAction.setIcon(QIcon.fromTheme(QIcon.ThemeIcon.ViewRefresh))
        self.__updateAction.setStatusTip("Update")

        self.__quitAction = QAction("Quit", self)
        self.__quitAction.setIcon(QIcon.fromTheme(QIcon.ThemeIcon.SystemShutdown))
        self.__quitAction.setShortcut(int(Qt.Key.Key_Control) | int(Qt.Key.Key_Q))
        self.__quitAction.setStatusTip("Quit")

        toolBar = QToolBar("Main Toolbar")
        toolBar.addAction(self.__scanAction)
        toolBar.addAction(self.__updateAction)
        toolBar.addAction(self.__quitAction)

        self.__terminal = QPlainTextEdit()
        self.__terminal.setReadOnly(True)
        charFormat = self.__terminal.currentCharFormat()
        charFormat.setFont(QFont('Courier New', 10))
        self.__terminal.setCurrentCharFormat(charFormat)

        self.__pictureWidgets = [PictureWidget(p + 1, self.__src) for p in range(4)]

        pictureLayout = QGridLayout()
        pictureLayout.addWidget(self.__pictureWidgets[0], 0, 0)
        pictureLayout.addWidget(self.__pictureWidgets[1], 0, 1)
        pictureLayout.addWidget(self.__pictureWidgets[2], 1, 0)
        pictureLayout.addWidget(self.__pictureWidgets[3], 1, 1)

        mainLayout = QVBoxLayout()
        mainLayout.addWidget(toolBar, stretch=0)
        mainLayout.addLayout(pictureLayout, stretch=3)
        mainLayout.addWidget(self.__terminal, stretch=1)

        self.setLayout(mainLayout)

        self.__scanAction.triggered.connect(self.scan)
        self.__updateAction.triggered.connect(self.update)
        self.__quitAction.triggered.connect(self.close)
        self.processStdout.connect(self.addToStdout)
        self.processStderr.connect(self.addToStderr)
        self.processFinished.connect(self.cleanup)

    def scan(self, checked):
        self.__scanAction.setEnabled(False)
        self.__quitAction.setEnabled(False)

        if self.__process is None:
            for d in range(4):
                if os.path.isfile(os.path.join(self.__src, f'diapo{d:04d}.png')):
                    os.remove(os.path.join(self.__src, f'diapo{d:04d}.png'))

            m = 0
            while (m <= 9999):
                for d in range(4, 0, -1):
                    if os.path.isfile(os.path.join(self.__dest, f'diapo{m + d - 1:04d}.jpg')):
                        m += d
                        break
                else:
                    break
            for n in range(4):
                self.__pictureWidgets[n].destFilePath = os.path.join(self.__dest, f'diapo{m + n:04d}.jpg')
                self.__pictureWidgets[n].clearPicture()

            self.__terminal.clear()
            pythonFilePath = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'sane_slide_scanner.py')
            # TEST args = ['python3', pythonFilePath, '-0']
            args = ['python3', pythonFilePath]
            env = os.environ.copy()
            env['LANG'] = 'en_US.UTF-8'
            self.__process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE, text=True, env=env, cwd=self.__src)
            self.__thread = threading.Thread(target=self.__updateTerminal, args=(self.__process, ))
            self.__thread.start()
        else:
            self.__process.stdin.write('\n')
            self.__process.stdin.flush()

    def update(self, checked):
        self.__scanAction.setEnabled(False)
        self.__quitAction.setEnabled(False)

        filePath = os.path.abspath(os.path.dirname(__file__))
        returnCode = subprocess.run(['git', 'pull', 'github', 'master'], cwd=filePath)

    def close(self):
        self.__scanAction.setEnabled(False)
        self.__quitAction.setEnabled(False)
        if self.__process is not None:
            self.__process.terminate()
            try:
                self.__process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.__process.kill()
        if self.__thread is not None:
            self.__thread.join(timeout=1)
        super().close()

    def addToStdout(self, line):
        self.__terminal.appendPlainText(line)
        match = re.match(r'^Saving frame (\d) as', line)
        if match is not None:
            n = int(match.group(1))
            self.__pictureWidgets[n - 1].loadPicture()
        if (line == 'Insert slide holder and press enter.'):
            self.__scanAction.setEnabled(True)
            self.__quitAction.setEnabled(True)

    def addToStderr(self, line):
        oldCharFormat = self.__terminal.currentCharFormat()
        newCharFormat = self.__terminal.currentCharFormat()
        newCharFormat.setTextOutline(QPen(QColor(QColor(Qt.GlobalColor.red))))
        self.__terminal.setCurrentCharFormat(newCharFormat)
        self.__terminal.appendPlainText(line)
        self.__terminal.setCurrentCharFormat(oldCharFormat)

    def cleanup(self, returnCode):
        self.__process = None
        self.__thread = None
        self.__scanAction.setEnabled(True)
        self.__quitAction.setEnabled(True)

    def __updateTerminal(cls, process):
        if process is not None:
            while(True):
                for line in iter(process.stdout.readline, ''):
                    print(f'__updateTerminal.stdout: {line.strip()}')
                    cls.processStdout.emit(line.strip())
                for line in iter(process.stderr.readline, ''):
                    print(f'__updateTerminal.stderr: {line}')
                    cls.processStderr.emit(line.strip())
                try:
                    process.wait(timeout=0.1)
                    break
                except subprocess.TimeoutExpired:
                    pass

        cls.processFinished.emit(process.returncode)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
