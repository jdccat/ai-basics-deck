# AI 활용 사내 교육 장표

사내 AI 교육을 맡은 분이 그대로 쓰거나 고쳐 쓸 수 있게 장표와 소스를 모았습니다. 특정 도구의 기능보다 도구가 바뀌어도 쓸 수 있는 기본을 다룹니다.

위쪽 **Code > Download ZIP**을 누르면 전부 받을 수 있습니다.

| | 정중한 버전: AI 활용의 기본 | 원본: AI 기본은 하는 법 |
|---|---|---|
| 어울리는 곳 | 전사 교육, 임원과 팀장 대상 | 팀 안의 편한 공유회 |
| 분량 | 89장 | 197장 |
| PPT | [ai-basics-formal.pptx](formal/ai-basics-formal.pptx) | [ai-basics.pptx](original/ai-basics.pptx) |
| HTML | [ai-basics-formal.html](formal/ai-basics-formal.html) | [ai-basics.html](original/ai-basics.html), [바로 보기](https://edu.wishket.com/ai-basics/?src=doc:ai-basics:github) |
| 발표자 노트 | 모든 장에 있음 | 없음 |
| 실습 | 환경 준비와 프롬프트 7개 | 복사해 쓰는 프롬프트 |

PPT는 눌러서 답을 여는 장과 넘겨 보는 화면을 여러 쪽으로 나누어, 쪽수가 HTML보다 많습니다(111쪽, 246쪽).

## 쓰는 방법

**PPT**: 글자, 표, 도형을 바로 고칠 수 있습니다. [Pretendard](https://github.com/orioncactus/pretendard/releases) 글꼴을 먼저 설치하면 줄바꿈이 원래대로 보입니다.

**HTML**: 파일을 브라우저로 엽니다. 방향키로 넘기고, 정중한 버전은 `N`을 누르면 발표자 노트가 나옵니다. 원본은 `original` 폴더를 통째로 받아야 그림이 보입니다.

## 시간에 맞춘 구성 (정중한 버전)

쪽 번호는 장표 오른쪽 아래의 번호입니다.

| 시간 | 다룰 곳 |
|---|---|
| 60분, 강의만 | 시작 1~13, 컨텍스트 14~21, 레퍼런스 22~29, 프롬프트 30~40, 마무리 69, 88 |
| 90분, 강의와 활동 | 위 내용에 에이전트 41~47, 결과 검토 48~55 |
| 3시간, 실습까지 | 90분 구성에 넣어도 되는 자료 77, 직접 해 보기 79~87, 마무리 88. 설치 71~76은 교육 전에 미리 |

## 우리 회사 것으로 바꿀 곳

발표자 노트에 **[우리 회사 사례로 바꿀 장]** 이라고 적힌 장은 위시켓 교육사업부의 사례입니다. 우리 회사의 전후 화면으로 바꾸면 훨씬 잘 전달됩니다. 77쪽은 회사의 AI 사용 지침에 맞춰 고치세요.

71~78쪽의 앱 화면과 요금은 2026년 12월 30일에 확인했습니다. 교육 전에 다시 확인하세요.

## 소스로 고치기 (정중한 버전)

`formal/source`에서 글은 `content.py`, 발표자 노트는 `notes.py`, 색과 글자 크기는 `page.css`에 있습니다.

```
cd formal/source
uv run --no-project --with fonttools --with brotli python build.py
```

HTML에서 PPT를 다시 만들려면 저장소 맨 위에서 실행합니다. Node.js와 Playwright가 필요합니다.

```
npm i playwright && npx playwright install chromium
node tools/extract.mjs formal/ai-basics-formal.html 1600 900 /tmp/deck
uv run --no-project --with python-pptx python tools/html2pptx.py /tmp/deck formal/ai-basics-formal.pptx "AI 활용의 기본" formal/source/ppt_words.json
```

AI 에이전트에게 맡겨도 됩니다. 이 폴더를 열고 이렇게 말해 보세요.

> 이 장표를 우리 회사 교육용으로 고치고 싶어. 업종은 [유통], 듣는 사람은 [영업팀 20명], 시간은 [90분]이야. 먼저 나한테 필요한 걸 하나씩 물어보고, 바꿀 장 목록을 보여준 다음에 고쳐줘.

## 이용 안내

- 위시켓이 쓴 글과 장표 구성은 사내 교육에 자유롭게 쓰고 고치셔도 됩니다. 밖에 공유할 때는 출처(위시켓 AI 기업교육)를 남겨 주세요.
- 인용문, 논문 수치, 다른 회사의 제품 화면과 상표, 원본에 들어간 밈 이미지는 각 권리자의 것이며 이 허락에 포함되지 않습니다. 밖에 공개하거나 상업적으로 쓸 때는 빼거나 따로 확인하세요.
- Pretendard 글꼴은 SIL Open Font License 1.1을 따릅니다([전문](formal/source/fonts/OFL.txt)).

틀린 곳이나 더 있었으면 하는 내용은 Issues에 남겨 주세요. 교육 문의는 [edu.wishket.com](https://edu.wishket.com/?src=doc:ai-basics:github)에서 받습니다.
