# Jihoop Aleph

[English](README.md) · [Aleph 가이드](docs/ko/aleph.md) · [사용 설명서](docs/ko/README.md) · [릴리스 노트](docs/ko/releases.md) · [기여 안내](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.ko.md)

Aleph에서는 **함수와 증명, 프로그램을 모두 `def`로 정의합니다.**
`Path`는 무엇을 증명할지, 결과 타입 뒤의 효과 표기는 실행 중에 어떤 작업을
허용할지 나타냅니다.

```jihoop
def flip(b : Bool) : Bool = !b
def twice(b : Bool) : Path(Bool, flip(flip(b)), b) = by decide
def main() : Unit ! IO { println(flip(false)) }
```

## 시작하기

x86-64 또는 AArch64 Linux에서 저장소 루트로 이동하세요. 첫 명령이
저장소에 포함된 시드로 컴파일러와 증명 검사기를 빌드합니다.

```sh
./bootstrap/stage1
out/jihoop check --offline examples/aleph/counter.aleph
out/jihoop run --offline examples/aleph/counter.aleph -- Aleph
out/jihoop test --offline aleph
```

[카운터](examples/aleph/counter.aleph)는 `42`와 `Aleph`를 한 줄씩 출력합니다.
[Aleph 가이드](docs/ko/aleph.md)에서 버퍼를 빌려 쓰는 방법, `jproof`로 증명을
다시 검사하는 방법, Jihoox 실행 파일을 읽고 UEFI 앱을 빌드하는 방법을 살펴보세요.

[부트스트랩 실험](examples/aleph/bootstrap/README.ko.md)에서는 Aleph로 작성한
번역기가 자기 소스를 C로 변환합니다. 그 결과로 만든 실행 파일이 다른 예제를 번역합니다.

현재 프로토타입은 큐비컬 커널에서 소스의 항을 검사합니다. 네이티브 실행은
컴파일러와 런타임을 신뢰합니다. 컴파일러 전체를 빌드하려면 아직 시드가 필요하고,
Jihoox 커널을 Aleph로 옮기는 작업도 남아 있습니다.

## Jihoop 0.29.0 참고 자료

> 아래에서는 이전 Jihoop의 사용법을 설명합니다. 일부 예제는 예전 문법과
> 도구, 실행 파일 검증 옵션을 사용합니다. 이 작업 트리에서 쓸 수 있는
> 명령은 [Aleph 가이드](docs/ko/aleph.md)에서 확인하세요.

[브라우저 실습](https://jihoop-lang.github.io/jihoop/?lang=ko#learn)에서 코드를 한 줄씩 고치며
첫 증명을 완성해 보세요. 실습을 마치면 [도전 문제 여섯 개](https://jihoop-lang.github.io/jihoop/?lang=ko#challenges)를 풀어 보세요.

x86-64 또는 AArch64 Linux에서는 이 저장소에서 다음 명령으로
[컴파일러를 빌드](docs/ko/bootstrap.md)하고 실습을 시작할 수 있습니다.

```sh
./bootstrap/stage1
out/jihoop learn --ko
```

실습 중에는 `:hint`로 힌트를 보고 `:quit`으로 나갈 수 있습니다.
`out/jihoop learn --ko challenge 4`로 가격 계산과 배열 뒤집기에 도전하세요.
0.29.0 도전 문제 중 1~3번은 현재 검증기가 지원하지 않는 기능을 씁니다.
자유롭게 실험하려면 `out/jihoop repl --ko`에서 `6 * 7`을 입력해 보세요.

Jihoox용 사용자 프로그램은
`out/jihoop build --target jihoox examples/static_bounds.jhp -o out/status.jihoox`로 빌드하세요.
Jihoop 0.29.0은 JX64 실행 파일을 만듭니다. 기존 `v0.28.0` 태그의 소스는
Jihoox용 ELF를 만듭니다. `./bootstrap/stage1`으로 컴파일러를 빌드하고
같은 소스 버전의 라이브러리를 쓰세요. 검증할 명령의 진입점은 `fn main()`이나
`fn main(argc: i64)`로 작성하세요. 0.29.0의 `fn main(args: []str)`은
프로그램 이름 뒤에 오는 인수를 받습니다.
Jihoox 프롬프트에서 `kernel.inspect("/bin/jihoop").format`으로 실행 파일
형식을 확인해 보세요. [프로그램 검사와 작업 실행](docs/ko/targets.md#프로그램-검사와-작업-실행)에서
백그라운드 작업을 다루는 방법도 볼 수 있습니다.

## x86-64 UEFI 부팅

[상태 코드 예제](examples/verified_uefi.jhp)를 빌드하고
[QEMU와 OVMF로 부팅](docs/ko/targets.md#x86-64-uefi)해 보세요.

```sh
mkdir -p out/uefi/esp/EFI/BOOT
out/jihoop check --target uefi --bv-proof out/uefi/status.jbv examples/verified_uefi.jhp
out/jihoop build --target x86_64-uefi -O3 examples/verified_uefi.jhp -o out/uefi/esp/EFI/BOOT/BOOTX64.EFI
out/jproof out/uefi/esp/EFI/BOOT/BOOTX64.EFI out/uefi/status.jbv
```

두 인수가 모두 널이 아니면 성공을, 하나라도 널이면 잘못된 인수라는 상태를
반환합니다. 펌웨어 콘솔 출력과 메모리 맵 접근은 아직 증명할 수 없습니다.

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
검사하고 추적할 수 있는 메모리의 수명과 할당 범위를 확인합니다. 원시 포인터 산술과
외부 함수 호출은 거부합니다.
자세한 내용은 [검사의 보장 범위](docs/ko/safety.md#보장-범위-확인하기)를 참고하세요.

## 프로젝트와 문서

[패키지 예제](examples/packages/)는 [의존 라이브러리](examples/packages/arithmetic/double.jhp)에
정수를 두 배로 늘려도 오버플로가 없는 입력 범위를 적습니다. 호출하는 쪽이 그 범위를
지키고 함수가 계약을 만족하는지 검사합니다. 실행 결과는 `42`입니다.
[새 프로젝트](docs/ko/project.md)는 `build --project`로 진입점을 직접 빌드할 수 있습니다.
기본 [빌드와 CI 작업](docs/ko/tasks.md), [테스트 실행기](docs/ko/testing.md)는
`std.task`에서 가져오는 포인터 코드의 증명이 필요해 현재 차단됩니다.

```sh
export PATH="$PWD/out:$PATH"
jihoop -C examples/packages run --offline
jihoop init hello
jihoop -C hello run
jihoop -C hello build --project --offline
jihoop doc --ko start
jihoop search --ko 커널
```

0.29.0 배포판에서 기본 설정으로 빌드한 `examples/hello.jhp`는 리눅스 x86-64에서 818바이트,
AArch64에서 828바이트입니다. 다섯 호스트 타깃에서 인사 예제와 증명 검사기,
컴파일러를 빌드한 [전체 파일 크기](docs/ko/optimization.md#코드-크기)를 비교해 보세요.

[검사 시간 벤치마크](docs/ko/benchmarks.md#개발-버전의-검사-시간)에서는
두 버전의 컴파일러로 Jihoop과 Jem의 같은 소스를 검사합니다. 측정 명령에
`--source FILE`을 지정하면 내 프로젝트에서도 비교할 수 있습니다.
