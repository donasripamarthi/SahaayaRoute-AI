
import cv2
from ultralytics import YOLO

_model = None

ROAD_OBJECT_CLASSES = [0, 1, 2, 3, 5, 7]


def get_model():
    global _model

    if _model is None:
        _model = YOLO("yolo11n.pt")

    return _model


def analyze_video(video_path):

    model = get_model()

    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        raise ValueError("Unable to open video file.")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0 or total_frames <= 0:
        cap.release()
        raise ValueError("Invalid or unsupported video.")

    duration = total_frames / fps
    sample_interval = max(1, int(fps * 2))

    frame_results = []
    object_summary = {}

    frame_index = 0
    analyzed_frames = 0

    try:
        while analyzed_frames < 60:

            success, frame = cap.read()

            if not success:
                break

            if frame_index % sample_interval == 0:

                result = model.predict(
                    source=frame,
                    classes=ROAD_OBJECT_CLASSES,
                    conf=0.35,
                    verbose=False
                )[0]

                detections = []

                for box in result.boxes:

                    class_id = int(box.cls.item())
                    confidence = float(box.conf.item())

                    name = result.names[class_id]

                    detections.append({
                        "object": name,
                        "confidence": round(confidence, 3)
                    })

                    object_summary[name] = (
                        object_summary.get(name, 0) + 1
                    )

                frame_results.append({
                    "timestamp_seconds": round(frame_index / fps, 2),
                    "detected_objects": detections,
                    "object_count": len(detections)
                })

                analyzed_frames += 1

            frame_index += 1

    finally:
        cap.release()

    return {
        "video_duration_seconds": round(duration, 2),
        "total_frames": total_frames,
        "analyzed_frames": analyzed_frames,
        "object_summary": object_summary,
        "frame_results": frame_results,
        "notice": (
            "Object detection only. Results do not establish "
            "that an accident occurred. Human review is required."
        )
    }
