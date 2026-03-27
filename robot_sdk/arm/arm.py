# arm/arm.py
import time
import threading
from typing import Optional, List, Callable, Any, Tuple
import numpy as np

# 注意：这里假设msg_bindings目录在父目录中
import sys
import os
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from robot_sdk.msg_bindings.kungshu_msgs.msg import Header, Time
from robot_sdk.msg_bindings.kungshu_msgs.msg import (
    
    ArmServoCommand,
    ArmState,
    MoveJRequest,
    MoveJResponse,
    SetEnableRequest,
    SetEnableResponse,

)

from robot_sdk.msg_bindings.std_msgs import Header

# 导入DDS客户端
from ..dds_client import dds_client


class Arm:
    """机械臂控制类（14轴机械臂）"""
    
    def __init__(self, arm_id: str = "arm_default"):
        """初始化机械臂实例
        
        Args:
            arm_id: 机械臂标识符，用于区分多台机械臂
                    会用于构造Topic名称（如：/arm_default/command）
        """
        self.arm_id = arm_id
        self._seq_num = 0
        
        # 定义Topic名称（与ROS2端保持一致的关键配置！）
        # 注意：这里使用绝对路径，确保与ROS2节点完全匹配
        # self._cmd_topic = f"/command"           # 发送指令的Topic
        self._state_topic = f"rt/states"           # 接收状态的Topic
        # self._movej_service_topic = f"/move_j_command"   # 运动服务
        # self._enable_service_topic = f"/enable" # 使能服务
    
        self._enable_service_base = "set_enable_service"
        # # 创建DDS Writer/Reader
        # self._cmd_writer = dds_client.create_writer(
        #     self._cmd_topic, 
        #     ArmServoCommand
        # )
        
        # 状态读取器（绑定回调）
        self._state_reader = dds_client.create_reader(
            self._state_topic,
            ArmState,
            self._on_state_update
        )
        
        # 状态相关
        self._current_state: Optional[ArmState] = None
        self._state_lock = threading.Lock()
        self._state_callbacks = []
        
        # 服务相关（简化的服务调用，实际生产环境需要更完整的实现）
        # self._service_lock = threading.Lock()
        # self._service_responses = {}
        
        print(f"[Arm SDK] 机械臂 '{arm_id}' 初始化完成")
        # print(f"  - 命令Topic: {self._cmd_topic}")
        print(f"  - 状态Topic: {self._state_topic}")
    
    def _get_new_header(self) -> Header:
        """生成符合 IDL 定义的消息头"""
        t = time.time()
        seconds = int(t)
        nanoseconds = int((t - seconds) * 1e9)
        
        # 根据 _SetEnable.py 定义：Header(stamp: Time, frame_id: str)
        return Header(
            stamp=Time(sec=seconds, nanosec=nanoseconds), 
            frame_id=self.arm_id
        )
    
    def _on_state_update(self, state: ArmState):
        """内部方法：处理接收到的状态消息"""
        with self._state_lock:
            self._current_state = state
        
        # 调用所有注册的回调函数
        for callback in self._state_callbacks:
            try:
                callback(state)
            except Exception as e:
                print(f"[Arm SDK] 状态回调执行错误: {e}")
    
    def enable(self, timeout: float = 5.0) -> Tuple[bool, str]:
        """发送使能请求
        
        Args:
            timeout: 等待响应的超时时间（秒）
            
        Returns:
            (成功标志, 消息字符串)
        """
        # 直接构造 SetEnableRequest 请求对象
        req = SetEnableRequest(
            header=self._get_new_header(),
            enable=True
        )
        print(f"[DEBUG] 准备发送的请求: enable={req.enable}, header stamp={req.header.stamp}")
        # 调用服务，直接使用 SetEnableRequest 和 SetEnableResponse 类型
        response = dds_client.call_service(
            topic_prefix=self._enable_service_base, # 即 "set_enable_service"
            request_data=req,
            reply_type=SetEnableResponse, # 注意：这里使用原始的响应类型
            timeout=timeout
        )
        
        if response:
            # 响应对象本身就是 SetEnableResponse
            return response.success, response.message
        return False, "服务调用超时"
    
    def disable(self, timeout: float = 5.0) -> Tuple[bool, str]:
        """发送去使能请求"""
        # 直接构造 SetEnableRequest 请求对象
        req = SetEnableRequest(
            header=self._get_new_header(),
            enable=False
        )
        
        # 调用服务
        response = dds_client.call_service(
            topic_prefix=self._enable_service_base,
            request_data=req,
            reply_type=SetEnableResponse, # 注意：这里使用原始的响应类型
            timeout=timeout
        )
        
        if response:
            return response.success, response.message
        return False, "服务调用超时"
    
    def move_j(self, 
               target_pos: List[float], 
               target_vel: Optional[List[float]] = None,
               target_acc: Optional[List[float]] = None) -> bool:
        """关节空间运动（MoveJ）
        
        Args:
            target_pos: 14个目标关节位置（弧度）
            target_vel: 14个目标关节速度（rad/s，可选）
            target_acc: 14个目标关节加速度（rad/s²，可选）
            
        Returns:
            是否成功发送命令
        """
        # 参数验证
        if len(target_pos) != 14:
            raise ValueError(f"目标位置必须是14维，当前维度: {len(target_pos)}")
        
        # 设置默认值
        if target_vel is None:
            target_vel = [0.5] * 14  # 默认速度
        if target_acc is None:
            target_acc = [1.0] * 14  # 默认加速度
        
        if len(target_vel) != 14 or len(target_acc) != 14:
            raise ValueError("速度和加速度必须是14维")
        
        # 创建运动请求
        # req = MoveJRequest(
        #     header=self._get_new_header(),
        #     pos=target_pos,
        #     vel=target_vel,
        #     acc=target_acc
        # )
        
        print(f"[{self.arm_id}] 发送MoveJ命令:")
        print(f"  目标位置: {target_pos[:3]}...")
        print(f"  目标速度: {target_vel[:3]}...")
        print(f"  目标加速度: {target_acc[:3]}...")
        
        # 简化的服务调用
        return True
    
    def servo_j(self, cmd: List[float], control_mode: str = "position"):
        """发送关节伺服指令（高频流式指令）
        
        Args:
            cmd: 14个关节的指令
                 位置模式：目标位置（弧度）
                 力矩模式：目标力矩（Nm）
            control_mode: 控制模式 ("position" 或 "torque")
        """
        if len(cmd) != 14:
            raise ValueError(f"伺服指令必须是14维，当前维度: {len(cmd)}")
        
        # 创建伺服指令消息
        # msg = ArmServoCommand(
        #     header=self._get_new_header(),
        #     servo_cmd=cmd
        # )
        
        # 发送指令
        # self._cmd_writer.write(msg)
        
        # 可选：打印调试信息（高频时建议关闭）
        # print(f"[{self.arm_id}] 伺服控制: {cmd[:3]}...")
    
    def get_state(self) -> Optional[ArmState]:
        """获取最新的机械臂状态
        
        Returns:
            ArmState对象，如果从未收到则为None
        """
        with self._state_lock:
            return self._current_state
    
    def get_joint_positions(self) -> Optional[np.ndarray]:
        """获取当前关节位置（便捷方法）
        
        Returns:
            14维numpy数组，如果没有数据则返回None
        """
        state = self.get_state()
        if state and state.q:
            return np.array(state.q)
        return None
    
    def get_joint_torques(self) -> Optional[np.ndarray]:
        """获取当前关节扭矩（便捷方法）"""
        state = self.get_state()
        if state and state.tau:
            return np.array(state.tau)
        return None
    
    def register_state_callback(self, callback: Callable[[ArmState], Any]):
        """注册状态回调函数
        
        Args:
            callback: 接收ArmState参数的回调函数
                      当收到新的状态消息时会被调用
        """
        if callback not in self._state_callbacks:
            self._state_callbacks.append(callback)
            print(f"[{self.arm_id}] 已注册状态回调，总数: {len(self._state_callbacks)}")
    
    def unregister_state_callback(self, callback: Callable[[ArmState], Any]):
        """注销状态回调函数"""
        if callback in self._state_callbacks:
            self._state_callbacks.remove(callback)
            print(f"[{self.arm_id}] 已注销状态回调，剩余: {len(self._state_callbacks)}")
    
    def is_connected(self) -> bool:
        """检查是否已连接到机械臂（通过状态消息判断）
        
        Returns:
            如果在最近1秒内收到过状态消息，返回True
        """
        state = self.get_state()
        if not state or not state.header:
            return False
        
        # 检查时间戳（假设状态以至少1Hz频率发布）
        current_time_ns = int(time.time() * 1e9)
        stamp_ns = state.header.stamp.sec * 1_000_000_000 + state.header.stamp.nanosec
        time_diff_ns = current_time_ns - stamp_ns
        
        # 如果1秒内收到过消息，认为连接正常
        return time_diff_ns < 1e9