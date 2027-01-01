# Lambda의 구조적 귀납법

[English](induction.md) · [순수 소스](pure.ko.md) · [예제](examples/induction.jhp)

네이티브 `.jhl` 파일과 순수 `.jhp` 파일에서 같은
`match ... return { ... } { ... }` 구문과 `with` 절을 쓸 수 있습니다.
이름 공간 안의 `mutual` 블록은 [네이티브 예제](examples/namespaces/store.jhl)를
참고하세요.

네이티브 `match ... with ... end` 구문에서도 생성자 패턴 뒤에 귀납 절을
붙일 수 있습니다. [트리 예제](examples/tree.jhl)는 두 하위 트리를 직접
사용하지 않고, 왼쪽과 오른쪽에서 계산한 합을 차례로 받습니다.

```jhl
data Tree(A: Type) = Leaf(value: A) | Fork(left: Tree(A), right: Tree(A))

def sum(t: Tree(U64)): U64 =
    match t with
        Fork(_, _) with (l, r) => l + r,
        Leaf(x) => x
    end
```

`_` 하나는 필드나 귀납 가정 한 자리와 대응합니다. 패턴에서 `_`를 여러 번
쓰면 새 이름을 만들지 않으므로 바깥 이름을 계속 쓸 수 있습니다. 일반 이름은
같은 패턴에서 중복할 수 없습니다. 기존 코드와의 호환을 위해 중괄호와
귀납 절이 모두 없는 네이티브 분기에서 `_`가 하나라면 `Leaf(_) => _`처럼
그 필드를 읽을 수 있습니다. 새 코드에서는 `Leaf(x) => x`를 권장합니다.
`out/jhl run lambda/examples/tree.jhl`을 실행하면 `42`가 출력됩니다.

## 두 번의 map을 한 번으로 합치기

트리 예제에서는 `f`와 `g`를 차례로 적용한 트리와 `λ x => g(f(x))`를
한 번 적용한 트리가 같다는 것도 증명합니다.

```jhl
theorem mapTwice[A: Type, B: Type, C: Type](t: Tree(A), f: A -> B, g: B -> C):
    Path(Tree(C), map(B, C, map(A, B, t, f), g), map(A, C, t, λ x => g(f(x)))) by {
    induction t
    simp
}
```

`induction t`는 지역 변수 `t`에 대한 `match`를 만들고 각 분기에서 남은
증명을 진행합니다. `Leaf`에서는 양쪽을 계산하면 같은 값이 나옵니다.
`Fork`에서는 왼쪽과 오른쪽 하위 트리에 대한 귀납 가정을 하나씩 얻습니다.
`simp`는 두 경로를 사용해 양쪽 `Fork`를 잇는 경로를 만듭니다. 검사기는
각 분기와 만들어진 경로의 본문, 두 끝점을 확인합니다.

한 줄로 `by { induction t; simp }`라고 쓰거나 `by { simp }`만 쓸 수도
있습니다. 타입이 고정된 `Path`에 대해 `simp`는 먼저 반사성을 시도하고,
지역 경로를 양방향으로 사용하거나 같은 생성자나 연산의 인자 사이에
경로를 만듭니다. 탐색량에는 한도가 있습니다. 이 단계로 두 끝점을
이을 수 없으면 직접 증명을 작성하세요.

`induction`은 `Bool`, 직접 재귀 필드가 있는 일반 데이터, 점 생성자만
있는 [단일 인덱스 타입 족](indexed.ko.md)에 쓸 수 있습니다. 중첩 귀납이나
상호 귀납, 명시적인 결과 타입 족, 경로 생성자가 필요하다면 `match`를
직접 작성하세요.

아래 예제는 순수 `.jhp` 문법을 씁니다.

패턴은 생성자의 각 필드에 이름을 붙입니다. 뒤에 `with` 절을 쓰면
재귀 필드마다 계산한 결과를 필드 순서대로 받습니다. 함수는 이
결과로 새 값을 계산하고, 증명은 이를 귀납 가정으로 사용합니다.

```jhp
hit Nat { zero: Nat next(n: Nat): Nat }

def plus(n: Nat, m: Nat) -> Nat {
    match n {
        zero => m
        next(_) with (sum) => next(sum)
    }
}

theorem plusZero(n: Nat) -> Path(Nat, plus(n, zero), n) {
    match n return { Nat(k) => Path(Nat, plus(k, zero), k) } {
        zero => refl
        next(_) with (proof) => path i => next(proof(i))
    }
}
```

`return` 절은 각 입력 `k`에 필요한 결과 타입을 정합니다. 후속자
분기에서 `proof`는 한 단계 작은 수 `k`에 대해 `plus(k, zero)`와
`k`를 잇는 경로입니다. 이 경로의 각 점에 `next`를 적용하면 후속자에
대한 증명이 됩니다. 이 예제에서는 정리의 기대 타입으로 `return` 절을
추론할 수도 있습니다.

사용하지 않는 필드에는 `_`를 씁니다. 필드가 `left: Tree`, `label: Bytes`,
`right: Tree`라면 `with (l, r)`에서 `left`와 `right`에 대한 두 결과를
받습니다. `label`에는 귀납 가정이 생기지 않습니다. 직접 재귀하는
필드에서는 자료형 선언의 타입 매개변수를 그대로 써야 합니다.

