# Jihoox에서 자식 프로그램 실행하기

개발 컴퓨터와 게스트에서 같은 Jihoop 소스를 사용할 수 있습니다.
[timed.jihoop](../../examples/checked/timed.jihoop)은 자식에게 인수를 전달하고
표준 출력과 표준 오류, 종료 코드의 하위 8비트를 돌려줍니다. 경과 시간은
표준 오류에 표시하며 5초가 지나면 자식을 중단합니다.

```sh
jihoop build --offline examples/checked/timed.jihoop -o timed
./timed ./out/jihoop --version
jihoop build --offline --target jihoox examples/checked/timed.jihoop -o timed.jx
```

JX64 실행 파일을 게스트에 복사한 다음 Jihoox에서
`:run /timed.jx -- /hello "Ada Lovelace"`를 실행하세요. 부팅할 때 만든 인사
프로그램은 인수 하나를 받아 42로 종료합니다. 컴파일러처럼 더 많은 권한을
요청하는 자식을 실행하려면 부모도 그 서비스를 요청하도록 빌드해야 합니다.

## 필요한 서비스 선택하기

검사기는 모듈 사이의 호출도 따라갑니다. 소스를 검사하거나 빌드하거나
작업에 관한 증명을 다시 검사할 때는 자식을 실행하지 않습니다. 진입점의
동작을 실제로 실행할 때만 자식을 시작할 수 있습니다.

```jihoop
def greet(name : String) : TaskResult ! {Files, Clock, Tasks} {
    captureTask("/hello", [name], "", 3000)
}
```

| 연산 | 결과 | 필요한 효과 |
| --- | --- | --- |
| `jxRequiredServices(path)` | `Option(u32)` | `Files` |
| `monotonicNanos()`, `unixNanos()` | `Option(u64)` | `Clock` |
| `sleepMillis(ms)` | `Bool` | `Clock` |
| `captureTask(program, args, input, ms)` | `TaskResult` | `Files`, `Clock`, `Tasks` |

Jihoop은 `main`에 선언한 효과로 JX64의 서비스 요청을 결정합니다.
`IO`는 콘솔(1), `Files`는 파일(2), `Clock`은 시계(4), `Tasks`는 작업(16)을
요청합니다. 스레드(8)를 요청하는 연산은 없습니다. 위 예제는 네 효과를
모두 사용하므로 마스크가 23입니다. 인사 프로그램의 출력을 파일로도
돌리려면 `--services console,files`로 빌드하세요. 서비스를 직접 지정할 때
`IO`에는 콘솔이나 파일 권한이 필요합니다. 권한이 부족하면 검사나 빌드
단계에서 오류가 납니다.

`jxRequiredServices`는 JX64 로더와 같은 방식으로 구간의 범위와 진입점,
서비스 비트까지 확인합니다. 파일을 읽을 수 없거나 잘못된 형식이거나
16 MiB를 넘으면 `none`을 반환합니다. 결과는 파일을 읽은 시점에만
유효합니다. Jihoox는 실행 시 이미지를 다시 검사하며 부모의 권한을
넘어서는 서비스 요청을 거절합니다.

시각을 얻을 수 없으면 시계 연산이 `none`을 반환합니다. 경과 시간을
재려면 단조 시계를 쓰세요. 대기 시간은 최대 2,147,483,647밀리초이며
성공 여부는 불리언으로 반환합니다. 시계와 자식 실행에는 네이티브
대상이 필요합니다.

## 결과별로 처리하기

```jihoop
def summary(result : TaskResult) : String =
    match result {
        taskExited(code, taskStreams(out, err)) => showUInt(code as u64) ++ "\n" ++ out ++ err
        taskTimedOut => "timeout"
        taskSignaled(signal) => "signal " ++ showUInt(signal as u64)
        taskError(_) => "could not start or capture the program"
    }
```

* `program`에는 직접 경로를 씁니다. 셸이나 경로 검색을 거치지 않고
  환경 변수도 상속하지 않습니다. 리스트 원소 하나가 인수 하나입니다.
  공백과 빈 인수, UTF-8은 그대로 전달합니다. 경로나 인수에 NUL이
  들어 있으면 요청을 거절합니다.
* 경로와 최대 63개의 인수가 4096바이트짜리 실행 페이지를 공유합니다.
  레코드에 64바이트, 인수마다 16바이트를 쓰며 경로와 각 인수 뒤에
  0바이트 하나가 필요합니다. 호스트에도 같은 제한을 적용합니다.
* `input`은 표준 입력입니다. `""`를 주면 즉시 EOF를 만나며 NUL을
  포함한 입력도 가능합니다. 표준 입력, 출력, 오류는 각각 1 MiB로
  제한합니다. 출력은 종료 후 확인하므로 실행 중에는 임시 공간을 더
  쓸 수 있습니다. 한도를 넘으면 자른 결과를 돌려주지 않고
  `taskError`를 반환합니다.
* 제한 시간은 1 이상 2,147,483,647 이하의 밀리초 값입니다. 종료 코드가
  0이 아니어도 정상 종료는 `taskExited`입니다. 시간 초과 시 자식을
  중단하고 회수합니다. 시작이나 출력 수집에 실패하면 부호 있는 오류
  코드를 받습니다. Jihoox의 권한 거절 코드는 `-13`입니다.
* 데스크톱에서는 신뢰하는 프로그램을 실행하세요. 효과 검사는 부모가
  수행하는 연산을 다룹니다. 자식은 호스트 사용자의 권한으로 실행됩니다.
