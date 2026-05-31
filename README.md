# AI 기반 Git 커밋 & PR 자동 생성기

OpenAI API를 활용하여 Git 변경 사항을 분석하고, 커밋 메시지와 Pull Request 설명을 자동으로 생성하는 CLI 도구입니다.

## 📋 목차

- [주요 기능](#주요-기능)
- [설치 방법](#설치-방법)
- [환경 설정](#환경-설정)
- [사용 방법](#사용-방법)
- [실행 예시](#실행-예시)
- [옵션 설명](#옵션-설명)
- [주의사항](#주의사항)

## ✨ 주요 기능

- **커밋 메시지 자동 생성**: `git diff`를 분석하여 의미 있는 커밋 메시지 생성
- **PR 제목/본문 자동 생성**: Why/What/How to Test 구조의 체계적인 PR 설명 생성
- **안전 모드**: 민감정보 자동 마스킹 및 diff 전송 제한
- **커스터마이징**: 모델, temperature, max_tokens 등 파라미터 조정 가능
- **검증 기능**: 생성된 텍스트의 길이 및 형식 검증

## 🚀 설치 방법

### 1. 저장소 클론

```bash
git clone <repository-url>
cd ai-git-commit-pr-generator
```

### 2. Python 가상환경 생성 (권장)

```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

## 🔑 환경 설정

### OpenAI API Key 발급

1. [OpenAI Platform](https://platform.openai.com/api-keys)에 접속
2. API Key 생성
3. 생성된 키를 안전하게 보관

### 환경변수 설정

#### macOS/Linux

```bash
export OPENAI_API_KEY="your_openai_api_key_here"
```

영구 설정을 원하는 경우 `~/.bashrc` 또는 `~/.zshrc`에 추가:

```bash
echo 'export OPENAI_API_KEY="your_openai_api_key_here"' >> ~/.zshrc
source ~/.zshrc
```

#### Windows (PowerShell)

```powershell
$env:OPENAI_API_KEY="your_openai_api_key_here"
```

영구 설정:

```powershell
[System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your_openai_api_key_here', 'User')
```

#### .env 파일 사용 (선택)

```bash
cp .env.example .env
# .env 파일을 열어 API Key 입력
```

## 📖 사용 방법

### 기본 사용법

프로젝트는 **Git이 초기화된 디렉토리**에서 실행해야 합니다.

#### 커밋 메시지 생성

```bash
python main.py commit
```

#### PR 제목/본문 생성

```bash
python main.py pr
```

### 고급 옵션

#### 모델 변경

```bash
python main.py commit --model gpt-4
python main.py pr --model gpt-4o
```

#### Temperature 조정 (0.0~2.0)

```bash
# 더 일관된 결과 (낮은 temperature)
python main.py commit --temperature 0.3

# 더 창의적인 결과 (높은 temperature)
python main.py commit --temperature 1.0
```

#### 최대 토큰 수 조정

```bash
python main.py commit --max-tokens 800
python main.py pr --max-tokens 1500
```

#### 안전 모드 활성화

```bash
# 민감정보 마스킹 + diff 제한
python main.py commit --safe-mode

# 전송할 최대 줄 수 지정
python main.py commit --safe-mode --max-lines 100
```

## 📝 실행 예시

### 커밋 메시지 생성 예시

**실행:**
```bash
python main.py commit
```

**출력:**
```
[INFO] Git 변경 사항 수집 중...
[INFO] Git status 수집 완료: 3개 파일 변경 감지
[INFO] Git diff 수집 완료: 128줄
[INFO] AI API 요청 중...
[DONE] 커밋 메시지 생성 완료

============================================================
  Commit Message
============================================================
feat: Git 변경 사항 기반 커밋 메시지 자동 생성 기능 추가

- git diff 결과를 수집해 AI 입력 컨텍스트로 전달하도록 구현
- 커밋 메시지 템플릿(feat/fix 등) 생성 규칙 적용
- API Key 미설정 시 안내 메시지 및 에러 처리 개선
============================================================
```

### PR 생성 예시

**실행:**
```bash
python main.py pr
```

**출력:**
```
[INFO] Git 변경 사항 수집 중...
[INFO] 현재 브랜치: feature/commit-pr-generator
[INFO] Git status 수집 완료: 5개 파일 변경 감지
[INFO] Git diff 수집 완료: 256줄
[INFO] AI API 요청 중...
[DONE] PR 초안 생성 완료

============================================================
  PR Title
============================================================
feat: 커밋/PR 자동 생성 기능 추가
============================================================

============================================================
  PR Body
============================================================
## Why
- 팀 협업 시 커밋 메시지와 PR 설명 작성에 시간이 소요되어 자동 생성 도구가 필요했습니다.
- Git 변경 사항을 기반으로 일관된 형식의 요약 텍스트를 생성해 리뷰 효율을 높이고자 했습니다.

## What
- git status, git diff 결과를 수집해 AI 입력 컨텍스트로 전달하는 로직 추가
- 커밋 메시지 자동 생성 기능(python main.py commit) 구현
- PR 제목/본문 자동 생성 기능(python main.py pr) 및 템플릿 적용
- API Key 누락/요청 실패 시 에러 메시지 및 예외 처리 개선

## How to Test
- 환경변수 설정: export OPENAI_API_KEY="YOUR_KEY"
- 커밋 메시지 생성: python main.py commit
- PR 초안 생성: python main.py pr
- 결과로 출력된 PR 본문이 Why/What/How to Test 구조와 길이 규칙을 만족하는지 확인
============================================================
```

### 에러 상황 예시

**API Key 미설정:**
```bash
$ python main.py commit
[ERROR] OPENAI_API_KEY 환경변수가 설정되지 않았습니다.
## 예) export OPENAI_API_KEY="YOUR_KEY"
```

**변경 사항 없음:**
```bash
$ python main.py commit
[INFO] Git 변경 사항 수집 중...
[INFO] 변경 사항이 없습니다. 커밋 메시지를 생성하지 않고 종료합니다.
```

## ⚙️ 옵션 설명

### 공통 옵션

| 옵션 | 설명 | 기본값 | 예시 |
|------|------|--------|------|
| `--model` | 사용할 OpenAI 모델 | `gpt-4o-mini` | `--model gpt-4` |
| `--temperature` | 생성 다양성 (0.0~2.0) | `0.7` | `--temperature 0.5` |
| `--max-tokens` | 최대 토큰 수 | commit: 500, pr: 1000 | `--max-tokens 800` |
| `--safe-mode` | 안전 모드 활성화 | `False` | `--safe-mode` |
| `--max-lines` | 안전 모드에서 전송할 최대 줄 수 | `200` | `--max-lines 100` |

### Temperature 가이드

- **0.0~0.3**: 매우 일관되고 예측 가능한 결과 (기술 문서, 정확한 요약)
- **0.4~0.7**: 균형잡힌 결과 (일반적인 커밋/PR 메시지) ⭐ **권장**
- **0.8~1.2**: 창의적이고 다양한 결과 (마케팅 문구, 창의적 글쓰기)
- **1.3~2.0**: 매우 창의적이지만 일관성 낮음 (실험적 용도)

### 모델 선택 가이드

| 모델 | 속도 | 비용 | 품질 | 추천 용도 |
|------|------|------|------|----------|
| `gpt-4o-mini` | ⚡⚡⚡ | 💰 | ⭐⭐⭐ | 일반적인 커밋/PR (기본값) |
| `gpt-4o` | ⚡⚡ | 💰💰 | ⭐⭐⭐⭐ | 복잡한 변경사항 |
| `gpt-4-turbo` | ⚡ | 💰💰💰 | ⭐⭐⭐⭐⭐ | 최고 품질 필요 시 |

## ⚠️ 주의사항

### 보안 및 민감정보

1. **API Key 관리**
   - API Key를 코드에 하드코딩하지 마세요
   - `.env` 파일을 Git에 커밋하지 마세요
   - 공개 저장소에 API Key가 노출되지 않도록 주의하세요

2. **민감정보 보호**
   - `--safe-mode` 옵션을 사용하여 민감정보를 자동으로 마스킹하세요
   - 다음 정보가 자동으로 마스킹됩니다:
     - API Keys, Secret Keys, Access Tokens
     - 이메일 주소
     - 비밀번호
     - JWT 토큰
     - 신용카드 번호
     - 전화번호

3. **diff 검토**
   - 생성된 커밋/PR 메시지는 반드시 검토 후 사용하세요
   - 민감한 프로젝트의 경우 `--safe-mode`를 항상 사용하세요

### 비용 관리

1. **API 사용량**
   - 1회 실행 시 API 호출 1회 발생
   - `gpt-4o-mini` 기준 호출당 약 $0.001~0.01 (입력 토큰 수에 따라 다름)
   - 월 예산을 설정하고 모니터링하세요

2. **비용 절감 팁**
   - 작은 변경사항에는 `gpt-4o-mini` 사용 (기본값)
   - `--max-tokens`를 적절히 제한
   - `--safe-mode --max-lines 100`으로 전송 데이터 제한

### 사용 제한

1. **Git 저장소 필수**
   - Git이 초기화된 디렉토리에서만 실행 가능
   - `git init` 후 사용하세요

2. **변경사항 필요**
   - 커밋할 변경사항이 있어야 메시지 생성 가능
   - `git add` 후 실행하거나 unstaged 변경사항이 있어야 함

3. **네트워크 연결**
   - OpenAI API 호출을 위해 인터넷 연결 필요

### 생성 결과 검토

- **AI가 생성한 텍스트는 참고용입니다**
- 다음 사항을 반드시 확인하세요:
  - 변경 내용이 정확히 반영되었는지
  - 불필요하거나 부정확한 내용이 없는지
  - 팀의 커밋/PR 컨벤션을 따르는지
  - 민감정보가 포함되지 않았는지

## 🛠️ 문제 해결

### API Key 오류

```
[ERROR] OPENAI_API_KEY 환경변수가 설정되지 않았습니다.
```

**해결방법:**
```bash
export OPENAI_API_KEY="your_key_here"
```

### Git 저장소 오류

```
RuntimeError: 현재 디렉토리는 Git 저장소가 아닙니다.
```

**해결방법:**
```bash
git init
```

### API 호출 실패

```
[ERROR] API 호출 실패: ...
```

**해결방법:**
1. 인터넷 연결 확인
2. API Key 유효성 확인
3. OpenAI 계정 크레딧 확인
4. [OpenAI Status](https://status.openai.com/) 확인

## 📄 라이선스

MIT License

## 🤝 기여

이슈와 PR을 환영합니다!

## 📧 문의

문제가 발생하거나 제안사항이 있으시면 이슈를 등록해주세요.
