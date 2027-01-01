# Jihoop 0.32 문서

[English](README.md) · [설치와 실행](../README.ko.md) · [바뀐 점](releases/0.32.0.md) · [예제](../examples/)

예제는 압축을 푼 패키지나 소스 저장소의 최상위 폴더에서 실행하세요.
문서의 `out/jihoop` 자리에 패키지에서는 `bin/jihoop`을, PowerShell에서는
`.\bin\jihoop.exe`를 씁니다. 컴파일러가 기존 파일을 덮어쓰지 않으므로
`-o`에는 매번 새 이름을 지정하세요.

## 직접 바꿔 보기

`jihoop repl examples/kernel/lamp.jhl`을 실행하고 한 줄씩 입력하세요.
처음에는 버튼을 계속 누릅니다. 두 번째는 중간에 버튼을 한 번 떼므로
다시 눌렀을 때 전등이 꺼집니다.

```text
replay("111")
replay("101")
:type light(false, false, true)
theorem stuck(): Path(Bool, light(true, true, true), false) by decide
replay("101")
:quit
```

처음 두 결과는 `"###\n"`과 `"##.\n"`입니다. 타입은 `Bool`입니다.
검사기가 `stuck`이 성립하지 않는 이유를 보여 줍니다. 실패한 선언은
저장하지 않으므로 그대로 마지막 식을 계산할 수 있습니다. 여러 줄로
선언할 때는 앞뒤에 `:{`와 `:}`를 각각 한 줄씩 넣으세요.

## 하고 싶은 일로 찾기

| 할 일 | 안내 |
| --- | --- |
| 프로그램 만들기, 타입과 식 확인 | [언어 안내](language.ko.md), [암시적 인자](implicit.ko.md) |
| 파일 가져오기, 소스 잠금 | [모듈과 프로젝트, 패키지](modules.ko.md) |
| 한 줄 읽기, 파일 쓰기, 응답 처리 | [네이티브 도구](tool.ko.md), [콘솔](../lib/console.jhl) |
| 큐 사용, 텍스트 검사, 정수 연산 | [자료 구조](../lib/data/README.ko.md), [UTF-8](../lib/text/README.ko.md), [워드 연산](../lib/README.md), [고정 폭 정수](../lib/width.md) |
| 성질 증명하기 | [전술](tactics.ko.md), [귀납법](induction.ko.md), [인덱스가 있는 타입](indexed.ko.md), [환](ring.ko.md), [대수](../lib/math/README.ko.md) |
| 할당과 스택 사용량 관리 | [값의 수명](memory.ko.md), [자원 한도](stack.ko.md) |
| 함수 내보내기, 보드 부팅 | [C와 C++](abi.ko.md), [커널과 스케줄링](../examples/kernel/README.ko.md) |
| 다른 환경용 코드 생성 | [빌드 대상](targets.ko.md), [Windows](windows.ko.md), [macOS](macos.ko.md) |
| 컴파일러 빌드와 증명 범위 확인 | [소스 빌드](bootstrap.ko.md), [컴파일러 증명](../proof/README.ko.md) |
| 0.31 모듈 재사용 | [지원하는 순수 문법](pure.ko.md), [변환](port.ko.md) |

## 편집기 연결

편집기에서 `.jhl`용 언어 서버 명령을 `jihoop lsp`로 설정합니다.
작업 폴더는 `jihoop.project`가 있는 폴더로 잡고 표준 입출력으로
통신하세요. 진단, 마우스를 올렸을 때의 설명, 정의로 이동, 자동 완성,
문서 기호 목록을 지원합니다. 문서 전체를 동기화하고 위치는 UTF-16으로
셉니다. 열어 둔 모듈이 바뀌면 그 모듈을 가져오는 문서도 다시 검사합니다.
저장하기 전에 짧은 선언을 시험할 때는 REPL을 열거나 `jihoop check -`의
표준 입력에 소스를 넣어 보세요.
