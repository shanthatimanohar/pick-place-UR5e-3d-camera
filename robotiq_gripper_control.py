import rtde_control
from robotiq_preamble import ROBOTIQ_PREAMBLE
import time


class RobotiqGripper(object):
    """Simple wrapper to control a Robotiq gripper via UR RTDE."""
    def __init__(self, rtde_c):
        self.rtde_c = rtde_c

    def call(self, script_name, script_function):
        return self.rtde_c.sendCustomScriptFunction(
            "ROBOTIQ_" + script_name,
            ROBOTIQ_PREAMBLE + script_function
        )

    def activate(self):
        ret = self.call("ACTIVATE", "rq_activate()")
        time.sleep(5)
        return ret

    def set_speed(self, speed):
        return self.call("SET_SPEED", "rq_set_speed_norm(" + str(speed) + ")")

    def set_force(self, force):
        return self.call("SET_FORCE", "rq_set_force_norm(" + str(force) + ")")

    def move(self, pos_in_mm):
        return self.call("MOVE", "rq_move_and_wait_mm(" + str(pos_in_mm) + ")")

    def open(self):
        return self.call("OPEN", "rq_open_and_wait()")

    def close(self):
        return self.call("CLOSE", "rq_close_and_wait()")