#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

def create_pose(navigator, x, y):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.orientation.w = 1.0
    return pose

def main():
    rclpy.init()
    navigator = BasicNavigator()

    print("Waiting for Nav2...")
    # Manual wait for essential Nav2 servers instead of using waitUntilNav2Active()
    # which in Humble always waits for AMCL.
    while not navigator.nav_to_pose_client.wait_for_server(timeout_sec=1.0):
        print("'NavigateToPose' action server not available, waiting...")
    
    # Also ensure the planner and controller are ready
    # Note: in BasicNavigator, these are lifecycle nodes. We'll trust the main action server.
    print("Nav2 is ready! Waiting 5 seconds for costmaps to populate...")
    import time
    time.sleep(5.0)

    # Core Task 4: Piecewise exploration demo
    # The pattern: Navigate to a spot -> Wait (user can teleop/observe) -> Navigate to next
    # Using slightly closer coordinates to ensure they are reachable in the initial maze view
    waypoints = [
        (-2.5, -2.5),
        (-1.5, -1.5),
        (0.0, -1.5),
        (1.0, 0.0)
    ]

    for i, (x, y) in enumerate(waypoints):
        print(f"\n--- Stage {i+1}: Piecewise Exploration ---")
        print(f"Goal: ({x}, {y})")
        
        goal_pose = create_pose(navigator, x, y)
        navigator.goToPose(goal_pose)

        while not navigator.isTaskComplete():
            pass

        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            print(f"Reached goal {i+1}. You can now use teleop to refine the local 3D map.")
            input("Press Enter when ready to continue to the next autonomous waypoint...")
        else:
            print(f"Failed to reach goal {i+1}. Result code: {result} (1=Succeeded, 2=Canceled, 3=Failed)")

    print("\nPiecewise exploration demonstration finished.")
    rclpy.shutdown()

if __name__ == '__main__':
    main()
