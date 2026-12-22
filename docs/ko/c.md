# C 컴파일

`jihoop cc`는 C의 일부 기능을 지원하는 실험적인 컴파일러입니다.
[C 프런트엔드](../../compiler/c/driver.jhp)가 소스를 Jihoop Core로 변환하면
두 언어가 같은 최적화기와 백엔드를 거쳐 리눅스와 WASI용 프로그램이 됩니다.
`PATH`가 비어 있어도 jihoop과 함께 설치한 라이브러리만으로 컴파일할 수 있습니다.

## 빌드와 실행

저장소에서 `jbuild build`를 한 번 실행하세요. 설치한 컴파일러를 쓰면
`out/jihoop` 자리에 `jihoop`을 쓰세요. 아래 코드를 `hello.c`로 저장하거나
[저장소의 예제](../../examples/c/hello.c)를 그대로 사용하세요.

```c
#include <stdio.h>

int main(int argc, char **argv) {
    const char *name = argc > 1 ? argv[1] : "world";
    printf("Hello, %s!\n", name);
    return 0;
}
```

```sh
out/jihoop cc examples/c/hello.c -o out/hello-c
out/hello-c Jihoop
out/jihoop run examples/c/hello.c -- Jihoop
out/jihoop cc -O3 --target wasm32 examples/c/hello.c -o out/hello-c.wasm
node scripts/wasi.cjs out/hello-c.wasm Jihoop
```

세 프로그램 모두 `Hello, Jihoop!`을 출력합니다. 인자가 필요 없으면
`int main(void)`를 쓰세요. `main`이 끝까지 도달하면 0을 반환합니다.
네이티브 리눅스에서 `run`은 `--` 뒤의 인자를 프로그램으로 넘기고
프로그램의 종료 상태를 그대로 반환합니다.

| 옵션 | 동작 |
| --- | --- |
| `-o FILE` | 실행 파일이나 Wasm 모듈을 씁니다. `cc`의 기본 출력 경로는 `a.out`입니다. |
| `--target ARCH` | `x86_64`, `aarch64`, `wasm32` 중에서 고릅니다. 기본값은 컴파일러의 호스트입니다. |
| `-O0`, `-O3` | 기본 빌드에서는 최적화를 생략하고 `-O3`에서는 [공용 최적화기](optimization.md)를 씁니다. |
| `-I DIR` | 헤더 디렉터리를 추가합니다. 여러 번 지정하면 해당 순서로 검색합니다. |
| `-D NAME`, `-D NAME=VALUE` | 각 C 파일에서 매크로를 정의합니다. 이름만 쓰면 `1`로 확장됩니다. |
| `-U NAME` | 매크로 정의를 지웁니다. 정의와 해제는 명령줄에 나타난 순서대로 적용합니다. |
| `-fsyntax-only` | `main`이나 외부 심벌의 정의가 없어도 선언과 본문을 검사합니다. |
| `-c` | C 파일 하나를 위치 독립적인 리눅스 ELF64 오브젝트로 컴파일합니다. |

`-Iinclude`와 `-DCOUNT=4`처럼 붙여 써도 됩니다. C 파일만 빌드할 때는
프로젝트 매니페스트를 읽지 않습니다. `build`, `check`, `run`과 `emit-core`도
C 파일을 받습니다. `build`에 소스를 직접 지정할 때는 `-o`를 함께 쓰세요.
`check`로 C 라이브러리를 검사하고 `emit-core`로 완성된 프로그램의
중간 명령어를 볼 수 있습니다.

## 소스 파일 사이에서 함수 공유하기

모든 `.c` 파일을 한 명령에 넘기세요. 매크로와 파일 범위의 `static` 이름은
파일마다 독립적입니다. 함수 원형과 `extern` 선언은 공용 헤더에 두세요.
큰따옴표로 감싼 헤더는 먼저 포함하는 파일의 디렉터리에서 찾습니다.
큰따옴표와 꺾쇠괄호 모두 `-I` 디렉터리들을 거쳐
[기본 제공 헤더](../../lib/libjihoop/include/)를 찾습니다. 호스트의 시스템
디렉터리는 자동으로 추가하지 않습니다.

`.jhp` 진입 파일 하나를 지정하면 외부 연결을 갖는 C 함수를 이름으로 호출할 수
있습니다. 컴파일러가 C 시그니처에 맞게 호출했는지 검사합니다. 이 예제에서는
[arithmetic.c](../../examples/c/arithmetic.c)가 `int gcd(int, int)`를
정의하고 [main.jhp](../../examples/c/main.jhp)가 `i32` 결과를 `i64`로
변환해 출력합니다.

```text
import std.io

fn main() {
    io.print_int(gcd(84, 126) as i64)
    io.println("")
}
```

```sh
out/jihoop cc -fsyntax-only examples/c/arithmetic.c
out/jihoop run examples/c/main.jhp examples/c/arithmetic.c
out/jihoop emit-core examples/c/main.jhp examples/c/arithmetic.c
```

