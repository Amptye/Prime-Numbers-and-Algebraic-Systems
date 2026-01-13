import numpy as np
import prime

######################################### 模拟乘法的函数 #####################################################
functions_map = {
    # 模拟乘法的函数
    "(a^2 + 3ab)/2" : lambda a,b : (a*a + 3*a*b) / 2,
    "floor((a^2 + 3ab)/2)" : lambda a,b : np.floor((a*a + 3*a*b)/2),
    "ceil((a^2 + 3ab)/2)" : lambda a,b : np.ceil((a*a + 3*a*b)/2),
    "2ab" : lambda a,b : 2*a*b,
}