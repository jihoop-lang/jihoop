# Apple Silicon에서 Jihoop 사용하기

[English](macos.md) · [전체 타깃](targets.ko.md)

`aarch64-macos` 타깃은 macOS 11 이상에서 실행할 arm64 Mach-O 파일을 만듭니다.
`macos`, `arm64-macos`, `aarch64-apple-darwin`도 같은 타깃을 가리킵니다.
[지원하는 호스트](targets.ko.md) 어디서든 Apple SDK나 외부 링커 없이 실행
파일을 만들 수 있습니다.

## 컴파일러 빌드와 검사

`out/jihoop`이 준비된 저장소 루트에서 실행합니다. 컴파일러는 기존 파일을
덮어쓰지 않으므로 출력 경로에는 새 이름을 지정하세요.

```sh
out/jihoop build selfhost --target aarch64-macos -o out/jihoop-mac
out/jihoop build --target aarch64-macos -o out/hello-mac examples/closure.jhl
out/jihoop build -o out/check-macos -- compiler/common.jhl compiler/macsign.jhl tests/formats/macos_image.jhl
out/check-macos < out/jihoop-mac
out/check-macos < out/hello-mac
```

호스트에서 실행하는 검사기는 Mach-O 로드 명령과 세그먼트 접근 권한,
외부 심볼 테이블을 검사합니다. SHA-256 계산 결과를 알려진 정답과 대조하고
코드 디렉터리에 저장된 각 페이지의 해시를 확인합니다. 서명은 4 KiB 단위로
해시를 계산하며 세그먼트 경계는 Apple Silicon의 16 KiB 메모리 페이지에 맞춥니다.

Apple Silicon Mac에서 같은 소스 트리를 준비하고 아래 명령을 실행하세요.
예제는 `42`를 출력합니다. 같은 소스로 컴파일러를 다시 빌드하면 처음 파일과
바이트 단위로 일치해야 합니다.

```sh
codesign --verify --strict --verbose out/jihoop-mac
codesign --verify --strict --verbose out/hello-mac
otool -L out/jihoop-mac
out/hello-mac
out/jihoop-mac run examples/closure.jhl
out/jihoop-mac build selfhost -o out/jihoop-next
cmp out/jihoop-mac out/jihoop-next
```

각 실행 파일은 메모리에 배치되는 주소와 무관하게 동작합니다. 시스템 로더
`dyld`가 쓰기 가능한 데이터 영역에 `libSystem` 함수 주소를 채웁니다.
코드 페이지는 읽기와 실행만 허용합니다. 컴파일러는 로컬 무결성 확인을 위한
애드혹 서명을 생성합니다. 이 서명에는 개발자 신원이나 Apple 공증이 포함되지
않으며 내려받은 프로그램의 실행 여부는 시스템 보안 정책에 따릅니다.

## 독립 오브젝트 파일 링크하기

[링 버퍼 예제](examples/object_pair.jhl)는 읽기 전용 바이트 범위와 커서
위치를 받습니다. 두 워드로 구성된 결과에는 다음 커서 위치와 현재 커서가
가리키는 바이트가 들어갑니다. 유효하지 않은 위치에서는 바이트 대신 256을
반환합니다.

```sh
out/jihoop object --target aarch64-macos -o out/ring.o -- lib/width.jhl lib/bounded.jhl examples/object_pair.jhl
out/check-macos object < out/ring.o
```

오브젝트는 C 심볼 `jihoop_main`을 내보냅니다. Mach-O 심볼 테이블에서는
`_jihoop_main`으로 보입니다. 미정의 심볼, 로더, 할당기, 재배치 항목이 없고
내부 호출 테이블과 명령어, 리터럴이 한 섹션에 들어갑니다. macOS 명령줄
개발 도구가 설치된 환경에서 다음처럼 C 프로그램과 링크할 수 있습니다.

```sh
clang -arch arm64 -Wl,-dead_strip out/ring.o -x c - -o out/read-ring <<'C'
#include <stdint.h>
struct sample { uint64_t next, value; };
extern struct sample jihoop_main(const unsigned char *, uint64_t, uint64_t);

int main(void) {
    const unsigned char bytes[] = {65, 255};
    struct sample s = jihoop_main(bytes, sizeof bytes, 1);
    struct sample empty = jihoop_main(0, 0, 0);
    return s.next != 0 || s.value != 255 ||
           empty.next != 0 || empty.value != 256;
}
C
out/read-ring
```

진입 함수는 `uint64_t` 인자를 최대 여섯 개 받습니다. 첫 인자가 `Bytes`이면
포인터와 길이에 두 자리를 씁니다. 호출이 끝날 때까지 해당 범위를 읽을 수
있는 상태로 유지하고 내용을 변경하지 마세요. 길이가 0이면 널 포인터도
허용합니다. 반환값은 한 워드 또는 두 워드이며 불리언 필드도 `uint64_t`에
0이나 1로 담습니다. 진입 코드는 스택 프레임과 정렬, 호출받은 함수가 보존할
레지스터를 유지합니다. 플랫폼 전용 레지스터 X18은 사용하지 않습니다.

## 프로세스 동작

일괄 처리 프로그램, 파일 이름을 받는 프로그램, `stream`과 [도구](tool.ko.md)는
같은 런타임 서비스를 사용합니다. 선택적으로 받는 머신 식별값은 `0x100000c`입니다.
도구는 파일과 디렉터리를 다루고, 지정한 바이트 수나 한 줄씩 입력을 읽고,
네이티브 프로그램을 실행할 수 있습니다. 경로나 인자에 공백과 비ASCII 바이트를
사용할 수 있습니다. 중간에 NUL이 들어오면 해당 경로나 인자를 운영체제에
전달하기 전에 상태 코드 2로 종료합니다.

`run`은 `/tmp` 아래에 새 파일을 만들고 완성된 이미지를 기록한 다음 소유자에게
실행 권한을 주고 파일을 닫습니다. `posix_spawn`에 인자 배열과 환경, 표준
스트림을 직접 전달합니다. 부모 프로세스는 임시 파일 이름을 삭제한 뒤 자식이
종료될 때까지 기다립니다. 자식의 종료 코드를 반환하며 시그널로 종료됐다면
시그널 번호에 128을 더해 반환합니다. 시스템 정책 때문에 실행할 수 없다면
실행이 허용된 볼륨에 `build -o NEW`로 파일을 만들어 보세요.
