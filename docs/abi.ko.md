# C와 C++에서 Jihoop 함수 호출하기

[English](abi.md) · [타깃](targets.ko.md) · [스택 한도](stack.ko.md) · [링크 테스트](../tests/formats/README.md)

[전등 예제](../examples/kernel/lamp.jhl)를 프로그램으로 실행하거나 커널로
부팅할 수 있습니다. 같은 소스에서 `light`와 `sample`만 골라 C에서 호출해
봅시다. 각 오브젝트는 필요한 함수와 상수를 포함합니다. Jihoop 런타임,
힙, 시작 코드, 전역 초기화가 필요 없습니다.

## 함수 두 개 연결하기

[컴파일러를 빌드](bootstrap.ko.md)한 뒤 저장소 루트에서 실행하세요.
호스트의 C 컴파일러로 호출 코드를 두 오브젝트와 연결합니다.

```sh
work=$(mktemp -d out/lamp.XXXXXXXX)
for name in light sample; do
    out/jihoop object --entry "$name" -o "$work/$name.o" examples/kernel/lamp.jhl
    out/jihoop header --entry "$name" -o "$work/$name.h" examples/kernel/lamp.jhl
done
cat >"$work/use.c" <<'C'
#include "light.h"
#include "sample.h"
#include <stdio.h>

int main(void) {
    const unsigned char buttons[] = {'1', '0', '1'};
    if (jihoop_light(1, 1, 1) != 1) return 1;
    uint64_t state = 0;
    for (;;) {
        struct JhlPair_jihoop_sample step =
            jihoop_sample(buttons, sizeof buttons, state);
        if (step.second == 256) return 0;
        if (step.second > 255 || putchar((int)step.second) == EOF) return 2;
        state = step.first;
    }
}
C
cc -std=c11 -O2 "$work/use.c" "$work/light.o" "$work/sample.o" -o "$work/use"
"$work/use"
```

`##.`과 줄바꿈이 출력됩니다. `printf 101 | out/jihoop run --entry replay
examples/kernel/lamp.jhl`과 같은 결과입니다. 첫째 필드는 다음 상태이고
둘째 필드는 출력할 값입니다. `256`은 이 작업의 종료를 뜻합니다.

## 호출 규칙

- 기본 함수는 `main`이고 C 심볼은 `jihoop_main`입니다. `--entry 이름`을
  지정하면 `jihoop_이름`이 됩니다. 모듈 접두사를 생략한 이름이 고유해야
  합니다. 심볼마다 한 번씩만 링크하세요. Mach-O 오브젝트에서는 관례에
  따라 맨 앞에 밑줄을 하나 더 붙입니다.
- `header`도 선택한 타깃에서 오브젝트를 실제로 만들 수 있는지 검사합니다.
  같은 소스, 옵션과 `--target`으로 두 파일을 만드세요. 코드 생성에 성공한
  경우에만 헤더가 출력됩니다.
- `U64` 또는 `Bool` 인자는 최대 여섯 개입니다. 첫 인자가 `Bytes`라면
  그 뒤에 최대 네 워드를 받습니다. C에서 한 워드는 `uint64_t`입니다.
  불리언은 0이면 거짓이고 나머지는 참입니다. 어댑터가 참을 1로 바꿉니다.
- `Bytes`는 `const unsigned char *`와 `uint64_t` 바이트 수입니다. 함수를
  호출하는 동안 이 범위가 읽기 가능하고 바뀌지 않도록 유지하세요. 널 포인터는
  바이트 수가 0일 때만 허용합니다.
- 결과는 한 워드 또는 두 워드짜리 레코드입니다. 헤더의 `first`와 `second`는
  레코드의 선언 순서입니다. 불리언 결과는 0 또는 1입니다. 호출 코드는
  타깃의 기본 C 호출 규약과 구조체 배치를 사용해야 합니다. 헤더는 C++에서도
  C 링크 규약을 유지합니다.
- [자원 검사](stack.ko.md)는 호출하는 내부 함수들을 포함하며 외부 어댑터는
  제외합니다. 힙을 쓰지 않는 함수도 호출 깊이에 따라 스택을 많이 쓸 수
  있습니다. 상한을 보장하려면 `verify`에 스택 한도를 지정하세요.
