from dataclasses import dataclass
from cyclonedds import idl
import cyclonedds.idl.annotations as annotate
import cyclonedds.idl.types as types

@dataclass
@annotate.final
@annotate.autoid("sequential")
class Time(idl.IdlStruct, typename="builtin_interfaces::msg::dds_::Time_"):
    sec: types.int32
    nanosec: types.uint32

@dataclass
@annotate.final
@annotate.autoid("sequential")
class Header(idl.IdlStruct, typename="std_msgs::msg::dds_::Header_"):
    stamp: Time
    frame_id: str

@dataclass
@annotate.final
@annotate.autoid("sequential")
class ArmState(idl.IdlStruct, typename="kungshu_msgs::msg::dds_::ArmState_"):
    header: Header
    q: types.array[types.float64, 14]
    dq: types.array[types.float64, 14]
    tau: types.array[types.float64, 14]
    load: types.array[types.float64, 14]
    mode: types.array[types.int8, 14]
    status: types.array[types.int8, 14]
    temperature: types.array[types.int32, 14]
    error_code: types.array[types.uint16, 14]