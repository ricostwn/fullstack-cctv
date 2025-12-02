import cv2, threading, time, os, subprocess as sp, requests, sys, torch
from ultralytics import YOLO

# --- Konfigurasi ---
RTSP_URL = os.getenv("RTSP_URL")
CAMERA_ID = os.getenv("CAMERA_ID", "unknown")
API_URL = os.getenv("API_URL", "http://nextjs_app:3000/api/log") 

if not RTSP_URL: sys.exit(f"[{CAMERA_ID}] ERROR: RTSP_URL not set.")

MODEL_PATH = "yolov8n.pt" # Gunakan Nano agar ringan di Mac
OUTPUT_HLS_DIR = f"/hls_output/{CAMERA_ID}" 
CONF_THRESHOLD = 0.25
OUTPUT_WIDTH, OUTPUT_HEIGHT = 1280, 720
TARGET_FPS = 15 # FPS aman untuk CPU
PROCESS_EVERY_N_FRAMES = 5 

os.makedirs(OUTPUT_HLS_DIR, exist_ok=True)

# Cek GPU (Di Mac Docker biasanya False)
gpu_available = torch.cuda.is_available()
print(f"[{CAMERA_ID}] GPU Available: {gpu_available}. Using {'NVENC' if gpu_available else 'CPU (libx264)'}.")

print(f"[{CAMERA_ID}] Loading YOLO model...")
model = YOLO(MODEL_PATH)
# Load nama kelas
class_names = model.names
car_id = next((k for k,v in class_names.items() if v == 'car'), None)
motorcycle_id = next((k for k,v in class_names.items() if v == 'motorcycle'), None)

print(f"[{CAMERA_ID}] Opening RTSP stream...")
cap = cv2.VideoCapture(RTSP_URL)
# ... (Logika retry connection bisa ditambahkan disini jika perlu)

source_fps = int(cap.get(cv2.CAP_PROP_FPS))
if source_fps == 0: source_fps = 25

# --- Command FFmpeg ---
annotated_playlist_path = os.path.join(OUTPUT_HLS_DIR, 'annotated.m3u8')
annotated_recording_path = f"/recordings/{CAMERA_ID}_annotated.mp4" # Simplifikasi path rekaman

# Base Command
command = [
    'ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
    '-s', f'{OUTPUT_WIDTH}x{OUTPUT_HEIGHT}', '-r', str(source_fps), '-i', '-',
    '-vf', f'fps={TARGET_FPS}'
]

# Encoder Command (Mac akan masuk ke Else)
if gpu_available:
    encoder_params = ['-c:v', 'h264_nvenc', '-preset', 'p1']
else:
    # Ultrafast sangat penting di Mac agar tidak lag
    encoder_params = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'ultrafast']

# Output Params
output_params = [
    '-f', 'hls', '-hls_time', '2', '-hls_list_size', '5', '-hls_flags', 'delete_segments', annotated_playlist_path,
    # Opsional: Matikan rekaman MP4 jika Mac terasa berat
    '-f', 'segment', '-segment_time', '3600', '-segment_format', 'mp4', '-strftime', '1', '-reset_timestamps', '1', annotated_recording_path
]

command = command + encoder_params + output_params
ffmpeg_process = sp.Popen(command, stdin=sp.PIPE)

# ... (Bagian Loop Deteksi & Threading sama persis dengan kode sebelumnya) ...
# Pastikan copy-paste bagian threading & logic loop dari kode process_cctv.py sebelumnya
frame_lock = threading.Lock()
current_frame, last_results, counted_ids = None, None, set()
frame_counter = 0

def log_detection(vehicle_type):
    try: requests.post(API_URL, json={"camera_id": CAMERA_ID, "vehicle_type": vehicle_type}, timeout=2)
    except: pass 

def detection_loop():
    global last_results, counted_ids, frame_counter
    while True:
        with frame_lock:
            if current_frame is None: time.sleep(0.01); continue
            frame_counter += 1
            if frame_counter % PROCESS_EVERY_N_FRAMES != 0: time.sleep(0.01); continue
            frame_copy = current_frame.copy()
        
        # CPU Inference di Mac M1/M2 sangat cepat
        results = model.track(frame_copy, conf=CONF_THRESHOLD, persist=True, verbose=False, classes=[car_id, motorcycle_id])
        last_results = results
        if results and results[0].boxes and results[0].boxes.id is not None:
            for box in results[0].boxes.cpu().numpy():
                track_id = int(box.id[0])
                if track_id not in counted_ids:
                    cls = int(box.cls[0])
                    if cls == car_id: log_detection('mobil')
                    elif cls == motorcycle_id: log_detection('motor')
                    counted_ids.add(track_id)

try:
    threading.Thread(target=detection_loop, daemon=True).start()
    while True:
        ret, frame = cap.read()
        if not ret:
            time.sleep(2); cap.release(); cap = cv2.VideoCapture(RTSP_URL); continue
        
        resized = cv2.resize(frame, (OUTPUT_WIDTH, OUTPUT_HEIGHT))
        with frame_lock: current_frame = resized.copy()
        
        output_frame = resized
        if last_results: output_frame = last_results[0].plot()
        
        try: ffmpeg_process.stdin.write(output_frame.tobytes())
        except: break
finally:
    if 'cap' in locals() and cap.isOpened(): cap.release()
    if 'ffmpeg_process' in locals(): ffmpeg_process.stdin.close(); ffmpeg_process.wait()