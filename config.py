# Edit these values before running on real hardware
ROBOT_IP = "169.254.37.99"        # UR5e RTDE IP
CAMERA_INDEX = 0                    # OpenCV camera index for the RealSense (usually 0)
MODEL_PATH = "weights/rec_cir-best.pt"  # relative path to your .pt
SETPOINT_X = 320
SETPOINT_Y = 240
PICK_Z = 0.17

# Image size (used by the controller setpoints)
IMAGE_WIDTH = 640
IMAGE_HEIGHT = 480

# Safety / tuning
MAX_SPEED = 0.5
DEPTH_SEARCH_RADIUS = 10