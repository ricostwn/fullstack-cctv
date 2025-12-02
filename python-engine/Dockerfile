FROM python:3.9-slim

# Install dependensi sistem (termasuk ffmpeg)
RUN apt-get update && apt-get install -y libgl1-mesa-glx libglib2.0-0 ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .

# Install PyTorch Standar (CPU) - Docker akan otomatis memilih versi ARM64 jika pakai M1/M2/M3
RUN pip install --no-cache-dir torch torchvision
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["python", "-u", "process_cctv.py"]