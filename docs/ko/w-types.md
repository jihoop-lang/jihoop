# W 타입과 가지가 있는 트리

생성자에는 자식을 고르는 함수를 담을 수 있습니다. 이진 트리라면
`Bool -> Tree`를 쓰면 됩니다. W 타입을 쓰면 노드마다 그 노드의
레이블에 따라 가지를 고르는 타입이 달라집니다. 논리 회로의 AND 게이트에는
자식이 두 개 있고 상수에는 자식이 없는 식입니다.

## 가지마다 결과 하나 얻기

`A`는 레이블의 타입입니다. 레이블이 `a`인 노드에서는 `B(a)`의 원소로
가지를 고릅니다. `sup(A, B, a, f)`로 트리를 만들면 `f(b)`가 가지 `b`의
하위 트리입니다.

```jihoop check
// A node with label a has one subtree for each b : B(a).
hit W.{u, v}(A: Type.{u}, B: A -> Type.{v}): Type.{max(u, v)} {
    sup(a: A, branches: B(a) -> W(A, B)): W(A, B)
}

def fold.{u, v, w}[A: Type.{u}, B: A -> Type.{v}, C: Type.{w}](
    step: (a: A) -> (B(a) -> C) -> C, t: W(A, B)) -> C {
    match t { sup(a, _) with (ih) => step(a, ih) }
}

theorem compute.{u, v, w}(A: Type.{u}, B: A -> Type.{v}, C: Type.{w},
    step: (a: A) -> (B(a) -> C) -> C, a: A, f: B(a) -> W(A, B))
    -> Path(C, fold[A, B, C](step, sup(A, B, a, f)), step(a, fn b => fold[A, B, C](step, f(b)))) { refl }
```

`sup`을 처리하는 절에서 `ih`의 타입은 `B(a) -> C`입니다. 계산 규칙에 따라
`ih(b)`는 `fold(step, f(b))`와 같습니다. `B(a)`의 원소를 열거할 필요가
없습니다. 가지를 고르는 타입은 비어 있거나 무한해도 됩니다.
[전체 예제](../../examples/w_types.jhp)에서는 두 상수에 빈 타입을 쓰고
이항 게이트에는 `Bool`을 씁니다.

[접기 실습](https://jihoop-lang.github.io/jihoop/?example=w_types#playground)에서
하위 트리를 접기 단계에 넘겨 보세요. 기대하는 입력과 실제 인자의 타입을
비교할 수 있습니다. `ih`를 복원하면 가지마다 결과를 하나씩 넘깁니다.

## 접기가 유일한 이유

`step`이 고정되어 있을 때 사상은 함수 `h`와 모든 노드에서
`h(sup(a, f))`가 `step(a, fn b => h(f(b)))`와 일치한다는 증명의
쌍입니다. `fold`와 `refl`이 그런 쌍 하나를 이룹니다.

[`initial`의 증명](../../examples/w_types.jhp)에서 `unique`는 먼저 각
트리에서 접기와 `h`를 비교합니다. 귀납 가설로 자식마다 경로를 하나씩
얻습니다. 이 경로들에 `step`을 적용하면 정사각형의 한 변이 생깁니다.
`h`와 함께 주어진 규칙이 다른 한 변을 이룹니다. `hcomp`로 구한 나머지
변은 부모 노드에서 두 함수를 비교하는 경로입니다.

`hfill`로 얻은 같은 정사각형의 내부는 함수 사이의 경로를 따라 두 규칙을
비교합니다. 따라서 `initial`은 선택한 쌍에서 **모든** 사상으로 가는
경로를 만듭니다. `C`에 고차 경로가 있어도 성립합니다. 한 규칙의 두 증명이
같다고 가정할 필요가 없습니다.

## 키와 값의 수송

[결정 트리](../../examples/branch_transport.jhp)의 잎에는 `A`의 원소가
있고 질문의 타입은 `K -> Choice(K, A)`입니다. 예제의 순환은 빨강을
초록으로, 초록을 파랑으로, 파랑을 빨강으로 옮깁니다. 잎의 값은 정방향으로
이동합니다. 새 키로 조회할 때는 역방향으로 원래의 키를 찾아야 합니다.

| 입력 | 값 이동 | 키 이동 |
| --- | --- | --- |
| 빨강 | 초록 | 파랑 |
| 초록 | 파랑 | 빨강 |
| 파랑 | 빨강 | 초록 |

[예제를 실행](https://jihoop-lang.github.io/jihoop/?example=branch_transport#playground)해
보세요. `everyValue`와 `everyKey`는 임의의 트리에서 두 방향을 귀납법으로
증명합니다. 두 번째 증명에서 `ih(shift(b))`를 사용하면 어떻게 되는지
확인해 보세요.

```sh
out/jihoop check --cubical-proof out/trees.jcube examples/branch_transport.jhp
out/jihoop check --cubical-goals out/trees.jgoals examples/branch_transport.jhp
out/jproof out/trees.jcube out/trees.jgoals
```

## 허용하는 함수

- 각 인자의 타입은 [상호 귀납 블록](families.md)에 속한 모든 타입과
  앞선 재귀 필드에 의존하지 않아야 합니다. 이 제약을 엄격 양성 조건이라고
  합니다. `Tree -> Tree`와 `(Tree -> Bool) -> Tree`는 둘 다 이를
  위반합니다. 타입 별칭은 펼친 다음 검사합니다.
- 결과는 원래 매개변수와 우주 인자를 적용한 그룹의 구성원일 수 있습니다.
  가지마다 인덱스가 달라도 됩니다. `f: (b: Bool) -> Shape(b)`의 동기가
  `P`라면 귀납 가설은 `(b: Bool) -> P(b, f(b))` 타입입니다. 인자가
  여러 개여도 됩니다.
- 가지가 재귀 경로를 반환하면 그 상은 동기 위의 의존 경로입니다.
  `Path(T, f(false), f(true))`처럼 [생성자의 면](hit.md)에서 앞선
  가지 함수를 적용할 수도 있습니다. [검사하는 예제](../../tests/branch_fields.jhp)를
  참고하세요.
- `Bool -> List(Tree)`처럼 결과에 [중첩 컨테이너](nested.md#가지별로-자식-목록-고르기)를
  쓸 수 있습니다. `List(Bool -> Tree)`처럼 [가지 함수를 목록에 담을
  수도 있습니다](nested.md#가지-함수를-목록에-담기). 함수가 돌려주는 컨테이너의
  매개변수는 가지 인자에 의존할 수 없습니다. [기존 검사 한도](cubical.md)도 적용됩니다.
