import cv2
import numpy as np
import tensorflow as tf
import time
import datetime
import csv

# Load TFLite model
interpreter = tf.lite.Interpreter(model_path="models/model.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Labels
labels = ["Active", "Idle", "No pet"]

# Feeder logic variables
last_feed_time = None
cooldown_period = datetime.timedelta(hours=2)  # owner-set (change as needed)
next_feed_time = None

# Logging setup
log_file = "feeder_log.csv"
with open(log_file, mode="a", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Timestamp", "Prediction", "Confidence", "Action"])

# Function to classify frame
def classify_frame(frame):
    img = cv2.resize(frame, (224, 224))
    img = np.expand_dims(img, axis=0).astype(np.float32) / 255.0
    interpreter.set_tensor(input_details[0]['index'], img)
    interpreter.invoke()
    output_data = interpreter.get_tensor(output_details[0]['index'])
    pred_idx = int(np.argmax(output_data))
    confidence = float(np.max(output_data))
    return labels[pred_idx], confidence

# Webcam loop with frame skipping
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Cannot access camera")
    exit()

print("✅ Pet Feeder Running with Cooldown Logic. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Classify frame
    prediction, confidence = classify_frame(frame)
    current_time = datetime.datetime.now()

    # Feeding logic with cooldown
    action = "NO FEED"
    if prediction == "Active":
        if last_feed_time is None or current_time >= last_feed_time + cooldown_period:
            action = "FEED"
            last_feed_time = current_time
            next_feed_time = current_time + cooldown_period
        else:
            action = f"NO FEED (Next at {next_feed_time.strftime('%H:%M')})"

    # Log results
    with open(log_file, mode="a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([current_time.strftime("%Y-%m-%d %H:%M:%S"),
                         prediction, f"{confidence:.2f}", action])

    # Show preview
    cv2.putText(frame, f"{prediction} ({confidence:.2f}) - {action}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.imshow("Pet Feeder", frame)

    # Frame skipping: wait 10 seconds before next frame
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    time.sleep(10)

# Release resources
cap.release()
cv2.destroyAllWindows()
print("✅ Resources released. Program closed safely.")




