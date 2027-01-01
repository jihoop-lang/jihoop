# 자기 소스를 번역하는 Jihoop 번역기

[English](README.md) · [효과 검사 가이드](../../../docs/ko/checked.md)

[translate.jihoop](translate.jihoop)는 자기 구현에 필요한 Jihoop 문법 일부를
C로 변환합니다. 먼저 `out/jihoop`로 번역기를 빌드합니다. 이 번역기에
자기 소스 파일의 경로를 입력한 뒤 출력된 C 코드를 `cc`로 빌드하면 독립 실행형
번역기가 생깁니다. 이 실행 파일로 [sum.jihoop](sum.jihoop)를 번역합니다.
마지막 프로그램은 1부터 9까지 더해 `45`를 출력합니다.

## 실험하기

Linux에서 저장소 루트로 이동하세요. `out/jihoop`가 없으면
`./bootstrap/stage1`으로 빌드하세요. GNU C11을 지원하는 C 컴파일러도
필요합니다. 번역기는 표준 입력에서 **소스 파일 경로** 한 줄을 읽고 표준
출력에 C 코드를 씁니다. 신뢰하는 소스만 사용하고 각 파일을 먼저
`out/jihoop`로 검사하세요. 번역에 실패하면 C 코드가 일부만 출력될 수
있으므로 오류가 생기면 즉시 중단합니다.

```sh
(
    set -eu
    src=examples/checked/translator
    work=$(mktemp -d out/translator.XXXXXXXX)

    out/jihoop check --offline "$src/translate.jihoop"
    out/jihoop build --offline -O3 "$src/translate.jihoop" -o "$work/native"
    printf '%s\n' "$src/translate.jihoop" | "$work/native" > "$work/translator.c"
    cc -std=gnu11 -O2 -Iexamples/checked/translator "$work/translator.c" -o "$work/translator"

    out/jihoop check --offline "$src/sum.jihoop"
    printf '%s\n' "$src/sum.jihoop" | "$work/translator" > "$work/sum.c"
    cc -std=gnu11 -O2 -Iexamples/checked/translator "$work/sum.c" -o "$work/sum"
    "$work/sum"
)
```

## 지원 범위

한 파일에 모든 정의를 넣고 함수 시그니처는 한 줄에 적습니다. 보조 함수는
호출하는 함수보다 앞에 정의하세요. 예제는 `u64`, `Bool`, 문자열, 직접 호출,
`let`, `var`, `if`, `while`을 사용합니다. [C 런타임](runtime.h)에서는
`&mut Bytes` 매개변수로 입력 바이트를 읽기만 할 수 있습니다. 생성된 C 코드의
정적 단언문은 직접 호출할 때마다 호출하는 쪽이 필요한 효과를 허용하는지
컴파일 시점에 검사합니다.

독립 실행형 번역기에는 큐비컬 커널이 없습니다. 증명을 검사할 수 없으며
임의의 Jihoop 프로그램을 올바르게 번역한다고 보장하지 않습니다.
Jihoop 컴파일러 전체를 빌드하려면 아직 저장소에 포함된 시드가 필요합니다.
