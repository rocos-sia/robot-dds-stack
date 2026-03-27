from robot_sdk.msg_bindings.kungshu_msgs.msg import ArmState
from cyclonedds.domain import DomainParticipant
from cyclonedds.topic import Topic

print("topic =", "rt/states")
print("ArmState class =", ArmState)
print("module =", ArmState.__module__)
print("typename attr =", getattr(ArmState, "__idl_typename__", None))
print("type id =", ArmState.__idl__.get_type_id())

dp = DomainParticipant(0)
topic = Topic(dp, "rt/states", ArmState)
print("topic created")