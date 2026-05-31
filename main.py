#!/usr/bin/env python3
"""
AI 기반 Git 커밋 & PR 자동 생성기
OpenAI API를 사용하여 git diff를 분석하고 커밋 메시지와 PR 설명을 자동 생성합니다.
"""

import sys
import argparse
from src.git_collector import GitCollector
from src.ai_generator import AIGenerator
from src.validator import Validator
from src.config import Config


def print_section(title: str, content: str):
    """섹션을 구분하여 출력"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(content)
    print(f"{'='*60}\n")


def generate_commit_message(args):
    """커밋 메시지 생성"""
    print("[INFO] Git 변경 사항 수집 중...")
    
    # Git 변경 사항 수집
    collector = GitCollector()
    status = collector.get_status()
    diff = collector.get_diff()
    
    if not diff.strip():
        print("[INFO] 변경 사항이 없습니다. 커밋 메시지를 생성하지 않고 종료합니다.")
        return
    
    print(f"[INFO] Git status 수집 완료: {len(status.splitlines())}개 파일 변경 감지")
    print(f"[INFO] Git diff 수집 완료: {len(diff.splitlines())}줄")
    
    # 안전 모드 적용
    if args.safe_mode:
        print("[INFO] 안전 모드 활성화: 민감정보 마스킹 및 diff 제한 적용")
        validator = Validator()
        diff = validator.apply_safe_mode(diff, max_lines=args.max_lines)
    
    # AI API 호출
    print("[INFO] AI API 요청 중...")
    generator = AIGenerator(
        model=args.model,
        temperature=args.temperature,
        max_tokens=args.max_tokens
    )
    
    commit_message = generator.generate_commit_message(diff, status)
    
    if commit_message:
        print("[DONE] 커밋 메시지 생성 완료")
        print_section("Commit Message", commit_message)
    else:
        print("[ERROR] 커밋 메시지 생성 실패")


def generate_pr(args):
    """PR 제목/본문 생성"""
    print("[INFO] Git 변경 사항 수집 중...")
    
    # Git 변경 사항 수집
    collector = GitCollector()
    branch = collector.get_current_branch()
    status = collector.get_status()
    diff = collector.get_diff()
    
    if not diff.strip():
        print("[INFO] 변경 사항이 없습니다. PR 초안을 생성하지 않고 종료합니다.")
        return
    
    print(f"[INFO] 현재 브랜치: {branch}")
    print(f"[INFO] Git status 수집 완료: {len(status.splitlines())}개 파일 변경 감지")
    print(f"[INFO] Git diff 수집 완료: {len(diff.splitlines())}줄")
    
    # 안전 모드 적용
    if args.safe_mode:
        print("[INFO] 안전 모드 활성화: 민감정보 마스킹 및 diff 제한 적용")
        validator = Validator()
        diff = validator.apply_safe_mode(diff, max_lines=args.max_lines)
    
    # AI API 호출
    print("[INFO] AI API 요청 중...")
    generator = AIGenerator(
        model=args.model,
        temperature=args.temperature,
        max_tokens=args.max_tokens
    )
    
    pr_title, pr_body = generator.generate_pr(diff, status, branch)
    
    if pr_title and pr_body:
        print("[DONE] PR 초안 생성 완료")
        print_section("PR Title", pr_title)
        print_section("PR Body", pr_body)
    else:
        print("[ERROR] PR 초안 생성 실패")


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description="AI 기반 Git 커밋 & PR 자동 생성기",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='사용 가능한 명령어')
    
    # commit 명령어
    commit_parser = subparsers.add_parser('commit', help='커밋 메시지 자동 생성')
    commit_parser.add_argument('--model', default='gpt-4o-mini', help='OpenAI 모델 (기본값: gpt-4o-mini)')
    commit_parser.add_argument('--temperature', type=float, default=0.7, help='Temperature (기본값: 0.7)')
    commit_parser.add_argument('--max-tokens', type=int, default=500, help='최대 토큰 수 (기본값: 500)')
    commit_parser.add_argument('--safe-mode', action='store_true', help='안전 모드 활성화 (민감정보 마스킹)')
    commit_parser.add_argument('--max-lines', type=int, default=200, help='안전 모드에서 전송할 최대 줄 수 (기본값: 200)')
    
    # pr 명령어
    pr_parser = subparsers.add_parser('pr', help='PR 제목/본문 자동 생성')
    pr_parser.add_argument('--model', default='gpt-4o-mini', help='OpenAI 모델 (기본값: gpt-4o-mini)')
    pr_parser.add_argument('--temperature', type=float, default=0.7, help='Temperature (기본값: 0.7)')
    pr_parser.add_argument('--max-tokens', type=int, default=1000, help='최대 토큰 수 (기본값: 1000)')
    pr_parser.add_argument('--safe-mode', action='store_true', help='안전 모드 활성화 (민감정보 마스킹)')
    pr_parser.add_argument('--max-lines', type=int, default=200, help='안전 모드에서 전송할 최대 줄 수 (기본값: 200)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # API Key 확인
    config = Config()
    if not config.validate_api_key():
        print("[ERROR] OPENAI_API_KEY 환경변수가 설정되지 않았습니다.")
        print("## 예) export OPENAI_API_KEY=\"YOUR_KEY\"")
        sys.exit(1)
    
    # 명령어 실행
    if args.command == 'commit':
        generate_commit_message(args)
    elif args.command == 'pr':
        generate_pr(args)


if __name__ == '__main__':
    main()
