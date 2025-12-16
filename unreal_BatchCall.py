import os
import sys
import subprocess

#unrealCMD = "C:/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor.exe"

#projPath = "X:/RUR/prd/assets/prp/furniture/HELcorbusierArmChairA/unreal/HELcorbusierArmChairA.uproject" # Ref as example
#subprocess.call('C:/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor-Cmd.exe ' + projPath +' -run=pythonscript -script="C:/Users/DANKSVFX10/PycharmProjects/BatchUnreal/unreal_BatchToolImport.py')

def runMe(projPath, publish):
    if publish == 1:
        subprocess.call('C:/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor-Cmd.exe ' + projPath +' -run=pythonscript -script="X:/RUR/admin/pipelineTools/unreal/unreal_BatchTool_ImportPublish.py')
    else:
        subprocess.call('C:/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor-Cmd.exe ' + projPath +' -run=pythonscript -script="X:/RUR/admin/pipelineTools/unreal/unreal_BatchTool_Import.py')



