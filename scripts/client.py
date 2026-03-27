# 修改 client.py
import time
import uuid
from topics import domain_participant, request_topic, reply_topic
from dds_types import CalcRequest, CalcReply
from cyclonedds.pub import Publisher, DataWriter
from cyclonedds.sub import Subscriber, DataReader

def send_request_and_wait_reply(request_writer, reply_reader, operand_a, operand_b, operator, timeout=5.0):
    """发送请求并等待回复，复用传入的 writer 和 reader"""
    request_id = str(uuid.uuid4())
    request = CalcRequest(request_id=request_id, operand_a=operand_a, operand_b=operand_b, operator=operator)
    
    print(f"发送请求: {request.operand_a} {request.operator} {request.operand_b} (ID: {request.request_id})")
    request_writer.write(request)
    
    start_time = time.time()
    while (time.time() - start_time) < timeout:
        samples = reply_reader.take(10)
        for sample in samples:
            # 同样需要过滤底层的控制消息
            if not isinstance(sample, CalcReply):
                continue
                
            if sample.request_id == request_id:
                print(f"收到回复: 结果={sample.result}, 成功={sample.success}, 消息='{sample.message}'")
                return sample
        time.sleep(0.01)
    
    print(f"错误: 等待回复超时 ({timeout} 秒)")
    return None

def run_client():
    print("启动计算客户端...")
    publisher = Publisher(domain_participant)
    subscriber = Subscriber(domain_participant)
    
    request_writer = DataWriter(publisher, request_topic)
    reply_reader = DataReader(subscriber, reply_topic)
    
    print("等待 DDS 网络发现机制完成握手...")
    time.sleep(1.0) # 关键：给底层 DDS 预留互相发现的时间
    
    requests = [
        (10.0, 5.0, '+'),
        (20.0, 4.0, '/'),
        (7.0, 0.0, '/'),
        (9.0, 3.0, '*')
    ]
    
    for a, b, op in requests:
        reply = send_request_and_wait_reply(request_writer, reply_reader, a, b, op)
        if reply:
            if reply.success:
                print(f"  {a} {op} {b} = {reply.result}\n")
            else:
                print(f"  计算失败: {reply.message}\n")
        time.sleep(1)

if __name__ == "__main__":
    run_client()