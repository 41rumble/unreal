import sys
# ## Globals
# productionArea = "P:"
# showName = "peach"
# adminArea = "admin"
# toolsArea = "pipelineTools"
#
# toolsPath = productionArea + '/' + showName + '/' + adminArea + '/' + toolsArea
# sys.path.insert(1, toolsPath + '/unreal')
# sys.path.insert(1, toolsPath + '/unreal/site-packages')
#
# import pipeline
#
# pipeline.runMe()

##########################

fathomTools = "X:/RUR/admin/pipelineTools/unreal"
sys.path.insert(1, fathomTools)
sys.path.insert(1, fathomTools + '/site-packages')

import fathomPipeline
fathomPipeline.runMe()