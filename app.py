from flask import Flask, request, jsonify, render_template, Response, send_file
from flask_cors import CORS
from ultralytics import YOLO
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input, decode_predictions
from tensorflow.keras.preprocessing.image import img_to_array
import numpy as np
import io
from PIL import Image
import threading
import cv2
import datetime
import time
import os

app = Flask(__name__)
CORS(app)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

@app.after_request
def add_header(response):
    response.cache_control.no_store = True
    response.cache_control.no_cache = True
    response.cache_control.must_revalidate = True
    response.cache_control.max_age = 0
    return response

prediction_history = []

# Load models once at startup
yolo_model  = YOLO("yolov8s.pt")
mobilenet_model = MobileNetV2(weights="imagenet")

# ── Shared camera state (protected by a lock) ─────────────────────────────────
camera_detection_lock     = threading.Lock()
latest_camera_detections  = []   # list of { "label": str, "confidence": float }

# ── Camera log throttle state ──────────────────────────────────────────────────
# Log a camera entry at most once every LOG_INTERVAL_SEC seconds,
# and only when the detected set actually changes.
LOG_INTERVAL_SEC      = 10
_last_log_time        = 0.0
_last_logged_labels   = ""   # string key of last logged label set


# ── Image-upload helpers ───────────────────────────────────────────────────────
def detect_objects(image, results_dict):
    results = yolo_model(image)
    detected_objects = {}
    for result in results:
        for obj in result.boxes:
            class_id = int(obj.cls)
            label    = yolo_model.names[class_id]
            detected_objects[label] = detected_objects.get(label, 0) + 1
    results_dict["yolo"] = detected_objects


def classify_image(image, results_dict):
    image     = image.convert("RGB").resize((224, 224))
    img_array = img_to_array(image)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = preprocess_input(img_array)
    preds     = mobilenet_model.predict(img_array)
    decoded   = decode_predictions(preds, top=1)[0]
    label     = decoded[0][1].replace("_", " ")
    score     = round(decoded[0][2] * 100, 2)
    results_dict["mobilenet"] = f"{label} ({score}%)"


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file  = request.files["file"]
    image = Image.open(io.BytesIO(file.read()))

    results_dict = {}
    t1 = threading.Thread(target=detect_objects, args=(image.copy(), results_dict))
    t2 = threading.Thread(target=classify_image, args=(image.copy(), results_dict))
    t1.start(); t2.start()
    t1.join();  t2.join()

    detected          = results_dict.get("yolo", {})
    prediction        = results_dict.get("mobilenet", "Unknown")
    formatted_objects = ", ".join([f"{k} ({v})" for k, v in detected.items()])
    if not formatted_objects:
        formatted_objects = "No objects detected"

    now          = datetime.datetime.now()
    readable_time = now.strftime("%d %B %Y at %I:%M %p")
    log_entry = (
        f"On {readable_time}, "
        f"Detected objects were: {formatted_objects}. "
        f"The predicted object was: {prediction}."
    )
    prediction_history.append(log_entry)

    return jsonify({
        "detected_objects"        : formatted_objects,
        "mobilenet_top_prediction": prediction,
        "message": f"Detected: {formatted_objects}. Prediction: {prediction}"
    })


@app.route("/download_log")
def download_log():
    filename = "prediction_log.txt"
    image_entries  = [e for e in prediction_history if not e.startswith("[CAMERA]")]
    camera_entries = [e for e in prediction_history if e.startswith("[CAMERA]")]

    with open(filename, "w", encoding="utf-8") as f:
        f.write("AI Vision System – Blind Assistance Log\n")
        f.write("========================================\n\n")

        f.write("── IMAGE UPLOADS ──────────────────────────────────────────────\n\n")
        if image_entries:
            for entry in image_entries:
                f.write(entry + "\n")
                f.write("-" * 70 + "\n")
        else:
            f.write("No image uploads recorded.\n")

        f.write("\n── LIVE CAMERA DETECTIONS ─────────────────────────────────────\n\n")
        if camera_entries:
            for entry in camera_entries:
                # Strip the [CAMERA] prefix for cleaner reading
                f.write(entry.replace("[CAMERA] ", "") + "\n")
                f.write("-" * 70 + "\n")
        else:
            f.write("No camera detections recorded.\n")

    return send_file(filename, as_attachment=True)


@app.route("/camera_detections")
def camera_detections():
    """Return the latest per-frame YOLO detections for the JS voice poller."""
    with camera_detection_lock:
        detections = list(latest_camera_detections)
    return jsonify(detections)


# ── Camera streaming ───────────────────────────────────────────────────────────
def generate_frames():
    """
    Generator that yields MJPEG frames.
    FIX: Do NOT break on a single failed read – just continue.
         This prevents the generator dying on transient camera hiccups.
    """
    global latest_camera_detections, _last_log_time, _last_logged_labels

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        # Yield a blank frame so the browser doesn't hang
        blank = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(blank, "Camera not found", (100, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 2)
        ret, buf = cv2.imencode('.jpg', blank)
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'
               + buf.tobytes() + b'\r\n')
        return

    while True:
        success, frame = cap.read()
        if not success:
            # ── FIX: skip bad frame instead of killing the whole generator ──
            continue

        results          = yolo_model(frame, verbose=False)
        frame_detections = []

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                class_id        = int(box.cls)
                label           = yolo_model.names[class_id]
                confidence      = round(float(box.conf) * 100, 1)

                frame_detections.append({"label": label, "confidence": confidence})

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"{label} ({confidence}%)",
                            (x1, max(y1 - 10, 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # ── Update shared state ──────────────────────────────────────────────
        with camera_detection_lock:
            latest_camera_detections = frame_detections

        # ── Log to prediction_history (throttled, change-triggered) ──────────
        if frame_detections:
            global _last_log_time, _last_logged_labels

            # Group by label, keep highest confidence per label
            grouped = {}
            for d in frame_detections:
                if d["label"] not in grouped or d["confidence"] > grouped[d["label"]]:
                    grouped[d["label"]] = d["confidence"]

            # Sorted label key — used to detect scene changes
            label_key = ", ".join(sorted(grouped.keys()))

            now_ts        = time.time()
            scene_changed = label_key != _last_logged_labels
            interval_ok   = (now_ts - _last_log_time) >= LOG_INTERVAL_SEC

            if scene_changed or interval_ok:
                formatted = ", ".join(
                    f"{lbl} ({conf}%)" for lbl, conf in sorted(grouped.items())
                )
                readable_time = datetime.datetime.now().strftime("%d %B %Y at %I:%M:%S %p")
                log_entry = (
                    f"[CAMERA] On {readable_time}, "
                    f"Live detected objects: {formatted}."
                )
                prediction_history.append(log_entry)
                _last_log_time      = now_ts
                _last_logged_labels = label_key

        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n'
               + buffer.tobytes() + b'\r\n')


@app.route('/video_feed')   
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # FIX: use_reloader=False is CRITICAL.
    # Flask debug mode with reloader spawns a child process that cannot share
    # the `latest_camera_detections` list with the video-feed thread,
    # so /camera_detections always returns [].
    app.run(debug=True, use_reloader=False, threaded=True)
