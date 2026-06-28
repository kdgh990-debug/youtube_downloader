import yt_dlp
import requests
from PyQt5.QtCore import QThread, pyqtSignal


class FetcherThread(QThread):
    result_ready = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            info = self._extract_info()
            thumbnail_data = self._load_thumbnail(info.get("thumbnail", ""))
            self.result_ready.emit({
                "title": info.get("title", "제목 없음"),
                "view_count": info.get("view_count", 0),
                "thumbnail": thumbnail_data,
            })
        except yt_dlp.utils.DownloadError as e:
            msg = str(e)
            if "Private video" in msg or "private" in msg.lower():
                self.error_occurred.emit("비공개 영상입니다.")
            elif "This video is unavailable" in msg or "removed" in msg.lower():
                self.error_occurred.emit("삭제되었거나 접근할 수 없는 영상입니다.")
            else:
                self.error_occurred.emit(f"영상 정보를 가져올 수 없습니다: {msg}")
        except requests.exceptions.ConnectionError:
            self.error_occurred.emit("네트워크 연결을 확인하세요.")
        except requests.exceptions.Timeout:
            self.error_occurred.emit("요청 시간이 초과되었습니다.")
        except Exception as e:
            self.error_occurred.emit(f"오류가 발생했습니다: {str(e)}")

    def _extract_info(self):
        opts = {"quiet": True, "no_warnings": True, "skip_download": True}
        with yt_dlp.YoutubeDL(opts) as ydl:
            return ydl.extract_info(self.url, download=False)

    def _load_thumbnail(self, url):
        if not url:
            return None
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.content
        except Exception:
            return None
