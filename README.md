# Pick‑Place 3D‑Camera — UR5e

A repo that detects a part using YOLOv5, reads depth from an Intel RealSense camera, centers the object in the image (visual servoing), and performs a pick‑and‑place with a UR5e robot and Robotiq gripper.



---

## What this does (simple)
- Detect an object in camera frames using YOLOv5
- Use the camera image centroid + RealSense depth to compute a target pose
- Command the UR5e (via RTDE) with velocity/pose commands to center and approach
- Activate the Robotiq gripper to pick and place the object

## Who this README is for
- Beginners who want a working visual‑servo pick‑and‑place example
- Users who have a UR5e + Robotiq gripper + Intel RealSense (or who want to run perception‑only tests)

## Prerequisites
- Python 3.8+ (Windows or Linux)
- PyTorch, OpenCV, pyrealsense2 (RealSense SDK installed)
- A UR5e with RTDE enabled and a Robotiq gripper (for full end‑to‑end run)

## Quick start (beginner steps)
1. Clone and open the folder:
   git clone <your-repo-url>
   cd pick-place-3d-camera-UR5e

2. Create & activate a Python virtual environment:
   python -m venv .venv
   (Windows) .\.venv\Scripts\activate
   (macOS/Linux) source .venv/bin/activate

3. Install dependencies:
   pip install -r requirements.txt

4. Configure before running:
   - Open `config.py` and set `ROBOT_IP` (UR controller IP) and `CAMERA_INDEX`.
   - `MODEL_PATH` defaults to `weights/best.pt` (already included).

5. Run the demo (first run with robot powered off / low speed):
   python pick_place.py

## Perception‑only test (no robot)
Run this quick check to verify camera + model work:
python -c "import torch,cv2; m=torch.hub.load('ultralytics/yolov5','custom',path='weights/best.pt'); cap=cv2.VideoCapture(0);ret,frame=cap.read(); print('cam',ret); print(m(frame).xyxy[0]); cap.release()"

## Important safety checklist (read before connecting robot)
- Verify camera feed and object detection work first.
- Set low speeds in `config.py` and keep a wide safety zone around the robot.
- Have emergency stop and teach pendant ready. Test in simulation if available.

## Common issues & fixes
- "Model cannot be loaded": check `MODEL_PATH` and that PyTorch is installed.  
- "No depth frames": ensure RealSense drivers and `pyrealsense2` are properly installed.  
- "RTDE connection refused": confirm `ROBOT_IP` and network reachability to the UR controller.

## File overview
- `pick_place.py` — main demo (image→depth→PID→UR moves→gripper)  
- `config.py` — editable runtime settings (IP, camera index, setpoints)  
- `realsense_depth.py` — RealSense frame helper  
- `robotiq_gripper_control.py`, `robotiq_preamble.py` — gripper control  
- `weights/best.pt` — included YOLOv5 model  
- `requirements.txt`, `.gitignore`, `.gitattributes`, `LICENSE`

## License
MIT — see `LICENSE`.

---
