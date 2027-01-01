# 네이티브 도구 만들기

[English](tool.md) · [타깃](targets.ko.md) · [프로세스 라이브러리](../lib/process.jhl)

함수는 다음 작업을 `Process` 값으로 표현합니다. 진입점은 `main()`,
`main(args: List[Bytes])`, `main(args: List[Bytes], machine: U64)` 중
필요한 형태로 쓰세요. 인자에서 실행 파일 이름은 빠집니다. 마지막 형태는
[호스트 식별자](targets.ko.md)도 받습니다. 컴파일러가 검사한 타입을 보고
실행 방식을 고릅니다. [콘솔 라이브러리](../lib/console.jhl)의 간단한 요청에는
`do`를 사용할 수 있습니다.

```jhl
import "@std/console.jhl" as Console

def main() = do
    let name ← Console.readLine()
    Console.println("Hello, " ++ name ++ "!")
```

## 한 줄 또는 파일 읽기

[예제](../examples/tool.jhl)는 인자가 없으면 표준 입력에서 한 줄을 읽고,
경로를 주면 파일 전체를 읽습니다. 저장소 루트에서 실행합니다.

```sh
out/jihoop prove examples/tool.jhl
out/jihoop build -o out/echo-line examples/tool.jhl
printf 'one\ntwo\n' | out/echo-line
out/echo-line examples/tool.jhl
```

파이프로 입력을 전달하면 `one`과 줄바꿈이 출력됩니다. 마지막 명령은
예제의 소스 코드를 출력합니다. 예제의 정리는 읽기에 성공했을 때
임의의 입력에 대해 프로그램이 무엇을 반환하는지 증명합니다. 파일을
열지 않고도 `Reply(0, "one\n")` 같은 값으로 같은 함수를 시험할 수 있습니다.

## 요청과 응답

[process.jhl](../lib/process.jhl)에서 타입과 보조 함수를 가져오세요.
컴파일러는 도구를 생성하기 전에 두 생성자의 필드 배치와 응답, 콜백의
[타입을 검사합니다](../compiler/tool_abi.jhl).

- `Done(status, output, error)`를 받으면 호스트가 `output`을 표준 출력에,
  `error`를 표준 오류에 쓰고 지정한 상태 코드로 종료합니다.
- `Request(op, name, payload, args, resume)`는 한 작업을 요청합니다.
  응답이 돌아오면 호스트가 `resume(Reply(status, body))`를 한 번 호출합니다.
  요청 4가 성공하면 `resume`을 호출하지 않고 제어권을 넘깁니다.

| 번호 | 작업 | 요청 필드 | 성공 시 결과 |
|---|---|---|---|
| 1 | 일반 파일 읽기 | `name` | 파일 내용 |
| 2 | 표준 입력 끝까지 읽기 | | 남은 바이트 |
| 3 | 새 파일 만들기 | `name`, `payload` | 빈 값 |
| 4 | 네이티브 이미지 실행 | `payload`, 프로그램 이름을 포함한 `args` | 현재 프로세스 교체 또는 자식의 상태 코드로 종료 |
| 5 | 표준 출력에 쓰기 | `payload` | 빈 값 |
| 6 | 한 줄 읽기 | | LF가 있으면 포함 |
| 7 | 새 디렉터리 만들기 | `name` | 빈 값 |
| 8 | 기존 대상을 덮어쓰지 않고 이동 | `name`, 새 경로를 담은 `payload` | 빈 값 |
| 9 | 빈 디렉터리 삭제 | `name` | 빈 값 |
| 10 | 파일 삭제 | `name` | 빈 값 |
| 11 | 디렉터리 열람 | `name` | 호스트 순서대로 각 이름 끝에 NUL을 붙인 목록 |
| 12 | 현재 실행 파일 경로 찾기 | | 호스트 경로 |
| 13 | 표준 오류에 쓰기 | `payload` | 빈 값 |
| 14 | 표준 입력에서 정확히 `len(name)`바이트 읽기 | `name` | 완전한 메시지 |

응답 상태는 0이면 성공, 1이면 경로가 없거나 입력이 끝난 경우, 2이면
대상이 이미 있는 경우입니다. 그 밖의 오류는 3, 지원하지 않는 요청은
4입니다. 이 코드는 `Done`에 지정하는 프로세스 종료 상태와 별개입니다.

- `readLine`은 LF 없이 끝나는 마지막 줄도 한 번 돌려줍니다. 그 다음에
  다시 읽으면 상태 1이 돌아옵니다.
- `readExact("....", next)`는 네 바이트를 요청합니다. 길이만 사용하므로
  내용은 무관합니다. 도중에 입력이 끝나면 상태 1과 빈 바이트열을 돌려줍니다.
  [Windows](windows.ko.md)에서 바이트 단위로 통신할 때는 파이프나 파일을 사용하세요.
- 디렉터리를 순회하기 전에 `.`과 `..`을 걸러내세요. 경로나 운영체제에
  전달할 인자에는 NUL을 넣을 수 없습니다. 파일 내용에는 임의의 바이트를 넣을 수 있습니다.

## 요청 사이에 값 유지하기

다음 작업에 필요한 값은 콜백에서 그대로 참조하세요.
[메모리 관리자](memory.ko.md)는 프로그램이 실행되는 동안 사용이 끝난 공간을
회수할 수 있습니다. 언어 서버도 이 방법으로 열린 문서를 유지합니다.
[회귀 테스트](../tests/fixtures/turns.jhl)는 요청 15만 건을 처리한 뒤 클로저와
바이트 조각을 담은 목록이 그대로인지 검사합니다.

```sh
out/jihoop run tests/fixtures/turns.jhl -- xyz
```

도구는 사용자 권한으로 실행되므로 신뢰하는 도구만 실행하세요. 호스트 코드와
파일 내용, 운영체제 동작은 증명 범위 밖입니다. Linux에서는 저수준 입출력 오류로
바로 종료될 수도 있습니다. 이미지 실행에는 실행 권한이 있는 `memfd` 파일과
`execveat`이 필요합니다.
