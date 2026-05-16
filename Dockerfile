FROM python:3.11-slim

# 安裝 ffmpeg (影片處理必備)
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 安裝 Python 套件
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製程式碼
COPY nyx_shorts_maker.py .
COPY nyx_web_ui.py .

# 暴露 Gradio 預設 port
EXPOSE 8000

# 啟動 Web UI
CMD ["python", "nyx_web_ui.py"]