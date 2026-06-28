import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QStatusBar, QProgressBar
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont

from core.fetcher import FetcherThread
from core.downloader import DownloaderThread

DOWNLOADS_DIR = os.path.join(os.path.expanduser("~"), "Downloads")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube Info Viewer")
        self.setFixedSize(600, 500)
        self._thread = None
        self._dl_thread = None
        self._current_url = None
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 10)
        layout.setSpacing(12)

        # 상단 입력 영역
        input_row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("유튜브 URL을 입력하세요...")
        self.url_input.returnPressed.connect(self._on_search)
        input_row.addWidget(self.url_input)

        self.search_btn = QPushButton("조회")
        self.search_btn.setFixedWidth(70)
        self.search_btn.clicked.connect(self._on_search)
        input_row.addWidget(self.search_btn)
        layout.addLayout(input_row)

        # 중앙 썸네일 영역
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setFixedSize(560, 315)
        self.thumbnail_label.setAlignment(Qt.AlignCenter)
        self.thumbnail_label.setStyleSheet("background-color: #1a1a1a; border-radius: 6px;")
        self.thumbnail_label.setText("썸네일이 여기에 표시됩니다")
        layout.addWidget(self.thumbnail_label, alignment=Qt.AlignHCenter)

        # 하단 정보 영역
        self.title_label = QLabel("")
        self.title_label.setWordWrap(True)
        self.title_label.setFont(QFont("", 11, QFont.Bold))
        self.title_label.setAlignment(Qt.AlignLeft)
        layout.addWidget(self.title_label)

        self.view_label = QLabel("")
        self.view_label.setStyleSheet("color: gray;")
        self.view_label.setAlignment(Qt.AlignLeft)
        layout.addWidget(self.view_label)

        # 다운로드 버튼
        self.download_btn = QPushButton("다운로드")
        self.download_btn.setEnabled(False)
        self.download_btn.clicked.connect(self._on_download)
        layout.addWidget(self.download_btn)

        # 진행바
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        layout.addStretch()

        # 상태바
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    def _on_search(self):
        url = self.url_input.text().strip()

        if not url:
            self.status_bar.showMessage("URL을 입력하세요.")
            return

        if "youtube.com" not in url and "youtu.be" not in url:
            self.status_bar.showMessage("올바른 유튜브 URL을 입력하세요.")
            return

        self._current_url = url
        self.download_btn.setEnabled(False)
        self._set_loading(True)
        self._thread = FetcherThread(url)
        self._thread.result_ready.connect(self._on_result)
        self._thread.error_occurred.connect(self._on_error)
        self._thread.start()

    def _on_result(self, data):
        self._set_loading(False)

        self.title_label.setText(data["title"])

        view_count = data.get("view_count") or 0
        self.view_label.setText(f"조회수: {view_count:,}회")

        thumbnail_bytes = data.get("thumbnail")
        if thumbnail_bytes:
            pixmap = QPixmap()
            pixmap.loadFromData(thumbnail_bytes)
            scaled = pixmap.scaled(
                self.thumbnail_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.thumbnail_label.setPixmap(scaled)
        else:
            self.thumbnail_label.setText("썸네일을 불러올 수 없습니다.")

        self.download_btn.setEnabled(True)
        self.status_bar.showMessage("정보 조회 완료.")

    def _on_error(self, message):
        self._set_loading(False)
        self.status_bar.showMessage(message)

    def _on_download(self):
        self.download_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)
        self.status_bar.showMessage(f"다운로드 중... 저장 위치: {DOWNLOADS_DIR}")
        self._dl_thread = DownloaderThread(self._current_url, DOWNLOADS_DIR)
        self._dl_thread.progress_updated.connect(self._on_progress)
        self._dl_thread.status_updated.connect(self.status_bar.showMessage)
        self._dl_thread.download_complete.connect(self._on_download_complete)
        self._dl_thread.error_occurred.connect(self._on_download_error)
        self._dl_thread.start()

    def _on_progress(self, percent):
        self.progress_bar.setValue(percent)

    def _on_download_complete(self, filepath):
        self.progress_bar.setValue(100)
        self.download_btn.setEnabled(True)
        filename = os.path.basename(filepath)
        self.status_bar.showMessage(f"다운로드 완료: {filename}")

    def _on_download_error(self, message):
        self.progress_bar.setVisible(False)
        self.download_btn.setEnabled(True)
        self.status_bar.showMessage(message)

    def _set_loading(self, is_loading):
        self.search_btn.setEnabled(not is_loading)
        self.url_input.setEnabled(not is_loading)
        if is_loading:
            self.title_label.setText("")
            self.view_label.setText("")
            self.thumbnail_label.clear()
            self.thumbnail_label.setText("불러오는 중...")
            self.status_bar.showMessage("정보를 가져오는 중...")
