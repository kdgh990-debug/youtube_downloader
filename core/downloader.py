import os
import yt_dlp
from PyQt5.QtCore import QThread, pyqtSignal

# bestvideo+bestaudio: ffmpeg 병합 우선
# bestvideo/best: 단일 스트림 fallback
FORMAT = "bestvideo+bestaudio/bestvideo/best"
MERGE_FORMAT = "mp4"


class DownloaderThread(QThread):
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    download_complete = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, url, output_dir):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self._downloading_files = []  # 다운로드 중인 파일 추적 (스트림 단계 감지)

    def run(self):
        try:
            opts = {
                "format": FORMAT,
                "merge_output_format": MERGE_FORMAT,
                "outtmpl": os.path.join(self.output_dir, "%(title)s.%(ext)s"),
                "quiet": True,
                "no_warnings": True,
                "progress_hooks": [self._hook],
                "postprocessor_hooks": [self._post_hook],
            }
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                filename = self._resolve_filename(info, ydl)
            self.download_complete.emit(filename)
        except yt_dlp.utils.DownloadError as e:
            self.error_occurred.emit(f"다운로드 실패: {str(e)}")
        except Exception as e:
            self.error_occurred.emit(f"오류: {str(e)}")

    def _resolve_filename(self, info, ydl):
        """병합된 최종 파일 경로를 반환. requested_downloads 우선, fallback으로 prepare_filename."""
        requested = info.get("requested_downloads") or []
        if requested and requested[0].get("filepath"):
            return requested[0]["filepath"]
        # fallback: 확장자를 merge_output_format으로 교체
        base = os.path.splitext(ydl.prepare_filename(info))[0]
        return f"{base}.{MERGE_FORMAT}"

    def _hook(self, d):
        filename = d.get("filename", "")
        if filename and filename not in self._downloading_files:
            self._downloading_files.append(filename)
            stage = len(self._downloading_files)
            if stage == 2:
                self.status_updated.emit("다운로드 중... (오디오)")

        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
            downloaded = d.get("downloaded_bytes", 0)
            if total > 0:
                # 2개 스트림이면 각각 0~50%, 50~100%로 분할
                n = max(len(self._downloading_files), 1)
                if n >= 2:
                    stage_idx = self._downloading_files.index(filename)
                    overall = int((stage_idx + downloaded / total) / n * 100)
                else:
                    overall = int(downloaded / total * 100)
                self.progress_updated.emit(overall)

    def _post_hook(self, d):
        if d["status"] == "started":
            pp = d.get("postprocessor", "")
            if "Merger" in pp or "FFmpeg" in pp:
                self.status_updated.emit("병합 중... (ffmpeg)")
