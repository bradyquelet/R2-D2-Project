import cv2
import serial
import time
#from playsound import playsound
#import threading

# ===== SERIAL SETUP =====
# Change COM3 to whatever port your Arduino is on
arduino = serial.Serial('COM4', 9600)
time.sleep(2)  # give Arduino time to reset

# ===== FACE DETECTOR =====
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

# ===== CAMERA =====
cap = cv2.VideoCapture(2)

face_was_detected = False



while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_width = frame.shape[1]
    frame_height = frame.shape[0]

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    if len(faces) > 0:
        # Pick the biggest face by area = width * height
        biggest_face = max(faces, key=lambda f: f[2] * f[3])
        x, y, w, h = biggest_face

        # Draw box around biggest face only
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

        # Find center of the face
        center_x = x + w // 2
        center_y = y + h // 2

        # Draw center point
        cv2.circle(frame, (center_x, center_y), 5, (0, 255, 0), -1)

        # Map face x-position to servo angle (0 to 180)
        servo_angle = int((center_x / frame_width) * 180)

        # Keep angle safe
        servo_angle = max(0, min(180, servo_angle))

        # Send angle to Arduino
        arduino.write(f"{servo_angle}\n".encode())

        # Show angle on screen
        cv2.putText(frame, f"Angle: {servo_angle}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

     
    else:
        face_was_detected = False

    cv2.imshow("Biggest Face Tracking", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
arduino.close()
cv2.destroyAllWindows()