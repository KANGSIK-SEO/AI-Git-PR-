"""
검증 및 안전 모드 모듈
민감정보 마스킹, diff 제한, 출력 형식 검증 등을 수행합니다.
"""

import re
from typing import List


class Validator:
    """검증 및 안전 모드 처리 클래스"""
    
    # 민감정보 패턴
    SENSITIVE_PATTERNS = [
        # API Keys
        (r'["\']?api[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']', 'API_KEY_MASKED'),
        (r'["\']?secret[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']', 'SECRET_KEY_MASKED'),
        (r'["\']?access[_-]?token["\']?\s*[:=]\s*["\']([^"\']+)["\']', 'ACCESS_TOKEN_MASKED'),
        
        # AWS Keys
        (r'AKIA[0-9A-Z]{16}', 'AWS_ACCESS_KEY_MASKED'),
        (r'aws_secret_access_key\s*=\s*([^\s]+)', 'AWS_SECRET_MASKED'),
        
        # 이메일
        (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 'EMAIL_MASKED'),
        
        # 비밀번호
        (r'["\']?password["\']?\s*[:=]\s*["\']([^"\']+)["\']', 'PASSWORD_MASKED'),
        (r'["\']?passwd["\']?\s*[:=]\s*["\']([^"\']+)["\']', 'PASSWORD_MASKED'),
        
        # JWT 토큰
        (r'eyJ[A-Za-z0-9-_=]+\.eyJ[A-Za-z0-9-_=]+\.[A-Za-z0-9-_.+/=]+', 'JWT_TOKEN_MASKED'),
        
        # 일반적인 토큰 패턴
        (r'["\']?token["\']?\s*[:=]\s*["\']([^"\']{20,})["\']', 'TOKEN_MASKED'),
        
        # 신용카드 번호 (간단한 패턴)
        (r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', 'CARD_NUMBER_MASKED'),
        
        # 전화번호 (한국)
        (r'\b01[0-9]-?\d{3,4}-?\d{4}\b', 'PHONE_MASKED'),
    ]
    
    def mask_sensitive_info(self, text: str) -> str:
        """
        민감정보 마스킹
        
        Args:
            text: 원본 텍스트
            
        Returns:
            마스킹된 텍스트
        """
        masked_text = text
        
        for pattern, replacement in self.SENSITIVE_PATTERNS:
            masked_text = re.sub(pattern, replacement, masked_text, flags=re.IGNORECASE)
        
        return masked_text
    
    def limit_diff_lines(self, diff: str, max_lines: int = 200) -> str:
        """
        diff 줄 수 제한
        
        Args:
            diff: 원본 diff
            max_lines: 최대 줄 수
            
        Returns:
            제한된 diff
        """
        lines = diff.splitlines()
        
        if len(lines) <= max_lines:
            return diff
        
        limited_lines = lines[:max_lines]
        limited_lines.append(f"\n... ({len(lines) - max_lines}줄 생략됨)")
        
        return '\n'.join(limited_lines)
    
    def limit_diff_files(self, diff: str, max_files: int = 10) -> str:
        """
        diff 파일 수 제한
        
        Args:
            diff: 원본 diff
            max_files: 최대 파일 수
            
        Returns:
            제한된 diff
        """
        # diff 파일 구분자로 분리
        file_diffs = re.split(r'diff --git', diff)
        
        if len(file_diffs) <= max_files + 1:  # 첫 번째는 빈 문자열
            return diff
        
        limited_diffs = file_diffs[:max_files + 1]
        limited_diffs.append(f"\n... ({len(file_diffs) - max_files - 1}개 파일 생략됨)")
        
        return 'diff --git'.join(limited_diffs)
    
    def apply_safe_mode(self, diff: str, max_lines: int = 200, max_files: int = 10) -> str:
        """
        안전 모드 적용 (마스킹 + 제한)
        
        Args:
            diff: 원본 diff
            max_lines: 최대 줄 수
            max_files: 최대 파일 수
            
        Returns:
            안전 모드가 적용된 diff
        """
        # 1. 민감정보 마스킹
        safe_diff = self.mask_sensitive_info(diff)
        
        # 2. 파일 수 제한
        safe_diff = self.limit_diff_files(safe_diff, max_files)
        
        # 3. 줄 수 제한
        safe_diff = self.limit_diff_lines(safe_diff, max_lines)
        
        return safe_diff
    
    def validate_commit_message(self, message: str) -> tuple[bool, List[str]]:
        """
        커밋 메시지 검증
        
        Args:
            message: 커밋 메시지
            
        Returns:
            (검증 성공 여부, 경고 메시지 리스트)
        """
        warnings = []
        
        lines = message.splitlines()
        if not lines:
            return False, ["커밋 메시지가 비어있습니다."]
        
        # 제목 검증
        title = lines[0]
        if len(title) > 72:
            warnings.append(f"커밋 제목이 72자를 초과합니다. (현재: {len(title)}자)")
        
        if len(title) > 50:
            warnings.append(f"커밋 제목이 50자를 초과합니다. (권장: 50자 이내, 현재: {len(title)}자)")
        
        # type 검증
        valid_types = ['feat', 'fix', 'docs', 'style', 'refactor', 'test', 'chore']
        if ':' in title:
            commit_type = title.split(':')[0].strip().lower()
            if commit_type not in valid_types:
                warnings.append(f"알 수 없는 커밋 타입: {commit_type} (권장: {', '.join(valid_types)})")
        
        return len(warnings) == 0, warnings
    
    def validate_pr(self, title: str, body: str) -> tuple[bool, List[str]]:
        """
        PR 제목/본문 검증
        
        Args:
            title: PR 제목
            body: PR 본문
            
        Returns:
            (검증 성공 여부, 경고 메시지 리스트)
        """
        warnings = []
        
        # 제목 검증
        if len(title) > 80:
            warnings.append(f"PR 제목이 80자를 초과합니다. (현재: {len(title)}자)")
        
        # 본문 섹션 검증
        required_sections = ['## Why', '## What', '## How to Test']
        for section in required_sections:
            if section not in body:
                warnings.append(f"필수 섹션이 누락되었습니다: {section}")
        
        # 각 섹션에 불릿이 있는지 확인
        for section in required_sections:
            if section in body:
                section_start = body.index(section)
                next_section_start = len(body)
                
                # 다음 섹션 찾기
                for other_section in required_sections:
                    if other_section != section and other_section in body:
                        pos = body.index(other_section)
                        if pos > section_start and pos < next_section_start:
                            next_section_start = pos
                
                section_content = body[section_start:next_section_start]
                if '-' not in section_content and '*' not in section_content:
                    warnings.append(f"{section} 섹션에 불릿 포인트가 없습니다.")
        
        return len(warnings) == 0, warnings
