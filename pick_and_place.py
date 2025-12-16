#!/usr/bin/env python

import rospy
import time
from geometry_msgs.msg import Pose
from std_msgs.msg import String

class PickAndPlace:
    def __init__(self):
        rospy.init_node('pick_and_place_node', anonymous=True)

        self.pub = rospy.Publisher('arm_cmd', String, queue_size=10)
        self.sub = rospy.Subscriber('arm_feedback', String, self.feedback_callback)

        self.rate = rospy.Rate(10)  # 10 Hz
        self.task_complete = False

        rospy.loginfo("Pick and Place Node Initialized")

    def feedback_callback(self, msg):
        rospy.loginfo(f"Feedback: {msg.data}")

    def move_to_pick_position(self):
        """Move arm to pick position"""
        rospy.loginfo("Moving to pick position...")
        positions = [
            {"j1": 0.0, "j2": 1.57, "j3": -1.57, "j4": 0.0, "j5": 1.57, "j6": 0.0},
            {"j1": 0.2, "j2": 1.47, "j3": -1.67, "j4": 0.1, "j5": 1.57, "j6": 0.1},
            {"j1": 0.5, "j2": 1.37, "j3": -1.77, "j4": 0.2, "j5": 1.57, "j6": 0.2}
        ]

        for pos in positions:
            cmd = f"MOVE {pos}"
            self.pub.publish(cmd)
            self.rate.sleep()

    def pick_object(self):
        """Close gripper to pick object"""
        rospy.loginfo("Picking object...")
        self.pub.publish("GRIPPER_CLOSE")
        time.sleep(0.5)
        self.rate.sleep()

    def move_to_place_position(self):
        """Move arm to place position"""
        rospy.loginfo("Moving to place position...")
        positions = [
            {"j1": 0.5, "j2": 1.37, "j3": -1.77, "j4": 0.2, "j5": 1.57, "j6": 0.2},
            {"j1": 1.0, "j2": 1.27, "j3": -1.87, "j4": 0.3, "j5": 1.57, "j6": 0.3},
            {"j1": 1.57, "j2": 1.17, "j3": -1.97, "j4": 0.4, "j5": 1.57, "j6": 0.4}
        ]

        for pos in positions:
            cmd = f"MOVE {pos}"
            self.pub.publish(cmd)
            self.rate.sleep()

    def place_object(self):
        """Open gripper to place object"""
        rospy.loginfo("Placing object...")
        self.pub.publish("GRIPPER_OPEN")
        time.sleep(0.5)
        self.rate.sleep()

    def run(self):
        """Execute pick and place task"""
        try:
            self.move_to_pick_position()
            self.pick_object()
            self.move_to_place_position()
            self.place_object()

            rospy.loginfo("Pick and place task completed successfully!")
            self.task_complete = True

        except Exception as e:
            rospy.logerr(f"Task failed: {e}")

if __name__ == '__main__':
    try:
        robot = PickAndPlace()
        robot.run()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("Node terminated")
