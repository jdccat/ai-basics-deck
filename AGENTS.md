# 이 장표를 고치는 에이전트에게

우리 회사용으로 바꿔 달라는 요청은 `.agents/skills/company-deck/SKILL.md`를 읽고 그대로 따른다(Claude Code는 `.claude/skills`에 같은 스킬이 있다). `company/settings.toml`을 고치고 `uv run make.py`를 실행하면 끝난다.

설정으로 안 되는 것만 소스를 고친다.

- 글은 `formal/source/content.py`, 발표자 노트는 `notes.py`, 색과 글자 크기는 `page.css`. 만들어진 HTML은 직접 고치지 않는다.
- 장을 더하거나 빼거나 제목을 바꾸면 `notes.py`의 순서와 제목도 맞춘다. 다르면 만들기가 멈추고 어느 장인지 알려 준다.
- 한 장에 한 가지 내용만 담는다. 제목은 쉬운 질문으로, 본문은 합니다체로 짧게 쓴다.
- 숫자와 인용은 출처를 확인한 것만 넣는다. 확인하지 못하면 "확인 필요"로 표시하고 사용자에게 묻는다.
- 원본(`original`)은 소스 없이 완성본만 있다. 내용을 고칠 때는 정중한 버전을 쓴다.
