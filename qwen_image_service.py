#主要的api调用程序，用于生成封装。
import os
import requests
from dashscope import ImageSynthesis


class QwenImageService:
    def __init__(self, api_key: str, save_dir: str = "./outputs"):
        self.api_key = api_key
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)

    def generate_image(self, prompt: str, size: str = "1328*1328", save_local: bool = True) -> dict:#根据文本描述生成一张图片
        try:
            result = ImageSynthesis.call(
                api_key=self.api_key,
                model="qwen-image",
                prompt=prompt,
                size=size,
                async_=False
            )

            #检查任务
            if result.output.task_status == "SUCCEEDED":
                item = result.output.results[0]
                image_url = item.url
                local_path = None

                if save_local:
                    clean_prompt = prompt[:10].replace(" ", "_").replace("*", "x").replace(":", "").replace("?", "").replace("<", "").replace(">", "").replace("|", "").replace("\"", "").replace("/", "").replace("\\", "")
                    clean_size = size.replace("*", "x")
                    filename = f"{clean_prompt}_{clean_size}.png"
                    local_path = self._save_image(image_url, filename)

                return {
                    "url": image_url,
                    "prompt": item.orig_prompt,
                    "description": item.actual_prompt,
                    "local_path": local_path,
                    "status": "SUCCEEDED"
                }

            else:
                raise Exception(f"任务失败: {result.output.message}")

        except Exception as e:
            print(f"图片生成失败 [{prompt}]：{e}")
            return {
                "url": None,
                "prompt": prompt,
                "description": None,
                "local_path": None,
                "status": "FAILED"
            }

    def generate_batch(self, prompts: list[str], size: str = "1328*1328", save_local: bool = True) -> list[dict]:#批量生成多张图片
        results = []
        for p in prompts:
            res = self.generate_image(p, size=size, save_local=save_local)
            results.append(res)
        return results

    def _save_image(self, url: str, filename: str) -> str:#下载图片并保存到本地
        try:
            if not os.path.exists(self.save_dir):
                os.makedirs(self.save_dir, exist_ok=True)
            
            if not os.access(self.save_dir, os.W_OK):
                print(f"保存目录无写入权限：{self.save_dir}")
                return None

            #必须要有充足的空间，所以先检测

            import shutil
            stat = shutil.disk_usage(self.save_dir)
            if stat.free < 10 * 1024 * 1024:  # 10MB
                print(f"磁盘空间不足：剩余 {stat.free / 1024 / 1024:.2f}MB")
                return None
            
            response = requests.get(url)
            if response.status_code == 200:
                filepath = os.path.join(self.save_dir, filename)
                with open(filepath, "wb") as f:
                    f.write(response.content)
                return filepath
            else:
                print(f"下载失败（状态码 {response.status_code}）：{url}")
        except Exception as e:
            print(f"图片下载异常：{e}")
        return None
