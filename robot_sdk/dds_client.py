# dds_client.py
import cyclonedds
from cyclonedds.domain import DomainParticipant
from cyclonedds.topic import Topic
from cyclonedds.pub import DataWriter, Publisher
from cyclonedds.sub import DataReader, Subscriber
from typing import Dict, Any, Optional, Type, Callable
import threading
import time

class DDSClient:
    """DDS通信客户端（单例模式）"""
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(DDSClient, cls).__new__(cls)
                cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, domain_id: int = 0):
        """初始化DDS客户端
        
        Args:
            domain_id: DDS域ID，必须与ROS2节点的域ID一致（默认都是0）
        """
        if not self._initialized:
            self.domain_id = domain_id
            self.participant = DomainParticipant(self.domain_id)
            self.publisher = Publisher(self.participant)
            self.subscriber = Subscriber(self.participant)
            
            # 存储已创建的Topic、Writer、Reader
            self._topics: Dict[str, Topic] = {}
            self._writers: Dict[str, DataWriter] = {}
            self._readers: Dict[str, DataReader] = {}
            
            # 存储回调函数
            self._callbacks: Dict[str, Callable] = {}
            
            # 启动数据接收线程
            self._running = True
            self._thread = threading.Thread(target=self._receive_loop, daemon=True)
            self._thread.start()
            
            self._initialized = True
            print(f"[DDS Client] 初始化成功，域ID: {domain_id}")
    def call_service(self, topic_prefix: str, request_data: Any, reply_type: Type, timeout: float = 5.0) -> Optional[Any]:
        """
        调用 ROS 2 风格的 Service
        Args:
            topic_prefix: Service 名称 (如 'set_enable_service')
            request_data: 填充好的 Request 对象
            reply_type: 期望得到的 Response 类型类
        """
        req_topic = f"rq/{topic_prefix}Request"
        rep_topic = f"rr/{topic_prefix}Reply"
        
        # 1. 确保 Writer 和 Reader 已创建
        writer = self.create_writer(req_topic, type(request_data))
        
        # 这里的关键是我们需要一个地方暂存响应
        response_event = threading.Event()
        received_response = []

        def service_callback(sample):
            # ROS 2 Service 通常在 header 中包含关联 ID，这里简化处理逻辑
            received_response.append(sample)
            response_event.set()

        self.register_callback(rep_topic, service_callback)
        self.create_reader(rep_topic, reply_type)

        try:
            # 2. 发送请求
            print(f"[DDS Client] 发送 Service 请求到: {req_topic}")
            writer.write(request_data)
            
            # 3. 等待响应
            if response_event.wait(timeout):
                return received_response[0]
            else:
                print(f"[DDS Client] Service 呼叫超时: {topic_prefix}")
                return None
        finally:
            self.unregister_callback(rep_topic)
    def _receive_loop(self):
        """数据接收线程，持续读取所有Reader的数据"""
        while self._running:
            for topic_name, reader in self._readers.items():
                try:
                    samples = reader.take(1)
                    for sample in samples:
                        if sample and topic_name in self._callbacks:
                            self._callbacks[topic_name](sample)
                except Exception as e:
                    print(f"[DDS Client] 读取数据错误 {topic_name}: {e}")
            time.sleep(1)  # 避免CPU占用过高
    
    def create_writer(self, topic_name: str, data_type: Type) -> DataWriter:
        """创建或获取指定Topic的DataWriter
        
        Args:
            topic_name: Topic名称
            data_type: 数据类型（来自生成的消息类）
            
        Returns:
            DataWriter: 数据写入器
        """

        if topic_name not in self._writers:
            print("DDS topic:", topic_name)
            print("DDS type:", data_type)
            if topic_name not in self._topics:
                self._topics[topic_name] = Topic(
                    self.participant, 
                    topic_name, 
                    data_type
                )
            topic = self._topics[topic_name]
            self._writers[topic_name] = DataWriter(self.publisher, topic)
            print(f"[DDS Client] 创建Writer: {topic_name}")
        
        return self._writers[topic_name]
    
    def create_reader(self, topic_name: str, data_type: Type, 
                     callback: Optional[Callable] = None) -> DataReader:
        """创建或获取指定Topic的DataReader
        
        Args:
            topic_name: Topic名称
            data_type: 数据类型
            callback: 数据到达时的回调函数
            
        Returns:
            DataReader: 数据读取器
        """
        
        if topic_name not in self._readers:
            print("Create Topic:", topic_name, data_type)
            if topic_name not in self._topics:
                self._topics[topic_name] = Topic(
                    self.participant, 
                    topic_name, 
                    data_type
                )
            topic = self._topics[topic_name]
            self._readers[topic_name] = DataReader(self.subscriber, topic)
            
            if callback:
                self._callbacks[topic_name] = callback
            
            print(f"[DDS Client] 创建Reader: {topic_name}")
        
        return self._readers[topic_name]
    
    def register_callback(self, topic_name: str, callback: Callable):
        """注册指定Topic的回调函数"""
        self._callbacks[topic_name] = callback
    
    def unregister_callback(self, topic_name: str):
        """注销指定Topic的回调函数"""
        if topic_name in self._callbacks:
            del self._callbacks[topic_name]
    
    def close(self):
        """关闭DDS客户端"""
        self._running = False
        if self._thread.is_alive():
            self._thread.join(timeout=1.0)


# 全局访问点
# dds_client = DDSClient()