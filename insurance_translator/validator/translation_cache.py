"""翻译结果缓存层 - 避免重复调用 LLM"""
import json
import os
from dataclasses import dataclass
from typing import Optional, Dict, Any
from pathlib import Path


@dataclass
class CachedTranslation:
    """缓存的翻译结果"""
    rule_code: str
    language: str
    translation: Dict[str, Any]  # TranslationResult.to_dict()
    cached_at: str  # ISO 格式时间戳

    def to_dict(self) -> Dict[str, Any]:
        return {
            'rule_code': self.rule_code,
            'language': self.language,
            'translation': self.translation,
            'cached_at': self.cached_at
        }

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> 'CachedTranslation':
        return CachedTranslation(
            rule_code=d['rule_code'],
            language=d['language'],
            translation=d['translation'],
            cached_at=d['cached_at']
        )


class TranslationCache:
    """
    翻译结果缓存 - 使用 JSON 文件存储

    缓存结构：
    - 键：rule_code + language (如 "CARD-001:zh")
    - 值：CachedTranslation 对象
    """

    def __init__(self, cache_dir: Optional[str] = None):
        """
        初始化缓存

        Args:
            cache_dir: 缓存目录路径，默认使用 data/.cache/
        """
        if cache_dir:
            self.cache_dir = Path(cache_dir)
        else:
            # 默认缓存在 data/.cache/ 目录
            self.cache_dir = Path('data/.cache')

        self.cache_file = self.cache_dir / 'translations.json'
        self._ensure_cache_dir()

    def _ensure_cache_dir(self):
        """确保缓存目录存在"""
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _load_cache(self) -> Dict[str, CachedTranslation]:
        """加载缓存文件"""
        if not self.cache_file.exists():
            return {}

        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            return {
                key: CachedTranslation.from_dict(value)
                for key, value in data.items()
            }
        except (json.JSONDecodeError, KeyError) as e:
            # 缓存文件损坏，返回空缓存
            print(f"Warning: 缓存文件损坏 ({e})，将重新创建")
            return {}

    def _save_cache(self, cache: Dict[str, CachedTranslation]):
        """保存缓存文件"""
        data = {
            key: value.to_dict()
            for key, value in cache.items()
        }

        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get(self, rule_code: str, language: str = "zh") -> Optional[Dict[str, Any]]:
        """
        获取缓存的翻译结果

        Args:
            rule_code: 规则代码
            language: 目标语言

        Returns:
            缓存的翻译结果字典，或 None（未命中）
        """
        cache = self._load_cache()
        key = self.cache_key(rule_code, language)

        if key in cache:
            cached = cache[key]
            # 返回翻译结果（不含缓存元数据）
            return cached.translation

        return None

    def set(self, rule_code: str, language: str, translation: Dict[str, Any]):
        """
        写入翻译结果到缓存

        Args:
            rule_code: 规则代码
            language: 目标语言
            translation: 翻译结果字典
        """
        from datetime import datetime

        cache = self._load_cache()
        key = self.cache_key(rule_code, language)

        cached = CachedTranslation(
            rule_code=rule_code,
            language=language,
            translation=translation,
            cached_at=datetime.now().isoformat()
        )

        cache[key] = cached
        self._save_cache(cache)

    def cache_key(self, rule_code: str, language: str) -> str:
        """
        生成缓存键

        Args:
            rule_code: 规则代码
            language: 目标语言

        Returns:
            缓存键（格式：rule_code:language）
        """
        return f"{rule_code}:{language}"

    def clear(self):
        """清空所有缓存"""
        if self.cache_file.exists():
            self.cache_file.unlink()

    def remove(self, rule_code: str, language: str = "zh"):
        """删除指定缓存"""
        cache = self._load_cache()
        key = self.cache_key(rule_code, language)

        if key in cache:
            del cache[key]
            self._save_cache(cache)

    def get_cache_info(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        cache = self._load_cache()

        return {
            'total_entries': len(cache),
            'cache_file': str(self.cache_file),
            'entries': [
                {
                    'key': key,
                    'rule_code': value.rule_code,
                    'language': value.language,
                    'cached_at': value.cached_at
                }
                for key, value in cache.items()
            ]
        }