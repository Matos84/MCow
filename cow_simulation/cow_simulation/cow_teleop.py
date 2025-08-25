#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import tty
import termios
import select

class CowTeleop(Node):
    def __init__(self):
        super().__init__('cow_teleop')
        
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # מהירויות
        self.linear_speed = 2.0
        self.angular_speed = 1.0
        self.speed_increment = 0.1
        
        self.get_logger().info("Cow Teleop Controller Started")
        self.get_logger().info("Use WASD for movement, Q/E for rotation, +/- for speed")
        self.get_logger().info("Space to stop, ESC to quit")
        
        # הגדרות טרמינל
        self.settings = termios.tcgetattr(sys.stdin)
        
    def get_key(self):
        """קבלת מקש מהמשתמש"""
        tty.setraw(sys.stdin.fileno())
        select.select([sys.stdin], [], [], 0)
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key
    
    def publish_cmd_vel(self, linear, angular):
        """פרסום פקודות תנועה"""
        cmd = Twist()
        cmd.linear.x = linear
        cmd.angular.z = angular
        self.cmd_vel_pub.publish(cmd)
        
    def run(self):
        """לולאת השליטה הראשית"""
        try:
            while True:
                key = self.get_key()
                
                if key == '\x1b':  # ESC
                    break
                elif key == 'w' or key == 'W':
                    # קדימה
                    self.publish_cmd_vel(self.linear_speed, 0.0)
                    self.get_logger().info(f"Moving forward at {self.linear_speed} m/s")
                elif key == 's' or key == 'S':
                    # אחורה
                    self.publish_cmd_vel(-self.linear_speed, 0.0)
                    self.get_logger().info(f"Moving backward at {self.linear_speed} m/s")
                elif key == 'a' or key == 'A':
                    # שמאלה
                    self.publish_cmd_vel(0.0, self.angular_speed)
                    self.get_logger().info(f"Turning left at {self.angular_speed} rad/s")
                elif key == 'd' or key == 'D':
                    # ימינה
                    self.publish_cmd_vel(0.0, -self.angular_speed)
                    self.get_logger().info(f"Turning right at {self.angular_speed} rad/s")
                elif key == 'q' or key == 'Q':
                    # סיבוב עצמי שמאלה
                    self.publish_cmd_vel(0.0, self.angular_speed)
                    self.get_logger().info("Rotating in place (left)")
                elif key == 'e' or key == 'E':
                    # סיבוב עצמי ימינה
                    self.publish_cmd_vel(0.0, -self.angular_speed)
                    self.get_logger().info("Rotating in place (right)")
                elif key == ' ':
                    # עצירה
                    self.publish_cmd_vel(0.0, 0.0)
                    self.get_logger().info("Stopped")
                elif key == '+':
                    # הגדלת מהירות
                    self.linear_speed += self.speed_increment
                    self.angular_speed += self.speed_increment * 0.5
                    self.get_logger().info(f"Speed increased: Linear={self.linear_speed:.1f}, Angular={self.angular_speed:.1f}")
                elif key == '-':
                    # הקטנת מהירות
                    self.linear_speed = max(0.1, self.linear_speed - self.speed_increment)
                    self.angular_speed = max(0.1, self.angular_speed - self.speed_increment * 0.5)
                    self.get_logger().info(f"Speed decreased: Linear={self.linear_speed:.1f}, Angular={self.angular_speed:.1f}")
                elif key == 'h' or key == 'H':
                    # עזרה
                    self.print_help()
                    
        except KeyboardInterrupt:
            pass
        finally:
            # עצירה סופית
            self.publish_cmd_vel(0.0, 0.0)
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
            
    def print_help(self):
        """הדפסת הוראות שימוש"""
        help_text = """
        Controls:
        W/w - Move forward
        S/s - Move backward  
        A/a - Turn left
        D/d - Turn right
        Q/q - Rotate in place (left)
        E/e - Rotate in place (right)
        Space - Stop
        +   - Increase speed
        -   - Decrease speed
        H/h - Show this help
        ESC - Quit
        """
        self.get_logger().info(help_text)

def main(args=None):
    rclpy.init(args=args)
    cow_teleop = CowTeleop()
    
    try:
        cow_teleop.run()
    except Exception as e:
        cow_teleop.get_logger().error(f"Error: {e}")
    finally:
        cow_teleop.destroy_node()
        rclpy.shutdown()

        if __name__ == '__main__':    
            main()