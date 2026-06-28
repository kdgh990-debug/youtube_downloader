# YouTube Downloader

PyQt5 기반 YouTube 동영상 다운로더. 고화질(bestvideo+bestaudio) 우선 다운로드 후 ffmpeg로 단일 MP4 파일로 병합합니다.

## 기능

- URL 입력 후 썸네일 · 제목 · 조회수 미리보기
- 고화질 다운로드: `bestvideo+bestaudio` → ffmpeg 병합 → MP4
- 단일 스트림 fallback (ffmpeg 없는 경우 또는 병합 불가 사이트)
- 2단계 진행바 (비디오 0~50% / 오디오 50~100%) + 상태 메시지
- 다운로드 완료 파일은 `~/Downloads` 에 저장

## 실행 파일 배포

Python 없이 실행 가능한 단일 `.exe`로 빌드:

```bat
build.bat
```

빌드 후 `dist/YouTubeDownloader.exe` 파일 하나만 배포하면 됩니다.

> ffmpeg가 설치되어 있어야 고화질 병합이 가능합니다. exe와 같은 폴더에 `ffmpeg.exe`를 넣어 함께 배포하는 것을 권장합니다.

## 개발 환경 설정

```bash
pip install yt-dlp PyQt5 pyinstaller
python main.py
```

## 요구사항

| 항목 | 버전 |
|------|------|
| Python | 3.9+ |
| yt-dlp | 최신 |
| PyQt5 | 5.15+ |
| ffmpeg | 설치 권장 |

## 프로젝트 구조

```
youtube_downloader/
├── main.py                   # 진입점
├── core/
│   ├── fetcher.py            # 영상 정보 조회 (QThread)
│   └── downloader.py         # 다운로드 · 병합 (QThread)
├── ui/
│   └── main_window.py        # PyQt5 메인 윈도우
├── youtube_downloader.spec   # PyInstaller 빌드 설정
└── build.bat                 # 빌드 스크립트
```
