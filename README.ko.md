# Jihoop 0.35.0

> 복구 릴리스 계열: [설계·호환성·검증 안내](RECOVERY.ko.md). 기존 `.jhp` 언어를 지원합니다. 순수 함수형 Lambda 연구는 [jihoop-lambda](https://github.com/jihoop-lang/jihoop-lambda)에서 별도로 보존합니다.

[English](README.md) · [첫 프로그램과 증명](docs/ko/start.md) · [사용 설명서](docs/ko/README.md) · [릴리스 노트](docs/ko/releases.md) · [기여 안내](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.ko.md)

Jihoop에서는 프로그램을 작성하고 그 프로그램의 성질을 같은 파일에서 증명할 수 있습니다.
Linux, macOS, Windows, [Jihoox](docs/ko/targets.md#x86-64-jihoox)용 실행 파일과
[x86-64 UEFI 애플리케이션](docs/ko/targets.md#x86-64-uefi),
WASI용 WebAssembly를 만듭니다.

기본 설정에서는 컴파일러가 배열과 슬라이스의 범위, 뷰를 만들 때 필요한
포인터 조건과 정수 나눗셈의 안전성을 컴파일할 때 증명합니다.
[인덱스 예제](docs/ko/safety.md#컴파일할-때-범위-증명하기)에서 입력이 범위를
벗어날 때 프로그램이 어떻게 처리할지 정하는 방법을 살펴보세요.

함수 계약, `verified module`, 컴파일러 옵션이나 [프로젝트 선언](docs/ko/project.md)으로
[증명을 요구할 범위](docs/ko/safety.md)를 정할 수 있습니다. 컴파일러를 빌드한 뒤
`out/jihoop check --verified --explain examples/manual_memory.jhp`를 실행해 보세요.

[콜백에서 증명 재사용까지](docs/ko/verified-workflows.md)에서는
`xs |> count(fn x => x > limit)`에서 출발해 순차 탐색을 이진 탐색으로
바꾼 뒤에도 호출자가 쓰던 인덱스의 범위 증명을 유지하는 방법을 다룹니다.

## 시작하기

[브라우저 실습](https://jihoop-lang.github.io/jihoop/?lang=ko#learn)에서 코드를 한 줄씩 고치며
첫 증명을 완성해 보세요. 실습을 마치면 [도전 문제 여섯 개](https://jihoop-lang.github.io/jihoop/?lang=ko#challenges)를 풀어 보세요.

x86-64 또는 AArch64 Linux에서는 이 저장소에서 다음 명령으로
[컴파일러를 빌드](docs/ko/bootstrap.md)하고 실습을 시작할 수 있습니다.

```sh
./bootstrap/stage1
out/jihoop learn --ko
```

실습 중에는 `:hint`로 힌트를 보고 `:quit`으로 나갈 수 있습니다.
도전 문제는 `out/jihoop learn --ko challenge`로 시작하세요.
자유롭게 실험하려면 `out/jihoop repl --ko`에서 `6 * 7`을 입력해 보세요.

[나눗셈](docs/ko/safety.md#정수-나눗셈의-안전성-증명하기)에서 나누는 수를 바꿔 보세요. 아래 명령은
`Some(14) None`을 출력합니다. 0으로 나누려 하면 `None`을 돌려주므로
프로그램에서 이 경우를 따로 처리할 수 있습니다.

```sh
out/jihoop -e 'import std.number { checked_div }
println(checked_div(42, 3), checked_div(42, 0))'
```

컴파일 오류가 나면 `out/jihoop fix --ko hello.jhp`로
[수정 제안을 미리 보세요](docs/ko/compiler.md#수정-제안-미리-보고-적용하기).
패치를 확인한 다음 `out/jihoop fix --write hello.jhp`를 쓰면 검사를 통과한
코드를 저장합니다. 편집기에서 [오류 모두 수정](docs/ko/compiler.md#현재-파일의-오류-모두-수정)을
선택하면 저장 전인 파일을 검사해 변경 사항을 한 번에 제안합니다.

Jihoox용 사용자 프로그램은
`out/jihoop build --target jihoox examples/hello.jhp -o out/hello.jihoox`로 빌드하세요.
Jihoop 0.35.0은 0.29.0에서 도입한 JX64 실행 파일 형식을 유지합니다. 기존 `v0.28.0` 태그의 소스는
Jihoox용 ELF를 만듭니다. `./bootstrap/stage1`으로 컴파일러를 빌드하고
같은 소스 버전의 라이브러리를 쓰세요. `fn main(args: []str)`은 프로그램
이름 뒤에 오는 인수를 받습니다.
Jihoox 프롬프트에서 `kernel.inspect("/bin/jihoop").format`으로 실행 파일
형식을 확인해 보세요. [프로그램 검사와 작업 실행](docs/ko/targets.md#프로그램-검사와-작업-실행)에서
백그라운드 작업을 다루는 방법도 볼 수 있습니다.

## x86-64 UEFI 부팅

[펌웨어 예제](examples/native/uefi.jhp)를 빌드하고
[QEMU와 OVMF로 부팅](docs/ko/targets.md#x86-64-uefi)해 보세요.

```sh
mkdir -p out/uefi/esp/EFI/BOOT
out/jihoop build --target x86_64-uefi -O3 examples/native/uefi.jhp -o out/uefi/esp/EFI/BOOT/BOOTX64.EFI
```

예제는 펌웨어 콘솔에 인사를 출력한 뒤 반환합니다. `out/jihoop test uefi_boot/handoff`는
QEMU와 OVMF에서 메모리 맵을 읽고 부트 서비스를 종료하는 과정까지 검사합니다.

## 프로그램과 증명

스위치를 두 번 누르면 처음 상태로 돌아옵니다. 다음 코드를
[예제 파일](examples/learn/switch.jhp)에서 실행해 보세요.

```jihoop
def flip(on) = !on

theorem twice(on) -> flip(flip(on)) == on by decide

let light = true
println(light, flip(light), flip(flip(light)))
```

`out/jihoop run examples/learn/switch.jhp`를 실행하면 `true false true`가 나옵니다.
`twice`는 불이 꺼진 상태에서 시작해도 같은 성질이 성립함을 증명합니다.
`decide`를 `?`로 바꾸면 증명할 목표를 볼 수 있습니다.

[`Fin`과 `Vec`으로 인덱스 범위를 검사](docs/ko/safety.md#호출할-때-인덱스-검사하기)하거나
[`Sigma`로 값과 증명을 함께 반환](examples/dependent_results.jhp)할 수 있습니다.
`out/jihoop run examples/dependent_results.jhp`를 실행하면 `7 42 42`가 나옵니다.

`out/jihoop emit-core --static-safety examples/static_bounds.jhp`로
[컴파일할 때 범위를 증명](docs/ko/safety.md#컴파일할-때-범위-증명하기)하고
실행 시 인덱스 검사 없이 원소를 읽는 코드를 확인해 보세요.

메모리는 프로그래머가 직접 관리합니다. 컴파일러는 최적화 전에 호출의 전제조건을
검사하고 추적할 수 있는 메모리의 수명과 할당 범위를 확인합니다. 원시 포인터 연산이나
외부 함수 호출을 거치면 같은 메모리를 가리키는 포인터를 놓칠 수 있습니다.
자세한 내용은 [검사의 보장 범위](docs/ko/safety.md#보장-범위-확인하기)를 참고하세요.

## 프로젝트와 문서

GitHub의 `jihoop-lang` 저장소는 `project.jhp`에서 선택한 브랜치를 따릅니다.
`jihoop fetch`로 `main`을 갱신하고 `jihoop run --offline`으로 캐시한 소스를
사용하세요. [의존성](docs/ko/packages.md)에 외부 Git 저장소가 있으면
해당 저장소만 기록한 `jihoop.lock`을 `project.jhp`와 함께 커밋하세요.

[스크립트](docs/ko/script.md)를 바로 실행하거나 [프로젝트](docs/ko/project.md)에
의존성을 선언하고 [빌드와 CI](docs/ko/tasks.md), [테스트](docs/ko/testing.md),
[명령 설치](docs/ko/tools.md)를 같은 컴파일러로 실행할 수 있습니다.
C 코드와 함께 빌드하는 방법은 [C 컴파일](docs/ko/c.md)을 참고하세요.

```sh
export PATH="$PWD/out:$PATH"
jihoop init hello
jihoop -C hello run
jihoop -C hello ci --offline
jihoop doc --ko start
jihoop search --ko 커널
```

컴파일러를 빌드한 뒤 저장소 루트에서 다음 명령을 실행해 보세요.

| 명령 | 확인할 내용 |
| --- | --- |
| `out/jihoop check --timings examples/verified_common_prefix.jhp` | [두 슬라이스가 처음으로 다른 위치](docs/ko/verified-workflows.md#처음으로-다른-위치-찾기)를 증명하면서 [단계별 검사 시간](docs/ko/compiler.md#검사-시간-측정하기)을 봅니다. |
| `out/jihoop fmt --diff --recursive examples/learn` | 디렉터리 전체의 [서식 변경 내역](docs/ko/compiler.md#소스-서식-정리)을 미리 봅니다. 고칠 부분이 없으면 아무것도 출력하지 않습니다. |
| `out/jihoop test --offline --report-junit out/hello.xml programs/hello` | 인사 예제의 테스트 결과를 [CI용 JUnit XML](docs/ko/testing.md#ci용-junit-xml)로 저장합니다. |
| `out/jihoop -C testing/terminal fetch` | 새 작업 폴더에서 전체 검사를 처음 실행하기 전에 Git으로 터미널 테스트용 `tui`를 가져옵니다. |
| `out/jihoop ci --offline` | 컴파일러와 증명 검사기를 검사하고 두 최적화 단계에서 [네이티브 테스트와 패키지 예제](docs/ko/bootstrap.md#네이티브-작업-실행하기)를 실행합니다. |

기본 설정으로 빌드한 `examples/hello.jhp`는 리눅스 x86-64에서 818바이트,
AArch64에서 828바이트입니다. 다섯 호스트 타깃에서 인사 예제와 증명 검사기,
컴파일러를 빌드한 [전체 파일 크기](docs/ko/optimization.md#코드-크기)를 비교해 보세요.

[편집기와 컴파일러 벤치마크](docs/ko/benchmarks.md#편집기-요청-분기-실행과-안전성-검사)에서는
한 번에 12,001곳의 이름 바꾸기, 정의로 이동하기, 연속된 정수 키를 쓰는 `match`
실행과 컴파일러 자체 검사 시간을 비교합니다. 작은 입력에서 느려진 경우도
포함해 측정값과 재현 명령을 볼 수 있습니다.

[검사 시간 벤치마크](docs/ko/benchmarks.md#개발-버전의-검사-시간)에서는
두 버전의 컴파일러로 Jihoop과 Jem의 같은 소스를 검사합니다. 측정 명령에
`--source FILE`을 지정하면 내 프로젝트에서도 비교할 수 있습니다.
