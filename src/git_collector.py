"""
Git 변경 사항 수집 모듈
git status, git diff 등의 명령을 실행하여 변경 사항을 수집합니다.
"""

import subprocess
import os


class GitCollector:
    """Git 변경 사항을 수집하는 클래스"""
    
    def __init__(self):
        """초기화"""
        self._check_git_repository()
    
    def _check_git_repository(self):
        """현재 디렉토리가 Git 저장소인지 확인"""
        try:
            subprocess.run(
                ['git', 'rev-parse', '--git-dir'],
                check=True,
                capture_output=True,
                text=True
            )
        except subprocess.CalledProcessError:
            raise RuntimeError(
                "현재 디렉토리는 Git 저장소가 아닙니다. "
                "Git이 초기화된 프로젝트 루트 디렉토리에서 실행해주세요."
            )
    
    def _run_git_command(self, command: list) -> str:
        """Git 명령 실행"""
        try:
            result = subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                cwd=os.getcwd()
            )
            return result.stdout
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Git 명령 실행 실패: {e.stderr}")
    
    def get_status(self) -> str:
        """git status 결과 반환"""
        return self._run_git_command(['git', 'status', '--short'])
    
    def get_diff(self) -> str:
        """git diff 결과 반환 (staged + unstaged)"""
        # staged 변경사항
        staged_diff = self._run_git_command(['git', 'diff', '--cached'])
        # unstaged 변경사항
        unstaged_diff = self._run_git_command(['git', 'diff'])
        
        # 둘 다 합쳐서 반환
        combined_diff = ""
        if staged_diff:
            combined_diff += "=== Staged Changes ===\n" + staged_diff + "\n"
        if unstaged_diff:
            combined_diff += "=== Unstaged Changes ===\n" + unstaged_diff
        
        return combined_diff if combined_diff else staged_diff + unstaged_diff
    
    def get_current_branch(self) -> str:
        """현재 브랜치 이름 반환"""
        branch = self._run_git_command(['git', 'branch', '--show-current'])
        return branch.strip()
    
    def get_changed_files(self) -> list:
        """변경된 파일 목록 반환"""
        status = self.get_status()
        files = []
        for line in status.splitlines():
            if line.strip():
                # git status --short 형식: "XY filename"
                parts = line.split(maxsplit=1)
                if len(parts) == 2:
                    files.append(parts[1])
        return files
