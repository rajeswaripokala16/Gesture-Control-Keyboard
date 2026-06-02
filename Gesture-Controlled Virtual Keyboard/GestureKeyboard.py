import cv2
import mediapipe as mp
import numpy as np
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Keyboard layout definition
keys = [
    ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
    ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
    ['Z', 'X', 'C', 'V', 'B', 'N', 'M', 'Space', 'Delete', 'Enter']
]

# Parameters for key detection
key_width, key_height = 60, 60
start_x, start_y = 50, 100

# Initialize text
final_text = ''

# Time for hover detection
hover_time_threshold = 1.0  # seconds
hover_start = None
hover_key = None

# Function to draw keyboard
def draw_keyboard(img):
    for i, row in enumerate(keys):
        for j, key in enumerate(row):
            x = start_x + j * (key_width + 10)
            y = start_y + i * (key_height + 10)
            cv2.rectangle(img, (x, y), (x + key_width, y + key_height), (255, 0, 255), cv2.FILLED)
            cv2.putText(img, key, (x + 15, y + 40), cv2.FONT_HERSHEY_PLAIN, 2, (255,255,255), 3)
    return img

# Function to get key at fingertip position and its row/column
def get_key(x, y):
    for i, row in enumerate(keys):
        for j, key in enumerate(row):
            key_x = start_x + j * (key_width + 10)
            key_y = start_y + i * (key_height + 10)
            if key_x < x < key_x + key_width and key_y < y < key_y + key_height:
                return key, i, j
    return None, None, None

# Start video capture
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(img_rgb)

    draw_keyboard(frame)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            # Get landmark for index fingertip
            x_tip = int(handLms.landmark[8].x * frame.shape[1])
            y_tip = int(handLms.landmark[8].y * frame.shape[0])

            cv2.circle(frame, (x_tip, y_tip), 15, (0,255,0), cv2.FILLED)

            # Detect key under fingertip and its position
            detected_key, row_idx, col_idx = get_key(x_tip, y_tip)

            if detected_key is not None:
                key_x = start_x + col_idx * (key_width + 10)
                key_y = start_y + row_idx * (key_height + 10)
                cv2.rectangle(frame,
                              (key_x, key_y),
                              (key_x + key_width, key_y + key_height),
                              (0,255,0), 3)

                # Hover detection logic
                current_time = time.time()
                if hover_key != detected_key:
                    hover_key = detected_key
                    hover_start = current_time
                else:
                    if current_time - hover_start >= hover_time_threshold:
                        hover_start = current_time  # Reset hover timer after press
                        if detected_key == 'Space':
                            final_text += ' '
                        elif detected_key == 'Delete':
                            final_text = final_text[:-1]
                        elif detected_key == 'Enter':
                            final_text += '\n'
                        else:
                            final_text += detected_key

    # Draw typed text
    cv2.rectangle(frame, (50, 400), (800, 480), (175, 0, 175), cv2.FILLED)
    cv2.putText(frame, final_text, (60, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (255,255,255), 2)

    cv2.imshow("Virtual Keyboard", frame)

    key = cv2.waitKey(1)
    if key == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()
