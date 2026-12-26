# Feedback to Principles

[English](README.en.md)

**같은 지적을 또 하지 않도록, 비슷한 피드백을 질문 하나로 묶어 제품 전체를 확인합니다.**

![비슷한 지적 두 건을 질문 하나로 묶는 모습](docs/overview.ko.svg)

## 이럴 때 쓰십시오

- 에이전트에게 같은 종류의 지적을 세 번째 하고 있을 때
- 고친 화면은 나아졌는데 다른 화면이 그대로일 때
- 흩어진 피드백을 팀의 기준으로 정리하고 싶을 때

## 시작하는 법

1. Claude Code가 있는 컴퓨터의 터미널에서 두 줄을 실행하십시오.

<pre>claude plugin marketplace add dennis7676/feedback-to-principles
claude plugin install feedback-to-principles@feedback-to-principles-catalog</pre>

2. 새 세션을 열고 `/feedback-to-principles:feedback-to-principles`를 입력한 뒤 이렇게 말하십시오. **"지금까지 한 지적을 모아서 원칙으로 정리해 주세요"**
3. 프로젝트마다 원칙 3개에서 7개를 정리합니다. 원칙마다 화면을 보고 예, 아니요로 답할 질문이 하나씩 있습니다. 그 질문으로 제품 전체를 확인합니다.

원칙을 찾는 일은 에이전트와 사람이 합니다. 도구는 프로젝트별 장부 파일 하나를 보관하고 정해진 규칙만 판정합니다.

## 30초 안에 예제 확인하기

설치하지 않고 먼저 볼 수도 있습니다. 저장소를 내려받은 폴더에서 아래 두 줄을 실행하십시오. 예제는 저장소에 든 가상 프로젝트 한 건을 판정합니다. 컴퓨터의 다른 파일은 읽지 않습니다.

```sh
tool=plugins/feedback-to-principles/scripts/main.py
python3 "$tool" example
```

```text
Project "recipe-box" | as of 2026-03-20
ID | Principle | Cases | Last review | Verdict
P1 | Every change can be taken back | 2 | 2026-03-06 | ok
P2 | An error names the next step | 2 | 2026-03-10 | FIX: the question does not end with a question mark
P3 | Work in progress is visible | 1 | 2026-03-11 | FIX: only 1 case, put it back on hold
Cases without a principle
C6, C7 | steady-layout | FIX: 2 cases share this, write one principle
C8 | calm-color | keep on hold, 1 case is not a principle
Active 3 of 7 | To fix 3
```

P1은 사례가 두 건이고 판정 질문과 검수 기록이 있습니다. P2의 판정 질문은 질문이 아니라 감상입니다. P3은 사례가 한 건뿐이라 아직 원칙이 아닙니다. C6과 C7은 다른 화면에서 나온 지적이지만 같은 속성을 공유하므로 원칙 하나로 적을 때가 됐습니다.

## 왜 지적을 바로 규칙으로 적지 않습니까

개별 피드백은 사례입니다. 사례를 하나씩 고치면 같은 종류의 결함이 다른 화면에 그대로 남습니다. 지적마다 규칙을 하나씩 만들면 규칙만 늘고 아무도 전부 확인하지 않습니다. 그래서 다음 규칙을 따릅니다.

| 규칙 | 이유 | 확인하는 쪽 |
|---|---|---|
| 사례 2건 이상이 공유하는 속성만 원칙이 됩니다. 1건은 보류합니다. | 한 번의 지적은 그 화면만의 사정일 수 있습니다. | 도구 |
| 원칙마다 화면을 보고 예 또는 아니오로 답할 판정 질문이 있습니다. | "직관적인가?"로는 검수할 수 없습니다. | 도구는 물음표만, 내용은 사람 |
| 원칙이 생기거나 새 사례가 붙으면 제품 전체를 검수합니다. | 지적받은 곳만 고치면 원칙을 적은 의미가 없습니다. | 도구는 날짜만, 검수는 에이전트 |
| 프로젝트마다 원칙은 3개에서 7개입니다. 넘으면 가까운 것끼리 병합합니다. | 외울 수 없는 원칙은 쓰이지 않습니다. | 도구는 상한만 |
| 여러 프로젝트에 걸친 상위 원칙은 프로젝트 2곳 이상에서 사례가 나온 뒤 사람이 확인해야 생깁니다. | 사례 없이 세운 철학을 막습니다. | 도구와 사람 |
| 90일 동안 쓰이지 않은 원칙은 보관으로 내립니다. 지우지 않습니다. | 새 사례가 나오면 되살립니다. | 도구 |

