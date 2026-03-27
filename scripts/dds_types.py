# 文件名: dds_types.py
import cyclonedds.idl as idl
import cyclonedds.idl.annotations as annotate
import cyclonedds.idl.types as types
from dataclasses import dataclass

@dataclass
@annotate.final
@annotate.autoid("sequential")
class CalcRequest(idl.IdlStruct, typename="examples::dds_::CalcRequest_"):
    """计算请求"""
    request_id: str
    operand_a: types.float64
    operand_b: types.float64
    operator: str  # 使用str类型，因为Literal注解在IDL中不支持

@dataclass
@annotate.final
@annotate.autoid("sequential")
class CalcReply(idl.IdlStruct, typename="examples::dds_::CalcReply_"):
    """计算回复"""
    request_id: str
    result: types.float64
    success: bool
    message: str = ""