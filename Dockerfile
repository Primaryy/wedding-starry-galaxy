FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8899

WORKDIR /app

# 仅依赖 Python 标准库，无第三方 pip 包，直接拷贝核心静态页面与轻量服务
COPY index.html server.py ./
COPY data/ ./data/

RUN mkdir -p /app/data /app/uploads/photos /app/uploads/music

EXPOSE 8899

CMD ["python3", "server.py"]