질문도 피드백입니다. "아직 저장 중인가요?"는 진행 상태가 보이지 않는다는 신호입니다.

만든 사람은 2026년 7월부터 10월까지 프로젝트 9곳에서 이 절차로 원칙 문서 9개를 만들었습니다. 첫 적용에서는 피드백 11건이 원칙 6개가 됐고 같은 세션에서 전체 검수를 마쳤습니다. 그 과정에서 확인한 실패 지점은 세 가지입니다.

- 판정 질문이 추상적이면 검수를 시작할 수 없습니다.
- 원칙만 적고 검수를 다음으로 미루면 문서만 남고 제품은 그대로입니다.
- 보류한 사례를 적어 두지 않으면 나중에 짝이 생겨도 알 수 없습니다.

## 설치하기

가장 빠른 방법은 [시작하는 법](#시작하는-법)의 두 줄입니다. 아래는 저장소를 내려받아 쓰는 방법입니다.

macOS 또는 Linux에서 Python 3.9 이상을 사용하십시오. Git으로 내려받거나 ZIP을 풀면 됩니다. 추가 패키지는 필요 없습니다. 다른 코딩 에이전트에서도 아래 명령을 그대로 사용할 수 있습니다.

Claude Code에서 사용하려면 저장소 루트에서 다음 명령을 실행하십시오.

```sh
claude plugin marketplace add .
claude plugin install feedback-to-principles@feedback-to-principles-catalog
```

새 세션에서 `/feedback-to-principles:feedback-to-principles`를 입력한 뒤 "지금까지 한 지적을 모아서 원칙으로 정리해 주세요"라고 요청하십시오. 설치한 플러그인을 중지하려면 Claude Code의 플러그인 메뉴에서 비활성화하십시오.

## 처음 설정하기

1. 장부를 모아 둘 폴더를 만들고 지정하십시오. 해당 폴더가 이미 있어야 합니다.

```sh
mkdir -p "$HOME/principle-ledgers"
python3 "$tool" setup --directory "$HOME/principle-ledgers"
python3 "$tool" config
```

2. 처음 설정하면 `~/.config/feedback-to-principles/config.json`이 생깁니다. XDG_CONFIG_HOME을 지정했다면 해당 폴더 아래에 저장합니다. [예시 설정](config.example.json)을 참고하십시오.
3. 프로젝트 이름으로 장부를 만드십시오. 같은 이름의 장부가 있으면 덮어쓰지 않고 중단합니다.

```sh
python3 "$tool" new --project my-app
```

4. 지적을 한 건씩 추가하십시오. said에는 들은 말을, need에는 무엇이 안 되어서 불편했는지를, property에는 다른 사례와 묶을 짧은 이름을 적습니다. 보류할지 원칙으로 적을지는 고르지 않습니다. 짝이 있는지에 따라 도구가 다음 할 일을 알려 줍니다.

```sh
python3 "$tool" add --project my-app --said "The import failed. What now?" --need "Know what to do after a failure" --property next-step
```

5. 같은 속성의 사례가 두 건이 되면 장부 파일의 principles 목록에 원칙을 적으십시오. property가 같은 사례가 그 원칙의 근거가 됩니다.

```json
{
  "id": "P1",
  "property": "next-step",
  "text": "An error names the next step",
  "question": "Does this error tell me what to do next?",
  "status": "active",
  "last_review": "2026-03-10"
}
```

6. 판정 질문으로 제품 전체를 검수한 뒤 그 날짜를 last_review에 적고 판정하십시오. 고칠 것이 남으면 종료 코드는 1입니다.

```sh
python3 "$tool" check --project my-app
python3 "$tool" list
```

list는 모든 프로젝트의 상태와 함께 프로젝트 2곳 이상에서 나온 속성을 보여 줍니다. 그 속성을 상위 원칙으로 올리려면 `new --project shared`로 공용 장부를 만들고 원칙을 적으십시오. 사람이 확인한 날짜를 confirmed에 적어야 통과합니다. 원래 프로젝트의 원칙은 status를 shared로 바꾸십시오.

쓰이지 않는 원칙은 status를 archived로 바꾸십시오. 도구는 장부에 사례를 추가할 때만 파일을 고칩니다. 장부를 지우려면 폴더에서 해당 파일을 직접 지우십시오.

## 설정 항목

폴더 경로는 명령 인자 `--directory`, 환경 변수 `FEEDBACK_TO_PRINCIPLES_DIRECTORY`, 사용자 설정, 기본값 순으로 선택합니다. 처음 setup에 지정한 경로를 저장합니다. 이후에는 설정 파일을 직접 수정하십시오.

| 항목 | 기본값 | 용도 |
|---|---|---|
| version | 1 | 설정 형식을 구분합니다. |
| directory | 홈 아래 principle-ledgers | 장부를 저장할 폴더를 지정합니다. |
| max_principles | 7 | 장부 하나에 둘 수 있는 활성 원칙의 상한입니다. |
| archive_after_days | 90 | 이 일수를 넘겨 쓰이지 않은 원칙을 보관 대상으로 표시합니다. |

원칙에 필요한 사례 수 2건은 설정으로 바꿀 수 없습니다. 1건으로 낮추면 지적마다 규칙을 만드는 방식과 같아집니다.

## 업데이트하기

Git으로 받았다면 저장소에서 `git pull --ff-only`를 실행하십시오. ZIP을 사용한다면 새 폴더에 압축을 푸십시오. 플러그인은 마켓플레이스를 갱신한 뒤 업데이트하십시오. 사용자 설정과 장부는 저장소 밖에 남습니다. 새 설정 항목은 실행할 때 기본값으로 채웁니다. 기존 파일은 변경하지 않습니다.

## 자주 묻는 질문

**도구가 원칙을 만들어 줍니까?** 만들지 않습니다. 공통 속성을 찾고 문장을 쓰는 일은 에이전트가 제안하고 사람이 확인합니다. 도구는 사례 수, 물음표, 상한, 날짜를 확인합니다. 판정 질문이 좋은 질문인지는 판단하지 못합니다.

**한 번만 나온 지적은 무시합니까?** 고칠 것은 바로 고치십시오. 원칙으로 적는 일만 보류합니다. 장부에 남겨 두면 짝이 생겼을 때 알 수 있습니다.

**모든 지적이 기존 원칙으로 설명되면 좋은 일입니까?** 의심하십시오. 새로운 종류의 불편을 기존 이름에 끼워 넣고 있을 수 있습니다. 설명되지 않으면 새 속성으로 적으십시오.

**상위 원칙과 프로젝트 원칙이 충돌하면 어떻게 합니까?** 더 구체적인 프로젝트 원칙을 따르고 이유를 함께 적으십시오. 이 충돌은 도구가 확인하지 않습니다.

## 문제 해결

- "Name the property"가 표시되면 속성 이름에서 공백을 빼십시오. 한글 이름도 사용할 수 있습니다.
- "two principles for one property"가 표시되면 두 원칙을 하나로 병합하십시오.
- 가까운 원칙을 병합할 때는 사례의 property도 남길 이름으로 바꾸십시오. 바꾸지 않으면 그 사례는 다시 보류로 표시됩니다.
- "No folder is set yet"가 표시되면 "처음 설정하기"의 setup 명령을 먼저 실행하십시오.
- "Folder not found"가 표시되면 폴더가 있는지 확인하십시오.
- 다른 경로 오류가 표시되면 장부가 있는지 확인하십시오. 새 터미널에서는 먼저 예제의 tool 변수를 다시 지정하십시오.

## 관련 자료

[claude-reflect](https://github.com/BayramAnnakov/claude-reflect)는 Claude Code에 한 교정을 자동으로 모으고, 사람이 검토한 항목을 CLAUDE.md와 스킬 파일에 저장합니다. 비슷한 항목을 병합하는 기능도 있습니다. 에이전트가 다음 세션에서 같은 교정을 기억하게 하려면 그 도구가 알맞습니다. 이 도구는 자동으로 모으지 않습니다. 에이전트의 행동보다 제품의 속성을 다루고, 교정 한 건을 규칙으로 저장하는 대신 사례 두 건을 기다립니다. 결과물은 지시문이 아니라 제품 전체를 검수할 질문입니다. 두 도구는 함께 사용할 수 있습니다.

[참여 방법](CONTRIBUTING.md)과 [보안 안내](SECURITY.md)를 확인하십시오. [MIT](LICENSE) 조건을 따릅니다.
