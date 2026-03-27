# 文件名: server.py
import time
from typing import Optional
from dataclasses import asdict
from topics import domain_participant, request_topic, reply_topic
from dds_types import CalcRequest, CalcReply
from cyclonedds.sub import Subscriber, DataReader
from cyclonedds.pub import Publisher, DataWriter

# server.py中的calculate函数修正
def calculate(request: CalcRequest) -> CalcReply:
    """处理计算请求"""
    try:
        if request.operator == '+':
            result = request.operand_a + request.operand_b
        elif request.operator == '-':
            result = request.operand_a - request.operand_b
        elif request.operator == '*':
            result = request.operand_a * request.operand_b
        elif request.operator == '/':
            if request.operand_b == 0:
                return CalcReply(
                    request_id=request.request_id,
                    result=0.0,
                    success=False,
                    message="Division by zero"
                )
            result = request.operand_a / request.operand_b
        else:
            return CalcReply(
                request_id=request.request_id,
                result=0.0,
                success=False,
                message=f"Unknown operator: {request.operator}"
            )
        return CalcReply(
            request_id=request.request_id,
            result=result,
            success=True,
            message="OK"
        )
    except Exception as e:
        return CalcReply(
            request_id=request.request_id,
            result=0.0,
            success=False,
            message=str(e)
        )

def run_server():
    print("启动计算服务端...")
    # 为服务端创建订阅者和发布者
    subscriber = Subscriber(domain_participant)
    publisher = Publisher(domain_participant)
    
    # 创建读取请求的DataReader和写入回复的DataWriter
    request_reader = DataReader(subscriber, request_topic)
    reply_writer = DataWriter(publisher, reply_topic)
    
    print("服务端就绪，等待计算请求...")
    try:
        while True:
            # 读取请求（非阻塞方式，可设置超时）
            samples = request_reader.take(1) # 取一个样本
            for sample in samples:
                # 过滤掉 DDS 内部的生命周期控制消息 (如 InvalidSample)
                if not isinstance(sample, CalcRequest):
                    continue
                    
                request_data = sample
                print(f"收到请求: {request_data.operand_a} {request_data.operator} {request_data.operand_b}")
                print(f"id: {request_data.request_id}")
                # 处理请求
                reply = calculate(request_data)
                
                # 发布回复
                if reply:
                    reply_writer.write(reply)
                    print(f"发送回复: 请求ID {reply.request_id}, 结果={reply.result}, 成功={reply.success}")
    except KeyboardInterrupt:
        print("服务端关闭。")

if __name__ == "__main__":
    run_server()