실행 결과는 `42`입니다. 진입 모듈에서만 C 함수를 볼 수 있습니다.
이 경계에서 `char *`, `const char *`와 `void *`는 `*u8`로 보입니다.
Jihoop 포인터는 가리키는 타입의 `const` 한정자를 보존하지 않으므로
C 함수가 반환한 읽기 전용 데이터를 수정하지 마세요. C 코드 안에서는
`const`를 계속 검사합니다.
함께 컴파일한 소스는 Jihoop의 내부 호출 규약을 사용합니다. 리눅스에서
기존 공유 라이브러리를 호출할 때는 [std.ffi](targets.md#리눅스에서-c-호출하기)를
쓰세요.

## 다른 C 빌드에서 오브젝트 사용하기

`jihoop cc -c`는 `x86_64`와 `aarch64`에서 재배치 가능한 오브젝트 파일을 만듭니다.
`-o`를 생략하면 `src/math.c`의 결과가 현재 디렉터리의 `math.o`에 저장됩니다.
기본으로 위치 독립 코드를 생성하며 `-fPIC`도 받습니다. 호스트의 C 라이브러리와
함께 쓰려면 jihoop으로 컴파일하고 시스템 C 드라이버로 링크하세요.

```sh
out/jihoop cc -c -O3 examples/c/hello.c -o out/hello-c.o
cc out/hello-c.o -o out/linked-c
out/linked-c Jihoop
```

이 프로그램도 `Hello, Jihoop!`을 출력합니다. 오브젝트가 `main`을 정의하고
`printf`를 참조합니다. 시동 코드와 라이브러리 함수는 마지막 링크 단계에서
연결됩니다. 외부 함수와 함수 포인터에는 플랫폼의 C 호출 규약을 씁니다.
이 경계에서는 스칼라와 포인터를 쓰고 구조체는 포인터로 넘기세요. 가변 인자
원형으로 선언한 외부 함수를 호출할 때는 기본 인자 승격을 적용합니다.

`jbuild test cc-objects/native cc-objects/shared`로 네이티브 링크와 콜백을
검사합니다. `jbuild test cc-objects/aarch64`에는 AArch64용 GNU 어셈블러와
링커(`AARCH64_AS`와 `AARCH64_LD`)가 필요하며 다른 호스트에서는 QEMU도 필요합니다.

## 언어와 라이브러리

- 전처리기는 `#include`, `#pragma once`, 객체형·함수형 매크로, `#undef`,
  `#if` 계열 지시문, `defined`와 `#error`를 지원합니다. `__FILE__`과
  `__LINE__`은 사용한 위치에서 확장됩니다. `__JIHOOP__`와 `__SIZEOF_POINTER__`를
  정의하고 타깃에 따라 `__wasm32__` 또는 `__linux__`와 `__x86_64__`나
  `__aarch64__`를 정의합니다.
- 기본 `char`는 부호가 없습니다. `short`, `int`, `long long`은 각각 16, 32,
  64비트입니다. `long`과 포인터는 리눅스에서 64비트, WASI에서 32비트입니다.
  `float`와 `double`은 각각 32, 64비트입니다.
- 고정 배열, 포인터, `struct`, `union`, `enum`, `typedef`, 함수 포인터,
  재귀, 전역 변수, 블록 안의 정적 변수와 `int a[] = {[2] = 42};` 같은
  [지정 초기화](../../tests/c/initialize.c)를 쓸 수 있습니다.
  반복문, `switch`, 단락 평가 연산자, `sizeof`, `_Alignof`와 `_Static_assert`도 지원합니다.
- `stdbool.h`, `stddef.h`, `stdint.h`, `limits.h`와 `inttypes.h`는 자주 쓰는
  타입과 매크로를 제공합니다. `stdio.h`, `string.h`와 `stdlib.h`는
  [버퍼 없는 입출력, 바이트 연산과 메모리 할당](../../lib/libjihoop/c.jhp)을
  제공합니다. 할당마다 별도의 메모리 매핑을 쓰며 한 번에 최대 1 GiB를 요청할 수 있습니다.
- 내장 `printf`는 리터럴 서식 문자열을 컴파일할 때 검사합니다. `%%`, `%s`, `%c`,
  `%d`, `%i`, `%u`, `%o`, `%x`와 `%X`를 지원합니다. 정수에는 `l`, `ll` 또는
  `z`도 쓸 수 있습니다. 각 변환에 맞는 승격 타입의 인자를 넘기세요.

## 제약

현재는 작은 프로그램을 소스에서 빌드하는 용도입니다. 기본 헤더는 C 라이브러리의
일부만 제공합니다. 가변 길이 배열, 비트 필드, 사용자 정의 가변 인자 함수, 매크로
토큰 결합과 문자열화, 어셈블리는 지원하지 않습니다. `.o` 파일을 생성할 수 있지만
`.o`와 `.a` 파일을 입력으로 받지는 않습니다. C 포인터 연산과 메모리 접근은
검사하지 않습니다. C 파일을 입력하면 jihoop의 검증 옵션과 증분 검사를
사용할 수 없습니다.
