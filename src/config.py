"""
설정 관리 모듈
환경변수 및 설정값을 관리합니다.
"""

import os
from typing import Optional


class Config:
    """설정 관리 클래스"""
    
    def __init__(self):
        """초기화"""
        self.api_key = os.getenv('OPENAI_API_KEY')
    
    def validate_api_key(self) -> bool:
        """
        API Key 유효성 검증
        
        Returns:
            API Key가 설정되어 있으면 True, 아니면 False
        """
        return self.api_key is not None and len(self.api_key) > 0
    
    def get_api_key(self) -> Optional[str]:
        """
        API Key 반환
        
        Returns:
            API Key 또는 None
        """
        return self.api_key
