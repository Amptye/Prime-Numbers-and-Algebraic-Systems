from typing import Dict, Callable, Any
import inspect

# 函数调度器，可向其注册函数，则被注册函数可被调度器调用
class FunctionDispatcher:
    def __init__(self):
        self._functions: Dict[str, Callable] = {}
        self._descriptions: Dict[str, str] = {}
    
    def __iter__(self):
        """返回一个迭代器，包含所有函数"""
        return iter(self._functions.items())
    
    def register(self, 
                 func: Callable = None,     # 可以是位置参数或关键字参数
                 *,                         # 在函数定义中，* 后面的参数必须是关键字参数
                 name: str = None,          # 必须是关键字参数
                 description: str = None):  # 必须是关键字参数
        """
        注册函数装饰器
        用法:
            dispatcher = FunctionDispatcher()

            @dispatcher.register
            def my_func(): ...
            # @是 Python 的装饰器语法糖，它让函数装饰变得非常简单直观。
            # 等价于：
            # def my_func(): ...
            # my_func = dispatcher.register(my_func)
            
            @dispatcher.register(name='custom_name', description='功能描述')
            def another_func(): ...
        """
        def decorator(func):
            # 优先使用装饰器中填写的名字 name，如果未填写，则使用被装饰的函数的名字 func.__name__
            func_name = name or func.__name__
            self._functions[func_name] = func
            # 优先使用装饰器中填写的描述 description，如果未填写，则使用被装饰的函数的描述 func.__doc__
            self._descriptions[func_name] = description or func.__doc__ or '无描述'
            return func
        
        if func is None:# 情况1: register() 被直接调用，返回装饰器函数
            return decorator
        else:           # 情况2: @register() 装饰了函数，则对该函数应用装饰器（将该函数的信息保存到注册器），并返回该函数
            return decorator(func)
    
    def get(self, name: str) -> Callable:
        """获取函数"""
        if name not in self._functions:
            raise KeyError(f"函数 '{name}' 未注册")
        return self._functions[name]
    
    def call(self, name: str, *args, **kwargs) -> Any:
        """调用函数"""
        func = self.get(name)
        return func(*args, **kwargs)
    
    def get_all(self) -> Dict[str, Callable]:
        """获取所有函数"""
        return self._functions.copy()
    
    def list_all(self) -> Dict[str, str]:
        """列出所有函数及其描述"""
        return self._descriptions.copy()
    
    def run_all(self, *args, **kwargs) -> Dict[str, Any]:
        """运行所有函数（相同的参数）"""
        results = {}
        for name, func in self._functions.items():
            try:
                # 检查函数签名
                sig = inspect.signature(func)
                params = list(sig.parameters.keys())
                
                # 根据参数数量调用
                if len(params) == 0:
                    result = func()
                else:
                    result = func(*args, **kwargs)
                
                results[name] = {'success': True, 'result': result}
            except Exception as e:
                results[name] = {'success': False, 'error': str(e)}
        
        return results