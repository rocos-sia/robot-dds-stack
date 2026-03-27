# 文件名: topics.py
from cyclonedds.domain import DomainParticipant
from cyclonedds.topic import Topic

from dds_types import CalcRequest, CalcReply

# 1. 换一个完全冷门的 Domain ID（比如 42），彻底避开默认的 0 域和 ROS 2 的干扰
domain_participant = DomainParticipant(42)

# 2. 给主题名字加上版本后缀，绕开网络中任何可能存在的历史残留
try:
    request_topic = Topic(domain_participant, 'CalcServiceRequest_V2', CalcRequest)
    print("CalcServiceRequest_V2 主题创建成功")
except Exception as e:
    print(f"创建请求主题失败: {e}")
    raise

try:
    reply_topic = Topic(domain_participant, 'CalcServiceReply_V2', CalcReply)
    print("CalcServiceReply_V2 主题创建成功")
except Exception as e:
    print(f"创建回复主题失败: {e}")
    raise