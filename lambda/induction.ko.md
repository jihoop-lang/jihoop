# 순수 .jhp 파일의 구조적 귀납법

[English](induction.md) · [순수 소스](pure.ko.md) · [예제](examples/induction.jhp)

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
