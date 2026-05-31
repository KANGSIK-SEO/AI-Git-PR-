"""
AI 생성 모듈
OpenAI API를 사용하여 커밋 메시지와 PR 설명을 생성합니다.
"""

import os
from openai import OpenAI
from typing import Tuple, Optional


class AIGenerator:
    """OpenAI API를 사용한 텍스트 생성 클래스"""
    
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.7, max_tokens: int = 500):
        """
        초기화
        
        Args:
            model: 사용할 OpenAI 모델
            temperature: 생성 다양성 (0.0~2.0)
            max_tokens: 최대 토큰 수
        """
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def _call_api(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        """
        OpenAI API 호출
        
        Args:
            system_prompt: 시스템 프롬프트
            user_prompt: 사용자 프롬프트
            
        Returns:
            생성된 텍스트 또는 None (실패 시)
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[ERROR] API 호출 실패: {str(e)}")
            return None
    
    def generate_commit_message(self, diff: str, status: str) -> Optional[str]:
        """
        커밋 메시지 생성
        
        Args:
            diff: git diff 결과
            status: git status 결과
            
        Returns:
            생성된 커밋 메시지
        """
        system_prompt = """당신은 Git 커밋 메시지를 작성하는 전문가입니다.
다음 규칙을 따라 커밋 메시지를 작성하세요:

1. 커밋 제목 (필수):
   - 50자 이내 권장 (최대 72자)
   - 형식: <type>: <subject>
   - type: feat, fix, docs, style, refactor, test, chore 중 선택
   - 명령형으로 작성 (예: "Add" not "Added")
   - 한글로 작성

2. 커밋 본문 (선택):
   - 변경된 파일 또는 모듈 1~3개 언급
   - 핵심 변경 사항 1~2개를 불릿(-)으로 요약
   - 각 불릿은 한 줄로 간결하게

출력 형식:
<type>: <제목>

- <변경사항 1>
- <변경사항 2>
"""
        
        user_prompt = f"""다음 Git 변경 사항을 분석하여 커밋 메시지를 생성해주세요.

=== Git Status ===
{status}

=== Git Diff ===
{diff[:3000]}  # 너무 길면 잘라서 전송

위 변경사항을 바탕으로 커밋 메시지를 작성해주세요."""
        
        return self._call_api(system_prompt, user_prompt)
    
    def generate_pr(self, diff: str, status: str, branch: str) -> Tuple[Optional[str], Optional[str]]:
        """
        PR 제목과 본문 생성
        
        Args:
            diff: git diff 결과
            status: git status 결과
            branch: 현재 브랜치 이름
            
        Returns:
            (PR 제목, PR 본문) 튜플
        """
        system_prompt = """당신은 Pull Request 설명을 작성하는 전문가입니다.
다음 규칙을 따라 PR을 작성하세요:

1. PR 제목:
   - 최대 80자
   - 형식: <type>: <제목>
   - type: feat, fix, docs, style, refactor, test, chore 중 선택
   - 한글로 작성

2. PR 본문:
   - 반드시 다음 3개 섹션을 포함:
     ## Why (변경 배경)
     ## What (핵심 변경 사항)
     ## How to Test (테스트 방법)
   - 각 섹션에 최소 1개 이상의 불릿(-) 포함
   - 구체적이고 명확하게 작성
   - 한글로 작성

출력 형식:
PR_TITLE: <제목>

PR_BODY:
## Why
- <배경 1>
- <배경 2>

## What
- <변경사항 1>
- <변경사항 2>

## How to Test
- <테스트 방법 1>
- <테스트 방법 2>
"""
        
        user_prompt = f"""다음 Git 변경 사항을 분석하여 PR 제목과 본문을 생성해주세요.

=== 브랜치 ===
{branch}

=== Git Status ===
{status}

=== Git Diff ===
{diff[:4000]}  # 너무 길면 잘라서 전송

위 변경사항을 바탕으로 PR 제목과 본문을 작성해주세요."""
        
        result = self._call_api(system_prompt, user_prompt)
        
        if not result:
            return None, None
        
        # PR 제목과 본문 분리
        try:
            lines = result.split('\n')
            title = None
            body_lines = []
            in_body = False
            
            for line in lines:
                if line.startswith('PR_TITLE:'):
                    title = line.replace('PR_TITLE:', '').strip()
                elif line.startswith('PR_BODY:'):
                    in_body = True
                elif in_body:
                    body_lines.append(line)
            
            body = '\n'.join(body_lines).strip()
            
            # 제목이 명시되지 않은 경우 첫 줄을 제목으로
            if not title and body_lines:
                title = body_lines[0].strip()
                body = '\n'.join(body_lines[1:]).strip()
            
            return title, body
        except Exception as e:
            print(f"[WARNING] PR 파싱 중 오류 발생: {e}")
            # 파싱 실패 시 전체를 본문으로
            return "PR 제목", result
