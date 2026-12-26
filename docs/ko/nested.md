# 중첩 재귀

재귀 필드 안에 또 다른 귀납 타입을 두고 자식을 담을 수 있습니다. 귀납 가설은 그 컨테이너와 같은 모양이 됩니다.

## 기본 접기

```jihoop check
hit List(A: Type) {
    nil: List(A)
    cons(x: A, xs: List(A)): List(A)
}

def foldRight[A: Type](xs: List(A), B: Type, op: A -> B -> B, start: B) -> B {
    match xs { nil => start, cons(x, _) with (rest) => op(x, rest) }
}

hit Tree(A: Type) {
    node(label: A, children: List(Tree(A))): Tree(A)
}

def allGreen(t: Tree(Bool)) -> Bool {
    match t {
        node(b, _) with (answers) =>
            if b { foldRight(answers, Bool, fn x => fn y => if x { y } else { false }, true) }
            else { false }
    }
}

theorem leafColor : Path(Bool, allGreen(node(Bool, true, nil(Tree(Bool)))), true) {
    refl
}
```

여기서 `answers`의 타입은 `List(Bool)`입니다. 각 항목은 그 위치의 자식에
`allGreen`을 적용한 결과입니다. 잎에는 빈 리스트가 주어집니다. 필드의 타입이
`List(List(Tree(A)))`라면 대응하는 가설은 `List(List(Bool))`입니다. 검사기는
컨테이너 생성자에서 순회 방법을 구성합니다. 인덱스를 보존해 `Vec(Tree(A), n)`을
`Vec(Bool, n)`으로 바꿀 수도 있습니다.

기본 순회는 결과 타입이 원소에 의존하지 않고 순회할 매개변수와 같은 우주에
있을 때 동작합니다. 귀납 가설 없이 경우만 나누면 순회가 필요하지 않습니다.

## 트리를 두 번 뒤집으면 원래대로 돌아오는 이유

[트리 예제](../../examples/nested_induction.jhp)의 `flip`은 모든 불리언
표시를 뒤집습니다. 두 번 뒤집은 결과가 원래 트리와 같음을 보이려면 트리와
자식 목록에 각각 결과 타입을 지정합니다. `cons`의 첫 귀납 가설은 트리
사이의 경로이고 두 번째 가설은 목록 사이의 경로입니다.

마지막 두 증명 `flipAlong`과 `forestAlong`은 순회의 입력을 다시 씁니다.
`p: Path(List(Tree), xs, ys)`가 있으면
`Path(List(Tree), flipForest(xs), flipForest(ys))`를
`rw <- p; refl`로 증명할 수 있습니다. 검사기는 목록과 트리의 생성자별 분기를
따로 복원합니다. `List(List(Tree))`에서도 어느 목록에서 순회를 시작하는지
구분합니다.

다음 명령은 다섯 증명과 각각의 목표 타입을 함께 검사합니다.

```sh
out/jihoop check --cubical-proof out/tree.jcube examples/nested_induction.jhp
out/jihoop check --cubical-goals out/tree.jgoals examples/nested_induction.jhp
out/jproof out/tree.jcube out/tree.jgoals
```

