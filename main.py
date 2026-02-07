import cv2
import numpy as np
import pyautogui
import time
import math
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

from hand_detector import HandDetector 

# Camera
wCam, hCam = 640, 480
frameR = 100
smoothening = 7

cap = cv2.VideoCapture(0)
# Create a resizable window with proper size
cv2.namedWindow("Gesture Smart Desktop", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Gesture Smart Desktop", 960, 720)
cap.set(3, wCam)
cap.set(4, hCam)

detector = HandDetector()

# Screen
wScr, hScr = pyautogui.size()
pLocX, pLocY = 0, 0

# Volume setup
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(
    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
)
volume = cast(interface, POINTER(IAudioEndpointVolume))
volMin, volMax = volume.GetVolumeRange()[:2]

# Timing locks
click_time = 0
media_time = 0

def fingers_up(lmList):
    tips = [4, 8, 12, 16, 20]
    fingers = []

    fingers.append(1 if lmList[tips[0]][1] > lmList[tips[0]-1][1] else 0)
    for i in range(1, 5):
        fingers.append(1 if lmList[tips[i]][2] < lmList[tips[i]-2][2] else 0)

    return fingers





while True:
    success, img = cap.read()
    img = detector.findHands(img)
    lmList = detector.findPosition(img)

    if lmList:
        x1, y1 = lmList[8][1], lmList[8][2]   # Index
        x2, y2 = lmList[12][1], lmList[12][2] # Middle
        x3, y3 = lmList[4][1], lmList[4][2]   # Thumb

        cv2.rectangle(img, (frameR, frameR),
                      (wCam-frameR, hCam-frameR),
                      (255, 0, 255), 2)

        # Mouse movement
        x = np.interp(x1, (frameR, wCam-frameR), (0, wScr))
        y = np.interp(y1, (frameR, hCam-frameR), (0, hScr))
        cLocX = pLocX + (x - pLocX) / smoothening
        cLocY = pLocY + (y - pLocY) / smoothening
        pyautogui.moveTo(cLocX, cLocY)
        pLocX, pLocY = cLocX, cLocY

        # Click
        if abs(y2 - y1) < 30 and time.time() - click_time > 0.4:
            pyautogui.click()
            click_time = time.time()

        # Volume (thumb + index)
        length = math.hypot(x3 - x1, y3 - y1)
        vol = np.interp(length, [30, 200], [volMin, volMax])
        volume.SetMasterVolumeLevel(vol, None)

        # Media controls
        fingers = fingers_up(lmList)

        if fingers == [0,1,1,1,0] and time.time() - media_time > 0.8:
            pyautogui.press("playpause")
            media_time = time.time()

        elif fingers == [0,1,1,1,1] and time.time() - media_time > 0.8:
            pyautogui.press("nexttrack")
            media_time = time.time()

        elif fingers == [0,0,0,0,0] and time.time() - media_time > 0.8:
            pyautogui.press("prevtrack")
            media_time = time.time()

    cv2.imshow("Gesture Smart Desktop", img)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()