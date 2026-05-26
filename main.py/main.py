# =========================================================
# FINAL PREMIUM DEMO UI
# EYE CONTROLLED SMART WHEELCHAIR SYSTEM
# =========================================================

import cv2
import mediapipe as mp
import serial
import time
from datetime import datetime

# =========================================================
# SERIAL
# =========================================================
ser = serial.Serial('COM3', 9600)
time.sleep(2)

# =========================================================
# CAMERA
# =========================================================
cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# =========================================================
# MEDIAPIPE
# =========================================================
mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(
    refine_landmarks=True,
    max_num_faces=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# =========================================================
# SETTINGS
# =========================================================
SCAN_SPEED = 2.0
BLINK_THRESHOLD = 0.18
BLINK_FRAMES = 2

# =========================================================
# COLORS
# =========================================================
BG = (18, 24, 38)

PANEL = (28, 38, 55)

WHITE = (255,255,255)

CYAN = (255,220,0)

BLUE = (255,120,40)

GREEN = (80,220,120)

RED = (60,60,255)

PURPLE = (220,80,255)

AQUA = (255,180,0)

GRAY = (100,100,100)

SOFT = (170,170,170)

# =========================================================
# COMMANDS
# =========================================================
ui_commands = [
    "FORWARD",
    "LEFT",
    "STOP",
    "RIGHT",
    "BACKWARD",
    "BULB ON",
    "BULB OFF",
    "ALERT",
    "ALERT OFF",
    "NEED WATER",
    "NEED HELP"
]

serial_map = {
    "FORWARD": "F",
    "LEFT": "L",
    "STOP": "S",
    "RIGHT": "R",
    "BACKWARD": "B",
    "BULB ON": "ON",
    "BULB OFF": "OFF",
    "ALERT": "ALERT",
    "ALERT OFF": "ALERT_OFF",
    "NEED WATER": "WATER",
    "NEED HELP": "HELP"
}

# =========================================================
# STATES
# =========================================================
scan_index = 0
scan_start = time.time()

blink_counter = 0

logs = []

# =========================================================
# EYE LANDMARKS
# =========================================================
LEFT_TOP = 159
LEFT_BOTTOM = 145
LEFT_LEFT = 33
LEFT_RIGHT = 133

RIGHT_TOP = 386
RIGHT_BOTTOM = 374
RIGHT_LEFT = 362
RIGHT_RIGHT = 263

# =========================================================
# EYE RATIO
# =========================================================
def eye_ratio(landmarks, w, h, t, b, l, r):

    eye_h = abs(landmarks[t].y - landmarks[b].y) * h
    eye_w = abs(landmarks[l].x - landmarks[r].x) * w

    if eye_w == 0:
        return 1

    return eye_h / eye_w

# =========================================================
# SEND COMMAND
# =========================================================
def send_command(cmd):

    serial_cmd = serial_map[cmd]

    try:

        ser.write((serial_cmd + "\n").encode())

        print(f"[COMMAND] >>> {serial_cmd}")

        current_time = datetime.now().strftime("%H:%M:%S")

        logs.insert(0, f"[{current_time}] {cmd}")

        if len(logs) > 5:
            logs.pop()

    except Exception as e:
        print("Serial Error:", e)

# =========================================================
# GLASS PANEL
# =========================================================
def glass_panel(frame, x1, y1, x2, y2):

    overlay = frame.copy()

    cv2.rectangle(
        overlay,
        (x1,y1),
        (x2,y2),
        PANEL,
        -1
    )

    cv2.addWeighted(
        overlay,
        0.55,
        frame,
        0.45,
        0,
        frame
    )

    cv2.rectangle(
        frame,
        (x1,y1),
        (x2,y2),
        (70,90,120),
        2
    )

# =========================================================
# PREMIUM BUTTON
# =========================================================
def premium_button(frame,
                   x1,y1,x2,y2,
                   text,
                   color,
                   active=False):

    overlay = frame.copy()

    alpha = 0.18

    if active:
        alpha = 0.45

    cv2.rectangle(
        overlay,
        (x1,y1),
        (x2,y2),
        color,
        -1
    )

    cv2.addWeighted(
        overlay,
        alpha,
        frame,
        1-alpha,
        0,
        frame
    )

    thick = 2

    if active:
        thick = 5

    cv2.rectangle(
        frame,
        (x1,y1),
        (x2,y2),
        color,
        thick
    )

    font = cv2.FONT_HERSHEY_SIMPLEX

    scale = 0.7

    (tw, th), _ = cv2.getTextSize(
        text,
        font,
        scale,
        2
    )

    tx = x1 + ((x2-x1)//2 - tw//2)
    ty = y1 + ((y2-y1)//2 + th//2)

    cv2.putText(
        frame,
        text,
        (tx,ty),
        font,
        scale,
        WHITE,
        2
    )

# =========================================================
# FULLSCREEN
# =========================================================
cv2.namedWindow("Eye Control", cv2.WND_PROP_FULLSCREEN)

cv2.setWindowProperty(
    "Eye Control",
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

# =========================================================
# MAIN LOOP
# =========================================================
while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)

    h, w = frame.shape[:2]

    # =====================================================
    # IMPORTANT FIX
    # =====================================================
    display = cv2.GaussianBlur(frame, (15,15), 0)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_mesh.process(rgb)

    current_cmd = ui_commands[scan_index]

    now = time.time()

    # =====================================================
    # AUTO SCAN
    # =====================================================
    if now - scan_start >= SCAN_SPEED:

        scan_index = (scan_index + 1) % len(ui_commands)

        scan_start = now

    # =====================================================
    # EYE DETECTION
    # =====================================================
    if results.multi_face_landmarks:

        landmarks = results.multi_face_landmarks[0].landmark

        left_eye = eye_ratio(
            landmarks, w, h,
            LEFT_TOP,
            LEFT_BOTTOM,
            LEFT_LEFT,
            LEFT_RIGHT
        )

        right_eye = eye_ratio(
            landmarks, w, h,
            RIGHT_TOP,
            RIGHT_BOTTOM,
            RIGHT_LEFT,
            RIGHT_RIGHT
        )

        ear = (left_eye + right_eye) / 2

        if ear < BLINK_THRESHOLD:

            blink_counter += 1

        else:

            if blink_counter >= BLINK_FRAMES:

                send_command(current_cmd)

            blink_counter = 0

    # =====================================================
    # HEADER
    # =====================================================
    glass_panel(display, 20, 20, 1260, 90)

    cv2.putText(
        display,
        "EYE CONTROLLED SMART WHEELCHAIR",
        (40,65),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        WHITE,
        3
    )

    current_time = datetime.now().strftime(
        "%d-%m-%Y  %I:%M:%S %p"
    )

    cv2.putText(
        display,
        current_time,
        (900,65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        CYAN,
        2
    )

    # =====================================================
    # WHEELCHAIR PANEL
    # =====================================================
    glass_panel(display, 20, 120, 420, 430)

    cv2.putText(
        display,
        "WHEELCHAIR CONTROL",
        (80,160),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        WHITE,
        2
    )

    wheel_buttons = [
        ("FORWARD", 140,190,300,250,GREEN),
        ("LEFT", 40,280,180,340,PURPLE),
        ("STOP", 140,280,300,340,BLUE),
        ("RIGHT", 260,280,400,340,AQUA),
        ("BACKWARD", 140,370,300,430,CYAN)
    ]

    for txt,x1,y1,x2,y2,col in wheel_buttons:

        premium_button(
            display,
            x1,y1,x2,y2,
            txt,
            col,
            current_cmd == txt
        )

    # =====================================================
    # APPLIANCE
    # =====================================================
    glass_panel(display, 450, 120, 820, 430)

    cv2.putText(
        display,
        "APPLIANCE CONTROL",
        (520,160),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        WHITE,
        2
    )

    premium_button(
        display,
        510,220,760,300,
        "BULB ON",
        GREEN,
        current_cmd == "BULB ON"
    )

    premium_button(
        display,
        510,330,760,410,
        "BULB OFF",
        GRAY,
        current_cmd == "BULB OFF"
    )

    # =====================================================
    # ALERT PANEL
    # =====================================================
    glass_panel(display, 850, 120, 1240, 430)

    cv2.putText(
        display,
        "EMERGENCY ALERT",
        (930,160),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        WHITE,
        2
    )

    premium_button(
        display,
        920,220,1180,300,
        "ALERT",
        RED,
        current_cmd == "ALERT"
    )

    premium_button(
        display,
        920,330,1180,410,
        "ALERT OFF",
        BLUE,
        current_cmd == "ALERT OFF"
    )

    # =====================================================
    # QUICK ACCESS
    # =====================================================
    glass_panel(display, 20, 470, 600, 690)

    cv2.putText(
        display,
        "QUICK ACCESS",
        (210,520),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        WHITE,
        2
    )

    premium_button(
        display,
        80,570,260,650,
        "NEED WATER",
        AQUA,
        current_cmd == "NEED WATER"
    )

    premium_button(
        display,
        340,570,520,650,
        "NEED HELP",
        PURPLE,
        current_cmd == "NEED HELP"
    )

    # =====================================================
    # LOG PANEL
    # =====================================================
    glass_panel(display, 640, 470, 1240, 690)

    cv2.putText(
        display,
        "CARETAKER LOG PANEL",
        (790,520),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        WHITE,
        2
    )

    ly = 570

    for log in logs:

        cv2.putText(
            display,
            log,
            (700,ly),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            CYAN,
            2
        )

        ly += 35

    # =====================================================
    # FOOTER
    # =====================================================
    cv2.putText(
        display,
        "BLINK WHEN OPTION HIGHLIGHTS TO SELECT",
        (420,715),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        SOFT,
        1
    )

    # =====================================================
    # SHOW
    # =====================================================
    cv2.imshow("Eye Control", display)

    key = cv2.waitKey(1)

    if key == 27:
        break

# =========================================================
# CLOSE
# =========================================================
cap.release()

ser.close()

cv2.destroyAllWindows()