[독립 검사기](../../proof/cubical/nested.jhp)는 매개변수에 구체적인 타입을
대입하기 전의 선언에서 재귀 필드를 찾습니다. 같은 컨테이너를 두 번 쓸 때
대입 후 인수가 같아져도 두 위치를 구분합니다. 고차 귀납 타입의 면에 나타나는
컨테이너 생성자도 따라갑니다.
[트리 예제를 열어](https://jihoop-lang.github.io/jihoop/?example=nested_induction#playground)
`head(i)`와 `tail(i)`를 바꿔 보세요.

## 가지별로 자식 목록 고르기

노드가 키마다 자식 목록 하나를 돌려줄 수 있습니다. 아래의 `node` 절에서
`go`는 `Bool -> Forest(Rose)` 타입입니다. `go(b)`는 가지 `b`의 원래
목록에 접기를 적용한 결과입니다. 같은 동시 귀납을 자식 목록에서도
시작할 수 있습니다.

```jihoop check
hit Forest(A: Type) {
    empty: Forest(A)
    add(x: A, xs: Forest(A)): Forest(A)
}
hit Rose {
    leaf(b: Bool): Rose
    node(kids: Bool -> Forest(Rose)): Rose
}

def toggle(t: Rose) -> Rose {
    match t {
        leaf(b) => leaf(!b)
        node(_) with (go) => node(go)
    }
}
def toggleList(xs: Forest(Rose)) -> Forest(Rose) {
    match xs return { Rose(_) => Rose } {
        leaf(b) => leaf(!b)
        node(_) with (go) => node(go)
    }
}
```

[두 번 적용하는 증명](../../tests/nested_branches.jhp)에서는 귀납 가설이
경로를 반환하는 함수입니다. 따라서 `go(b, i)`는 차원 `i`에서 가지 `b`의
목록을 돌려줍니다. `(b: Bool) -> Slot(Tr, b)`처럼 가지 인자로 컨테이너의
인덱스를 고를 수도 있습니다. 컨테이너의 매개변수는 그대로 유지해야 합니다.

[컨테이너 자체가 가지를 가질 수도 있습니다](../../tests/mixed_branches.jhp).
`Bin(A)`의 `Bool -> A`, `Bool -> Bin(A)` 타입 필드에서는 키마다 상을
구합니다. 앞의 경우에는 원소에 관한 귀납 가설을, 뒤의 경우에는 컨테이너에
관한 귀납 가설을 얻습니다. 생성자의 면에서 둘 다 사용할 수 있습니다.

## 가지 함수를 목록에 담기

[가지 함수 목록 예제](../../examples/branch_lists.jhp)에서 노드의 자식들은
`List(Bool -> Tree(A))` 타입입니다. 기본 접기는 목록을 순회하며 각 원소의
두 가지에 접기를 적용합니다. `unfold`는 임의의 우주 준위에서 비어 있지 않은
목록에 대한 계산을 확인합니다.

`identity` 증명의 `cons` 분기에는 귀납 가설이 두 개 있습니다. 불리언 `b`마다
`point(b)`는 그 가지에서 항등 법칙을 증명합니다. 두 번째 가설 `rest`는
꼬리 전체에 대한 경로입니다. 차원 `i`에서 새 머리는 `fn b => point(b, i)`이고
새 꼬리는 `rest(i)`입니다. [반대쪽 가지를 고르면](https://jihoop-lang.github.io/jihoop/?example=branch_lists#playground)
첫 번째 면에서 어긋난 부분을 볼 수 있습니다.

목록에 담은 함수의 뒤 인자는 앞 인자에 의존할 수 있습니다.
[인덱스 예제](../../tests/stored_indices.jhp)의 `hold`는
`(b: Bool) -> Key(b) -> Branch(b)`를 담습니다. `b`에서의 가설은 `Key(b)`
타입의 키를 받습니다. 각 입력 타입은 재귀 타입족과 독립적이어야 하므로
`List(Tree -> Tree)`는 이 검사에서 거부됩니다.
함수가 [다른 컨테이너를 돌려주거나](../../tests/stored_depth.jhp)
[고차 생성자의 경계에 쓰이는](../../tests/stored_faces.jhp) 경우도 지원합니다.

## 중첩 함수 호출

중첩 재귀에는 다른 용도도 있습니다. 아커만 방정식
`A(m+1,n+1) = A(m,A(m+1,n))`에서는 재귀 호출의 결과가 다른 재귀 호출의 입력이
됩니다. 아래 바깥쪽 자연수 귀납법은 행 하나를 통째로 계산할 함수를 만듭니다. 안쪽
귀납법은 이전 행의 1에서의 값부터 시작해 이전 행의 함수를 반복 적용합니다.

```jihoop check
hit Nat { zero: Nat, suc(n: Nat): Nat }

def ack(m: Nat) -> Nat -> Nat {
    match m {
        zero => fn n => suc(n)
        suc(_) with (prev) => fn n => match n {
            zero => prev(suc(zero))
            suc(_) with (result) => prev(result)
        }
    }
}

theorem step(m: Nat, n: Nat) -> Path(Nat, ack(suc(m), suc(n)), ack(m, ack(suc(m), n))) {
    refl
}
```

## 적용 범위와 검사

- [검사기](../../compiler/cubical/nested.jhp)는 컨테이너의 매개변수를 대입하기
  전에 정규화한 생성자 타입을 조사합니다. 재귀를 담는 각 매개변수의 타입은
  어떤 수준 `u`에서 `Type.{u}`여야 합니다. 필드 전체, [가지 함수](w-types.md)의
  결과 또는 컨테이너의 재귀 호출에서 변하지 않는 매개변수로 나타날 수 있습니다.
  가지의 정의역은 상을 구하는 매개변수와 필드에 의존할 수 없습니다. `Consumer(A)`에 `A -> Bool` 같은 필드가 있으면
  `Consumer(Tree)`는 허용되지 않습니다. 뒤에 오는 필드나 인덱스는 함수를 적용할
  원소에 의존할 수 없습니다. 컨테이너의 매개변수는 바깥 매개변수를 쓸 수 있고
  인덱스는 앞에 나온 비재귀 생성자 필드도 쓸 수 있습니다.
- 컨테이너는 통상적인 재귀를 쓰며 점 생성자만 있는 별도의 단일 귀납 타입족입니다.
  인덱스가 있거나 여러 매개변수에 함수를 적용하거나 여러 번 중첩해도 됩니다. 서로
  다른 컨테이너 적용마다 고유한 귀납 메서드를 가지며 그룹당 최대 128개입니다. 직접
  쓴 반환 절은 컨테이너를 이름으로 식별하므로 그룹 안에서 해당 컨테이너의 적용이
  유일해야 합니다.
- 바깥 타입은 상호 귀납 타입이나 고차 귀납 타입이어도 됩니다. 재귀하는 곳에서는
  그룹의 원래 매개변수를 씁니다. 생성 면은 컨테이너 생성자와 재귀 입력으로 중첩된
  인자를 만들 수 있습니다. [tests/rose.jhp](https://github.com/jihoop-lang/libmath/blob/main/tests/rose.jhp)는 한 끝점이
  리스트에 자식을 하나 추가하는 예제를 검사합니다. 운반, 인덱스가 있는 자식, 두
  상호 귀납 타입에 서로 다른 결과 타입을 주는 경우도 시험합니다.
- 여기서 지원하는 것은 생성자 필드에 대한 구조적 재귀입니다. `def`를 이름으로 재귀
  호출하거나 `T(A)` 안에서 `T(List(A))`처럼 매개변수를 바꾸는 재귀는 지원 범위를
  벗어납니다.

컨테이너의 반환 절과 의존 귀납법은 [libmath의 장미 트리 예제](https://jihoop-lang.github.io/libmath/docs/ko/nested/)에서 살펴보세요.
