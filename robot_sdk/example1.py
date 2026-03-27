#!/usr/bin/env python3
# example.py
"""
机械臂SDK使用示例
使用前请确保：
1. ROS2机械臂节点正在运行
2. 发布的Topic名称与SDK中配置的一致
3. DDS域ID匹配（默认都是0）
"""

import time
import numpy as np
from robot_sdk.robot import Robot


def state_monitor(state):
    """状态回调函数示例"""
    # 打印第一个关节的信息
    print(f"[回调] 关节1 - 位置: {state.q[0]:.3f} rad, "
          f"速度: {state.dq[0]:.3f} rad/s, "
          f"力矩: {state.tau[0]:.3f} Nm")
    
    # 可以检查错误码
    if any(state.error_code):
        print(f"[警告] 检测到错误码: {state.error_code}")


def main():
    """主函数示例"""
    print("=== 机械臂SDK示例程序 ===")
    
    # 1. 创建机器人实例
    robot = Robot("example_robot")
    
    # 2. 获取机械臂接口
    # 注意：这里的"arm_default"需要与ROS2节点的命名空间匹配
    arm = robot.get_arm("arm_default")
    
    # 3. 注册状态回调
    
    
    # 4. 等待连接建立
    print("等待机械臂连接...")
    for i in range(10):
        if arm.is_connected():
            print("机械臂连接成功！")
            break
        print(f"尝试连接... ({i+1}/10)")
        time.sleep(1)
    else:
        print("错误: 无法连接到机械臂")
        print("请检查:")
        print("  1. ROS2节点是否运行")
        print("  2. Topic名称是否匹配")
        print("  3. DDS域ID是否一致")
        return
    
    # # 5. 使能机械臂
    print("\n5. 使能机械臂...")
    success, message = arm.enable()
    time.sleep(2)
    success, message = arm.disable()
    print(f"  结果: {success}, 消息: {message}")
    time.sleep(2)
    
    # 6. 获取当前状态
    print("\n6. 获取当前状态...")
    state = arm.get_state()
    if state:
        print(f"  当前关节位置: {state.q[:3]}...")
        print(f"  当前关节温度: {state.temperature}")
    
    


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n程序被用户终止")
    except Exception as e:
        print(f"\n程序出错: {e}")
        import traceback
        traceback.print_exc()