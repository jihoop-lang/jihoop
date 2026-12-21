# jihoop 커널 문법

`.jhp` 한 파일 안에 프로그램과 증명을 함께 쓸 수 있습니다. `fn`은 실행할 함수를
정의하고, `def`와 `theorem`은 커널이 타입을 검사할 항을 정의합니다.
[언어 문법](language.md)에서 쓰는 불 값과 필드 없는 합 타입은 양쪽에서 공유합니다.

## 첫 번째 증명 검사하기

아래 코드를 `proof.jhp`로 저장하고 `jihoop check proof.jhp`를 실행하세요.
증명만 있는 파일에는 `main`이 필요 없습니다. 브라우저에서는 아래 예제를 직접
고치고 검사할 수 있습니다.

```jihoop check
// A pair packages a result with a proof about that result.
def flip(b: Bool) -> Bool { !b }

theorem undo(b: Bool) -> Path(Bool, flip(flip(b)), b) by {
    cases b
    refl
}

def checked(b: Bool) -> Sigma(y: Bool, Path(Bool, flip(y), b)) {
    (flip(b), undo(b))
}

theorem example : Path(Bool, fst(checked(true)), false) { refl }
```

`checked(true)`는 결과와 그 결과에 대한 증명을 한 쌍으로 돌려줍니다.
`fst`로 결과를 꺼냅니다. 마지막 줄의 `false`를 `true`로 바꾸면 두 끝점이
서로 달라 `refl`이 실패합니다. `undo`의 `cases b`는 두 입력에 대한 목표를
만들고 `refl`은 각 목표의 양 끝을 계산해서 비교합니다.

## 선언과 항

| 문법 | 용도 |
| --- | --- |
| `def f(x: A) -> B { t }` | 결과 타입 `B`에 맞게 본문을 검사합니다. `B`에서 `x`를 쓸 수 있습니다. |
| `theorem h : T by { ... }` | [전술](tactics.md)로 타입 `T`의 항을 만듭니다. 중괄호에 직접 항을 써도 됩니다. |
| `opaque h : T { t }` | 본문을 검사한 뒤 다른 식을 계산할 때는 펼치지 않습니다. |
| `[A: Type]`, `.{u}` | 암묵적 인자와 [우주 매개변수](cubical.md#우주-매개변수)를 선언합니다. |
| `Sigma(x: A, B)` | 두 번째 필드의 타입이 첫 번째 값에 의존하는 쌍입니다. |
| `Path(A, x, y)`, `PathP(p, x, y)` | 같은 타입 안의 경로와 타입이 변하는 [의존 경로](cubical.md#항-작성하기)를 나타냅니다. |
| `hit`, `mutual` | [생성자와 경계](hit.md)를 선언하거나 [여러 타입족](families.md)을 함께 정의합니다. |

## 함수에서 증명 사용하기

유한한 입력과 출력의 `def`를 일반 함수에서 호출할 수 있습니다. 커널이 식을
계산한 뒤 컴파일러가 실행 코드를 만듭니다. `theorem`과 `opaque`는 런타임에서
직접 호출할 수 없습니다. [신호등 예제](start.md)에서 두 부분이 만나는 지점을
살펴보세요.

[큐비컬 문법](cubical.md)은 차원, 운반, 합성, 붙이기를 다룹니다. 귀납법을
공부할 때는 [중첩 재귀](nested.md)와 [귀납적 귀납 타입](inductive.md)으로
이어가세요. [libmath](https://jihoop-lang.github.io/libmath/docs/ko/)는
이 문법으로 작성한 수학 라이브러리입니다.

## 유한한 정의와 구현 비교하기

`verified fn`으로 실행 함수가 투명한 `def` 명세와 일치하는지 확인합니다.
매개변수의 타입과 순서, 반환 타입이 일치해야 합니다. 불리언은 함수에서
`bool`, 명세에서 `Bool`로 씁니다.

```jihoop check
def invert(x: Bool) -> Bool { !x }

verified fn flip(x: bool) -> bool implements invert {
    if x { false } else { true }
}
```

첫 번째 분기의 값을 `true`로 바꾸면
`counterexample: flip(true) expected false, got true`라는 반례가 나옵니다.
`jihoop check --cubical-stats examples/verified.jhp`로
[신호등과 불리언 예제](../../examples/verified.jhp)의 두 검증 결과를 확인하세요.
빌드할 때도 최적화 전에 호출되지 않는 함수까지 검사합니다.

- 제네릭이 아닌 함수에서 불리언과 각 생성자에 데이터가 없는 합 타입을
  지원합니다. 합 타입의 생성자는 최대 128개이며 전체 입력 조합은 1개부터
  65,536개까지 허용합니다. 인자가 없는 함수의 입력 조합은 1개입니다.
- Core 명령 중 상수, 슬롯 복사, 동등·부등 비교, 레이블, 분기, 반환을
  허용합니다. 실행되지 않는 분기에 있는 호출과 포인터 연산도 거부합니다.
  함수당 모든 입력을 합쳐 Core 평가 비용의 상한은 100만 단위입니다.
  커널의 작업 한도도 적용됩니다. 한도를 넘으면 검증 미완료로 컴파일을 멈춥니다.
- 컴파일러가 모든 입력에서 Core 인터프리터의 결과와 커널이 계산한 생성자를
  비교합니다. Core 변환과 인터프리터, 비교 코드의 정확성을 전제합니다.
  재사용 가능한 정리를 생성하지 않으며 최적화와 기계어의 정확성은 검증
  범위에서 제외됩니다. 외부 솔버가 필요 없고 실행 시 검사를 추가하지 않습니다.
