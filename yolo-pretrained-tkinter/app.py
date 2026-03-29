import cv2
from ultralytics import YOLO
from tkinter import *
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from playsound import playsound
import threading
import time
import smtplib
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv

# ---------------- CONFIG ----------------
IOU_THRESHOLD = 0.2
MIN_COLLISION_FRAMES = 6
ALERT_SOUND = "alarm.wav" 
COOLDOWN_SECONDS = 5
EMAIL_ALERT = True
EMAIL_RECIPIENT = os.getenv("RECIPIENT_EMAIL")
EMAIL_SENDER = os.getenv("SENDER_EMAIL")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")  
SNAPSHOT_DIR = "snapshots"
os.makedirs(SNAPSHOT_DIR, exist_ok=True)

# ---------------- GLOBALS ----------------
video_path = None
cap = None
model = YOLO("yolov8n.pt")
collision_counter = 0
ACCIDENT_DETECTED = False
last_alert_time = 0
total_accidents = 0
live_camera = False

# ---------------- FUNCTIONS ----------------
def iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    inter = max(0, xB - xA) * max(0, yB - yA)
    areaA = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    areaB = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])
    return inter / (areaA + areaB - inter + 1e-6)

def send_email_alert():
    try:
        msg = MIMEText("Accident detected!")
        msg['Subject'] = "Accident Alert!"
        msg['From'] = EMAIL_SENDER
        msg['To'] = EMAIL_RECIPIENT
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        root.after(0, lambda: email_status_label.config(text="Email sent!", fg="green"))
    except Exception as e:
        root.after(0, lambda: email_status_label.config(text="Email failed!", fg="red"))

def play_alert():
    playsound(ALERT_SOUND)

def blink_alert():
    alert_label.place(x=200, y=120, width=600, height=60)
    for _ in range(6):
        alert_label.lift()
        root.update()
        time.sleep(0.3)
        alert_label.lower()
        root.update()
        time.sleep(0.3)
    alert_label.lift()

def take_snapshot(frame):
    timestamp = int(time.time())
    path = os.path.join(SNAPSHOT_DIR, f"accident_{timestamp}.png")
    cv2.imwrite(path, frame)
    messagebox.showinfo("Snapshot", f"Snapshot saved at {path}")

# ---------------- VIDEO LOOP ----------------
def update_frame():
    global collision_counter, ACCIDENT_DETECTED, last_alert_time, total_accidents, cap
    if not cap or not cap.isOpened():
        return

    ret, frame = cap.read()
    if not ret:
        if live_camera:
            # For camera, loop continuously
            cap.release()
            cap = cv2.VideoCapture(0)
            root.after(10, update_frame)
        else:
            cap.release()
        return

    boxes = []
    results = model(frame, conf=0.4)

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            if cls in [2,3,5,7]:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                boxes.append((x1, y1, x2, y2))
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

    vehicle_label.config(text=f"Vehicles detected: {len(boxes)}")

    # Collision
    collision_this_frame = False
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            if iou(boxes[i], boxes[j]) > IOU_THRESHOLD:
                collision_this_frame = True
                cv2.rectangle(frame, (boxes[i][0], boxes[i][1]), (boxes[i][2], boxes[i][3]), (0,0,255), 2)
                cv2.rectangle(frame, (boxes[j][0], boxes[j][1]), (boxes[j][2], boxes[j][3]), (0,0,255), 2)

    if collision_this_frame:
        collision_counter += 1
    else:
        collision_counter = 0

    collision_label.config(text=f"Collision frames: {collision_counter}")

    # Accident check
    current_time = time.time()
    if collision_counter >= MIN_COLLISION_FRAMES:
        if not ACCIDENT_DETECTED:
            ACCIDENT_DETECTED = True
            total_accidents +=1
            accident_label.config(text=f"Accidents detected: {total_accidents}")
            if current_time - last_alert_time > COOLDOWN_SECONDS:
                threading.Thread(target=play_alert).start()
                last_alert_time = current_time
            if EMAIL_ALERT:
                threading.Thread(target=send_email_alert).start()
            threading.Thread(target=blink_alert).start()
            threading.Thread(target=take_snapshot, args=(frame.copy(),)).start()

    cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
    img = Image.fromarray(cv2image)
    imgtk = ImageTk.PhotoImage(image=img)
    video_label.imgtk = imgtk
    video_label.configure(image=imgtk)

    if ACCIDENT_DETECTED:
        alert_label.lift()

    root.after(10, update_frame)

# ---------------- GUI ----------------
root = Tk()
root.title("Accident Detection System")
root.geometry("1000x600")
root.configure(bg="#1e1e1e")

Label(root, text="Accident Detection System", fg="white", bg="#1e1e1e", font=("Helvetica", 24, "bold")).pack(pady=10)

# Video Buttons Frame
btn_frame = Frame(root, bg="#1e1e1e")
btn_frame.pack(pady=5)

def upload_video():
    global video_path, cap, collision_counter, ACCIDENT_DETECTED, last_alert_time, total_accidents, live_camera
    live_camera = False
    path = filedialog.askopenfilename(filetypes=[("Video files","*.mp4 *.avi *.mov")])
    if path:
        video_path = path
        cap = cv2.VideoCapture(video_path)
        reset_stats()
        update_frame()

def start_camera():
    global cap, live_camera
    live_camera = True
    cap = cv2.VideoCapture(0)
    reset_stats()
    update_frame()

def reset_stats():
    global collision_counter, ACCIDENT_DETECTED, last_alert_time, total_accidents
    collision_counter = 0
    ACCIDENT_DETECTED = False
    last_alert_time = 0
    total_accidents = 0
    vehicle_label.config(text="Vehicles detected: 0")
    collision_label.config(text="Collision frames: 0")
    accident_label.config(text="Accidents detected: 0")
    email_status_label.config(text="Email status: None")
    alert_label.place_forget()

def reset_video():
    global cap
    if cap:
        cap.release()
    reset_stats()

Button(btn_frame, text="Upload Video", font=("Helvetica",12), command=upload_video).pack(side=LEFT, padx=5)
Button(btn_frame, text="Live Camera", font=("Helvetica",12), command=start_camera).pack(side=LEFT, padx=5)
Button(btn_frame, text="Reset", font=("Helvetica",12), command=reset_video).pack(side=LEFT, padx=5)

# Video display
video_label = Label(root, bg="#1e1e1e")
video_label.pack(side=LEFT, padx=10, pady=10)

# Stats
stats_frame = Frame(root, bg="#2e2e2e", width=250)
stats_frame.pack(side=RIGHT, fill=Y, padx=10, pady=10)
Label(stats_frame, text="SYSTEM STATS", fg="white", bg="#2e2e2e", font=("Helvetica", 16, "bold")).pack(pady=10)
vehicle_label = Label(stats_frame, text="Vehicles detected: 0", fg="white", bg="#2e2e2e", font=("Helvetica", 12))
vehicle_label.pack(pady=5)
collision_label = Label(stats_frame, text="Collision frames: 0", fg="white", bg="#2e2e2e", font=("Helvetica", 12))
collision_label.pack(pady=5)
accident_label = Label(stats_frame, text="Accidents detected: 0", fg="white", bg="#2e2e2e", font=("Helvetica", 12))
accident_label.pack(pady=5)
email_status_label = Label(stats_frame, text="Email status: None", fg="white", bg="#2e2e2e", font=("Helvetica", 12))
email_status_label.pack(pady=5)

# Alert banner
alert_label = Label(root, text="ACCIDENT DETECTED!", fg="white", bg="red", font=("Helvetica", 28, "bold"))

root.mainloop()