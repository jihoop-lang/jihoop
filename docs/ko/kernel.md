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
