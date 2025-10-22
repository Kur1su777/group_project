#配置管理器
import json
import os
import base64
from typing import Any, Optional


class ConfigManager:
    # 默认配置
    DEFAULT_CONFIG = {
        "api_key": "",
        "save_dir": "./outputs",
        "default_size": "1328*1328",
        "auto_save": True,
        "window_geometry": {
            "width": 1200,
            "height": 800
        }
    }
    
    def __init__(self, config_file: str = "config.json"):
        #初始化配置管理器
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> dict:#从文件加载配置，如果文件不存在则使用默认配置
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)

                    return {**self.DEFAULT_CONFIG, **config}
            except Exception as e:
                print(f"加载配置文件失败: {e}")
                return self.DEFAULT_CONFIG.copy()
        else:
            return self.DEFAULT_CONFIG.copy()
    
    def save_config(self, config: Optional[dict] = None) -> bool:#保存配置到文件
        if config is not None:
            self.config = config
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:#获取配置项的值

        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:#设置配置项的值

        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config or not isinstance(config[k], dict):
                config[k] = {}
            config = config[k]
        
        # 设置值
        config[keys[-1]] = value
    
    def encode_api_key(self, api_key: str) -> str:
        if not api_key:
            return ""
        return base64.b64encode(api_key.encode('utf-8')).decode('utf-8')
    
    def decode_api_key(self, encoded_key: str) -> str:
        if not encoded_key:
            return ""
        try:
            return base64.b64decode(encoded_key.encode('utf-8')).decode('utf-8')
        except Exception:
            return ""
    
    def get_api_key(self) -> str:
        encoded_key = self.get("api_key", "")
        return self.decode_api_key(encoded_key)
    
    def set_api_key(self, api_key: str) -> None:
        encoded_key = self.encode_api_key(api_key)
        self.set("api_key", encoded_key)
    
    def reset_to_default(self) -> None:
        self.config = self.DEFAULT_CONFIG.copy()
