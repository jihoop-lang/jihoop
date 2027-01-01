# Lambda에서 다루는 구성적 대수

[English](README.md) · [언어 안내서](../../README.ko.md) · [공개 이름](mod.jhl)

x86-64 또는 AArch64 Linux에서 저장소 최상위 디렉터리로 이동해 실행하세요.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl check lambda/lib/math/mod.jhl
printf 0 | out/jhl run lambda/examples/switches.jhl
printf 1 | out/jhl run lambda/examples/field.jhl
printf 01 | out/jhl run lambda/examples/foundations.jhl
```

세 프로그램은 차례로 `false true false`, `1+1=0  1*1=1  zero=false`,
`different`를 출력합니다. [유한체 예제](../../examples/field.jhl)에서는
왼쪽 평행이동을 타입 사이의 경로로 바꾸고 그 경로를 따라 값을 전송해
덧셈을 계산합니다. 곱셈에는 1이 0과 다르다는 증명으로 구한 역원을 씁니다.
[스위치 예제](../../examples/switches.jhl)는 같은 값을 두 번 더하면
원래 상태로 돌아오는 성질을 경우 나누기와 다시 쓰기로 증명합니다.

## 라이브러리 사용법

다음 파일을 `mod.jhl` 옆에 두면 유한체의 곱셈 법칙을 직접 확인할 수 있습니다.

```jhl
import "mod.jhl" { F2, fieldRing, times, timesZero }

theorem zeroAnnihilates(x: Bool): Path(times(fieldRing(F2()))(x)(false), false) =
    timesZero(fieldRing(F2()), x)
```

| 모듈 | 내용 |
| --- | --- |
| [큐비컬 연산](cubical.jhl) | 경로 귀납법, 이어 붙이기, 소거와 전송 |
| [명제](proposition.jhl)와 [집합](sets.jhl) | 수축, 부분 타입과 의존쌍 |
| [결정 가능성](decidable.jhl) | 빈 타입 제거, 동일성 판정과 헤드베리 정리 |
| [모노이드](monoid.jhl), [군](group.jhl)과 [준동형](grouphom.jhl) | 항등원, 역원, 작용과 연산 보존 |
| [환](ring.jhl)과 [체](field.jhl) | 분배법칙, 소거법칙, 역수와 가역원군 |
| [F₂](f2.jhl) | 불리언으로 구성한 두 원소 체, 표수와 영 판정 |

[jihoop-lang/libmath의 830b61f 버전](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)
일부를 [Apache-2.0](../../../LICENSE)에 따라 옮겼습니다. Lambda에 맞게
이름과 함수 타입, 증명을 수정했습니다. 커널은 의존 파일과 각 증명 본문을
오프라인으로 검사합니다. `mod.jhl`에서 필요한 이름만 골라 가져오거나
작은 모듈을 직접 가져올 수 있습니다.