직접 작성한 재귀 호출에는 구조적으로 더 작은 인자가 필요합니다.
귀납 가정은 이미 계산된 결과이므로 작은 인자 대신 쓸 수 없습니다.

```sh
out/jhl check lambda/examples/induction.jhp
out/jhl run lambda/examples/induction.jhp
```

예제는 `plusZero`를 검증하고 `four`를 출력합니다.

## 컨테이너를 통한 귀납법

[트리 예제](examples/nested.jhp)에서 각 노드는 값과 자식들의 연결
목록을 담습니다. `Tree(A)`는 재귀 자료형입니다. `Chain`은 타입
매개변수가 하나인 일반 자료형입니다.

```jhp
hit Chain(A: Type) {
    end: Chain(A)
    link(x: A, xs: Chain(A)): Chain(A)
}
hit Tree(A: Type) { node(x: A, xs: Chain(Tree(A))): Tree(A) }

def map[A: Type](t: Tree(A), B: Type, f: A -> B) -> Tree(B) {
    match t { node(x, _) with (ys) => node(B, f(x), ys) }
}
```

결과 타입 `Tree(B)`는 입력 트리에 의존하지 않습니다. 따라서 검사기는
각 자식의 결과를 원래 순서대로 모아 `ys: Chain(Tree(B))`를 만드는
순회 함수를 생성할 수 있습니다. 컨테이너는 엄격한 양성 조건을
만족해야 하며, 검사기는 생성자 호출을 하나씩 검증합니다. 연결
목록에서 시작하려면 `match ts return { Tree(_) => Tree(B) }` 뒤에
위와 같은 `node` 분기를 씁니다.

결과 타입이 입력에 의존하면 두 자료형의 `return` 절과 모든 생성자의
분기를 작성합니다. 예제에서는 항등 함수를 적용해도 트리 목록이
그대로임을 증명합니다. `link` 분기는 첫 트리에 대한 증명과 나머지
목록에 대한 증명을 받습니다. 예제에는 모든 트리의 합을 구하는
계산도 있습니다. `out/jhl run lambda/examples/nested.jhp`로 실행하면
종료 코드는 42입니다.

## 상호 재귀하는 인덱스 자료형

`mutual` 블록에서는 앞서 선언한 자료형을 뒤에 오는 자료형의 인덱스로
쓸 수 있습니다. 각 자료형의 생성자는 서로를 참조할 수 있습니다.
[스키마 예제](examples/mutual.jhp)에서는 현재 스키마에 속하는 열을
추가해 스키마를 확장합니다. 셀에는 인덱스가 두 개 있습니다. 둘째
인덱스인 열은 첫째 인덱스로 지정한 스키마에 속해야 합니다.

```jhp
pub mutual {
    hit Schema {
        start: Schema
        add(s: Schema, c: Column(s)): Schema
    }
    hit Column : Schema -> Type {
        flag(s: Schema): Column(s)
        count(s: Schema): Column(s)
        lift(s: Schema, c: Column(s), d: Column(s)): Column(add(s, c))
    }
    hit Cell : (s: Schema) -> Column(s) -> Type {
        bit(s: Schema, b: Bool): Cell(s, flag(s))
        number(s: Schema, n: U64): Cell(s, count(s))
        newest(s: Schema, c: Column(s)): Cell(add(s, c), lift(s, c, c))
    }
}
```

예제는 스키마, 열, 셀 중 어디에서 시작하든 같은 세 가지 `return`
절을 씁니다.

```jhp
Schema(_) => Type
Column(_, _) with (R) => R -> Type
Cell(_, _, _) with (R, C) => (r: R) -> C(r)
```

각 절에서 인덱스를 먼저 나열하고 마지막에 분해할 값을 씁니다.
이 위치의 `with`는 **귀납적으로 정의된 인덱스에 대한 계산 결과**를
받습니다. `R`은 스키마에서 구한 행 타입입니다. `C`는 행에 따라
선택한 열의 타입을 정합니다. 따라서 행 `r`에서 셀을 읽은 값의
타입은 `C(r)`입니다.

블록 안의 모든 생성자에 대해 분기를 하나씩 작성합니다.
`add(_, _) with (R, C) => Sigma(r: R, C(r))` 분기의 귀납 가정은
생성자의 두 필드에 대응합니다. 이 분기 덕분에 검사기는 인덱스
`add(s, c)`의 계산 결과가 쌍임을 알 수 있습니다. 따라서 `newest`
분기에서 `snd`로 새 값을 읽을 수 있습니다. 예제는 임의의 스키마와
열에서도 이 계산 규칙이 성립함을 증명합니다.

모든 분기의 결과 타입이 같은 상수라면 `return` 절을 생략할 수
있습니다. 한 블록의 자료형은 같은 수의 타입 매개변수를 공유합니다.
귀납적으로 정의된 인덱스에는 필드나 이미 검증한 생성자의 적용을
쓸 수 있습니다. 검사기는 함수 인자 타입 안의 재귀 참조, 재귀
참조에서의 타입 매개변수 변경, 선언을 검사하는 도중 해당 자료형을
분해하는 식을 거부합니다.

```sh
out/jhl check lambda/examples/mutual.jhp
out/jhl run lambda/examples/mutual.jhp
```

프로그램은 행에서 숫자를 읽어 `42`를 출력합니다.
