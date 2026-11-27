import cv2
import serial
from cvzone.HandTrackingModule import HandDetector
import time

USE_ARDUINO = False      # False = только камера и ИИ, True = слать на Arduino
PORT = "COM7"            # нужен только когда USE_ARDUINO = True

path = None

if USE_ARDUINO:
    path = serial.Serial(PORT, 9600)
    time.sleep(2)        # Arduino перезагружается при открытии порта

detector = HandDetector(detectionCon=0.75, maxHands=1)
cap = cv2.VideoCapture(0)

NAMES = ["большой (3)", "указательный (5)", "средний (6)", "безымянный (9)", "мизинец (10)"]

FINGERS = [
    ([0, 1, 2, 3, 4],     (80, 200, 255)),
    ([5, 6, 7, 8],        (200, 60, 160)),
    ([9, 10, 11, 12],     (0, 200, 255)),
    ([13, 14, 15, 16],    (0, 220, 0)),
    ([17, 18, 19, 20],    (255, 100, 0)),
]
PALM = [(0, 5), (5, 9), (9, 13), (13, 17), (0, 17)]


def draw_hand(img, lm):
    for a, b in PALM:
        cv2.line(img, tuple(lm[a][:2]), tuple(lm[b][:2]), (150, 150, 150), 2)
    for ids, color in FINGERS:
        for i in range(len(ids) - 1):
            cv2.line(img, tuple(lm[ids[i]][:2]), tuple(lm[ids[i + 1]][:2]), color, 3)
        for i in ids:
            cv2.circle(img, tuple(lm[i][:2]), 6, (0, 0, 255), cv2.FILLED)


prev_state = None
last_sent = 0
shown = "-----"          # что показываем на экране

while True:
    success, img = cap.read()
    if not success:
        break

    hands, img = detector.findHands(img, draw=False)

    if hands:
        hand1 = hands[0]
        draw_hand(img, hand1["lmList"])

        fingers = detector.fingersUp(hand1)
        state = "".join(str(f) for f in fingers)
        shown = state

        if state != prev_state and time.time() - last_sent > 0.1:
            if USE_ARDUINO:
                path.write((state + "\n").encode())
            up = [NAMES[i] for i, f in enumerate(fingers) if f == 1]
            print("Состояние:", state, "| подняты:", ", ".join(up) if up else "нет")
            prev_state = state
            last_sent = time.time()
    else:
        shown = "-----"

    img = cv2.flip(img, 1)
    cv2.putText(img, shown, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    cv2.imshow("HAND", img)

    if cv2.waitKey(1) & 0xFF == ord("c"):
        break

if path:
    path.close()
cap.release()
cv2.destroyAllWindows()