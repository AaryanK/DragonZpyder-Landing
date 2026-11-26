FROM python:3.12-slim
WORKDIR /event
RUN pip install --no-cache-dir 'qrcode[pil]==8.2'
COPY thanksgiving_server.py .
EXPOSE 8080
CMD ["python", "thanksgiving_server.py"]
