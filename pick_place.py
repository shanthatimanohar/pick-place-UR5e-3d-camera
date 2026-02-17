"""Simple entry script for the pick/place IBVS.
Make sure to edit `config.py` before running on your hardware.
"""
from simple_pid import PID
import cv2
import torch
import rtde_control
import rtde_receive
import numpy as np
import time
import os
from realsense_depth import DepthCamera
from robotiq_gripper_control import RobotiqGripper
import config


def get_depth_with_surrounding_pixels(depth_frame, x, y, radius=10):
    height, width = depth_frame.shape
    if x < 0 or y < 0 or x >= width or y >= height:
        return -1
    depth = depth_frame[y, x]
    if depth == 0:
        surrounding_pixels = depth_frame[max(0, y - radius):min(height, y + radius + 1),
                                         max(0, x - radius):min(width, x + radius + 1)]
        surrounding_pixels = surrounding_pixels[surrounding_pixels != 0]
        if len(surrounding_pixels) > 0:
            depth = np.mean(surrounding_pixels)
        else:
            depth = -1
    return depth


def start():
    # validate model
    if not os.path.exists(config.MODEL_PATH):
        raise FileNotFoundError(f"Model not found: {config.MODEL_PATH}\nPlace your .pt file in the weights/ folder or update config.MODEL_PATH.")

    # PID controllers for image X / Y and depth Z
    pidx = PID(0.0003, 0.0, 0.0001, setpoint=config.SETPOINT_X)
    pidy = PID(-0.0003, 0.0, 0.0001, setpoint=config.SETPOINT_Y)
    pidz = PID(0.2, 0.0, 0.0001, setpoint=config.PICK_Z)
    pidx.sample_time = 0.01
    pidy.sample_time = 0.01
    pidz.sample_time = 0.01

    # RTDE interfaces
    rtde_r = rtde_receive.RTDEReceiveInterface(config.ROBOT_IP, 100.0, verbose=True)
    rtde_c = rtde_control.RTDEControlInterface(config.ROBOT_IP)

    # camera + gripper
    dc = DepthCamera()
    gripper = RobotiqGripper(rtde_c)

    # initial robot pose (user may change)
    capPose = [-0.115, -0.525, 0.380, 0.032, -3.154, -0.017]
    rtde_c.moveL(capPose, 0.15, 0.1)

    # activate gripper
    gripper.activate()
    gripper.open()

    # load YOLO model
    print('Loading YOLO model from', config.MODEL_PATH)
    try:
        model = torch.hub.load('ultralytics/yolov5', 'custom', path=config.MODEL_PATH)
    except Exception as e:
        raise RuntimeError('Could not load YOLOv5 model. Install YOLOv5 (see requirements) or set MODEL_PATH to a valid .pt') from e

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(3, config.IMAGE_WIDTH)
    cap.set(4, config.IMAGE_HEIGHT)

    position = [0, 0, 0]

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print('No frame detected from camera index', config.CAMERA_INDEX)
                break

            ok, depth_frame, color_frame = dc.get_frame()
            if not ok:
                print('No depth frame')
                break

            results = model(frame)
            if results is None:
                continue

            bboxes = results.xyxy[0].numpy() if len(results.xyxy) else []
            for bbox in bboxes:
                x1, y1, x2, y2 = bbox[:4].astype(int)
                object_px = [(x1 + x2) / 2.0, (y1 + y2) / 2.0]
                position = [object_px[0], object_px[1], 0]

                depth = get_depth_with_surrounding_pixels(depth_frame, int(position[0]), int(position[1]),
                                                          radius=config.DEPTH_SEARCH_RADIUS)
                position[2] = depth / 1000 if depth > 0 else -1

                label = f"obj: {round(float(bbox[4]),2)} [{int(position[0])},{int(position[1])}]"
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                # compute control and drive
                vel_x = pidx(position[0])
                vel_y = pidy(position[1])
                vel_z = pidz(position[2]) if position[2] > 0 else 0
                rtde_c.speedL([vel_x, vel_y, vel_z, 0, 0, 0], config.MAX_SPEED, 0.5)

            cv2.imshow('frame', frame)
            if (319 <= position[0] <= 321 and 239.5 <= position[1] <= 240.5) or (0.165 <= round(position[2], 3) <= 0.175):
                print('Reached image setpoint or depth threshold — executing pick sequence')
                rtde_c.disconnect()
                rtde_r.disconnect()
                rtde_c.reconnect()
                rtde_r.reconnect()
                camera_pose = rtde_r.getActualTCPPose()
                # compute pick offsets (tweak for your cell)
                pick_loc = camera_pose
                pick_loc[0] += 0.0365
                pick_loc[1] -= 0.05085
                rtde_c.moveL(pick_loc, 0.5, 0.5)
                pick_loc[2] = 0.117
                rtde_c.moveL(pick_loc, 0.5, 0.5)
                gripper.close()
                pick_z = rtde_r.getActualTCPPose()
                pick_z[2] = 0.20
                rtde_c.moveL(pick_z, 0.5, 0.5)

                # place location (example)
                rtde_c.moveL([0.3326, -0.5229, 0.2, 0.032, -3.154, -0.017], 0.15, 0.15)
                rtde_c.moveL([0.334, -0.52579, 0.0685, 0.032, -3.154, -0.017], 0.15, 0.15)
                gripper.open()
                rtde_c.moveL([0.334, -0.52579, 0.2, 0.032, -3.154, -0.017], 0.15, 0.15)
                break

            if cv2.waitKey(1) & 0xFF == 27:
                break

    except KeyboardInterrupt:
        print('\nInterrupted by user — shutting down')

    finally:
        cap.release()
        dc.release()
        cv2.destroyAllWindows()
        try:
            rtde_c.disconnect()
            rtde_r.disconnect()
        except Exception:
            pass


if __name__ == '__main__':
    start()