@echo off
chcp 65001 > nul
echo [1/3] PyInstaller 설치 중...
pip install pyinstaller --quiet
if %errorlevel% neq 0 (
    echo PyInstaller 설치 실패
    pause & exit /b 1
)

echo [2/3] 이전 빌드 정리 중...
if exist dist\YouTubeDownloader.exe del /f dist\YouTubeDownloader.exe
if exist build rmdir /s /q build

echo [3/3] 빌드 중... (최초 빌드는 2~5분 소요)
pyinstaller youtube_downloader.spec --clean --noconfirm
if %errorlevel% neq 0 (
    echo 빌드 실패
    pause & exit /b 1
)

echo.
echo 완료! 실행 파일 위치:
echo   %~dp0dist\YouTubeDownloader.exe
pause
