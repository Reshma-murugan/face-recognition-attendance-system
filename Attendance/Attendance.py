import sqlite3
import cv2
import face_recognition
from datetime import datetime
from scipy.spatial import distance as dist

# Constants
TOLERANCE = 0.45
FRAME_RESIZE_SCALE = 0.25
BLINK_THRESHOLD = 0.21

# EAR Calculation for liveness detection
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])  # vertical
    B = dist.euclidean(eye[2], eye[4])  # vertical
    C = dist.euclidean(eye[0], eye[3])  # horizontal
    ear = (A + B) / (2.0 * C)
    return ear

# Connect to SQLite database
conn = sqlite3.connect("db.sqlite3")
cursor = conn.cursor()

# Load known users from DB
cursor.execute("SELECT * FROM appdata_admission")
rows = cursor.fetchall()

known_face_encodings = []
known_face_names = []
known_ids = []

print("🧠 Loading and encoding known faces...")
for row in rows:
    user_id = row[0]
    name = row[1]
    image_path = "media/" + str(row[13])

    try:
        image = face_recognition.load_image_file(image_path)
        encodings = face_recognition.face_encodings(image)

        if len(encodings) == 1:
            known_face_encodings.append(encodings[0])
            known_face_names.append(name)
            known_ids.append(user_id)
            print(f"✅ Encoded: {name}")
        else:
            print(f"❌ Invalid face in: {image_path}")
    except Exception as e:
        print(f"⚠️ Error with {image_path}: {e}")

print("🎥 Starting camera...")
video_capture = cv2.VideoCapture(0)

while True:
    ret, frame = video_capture.read()
    if not ret:
        print("❌ Failed to grab frame.")
        break

    # Resize and convert
    small_frame = cv2.resize(frame, (0, 0), fx=FRAME_RESIZE_SCALE, fy=FRAME_RESIZE_SCALE)
    rgb_small_frame = small_frame[:, :, ::-1]

    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
    face_landmarks_list = face_recognition.face_landmarks(rgb_small_frame)

    for i, (face_encoding, face_landmarks) in enumerate(zip(face_encodings, face_landmarks_list)):
        name = "Unknown"
        matched_id = None
        live_detected = False

        # Liveness: check for blink
        try:
            left_eye = face_landmarks['left_eye']
            right_eye = face_landmarks['right_eye']
            left_EAR = eye_aspect_ratio(left_eye)
            right_EAR = eye_aspect_ratio(right_eye)
            avg_EAR = (left_EAR + right_EAR) / 2.0

            if avg_EAR < BLINK_THRESHOLD:
                live_detected = True
                print("👁️ Live person detected (blink)")
        except:
            pass

        if not live_detected:
            print("⚠️ Fake/spoof image detected — skipping")
            continue

        # Match known face
        distances = face_recognition.face_distance(known_face_encodings, face_encoding)
        best_match_index = distances.argmin()

        if distances[best_match_index] < TOLERANCE:
            matched_id = known_ids[best_match_index]
            name = known_face_names[best_match_index]

            current_time = datetime.now()
            today = current_time.strftime("%Y-%m-%d")
            full_time = current_time.strftime("%Y-%m-%d %H:%M:%S")

            # Check time window
            cursor.execute("SELECT * FROM appdata_settime")
            set_time_row = cursor.fetchone()
            if set_time_row:
                deadline = datetime.strptime(str(set_time_row[1]), "%Y-%m-%d %H:%M:%S")
                if current_time <= deadline:
                    cursor.execute("SELECT * FROM appdata_attendance WHERE admission_id = ? AND dt1 = ?", (matched_id, today))
                    if not cursor.fetchone():
                        cursor.execute("SELECT * FROM appdata_admission WHERE id = ?", (matched_id,))
                        user_row = cursor.fetchone()
                        if user_row:
                            course = user_row[9]
                            deg = user_row[15]
                            dept = user_row[10]
                            batch = user_row[16]

                            cursor.execute("""
                                INSERT INTO appdata_attendance (admission_id, dt, course, deg, dept, batch, dt1)
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            """, (matched_id, full_time, course, deg, dept, batch, today))
                            conn.commit()
                            print(f"✅ Attendance recorded for {name} at {full_time}")
                    else:
                        print(f"🟡 Already marked for: {name}")
                else:
                    print(f"⏰ Time over for {name}")

        # Draw face box
        (top, right, bottom, left) = face_locations[i]
        top *= int(1 / FRAME_RESIZE_SCALE)
        right *= int(1 / FRAME_RESIZE_SCALE)
        bottom *= int(1 / FRAME_RESIZE_SCALE)
        left *= int(1 / FRAME_RESIZE_SCALE)

        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)

    cv2.imshow("Face Recognition Attendance", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video_capture.release()
cv2.destroyAllWindows()
conn.close()
print("📴 Session ended.")
