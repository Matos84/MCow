import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from nav_msgs.msg import Odometry
from gazebo_msgs.srv import SetEntityState
from gazebo_msgs.msg import EntityState
import random
import math
import time
import yaml
import os
import tf_transformations
from ament_index_python.packages import get_package_share_directory

class CowController(Node):
    def __init__(self):
        super().__init__('cow_controller')
        
        # טעינת קונפיגורציה
        self.load_config()
        
        # משתנים למעקב מיקום
        self.current_pose = None
        self.target_pose = None
        self.current_state = "wandering"  # wandering, resting, feeding
        self.state_start_time = time.time()
        self.movement_start_time = time.time()
        self.current_movement_duration = 0.0
        
        # Publishers and Subscribers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        
        # שירותי Gazebo
        self.set_entity_client = self.create_client(SetEntityState, '/gazebo/set_entity_state')
        
        # Timer לעדכון התנהגות
        self.behavior_timer = self.create_timer(0.1, self.behavior_update)
        
        self.get_logger().info("Cow Controller initialized")
        
    def load_config(self):
        """טעינת קובץ קונפיגורציה"""
        try:
            pkg_share = get_package_share_directory('cow_simulation')
            config_path = os.path.join(pkg_share, 'config', 'cow_behavior.yaml')
            
            with open(config_path, 'r') as file:
                self.config = yaml.safe_load(file)['cow_behavior']
                
            self.get_logger().info(f"Configuration loaded from {config_path}")
        except Exception as e:
            self.get_logger().warn(f"Could not load config file: {e}")
            # ערכי ברירת מחדל
            self.config = {
                'movement': {
                    'max_linear_speed': 2.0,
                    'max_angular_speed': 1.0,
                    'min_move_time': 2.0,
                    'max_move_time': 5.0,
                    'stop_probability': 0.2,
                    'turn_probability': 0.3
                },
                'boundaries': {
                    'min_x': -9.0, 'max_x': 9.0,
                    'min_y': -9.0, 'max_y': 9.0
                },
                'behavior': {
                    'wander_radius': 3.0,
                    'rest_duration_min': 5.0,
                    'rest_duration_max': 15.0,
                    'feeding_duration': 10.0
                },
                'points_of_interest': {
                    'water_trough': [-5.0, -5.0],
                    'hay_bale': [5.0, 5.0],
                    'feeding_area': [0.0, 8.0]
                }
            }
    
    def odom_callback(self, msg):
        """עדכון מיקום נוכחי"""
        self.current_pose = msg.pose.pose
    
    def behavior_update(self):
        """עדכון התנהגות הפרה"""
        if self.current_pose is None:
            return
            
        current_time = time.time()
        
        # בדיקת מעבר בין מצבים
        if self.current_state == "wandering":
            # הסתברות לעבור למנוחה או האכלה
            if random.random() < 0.001:  # הסתברות נמוכה כל עדכון
                if random.random() < 0.7:
                    self.switch_to_resting()
                else:
                    self.switch_to_feeding()
            else:
                self.wander_behavior()
                
        elif self.current_state == "resting":
            rest_duration = random.uniform(
                self.config['behavior']['rest_duration_min'],
                self.config['behavior']['rest_duration_max']
            )
            if current_time - self.state_start_time > rest_duration:
                self.switch_to_wandering()
            else:
                self.rest_behavior()
                
        elif self.current_state == "feeding":
            if current_time - self.state_start_time > self.config['behavior']['feeding_duration']:
                self.switch_to_wandering()
            else:
                self.feeding_behavior()
    
    def wander_behavior(self):
        """התנהגות נדידה רנדומלית"""
        current_time = time.time()
        
        # בדיקה אם צריך להתחיל תנועה חדשה
        if (current_time - self.movement_start_time > self.current_movement_duration or 
            self.target_pose is None):
            
            # הגרלת מידע לתנועה חדשה
            if random.random() < self.config['movement']['stop_probability']:
                # עצירה
                self.publish_cmd_vel(0.0, 0.0)
                self.current_movement_duration = random.uniform(1.0, 3.0)
            else:
                # תנועה
                self.generate_new_movement()
            
            self.movement_start_time = current_time
        else:
            # המשכת התנועה הנוכחית
            self.execute_current_movement()
    
    def generate_new_movement(self):
        """יצירת תנועה רנדומלית חדשה"""
        # הגדרת משך התנועה
        self.current_movement_duration = random.uniform(
            self.config['movement']['min_move_time'],
            self.config['movement']['max_move_time']
        )
        
        # בדיקת הסתברות פנייה
        if random.random() < self.config['movement']['turn_probability']:
            # פנייה במקום
            angular_vel = random.uniform(
                -self.config['movement']['max_angular_speed'],
                self.config['movement']['max_angular_speed']
            )
            self.publish_cmd_vel(0.0, angular_vel)
        else:
            # תנועה קדימה
            linear_vel = random.uniform(0.5, self.config['movement']['max_linear_speed'])
            angular_vel = random.uniform(-0.5, 0.5)  # פנייה קלה
            
            # בדיקת גבולות
            if self.check_boundaries():
                self.publish_cmd_vel(linear_vel, angular_vel)
            else:
                # פנייה אם מתקרבים לגבול
                self.turn_away_from_boundary()
    
    def execute_current_movement(self):
        """ביצוע התנועה הנוכחית"""
        # אפשר להוסיף כאן לוגיקה מתקדמת יותר
        pass
    
    def check_boundaries(self):
        """בדיקת גבולות הרפת"""
        if self.current_pose is None:
            return True
            
        x = self.current_pose.position.x
        y = self.current_pose.position.y
        
        margin = 1.0  # מרחק בטחון מהגבול
        
        return (self.config['boundaries']['min_x'] + margin < x < 
                self.config['boundaries']['max_x'] - margin and
                self.config['boundaries']['min_y'] + margin < y < 
                self.config['boundaries']['max_y'] - margin)
    
    def turn_away_from_boundary(self):
        """פנייה הרחק מהגבול"""
        if self.current_pose is None:
            return
            
        x = self.current_pose.position.x
        y = self.current_pose.position.y
        
        # חישוב כיוון הפנייה
        turn_direction = 0.0
        
        if x <= self.config['boundaries']['min_x'] + 2.0:
            turn_direction = 1.0  # פנייה שמאלה
        elif x >= self.config['boundaries']['max_x'] - 2.0:
            turn_direction = -1.0  # פנייה ימינה
        elif y <= self.config['boundaries']['min_y'] + 2.0:
            turn_direction = 1.0
        elif y >= self.config['boundaries']['max_y'] - 2.0:
            turn_direction = -1.0
        
        self.publish_cmd_vel(0.0, turn_direction * self.config['movement']['max_angular_speed'])
    
    def switch_to_resting(self):
        """מעבר למצב מנוחה"""
        self.current_state = "resting"
        self.state_start_time = time.time()
        self.get_logger().info("Cow is now resting")
    
    def switch_to_feeding(self):
        """מעבר למצב האכלה"""
        self.current_state = "feeding"
        self.state_start_time = time.time()
        # ניווט לנקודת האכלה
        self.navigate_to_point(self.config['points_of_interest']['hay_bale'])
        self.get_logger().info("Cow is now feeding")
    
    def switch_to_wandering(self):
        """מעבר למצב נדידה"""
        self.current_state = "wandering"
        self.state_start_time = time.time()
        self.get_logger().info("Cow is now wandering")
    
    def rest_behavior(self):
        """התנהגות במצב מנוחה"""
        # עצירה מוחלטת
        self.publish_cmd_vel(0.0, 0.0)
        
        # מדי פעם תנועה קלה (כמו זנב)
        if random.random() < 0.01:
            small_turn = random.uniform(-0.1, 0.1)
            self.publish_cmd_vel(0.0, small_turn)
    
    def feeding_behavior(self):
        """התנהגות במצב האכלה"""
        # תנועה איטית בסביבת נקודת האכלה
        if self.is_near_point(self.config['points_of_interest']['hay_bale'], 2.0):
            # תנועה איטית וקצרה
            if random.random() < 0.05:
                linear_vel = random.uniform(0.0, 0.5)
                angular_vel = random.uniform(-0.3, 0.3)
                self.publish_cmd_vel(linear_vel, angular_vel)
            else:
                self.publish_cmd_vel(0.0, 0.0)
        else:
            # ניווט לנקודת האכלה
            self.navigate_to_point(self.config['points_of_interest']['hay_bale'])
    
    def navigate_to_point(self, target_point):
        """ניווט פשוט לנקודה"""
        if self.current_pose is None:
            return
            
        # חישוב וקטור לנקודת המטרה
        dx = target_point[0] - self.current_pose.position.x
        dy = target_point[1] - self.current_pose.position.y
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > 0.5:  # אם רחוק מהמטרה
            # חישוב זווית למטרה
            target_angle = math.atan2(dy, dx)
            
            # קבלת זווית נוכחית
            current_angle = self.get_yaw_from_pose(self.current_pose)
            
            # חישוב הפרש זוויות
            angle_diff = target_angle - current_angle
            
            # נרמול הזווית
            while angle_diff > math.pi:
                angle_diff -= 2*math.pi
            while angle_diff < -math.pi:
                angle_diff += 2*math.pi
            
            # בקרה פשוטה
            if abs(angle_diff) > 0.1:
                angular_vel = 0.5 if angle_diff > 0 else -0.5
                linear_vel = 0.2
            else:
                linear_vel = min(1.0, distance)
                angular_vel = angle_diff * 0.5
                
            self.publish_cmd_vel(linear_vel, angular_vel)
    
    def is_near_point(self, point, threshold):
        """בדיקה אם הפרה קרובה לנקודה"""
        if self.current_pose is None:
            return False
            
        dx = point[0] - self.current_pose.position.x
        dy = point[1] - self.current_pose.position.y
        distance = math.sqrt(dx*dx + dy*dy)
        
        return distance < threshold
    
    def get_yaw_from_pose(self, pose):
        """חילוץ זווית yaw מהרבע יון"""
        quaternion = [
            pose.orientation.x,
            pose.orientation.y,
            pose.orientation.z,
            pose.orientation.w
        ]
        _, _, yaw = tf_transformations.euler_from_quaternion(quaternion)
        return yaw
    
    def publish_cmd_vel(self, linear, angular):
        """פרסום פקודות תנועה"""
        cmd = Twist()
        cmd.linear.x = linear
        cmd.angular.z = angular
        self.cmd_vel_pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    cow_controller = CowController()
    
    try:
        rclpy.spin(cow_controller)
    except KeyboardInterrupt:
        pass
    finally:
        cow_controller.destroy_node()
        rclpy.shutdown()