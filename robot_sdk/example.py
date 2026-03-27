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
from robot import Robot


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
    arm.register_state_callback(state_monitor)
    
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
    # print("\n5. 使能机械臂...")
    # success, message = arm.enable()
    # print(f"  结果: {success}, 消息: {message}")
    # time.sleep(2)
    
    # 6. 获取当前状态
    print("\n6. 获取当前状态...")
    state = arm.get_state()
    if state:
        print(f"  当前关节位置: {state.q[:3]}...")
        print(f"  当前关节温度: {state.temperature}")
    
    # 7. 执行关节空间运动
    print("\n7. 执行MoveJ运动...")
    # 目标位置：所有关节归零，第一个关节移动到0.5弧度
    target_pos = [0.0] * 14
    target_pos[0] = 0.5  # 第一个关节
    
    if arm.move_j(target_pos):
        print("  MoveJ命令发送成功")
        print("  等待运动完成...")
        time.sleep(3)
    
    # 8. 伺服控制示例（高频控制）
    print("\n8. 开始伺服控制示例（5秒）...")
    start_time = time.time()
    duration = 5.0  # 运行5秒
    
    try:
        while time.time() - start_time < duration:
            # 生成正弦波轨迹
            t = time.time() - start_time
            freq = 0.5  # 0.5 Hz
            
            # 创建指令：第一个关节做正弦运动
            cmd = [0.0] * 14
            cmd[0] = 0.3 * np.sin(2 * np.pi * freq * t)  # 幅度0.3弧度
            
            # 发送伺服指令
            arm.servo_j(cmd)
            
            # 控制频率（例如100Hz）
            time.sleep(0.01)
            
    except KeyboardInterrupt:
        print("\n伺服控制被用户中断")
    
    print("伺服控制结束")
    
    # 9. 回到安全位置
    print("\n9. 回到零位...")
    zero_pos = [0.0] * 14
    arm.move_j(zero_pos)
    time.sleep(3)
    
    # 10. 下使能
    print("\n10. 下使能机械臂...")
    success, message = arm.disable()
    print(f"  结果: {success}, 消息: {message}")
    
    # 11. 注销回调
    arm.unregister_state_callback(state_monitor)
    
    print("\n=== 示例程序结束 ===")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n程序被用户终止")
    except Exception as e:
        print(f"\n程序出错: {e}")
        import traceback
        traceback.print_exc()