#图片生成工作线程 - 在后台执行图片生成任务
from PySide6.QtCore import QThread, Signal
from qwen_image_service import QwenImageService


class ImageGeneratorWorker(QThread):
    # 信号定义
    progress_updated = Signal(int, int)  #当前进度
    generation_completed = Signal(dict)  #生成成功
    generation_failed = Signal(str)      #生成失败
    batch_completed = Signal(list)       #批量生成完成
    
    def __init__(self, service: QwenImageService, prompts: list, size: str = "1328*1328", save_local: bool = True):

        super().__init__()
        self.service = service
        self.prompts = prompts if isinstance(prompts, list) else [prompts]
        self.size = size
        self.save_local = save_local
        self.is_cancelled = False
    
    def run(self):
        total = len(self.prompts)
        results = []
        
        for index, prompt in enumerate(self.prompts):
            # 检查是否取消
            if self.is_cancelled:
                break
            
            # 发送进度更新
            self.progress_updated.emit(index + 1, total)
            
            try:
                # 调用服务生成图片
                result = self.service.generate_image(
                    prompt=prompt,
                    size=self.size,
                    save_local=self.save_local
                )
                
                # 检查生成状态
                if result.get('status') == 'SUCCEEDED':
                    # 发送单个生成完成信号
                    self.generation_completed.emit(result)
                    results.append(result)
                else:
                    # 生成失败
                    error_msg = f"生成失败: {prompt[:30]}..."
                    self.generation_failed.emit(error_msg)
                    results.append(result)
                    
            except Exception as e:
                # 捕获异常
                error_msg = f"生成异常: {str(e)}"
                self.generation_failed.emit(error_msg)
                
                # 创建失败结果
                failed_result = {
                    'url': None,
                    'prompt': prompt,
                    'description': None,
                    'local_path': None,
                    'status': 'FAILED',
                    'error': str(e)
                }
                results.append(failed_result)
        
        # 批量生成完成
        if len(self.prompts) > 1:
            self.batch_completed.emit(results)
    
    def cancel(self):
        self.is_cancelled = True


class BatchImageGeneratorWorker(QThread):
    # 信号定义
    progress_updated = Signal(int, int, str)  # 当前进度, 总数, 当前prompt
    single_completed = Signal(dict)           # 单个生成完成
    single_failed = Signal(str, str)          # 单个生成失败
    all_completed = Signal(list)              # 全部完成，传递所有结果
    
    def __init__(self, service: QwenImageService, prompts: list, size: str = "1328*1328", save_local: bool = True):

        super().__init__()
        self.service = service
        self.prompts = prompts
        self.size = size
        self.save_local = save_local
        self.is_cancelled = False
        self.results = []
    
    def run(self):
        """执行批量生成任务"""
        total = len(self.prompts)
        
        for index, prompt in enumerate(self.prompts):
            # 检查是否取消
            if self.is_cancelled:
                break
            
            # 发送进度更新（包含当前prompt）
            current = index + 1
            prompt_preview = prompt[:30] + '...' if len(prompt) > 30 else prompt
            self.progress_updated.emit(current, total, prompt_preview)
            
            try:
                # 生成图片
                result = self.service.generate_image(
                    prompt=prompt,
                    size=self.size,
                    save_local=self.save_local
                )
                
                # 检查结果
                if result.get('status') == 'SUCCEEDED':
                    self.single_completed.emit(result)
                    self.results.append(result)
                else:
                    error_msg = result.get('error', '未知错误')
                    self.single_failed.emit(prompt, error_msg)
                    self.results.append(result)
                    
            except Exception as e:
                # 异常处理
                error_msg = str(e)
                self.single_failed.emit(prompt, error_msg)
                
                # 创建失败结果
                failed_result = {
                    'url': None,
                    'prompt': prompt,
                    'description': None,
                    'local_path': None,
                    'status': 'FAILED',
                    'error': error_msg
                }
                self.results.append(failed_result)
        
        # 全部完成
        self.all_completed.emit(self.results)
    
    def cancel(self):
        self.is_cancelled = True
    
    def get_results(self) -> list:

        return self.results.copy()
    
    def get_statistics(self) -> dict:
        total = len(self.results)
        succeeded = sum(1 for r in self.results if r.get('status') == 'SUCCEEDED')
        failed = total - succeeded
        
        return {
            'total': total,
            'succeeded': succeeded,
            'failed': failed,
            'success_rate': (succeeded / total * 100) if total > 0 else 0
        }


class PromptOptimizerWorker(QThread):
    # 信号定义
    optimization_completed = Signal(str)  # 优化成功，传递优化后的描述
    optimization_failed = Signal(str)     # 优化失败，传递错误信息
    
    def __init__(self, service: QwenImageService, prompt: str):
        super().__init__()
        self.service = service
        self.prompt = prompt
        self.is_cancelled = False
    
    def run(self):
        try:
            # 调用服务优化描述（不保存图片）
            result = self.service.generate_image(
                prompt=self.prompt,
                save_local=False
            )
            
            if result["status"] == "SUCCEEDED" and result.get("description"):
                # 优化成功
                self.optimization_completed.emit(result["description"])
            else:
                # 优化失败
                self.optimization_failed.emit("描述优化失败，请检查网络连接或API配置")
                
        except Exception as e:
            # 发生异常
            self.optimization_failed.emit(f"优化描述时发生错误：{str(e)}")
    
    def cancel(self):
        #取消优化任务
        self.is_cancelled = True
