# robot.py
from .arm import Arm


class Robot:
    """统一的机器人主类，聚合所有部件接口"""
    
    def __init__(self, name: str = "my_robot"):
        """初始化机器人
        
        Args:
            name: 机器人名称
        """
        self.name = name
        self._arms = {}  # 存储多个机械臂实例
        
        print(f"=== 机器人 '{name}' 初始化 ===")
        print("提示: 确保ROS2节点正在运行，且DDS域ID匹配")
    
    def get_arm(self, arm_id: str = "arm_default") -> Arm:
        """获取机械臂实例
        
        Args:
            arm_id: 机械臂ID，用于区分多台机械臂
                    也用作ROS2节点中的命名空间
            
        Returns:
            Arm: 机械臂控制对象
        """
        if arm_id not in self._arms:
            self._arms[arm_id] = Arm(arm_id)
            print(f"已创建机械臂实例: {arm_id}")
        
        return self._arms[arm_id]
    
    def get_all_arms(self):
        """获取所有已创建的机械臂实例"""
        return list(self._arms.values())
    
    def shutdown(self):
        """关闭所有连接，清理资源"""
        print(f"正在关闭机器人 '{self.name}'...")
        # 这里可以添加其他清理逻辑
        print("关闭完成")


# 创建全局默认实例（可选）
# default_robot = Robot()