#!/bin/bash
# -l cpp     生成 C++代码
# -l c       生成 C代码
# -l python  生成 Python代码
OUT=generated

mkdir -p $OUT
cd $OUT
echo "====== 当前启动目录 ======"

/home/sun/Music/cyclonedds/build/bin/idlc -l py ../interfaces/common/Header.idl
/home/sun/Music/cyclonedds/build/bin/idlc -l py ../interfaces/arm_interface/ArmServoCommand.idl
/home/sun/Music/cyclonedds/build/bin/idlc -l py ../interfaces/arm_interface/ArmState.idl
/home/sun/Music/cyclonedds/build/bin/idlc -l py ../interfaces/arm_interface/MoveJ.idl
/home/sun/Music/cyclonedds/build/bin/idlc -l py ../interfaces/arm_interface/SetEnable.idl


