# C 컴파일

Jihoop에서 C 헤더를 가져오거나 두 언어의 소스를 함께 빌드할 수 있습니다.
C로만 작성한 프로그램도 컴파일할 수 있습니다.
[C 프런트엔드](../../compiler/c/driver.jhp)가 C의 일부 문법을 Jihoop Core로
변환하면 두 언어가 같은 [최적화기](optimization.md)와 백엔드를 거칩니다.
리눅스 x86-64와 AArch64, [Jihoox x86-64](targets.md#x86-64-jihoox), macOS arm64,
Windows x64와 WASI용 소스 빌드를 지원합니다. 리눅스와 Jihoox에서는
ELF 오브젝트와 정적 라이브러리도 쓸 수 있습니다. 이 빌드에는
jihoop과 함께 설치한 라이브러리만 있으면 됩니다.

저장소 최상위 디렉터리에서 `./bootstrap/stage1`를 한 번 실행한 뒤 아래 명령을
따라 해 보세요. 설치한 컴파일러를 쓸 때는 `out/jihoop` 자리에 `jihoop`을 쓰세요.

## C 헤더 가져오기

[플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=c_import#playground)에서
[이 예제](../../examples/c_import.jhp)를 실행해 보세요. `strtol`에 진법으로
`0`을 넘기면 `0x` 접두사를 보고 16진수로 읽습니다. 숫자 뒤에 남은 문자열을
가리키는 포인터는 `rest`에 저장합니다. 출력은 `42 ms`입니다.

```jihoop run
import "stdlib.h" as c
import "stdio.h" { printf }

fn main() -> i64 {
    let text = "0x2a ms"
    var rest: *u8 = null
    let value = c.strtol(text, &rest, 0)
    if rest == text { return 1 }
    printf("%ld%s\n", value, rest)
    0
}
```

컴파일러는 [기본 제공 헤더](../../lib/libjihoop/include/stdlib.h)에서
`strtol` 선언을 읽습니다. 반환 타입인 C의 `long`은 리눅스, Jihoox, macOS에서 `i64`,
Windows와 WASI에서 `i32`입니다. `printf`의 `%ld`는 해당 타깃의 `long`을 받습니다.
`0x2a`를 `0x10`으로 바꾸면 `16 ms`가 출력됩니다.

직접 작성한 헤더도 같은 방법으로 가져옵니다.
[main.jhp](../../examples/c/main.jhp)의 `c.gcd`는
[arithmetic.h](../../examples/c/arithmetic.h)의 선언을 따릅니다.
링크할 때 구현이 들어 있는 [arithmetic.c](../../examples/c/arithmetic.c)를 넘기세요.

```text
import std.io
import "arithmetic.h" as c

fn main() {
    io.print_int(c.gcd(84, 126) as i64)
    io.println("")
}
```

```sh
out/jihoop check examples/c/main.jhp
out/jihoop run examples/c/main.jhp examples/c/arithmetic.c
out/jihoop emit-core examples/c/main.jhp examples/c/arithmetic.c
```

`check`는 선언만 있어도 타입을 검사할 수 있습니다. `run`은 `42`를 출력합니다.
`run`에서 구현 파일을 빼면 함수를 정의하지 않았다는 오류가 납니다.
헤더에 구현까지 들어 있다면 바로 실행할 수 있습니다.
[JSON 예제](../../examples/c/json/main.jhp)는
[jsmn 1.1.0 헤더](https://github.com/zserge/jsmn/blob/v1.1.0/jsmn.h)를
수정 없이 가져옵니다([MIT 라이선스](../../examples/c/json/jsmn.h)).
토큰 32개를 담을 수 있는 배열을 사용해 비어 있지 않은 객체의 첫 번째 값을
출력합니다. 파서에서 부모 토큰을 기록하는 옵션을 켜면 가져온 토큰 타입의
필드 구성도 바뀝니다.

```sh
out/jihoop run examples/c/json/main.jhp -- '{"answer":42}'
out/jihoop run -O3 -DJSMN_PARENT_LINKS examples/c/json/main.jhp -- '{"text":"안녕"}'
```

두 명령은 각각 `42`와 `안녕`을 출력합니다. 가져온 헤더는 매크로 상태를
따로 관리합니다. 같은 파일을 여러 이름으로 가져올 수도 있고,
`pub import "arithmetic.h" { gcd as divisor }`처럼 일부 선언을 골라
[다시 공개](modules.md)할 수도 있습니다. `math`라는 이름으로 등록한
[패키지 의존성](packages.md)의 헤더는 `import "@math/include/double.h" { twice }`처럼
가져오세요. 구현을 별도로 컴파일할 때는
헤더를 가져올 때와 같은 `-I`, `-D`, `-U` 옵션과 타깃을 쓰세요.

## 인터페이스 확인과 편집

`translate-c`는 가져올 수 있는 이름을 Jihoop 모듈로 출력합니다.
주석에서 타깃별 타입과 상숫값을 확인하고 목록에서 이름을 빼거나 바꿀 수 있습니다.
생성한 `pub import`는 컴파일할 때 원본 헤더를 다시 읽으므로 헤더를 함께
보관하세요. `-o`를 쓰면 출력 파일을 기준으로 로컬 헤더의 상대 경로를
계산합니다. 표준 헤더는 짧은 이름을 유지합니다. 표준 출력으로 보낼 때도
헤더 이름만 쓰므로 원본 헤더 옆에 저장하면 됩니다.

```sh
out/jihoop translate-c --target wasm32 stddef.h
out/jihoop translate-c examples/c/arithmetic.h -o out/arithmetic.jhp
out/jihoop check --lib out/arithmetic.jhp
```

| C 선언 | Jihoop에서 보이는 형태 |
| --- | --- |
| `int`, `unsigned int`, `float`, `double` | `i32`, `u32`, `f32`, `f64` |
| `size_t` | 네이티브 타깃은 `u64`, WASI는 `u32` |
| `char *`, `const char *`, `void *` | `*u8`입니다. C에서 `const`로 선언한 데이터는 포인터를 통해 수정하지 마세요. |
| `typedef`, 태그가 있는 구조체와 공용체 | C의 필드 배치를 유지하는 이름 있는 타입입니다. 내부가 공개되지 않은 구조체는 포인터로 넘기세요. |
| 열거 상수와 단순한 정수·문자열 매크로 | `json.JSMN_OBJECT` 같은 상수입니다. 함수형 매크로는 C 코드에서 확장됩니다. |
| `extern` 객체 | 같은 저장 공간을 공유합니다. 상수 객체에 대입하면 오류가 납니다. |
| 함수 원형과 `static inline` 함수 | 타입이 있는 함수입니다. `printf`, `fprintf`, `snprintf`와 `sprintf`는 리터럴 서식 문자열을 넘겨 직접 호출하세요. |

C 선언은 정수의 폭과 타입이 모두 일치해야 합니다. 예를 들어 리눅스에서
`long`과 `long long`은 모두 `i64`로 보이지만, 함수 원형과 정의에 각각
다르게 쓰면 오류가 납니다. `char`와 `unsigned char`도 C에서 서로 다른
타입이며 Jihoop에서는 둘 다 `u8`로 보입니다.

[bridge.h](../../tests/c/bridge.h)와 [bridge.jhp](../../tests/c/bridge.jhp)에서
재귀 구조체, 공용체, 콜백과 배열 길이로 쓰는 정수 매크로를 함께 볼 수 있습니다.
프로그램 어디에서도 C 헤더를 가져오지 않는 경우에는 Jihoop 진입 모듈에서
함께 넘긴 C 소스의 외부 연결 함수를 이름만으로도 호출할 수 있습니다.
헤더를 가져오면 해당 네임스페이스를 쓰거나 이름을 명시적으로 선택하세요.

## C에서 Jihoop 호출하기

C의 함수 원형과 일치하는 `pub fn`을 Jihoop 진입 모듈에 정의할 수 있습니다.
`main`은 두 언어 중 한 곳에 정의하세요. [shop.c](../../examples/c/shop.c)는
상품 정보 `Item`과 할인 콜백을 [quote.jhp](../../examples/c/quote.jhp)에 넘깁니다.
Jihoop 함수는 다시 C 함수를 호출해 상품 이름을 검사한 뒤 할인을 적용합니다.
두 파일 모두 [quote.h](../../examples/c/quote.h)를 읽습니다.

```text
import "quote.h" as c
import "string.h" as text

fn valid(name: *u8) -> bool {
    name != null && text.strlen(name) > 0 && c.valid_name(name) != 0
}

pub fn quote(item: *c.Item, apply: c.Discount) -> f64 {
    if !valid(item.name) { return -1.0 }
    apply((item.count as f64) * (item.price as f64))
}
```

```sh
out/jihoop run examples/c/shop.c examples/c/quote.jhp
out/jihoop build --target wasm32 examples/c/shop.c examples/c/quote.jhp -o out/shop.wasm
node scripts/wasi.cjs out/shop.wasm
```

두 실행 결과 모두 `Tea: 42.00`입니다. 소스를 함께 컴파일하면 C 함수 포인터는
Jihoop의 `fn` 호출 규약을 따릅니다. 리눅스와 Jihoox에서 오브젝트를 만들거나 `.o`, `.a`를
링크할 때는 가져온 함수 포인터의 타입이 [`cfn`](targets.md#리눅스에서-c-호출하기)이
됩니다. 이때 Jihoop 함수를 넘기려면 `c_callback(read)`처럼 쓰세요.
예제는 `c.Discount`라는 타입 이름을 써서 두 방식 모두로 콜백을 받습니다.

## 정적 라이브러리 만들고 링크하기

리눅스와 Jihoox용 `build -c`는 Jihoop 진입 모듈에 정의한 제네릭이 아닌 공개 함수를
내보냅니다. `cc -c`는 C 파일 하나를 컴파일합니다. 두 명령 모두 시동 코드가
없는 위치 독립적인 ELF64 오브젝트를 만듭니다. 네이티브 C ABI 경계에서는
스칼라와 포인터를 쓰고 구조체는 포인터로 넘기세요.

```sh
out/jihoop build -c -O3 examples/c/quote.jhp -o out/quote.o
out/jihoop ar rcs out/libquote.a out/quote.o
out/jihoop ar t out/libquote.a
out/jihoop run examples/c/shop.c -Lout -lquote
out/jihoop cc -c examples/c/arithmetic.c -o out/gcd.o
out/jihoop run examples/c/main.jhp out/gcd.o
```

위 명령은 `quote.o`를 나열하고 `Tea: 42.00`과 `42`를 출력합니다.
`ar rcs`는 같은 입력에서 같은 바이트가 나오는 색인 있는 아카이브를 만듭니다.
파일 이름이 같으면 기존 멤버를 교체합니다. 아카이브 하나에는 같은 타깃의
오브젝트를 넣으세요. 링커는 심벌을 해결하는 데 필요한 멤버를 불러옵니다.
아카이브 경로를 직접 넘기거나 `-L DIR -l NAME`으로 지정한 디렉터리에서
순서대로 `libNAME.a`를 찾을 수 있습니다.

호스트의 C 라이브러리를 쓰고 싶다면 시스템 C 드라이버로도 이 오브젝트나
아카이브를 링크할 수 있습니다. 아래 예제에는 호스트의 `cc`가 필요합니다.

```sh
cc examples/c/shop.c out/libquote.a -o out/host-shop
out/host-shop
```

다른 컴파일러가 만든 호환 오브젝트를 jihoop에 넘길 수도 있습니다.
[내장 링커](../../compiler/tinyasm/link.jhp)는 x86-64와 AArch64에서
리틀 엔디언 ELF64 재배치 형식의 일부를 지원합니다. 시동 코드와 기본 C 함수를
제공하며 시스템 라이브러리를 자동으로 검색하지 않습니다. 리눅스에서 기존
공유 라이브러리를 열려면 [std.ffi](targets.md#리눅스에서-c-호출하기)를 쓰세요.
[macOS와 Windows](targets.md#macos와-windows)에서도 같은 API로 시스템
라이브러리나 DLL을 불러올 수 있습니다.

## C 프로그램만 컴파일하기

아래 코드를 `hello.c`로 저장하거나 [저장소의 예제](../../examples/c/hello.c)를 사용하세요.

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
네이티브 `run`은 `--` 뒤의 인자를 프로그램에 넘기고 종료 상태를 그대로
반환합니다. 여러 `.c` 파일을 한 명령에 넘겨도 매크로와 파일 범위의
`static` 이름은 파일마다 독립적입니다. C 파일만 빌드하면 프로젝트 매니페스트를
읽지 않습니다.

## 타입에 따라 식 고르기

C11의 `_Generic`으로 호출할 함수를 고를 수 있습니다. 다음 코드를
`scale.c`로 저장하고 `out/jihoop run scale.c`를 실행하면 `42 2.5`를
출력하고 종료 코드 0을 반환합니다.

```c
#include <stdio.h>

static int twice(int x) { return 2 * x; }
static double twice_real(double x) { return 2.0 * x; }
#define SCALE(x) _Generic((x), double: twice_real, default: twice)(x)

int main(void) {
    int n = 21;
    printf("%d %.1f\n", SCALE(n++), SCALE(1.25));
    return n == 22 ? 0 : 1;
}
```

첫 번째 식은 타입만 확인하고 실행하지 않습니다. `n`은 `twice`의 인자를
계산할 때 한 번만 증가합니다. 배열과 함수는 포인터로 변환됩니다.
최상위 `const`는 제거하지만 포인터가 가리키는 타입의 한정자는 유지합니다.
예를 들어 `const char text[]`는 `const char *`와 일치합니다. `short`
변수는 `int`로 승격하지 않고 `short`로 판별합니다.

각 항목에는 서로 다른 완전한 객체 타입을 쓰세요. `default`는 어느 위치에나
한 번 쓸 수 있습니다. 컴파일러는 모든 식을 검사하고 선택한 식의 코드만
생성합니다. [선택한 변수에 대입하거나 배열 크기를 확인하는
예제](../../tests/c/generic.c)도 살펴보세요.

## 옵션과 프로젝트

| 옵션 | 동작 |
| --- | --- |
| `-o FILE` | 출력 경로를 정합니다. `cc`의 기본값은 Windows에서 `a.exe`, 그 외 타깃에서 `a.out`입니다. `cc -c src/math.c`는 `math.o`를 만듭니다. |
| `--target ARCH` | `x86_64`, `aarch64`, `jihoox`, `macos`, `windows`, `wasm32` 중에서 고릅니다. 기본값은 컴파일러의 호스트입니다. |
| `-O0`, `-O3` | 기본 빌드에서는 이름이 있는 변수의 프레임 위치를 유지합니다. `-O3`에서는 Core도 최적화합니다. |
| `-g` | [리눅스와 Jihoox 실행 파일](compiler.md#리눅스-실행-파일-디버깅)이나 [WASI 모듈](compiler.md#wasi-모듈-디버깅)에 함수 이름과 소스 줄 정보를 추가합니다. `-O0`에서는 호환 디버거로 이름이 있는 매개변수와 자동 변수도 확인할 수 있습니다. |
| `-I DIR` | 헤더 검색 경로를 추가합니다. 큰따옴표로 감싼 헤더는 로컬 디렉터리 다음, 기본 제공 헤더보다 먼저 찾습니다. |
| `-D NAME`, `-D NAME=VALUE`, `-U NAME` | 명령줄 순서에 따라 매크로를 정의하거나 지웁니다. 이름만 정의하면 `1`로 확장됩니다. |
| `-std=c99`, `-std=c11`, `-std=c17` | `__STDC_VERSION__` 등 기능 매크로를 설정합니다. 기본값은 C11이고 세 옵션에서 지원하는 문법은 같습니다. |
| `cc -E` | `.c`나 `.h` 파일 하나를 전처리한 결과를 출력합니다. `-o`를 쓰면 파일에 저장합니다. |
| `cc -fsyntax-only` | `main`이나 외부 심벌의 정의가 없어도 선언과 본문을 검사합니다. |
| `-c`, `-fPIC` | 리눅스와 Jihoox용 오브젝트를 만듭니다. 기본으로 위치 독립 코드를 생성합니다. |
| `--project` | 명시적으로 지정한 C 입력과 매니페스트의 Jihoop 진입점을 함께 사용합니다. |

`--target jihoox`에서 전처리기는 `__jihoox__`, `__x86_64__`, `__LP64__`를
정의합니다. `__linux__`는 정의하지 않습니다.

`-Iinclude`와 `-DCOUNT=4`처럼 붙여 써도 됩니다. 큰따옴표로 감싼 헤더와
Jihoop에서 가져오는 헤더는 먼저 소스 파일 옆에서 찾습니다. 꺾쇠괄호로 감싼
헤더는 `-I` 디렉터리부터 찾습니다. 두 방법 모두 마지막으로
[기본 제공 헤더](../../lib/libjihoop/include/)를 찾습니다.
저장소 최상위 디렉터리에서 다음 명령으로 전처리 결과를 확인하고
[혼합 프로젝트](../../examples/c/build.jhp)를 실행할 수 있습니다.

```sh
out/jihoop cc -E examples/c/arithmetic.c
out/jihoop cc -fsyntax-only examples/c/arithmetic.c
(cd examples/c && ../../out/jihoop build --project -O3 arithmetic.c)
examples/c/out/gcd
out/jihoop -C examples/c build shop
```

## 부트스트랩 변환기 빌드하기

리눅스에서 [jihoop-boot](https://github.com/jihoop-lang/jihoop-boot)를 이
저장소 옆에 두면 원본 C 파일을 한 번에 빌드하고 Jihoop 컴파일러 소스를
C로 변환할 수 있습니다.

```sh
out/jihoop cc -std=c11 -O3 ../jihoop-boot/src/*.c -o out/jihoop-boot
out/jihoop-boot compiler/main.jhp > out/compiler.c
out/jihoop test cc-boot/translator
```

선택 테스트는 시스템 C 컴파일러로도 변환기를 빌드하고 두 변환기가 생성한
C 코드의 모든 바이트를 비교합니다. 이 테스트는 C 호환성을 확인합니다.
[독립적인 시드 검증](bootstrap.md#독립적으로-시드-비교하기)에서는 첫 빌드에
Jihoop이 개입하지 않도록 신뢰할 수 있는 시스템 컴파일러와 검증 대상에
맞는 소스로 검증 스크립트를 직접 실행하세요.

## 가변 인자 함수와 스트림

소스 빌드에서는 `<stdarg.h>`를 포함하고 고정 매개변수를 하나 이상 쓴 뒤
`...`를 붙여 가변 인자 함수를 정의할 수 있습니다. `va_start`에는 마지막
고정 매개변수를 넘기세요. `va_arg`로 읽을 때는 승격된 스칼라 타입을
호출자가 넘긴 값에 맞춰야 합니다. 폭이 작은 정수는 `int`, `float`는
`double`로 읽으세요. 두 번 읽으려면 `va_copy`로 복사하고 각 목록마다
`va_end`를 호출합니다. [예제](../../tests/c/variadic.c)는 `vsnprintf`로
출력 길이를 구하고 인자 목록을 스트림에 전달합니다.
`out/jihoop run tests/c/variadic.c`는 `42 2.5 text`를 출력하고 42로 종료합니다.

기본 런타임의 `vprintf`, `vfprintf`, `vsnprintf`는 실행 중에 정해진 서식
문자열도 받습니다. `printf` 계열을 직접 호출할 때는 리터럴 서식이 필요합니다.
사용자 정의 가변 인자 함수와 `va_list`는 승격된 인자를 Core 워드에 담으므로
네이티브 오브젝트를 섞지 않은 소스 빌드에서만 지원합니다. `-c`로 컴파일하면
외부 가변 인자 함수의 원형에는 플랫폼 ABI를 적용합니다.

네이티브 타깃의 [파일 스트림](../../tests/c/streams.c)은 `fopen`, `freopen`, `fclose`,
`fread`, `fwrite`, `fseek`, `ftell`, `rewind`를 지원합니다. 기존 파일을 덮어쓰지
않으려면 `wx` 모드를 사용하세요. 출력은 버퍼를 쓰지 않습니다. `ferror`와
`feof`로 상태를 확인하고 `clearerr`로 초기화합니다. 리눅스와 macOS에서는
`realpath(path, NULL)`을 지원합니다. 리눅스에서는 `/proc/self/fd`를 사용합니다. 반환된 버퍼는
호출자가 `free`로 해제하세요.

리눅스와 macOS에서는 [`open_memstream(&data, &n)`](../../tests/c/memstream.c)으로
메모리에 쓰는 스트림을 엽니다. `fprintf`, `vfprintf`, `fputc`, `fwrite`를
섞어 쓰거나 이전 위치로 돌아가 값을 고칠 수 있습니다. 끝을 넘어 이동하면
빈 곳을 0으로 채웁니다. `fflush`나 `fclose` 후 `data`에서 앞의 `n`바이트를
읽으세요. 다시 쓰면 버퍼 주소가 바뀔 수 있습니다. 스트림 끝에 덧붙이는
0은 내용에 포함되지 않습니다. 스트림을 닫고 결과를 다 쓰면 `free(data)`로
해제하세요. 기본 할당기에서는 끝의 0까지 합쳐 1 GiB가 한도입니다.
독립 부트스트랩 변환기도 이 API를 이용해 함수 본문보다 선언을 먼저 출력합니다.

## 언어와 라이브러리의 범위

- 전처리기는 헤더 포함, `#pragma once`, 조건부 지시문, `#error`,
  객체형·함수형 매크로, `__VA_ARGS__`, `#`와 `##`를 지원합니다.
  [매크로](../../tests/c/macros.c)에서 `0x`와 `2A`를 붙여 `0x2A`를 만들 수
  있습니다. `cc -E`나 문자열 변환에서는 숫자 조각의 원래 표기를 유지합니다.
  `0xE + 28`을 쓸 때는 `+` 앞에 공백을 넣으세요. 공백이 없으면 전처리기가
  `0xE+28`을 토큰 하나로 읽습니다.
  `__FILE__`, `__LINE__`, `__JIHOOP__`, `__SIZEOF_POINTER__`와
  `__aarch64__`, `__wasm32__` 같은 타깃 매크로를 쓸 수 있습니다.
- 기본 `char`는 부호가 없습니다. `short`, `int`, `long long`은 각각 16, 32,
  64비트입니다. 리눅스, Jihoox, macOS는 LP64를 씁니다. Windows x64는 LLP64로
  `long`은 32비트, 포인터와 `size_t`는 64비트입니다. WASI에서 셋 모두
  32비트입니다. 크기는 `__SIZEOF_LONG__`과 `__SIZEOF_POINTER__`로 확인할 수
  있습니다. macOS에서는 `__APPLE__`과 `__MACH__`, Windows에서는 `_WIN32`와
  `_WIN64`가 정의됩니다.
  고정 배열, [지정 초기화](../../tests/c/initialize.c),
  [복합 리터럴](../../tests/c/compound.c), `goto`, `switch`, `sizeof`,
  `_Alignof`와 `_Static_assert`를 지원합니다.
- [16진 부동소수점 상수](../../tests/c/hex_float.c)는 2의 거듭제곱을 씁니다.
  예를 들어 `0x1.5p5`는 1.3125에 2⁵를 곱한 42입니다. 기본 타입은 `double`이고
  끝에 `f`나 `F`를 붙이면 곧바로 `float` 정밀도로 반올림합니다. 두 타입 모두
  비정규화 수를 포함해 가장 가까운 값으로 반올림하며, 정확히 중간이면
  마지막 비트가 0인 값을 택합니다.
- [런타임](../../lib/libjihoop/c.jhp)은 버퍼 없는 입출력, 메모리와 문자열 연산,
  ASCII 문자 분류, 정수 변환과 단언을 제공합니다. 정수 변환 범위를 넘으면
  경곗값을 반환하고 `errno`를 `ERANGE`로 설정합니다. 같은 프로세스의 번역
  단위는 `errno`와 스트림 상태를 공유합니다. C 소스만 빌드할 때 1024바이트
  이하의 할당은 64 KiB 매핑을 공유합니다. 한 번에 최대 1 GiB를 요청할 수
  있습니다.
- Jihoop에서 [서식 출력 함수](../../tests/c/print.jhp)를 호출하거나 기본 런타임을
  쓰는 C 소스를 컴파일하면 리터럴 서식 문자열을 기준으로 인자를 검사합니다.
  `%%`, `%c`, `%s`, `%p`, `%d`, `%i`, `%u`, `%o`, `%x`,
  `%X`, `%f`, `%e`, `%g`와 실수 변환의 대문자 표기를 쓸 수 있습니다.
  실수 정밀도는 최대 64입니다. 플래그, 폭과 정밀도는
  [format.c](../../tests/c/format.c)를 참고하세요. `i32`에는 `%d`, `i64`에는
  `%lld`, `size_t`에는 `%zu`를 쓰세요. 오브젝트로 컴파일할 때
  외부 가변 인자 함수 호출에는 기본 인자 승격을 적용합니다.
- C 지원은 실험 단계입니다. 가변 길이 배열, 비트 필드, 인라인 어셈블리와
  가변 인자 함수 포인터는 지원하지 않습니다. 네이티브 링크에서는 TLS,
  생성자, 얇은 아카이브와 공유 오브젝트를 지원하지 않습니다. C 포인터 연산과
  메모리 접근은 검사하지 않습니다. C 입력과 함께 검증 옵션이나 증분 검사를
  사용할 수 없습니다.
