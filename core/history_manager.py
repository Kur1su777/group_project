#负责管理图片生成历史记录
import json
import os
import uuid
from datetime import datetime
from typing import List, Dict, Optional


class HistoryManager:
    
    def __init__(self, history_file: str = "history.json", max_records: int = 100):

        self.history_file = history_file
        self.max_records = max_records
        self.records: List[Dict] = []
        self.load_history()
    
    def add_record(self, record: Dict) -> str: #添加一条历史记录
        # 生成唯一ID
        record_id = str(uuid.uuid4())
        
        # 添加ID和时间戳
        record['id'] = record_id
        record['timestamp'] = datetime.now().isoformat()
        
        #添加到记录列表开头（最新的在前面）
        self.records.insert(0, record)
        
        #限制记录数量
        if len(self.records) > self.max_records:
            self.records = self.records[:self.max_records]
        
        # 保存到文件
        self.save_history()
        
        return record_id
    
    def get_all_records(self) -> List[Dict]:#获取所有历史记录
        return self.records.copy()
    
    def get_record_by_id(self, record_id: str) -> Optional[Dict]:#根据ID获取记录
        for record in self.records:
            if record.get('id') == record_id:
                return record.copy()
        return None
    
    def clear_history(self) -> bool:#清空所有历史记录
        self.records = []
        return self.save_history()
    
    def load_history(self) -> List[Dict]:#从文件加载历史记录
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.records = json.load(f)
                    
                # 确保记录按时间倒序排列
                self.records.sort(
                    key=lambda x: x.get('timestamp', ''),
                    reverse=True
                )
                
                # 限制记录数量
                if len(self.records) > self.max_records:
                    self.records = self.records[:self.max_records]
                    self.save_history()
                    
                return self.records
            except Exception as e:
                print(f"加载历史记录失败: {e}")
                self.records = []
                return []
        else:
            self.records = []
            return []
    
    def save_history(self) -> bool:#保存历史记录到文件
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存历史记录失败: {e}")
            return False
    
    def delete_record(self, record_id: str) -> bool:#删除指定的历史记录
        original_length = len(self.records)
        self.records = [r for r in self.records if r.get('id') != record_id]
        
        if len(self.records) < original_length:
            self.save_history()
            return True
        return False
    
    def get_recent_records(self, count: int = 10) -> List[Dict]:#获取最近的N条记录
        return self.records[:count]
    
    def search_records(self, keyword: str) -> List[Dict]:#搜索包含关键词的记录

        if not keyword:
            return self.records.copy()
        
        keyword_lower = keyword.lower()
        results = []
        
        for record in self.records:
            # 在 prompt 和 description 中搜索
            prompt = record.get('prompt', '').lower()
            description = record.get('description', '').lower()
            
            if keyword_lower in prompt or keyword_lower in description:
                results.append(record)
        
        return results
    
    def get_statistics(self) -> Dict:#获取历史记录统计信息

        total = len(self.records)
        succeeded = sum(1 for r in self.records if r.get('status') == 'SUCCEEDED')
        failed = sum(1 for r in self.records if r.get('status') == 'FAILED')
        

        size_stats = {}
        for record in self.records:
            size = record.get('size', 'unknown')
            size_stats[size] = size_stats.get(size, 0) + 1
        
        return {
            'total': total,
            'succeeded': succeeded,
            'failed': failed,
            'success_rate': (succeeded / total * 100) if total > 0 else 0,
            'size_distribution': size_stats # 统计各种尺寸的数量
        }
