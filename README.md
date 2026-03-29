# 🚗 Accident Detection System using YOLOv8

## 📌 Overview

This project is a **real-time accident detection system** built using **computer vision and deep learning**. It uses the YOLOv8 object detection model to identify vehicles in video streams and detect possible collisions based on bounding box overlap (IoU).

When a potential accident is detected, the system:

* 🔊 Plays an alert sound
* 📸 Captures and saves a snapshot
* 📧 Sends an email notification
* 🚨 Displays a visual alert in the GUI

The application supports both **video file input** and **live camera feed**, making it practical for real-world monitoring scenarios.

---

## 🎯 Features

* 🚘 Real-time vehicle detection using YOLOv8
* 💥 Collision detection using Intersection over Union (IoU)
* 🔁 Multi-frame validation to reduce false positives
* 🔊 Audio alert system
* 📸 Automatic snapshot capture with timestamp
* 📧 Email alert system using SMTP
* 🎥 Supports both uploaded video and live webcam
* 🖥️ Interactive GUI built with Tkinter
* 📊 Live statistics display (vehicles, collisions, accidents)
* ⚡ Multi-threading for smooth performance

---

## 🧠 How It Works

### 1. Object Detection

* The system uses YOLOv8 to detect vehicles such as cars, trucks, buses, etc.
* Only relevant classes are considered for collision detection.

### 2. Collision Detection

* Bounding boxes of detected vehicles are compared.
* Intersection over Union (IoU) is calculated.
* If IoU exceeds a threshold, a collision is suspected.

### 3. Multi-frame Confirmation

* A collision must persist for multiple frames before being confirmed as an accident.
* This reduces false positives caused by temporary overlaps.

### 4. Alert System

Once an accident is confirmed:

* Alarm sound is triggered
* Snapshot is saved
* Email alert is sent
* GUI displays warning

---

## 🛠️ Tech Stack

| Component       | Technology           |
| --------------- | -------------------- |
| Language        | Python               |
| Computer Vision | OpenCV               |
| Deep Learning   | YOLOv8 (Ultralytics) |
| GUI             | Tkinter              |
| Image Handling  | Pillow               |
| Alerts          | Playsound            |
| Email           | SMTP (smtplib)       |
| Environment     | python-dotenv        |

---

## 📂 Project Structure

```
accident-detection-system/
│── main.py                # Main application
│── yolov8n.pt            # YOLO model file (optional)
│── alarm.wav             # Alert sound
│── snapshots/            # Saved accident images
│── sample_video.mp4      # Test video
│── requirements.txt      # Dependencies
│── README.md             # Project documentation
│── .gitignore            # Ignored files
│── .env                  # Environment variables (not uploaded)
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```
git clone https://github.com/itsdeepaliii/accident-detection-system.git
cd accident-detection-system
```

### 2️⃣ Install Dependencies

```
pip install -r requirements.txt
```

### 3️⃣ Download YOLO Model

If not included, download:

* `yolov8n.pt` from Ultralytics

Place it in the project root folder.

---

## 🔐 Environment Variables Setup

Create a `.env` file in the root directory:

```
RECIPIENT_EMAIL=your_email@gmail.com
SENDER_EMAIL=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
```


## ▶️ Running the Application

```
python main.py
```

### Options:

* 📂 Upload Video
* 📷 Start Live Camera
* 🔄 Reset System

---

## 📸 Output

* Detected vehicles highlighted with bounding boxes
* Colliding vehicles marked in red
* Alert banner displayed
* Snapshot saved in `/snapshots` folder
* Email notification sent

---

## ⚠️ Limitations

* May produce false positives in dense traffic
* Performance depends on hardware
* Accuracy depends on YOLO model used
* Works best with clear video input

---

## 🚀 Future Improvements

* 🔍 Use advanced tracking (SORT/DeepSORT)
* 📈 Improve accuracy with custom-trained model
* 🌐 Convert into web application (Flask/Spring Boot)
* ☁️ Deploy on cloud for real-time monitoring
* 📊 Add analytics dashboard
* 📱 Mobile notifications

---

## 💡 Learning Outcomes

* Real-time computer vision pipeline
* Object detection using YOLOv8
* GUI development with Tkinter
* Multi-threading in Python
* Email automation using SMTP
* Project structuring for real-world applications

---

