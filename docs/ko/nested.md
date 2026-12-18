# 중첩 재귀

다분기 트리의 각 노드에는 라벨과 자식 리스트가 있습니다. 이 리스트도 평범한
[사용자 정의 타입](../../lib/libmath/data/list.jhp)입니다. 트리 라벨의 타입을 바꾸면
자식 리스트의 원소 타입도 달라집니다.

```sh
./dev
out/jihoop check lib/libmath/data/rose.jhp
out/jihoop run examples/rose.jhp
out/jihoop run examples/rose.jhp -- odd
```

[예제](../../examples/rose.jhp)는 참인 라벨 수를 2로 나눈 나머지를 계산합니다.
`exampleTree`의 루트에는 라벨이 각각 `true`와 `false`인 자식이 둘 있습니다.
둘째 자식에만 라벨이 `bit`인 자식이 하나 있습니다.

```diagram tree
true
  true
  false
    bit
```

인자 없이 실행하면 `bit`가 거짓이라 참인 라벨이 두 개입니다. `odd`를 넘기면
`bit`가 참이 되어 세 개로 늘어납니다. 노드 네 개의 라벨을 모두 참으로 바꾸면
어느 쪽이든 짝수가 됩니다.

아래 예제는 하나씩 `demo.jhp`로 저장하고 `jihoop check demo.jhp`로 검사할 수 있습니다.

## 기본 접기

```jihoop check
import "@libmath/data/list.jhp" { List, foldRight, nil }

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

기본 순회는 각 원소에 적용한 결과가 그 원소에 의존하지 않는 알려진 작은 타입일 때
동작합니다. 귀납 가설 없이 경우만 나누면 순회가 필요하지 않습니다.

## 어느 타입에서든 시작하기

```jihoop check
import "@libmath/data/list.jhp" { List, cons, nil }
import "@libmath/data/nat.jhp" { Nat, plusNat, suc, zero }
import "@libmath/data/rose.jhp" { Rose, rose, roseLeaf }

def forestSize[A: Type](xs: List(Rose(A))) -> Nat {
    match xs return { Rose(_) => Nat, List(_) => Nat } {
        rose(_, _) with (n) => suc(n)
        nil => zero
        cons(_, _) with (x, y) => plusNat(x, y)
    }
}

theorem sizePair(x: Bool, y: Bool) -> Path(Nat,
    forestSize(cons(Rose(Bool), roseLeaf(x), cons(Rose(Bool), roseLeaf(y), nil(Rose(Bool))))),
    suc(suc(zero))) { refl }
```

대상이 리스트여도 `Rose` 절이 있으면 중첩 귀납법을 선택합니다. `List` 절에서는 숲
전체의 합계를 하나 구합니다. 리스트 생성자마다 메서드를 하나씩 지정하세요.
`cons`의 두 가설은 첫 트리의 크기와 나머지 트리의 크기를 합한 값입니다. `List`
절과 그 메서드들을 생략하면 기본 순회로 각 트리의 크기를 담은 리스트를 반환합니다.

## 의존 귀납법

[roseMap](../../lib/libmath/data/rose.jhp)은 트리의 모든 라벨에 함수를 적용합니다.
짝을 이루는 `rosesMap`은 같은 귀납법을 리스트에서 시작합니다. 항등함수를 적용하면
모든 트리가 그대로임을 증명하려면 두 타입 모두에 대한 법칙을 적습니다.

```jihoop check
import "@libmath/data/list.jhp" { List, cons, nil }
import "@libmath/data/rose.jhp" { Rose, rose, roseMap, rosesMap }

theorem mapId[A: Type](t: Rose(A)) -> Path(Rose(A), roseMap(t, A, fn x => x), t) {
    match t return {
        Rose(r) => Path(Rose(A), roseMap(r, A, fn x => x), r)
        List(xs) => Path(List(Rose(A)), rosesMap(xs, A, fn x => x), xs)
    } {
        rose(x, _) with (p) => path i => rose(A, x, p(i))
        nil => refl
        cons(_, _) with (p, q) => path i => cons(Rose(A), p(i), q(i))
    }
}
```

노드에서 `p`는 함수를 적용한 자식 리스트에서 원래 리스트로 돌아가는 경로입니다. 이
경로를 따라 생성자를 적용하면 됩니다. `cons`에서는 두 경로가 첫 원소와 나머지
리스트를 함께 복원합니다.

## 중첩 함수 호출

중첩 재귀에는 다른 용도도 있습니다. 아커만 방정식
`A(m+1,n+1) = A(m,A(m+1,n))`에서는 재귀 호출의 결과가 다른 재귀 호출의 입력이
됩니다. 아래 바깥쪽 자연수 귀납법은 행 하나를 통째로 계산할 함수를 만듭니다. 안쪽
귀납법은 이전 행의 1에서의 값부터 시작해 이전 행의 함수를 반복 적용합니다.

```jihoop check
import "@libmath/data/nat.jhp" { Nat, suc, zero }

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

[ackermann.jhp](../../lib/libmath/data/ackermann.jhp)는 정의에 쓰이는 세 방정식과
`A(3,n) + 3 = 2^(n+3)`까지의 닫힌 형태의 공식을 증명합니다. 정리는 임의의 `n`에
대해 성립합니다. 구체적인 단항 표기 수를 계산하려면 여전히 공간이 필요합니다.
검사기는 `A(3,4)`를 125로 줄일 수 있지만 `A(3,5)`는
[정규형 깊이 한도](cubical.md#적용-범위와-신뢰)를 넘습니다.

## 적용 범위와 검사

- [검사기](../../compiler/cubical/nested.jhp)는 컨테이너의 매개변수를 대입하기
  전에 정규화한 생성자 타입을 조사합니다. 재귀를 담는 각 매개변수의 타입은
  `Type`이어야 하며, 필드 전체 또는 컨테이너의 재귀 호출에서 변하지 않는
  매개변수로 나타날 수 있습니다. `Consumer(A)`에 `A -> Bool` 같은 필드가 있으면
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
  인자를 만들 수 있습니다. [tests/rose.jhp](../../tests/rose.jhp)는 한 끝점이
  리스트에 자식을 하나 추가하는 예제를 검사합니다. 운반, 인덱스가 있는 자식, 두
  상호 귀납 타입에 서로 다른 결과 타입을 주는 경우도 시험합니다.
- 여기서 지원하는 것은 생성자 필드에 대한 구조적 재귀입니다. `def`를 이름으로 재귀
  호출하거나 `T(A)` 안에서 `T(List(A))`처럼 매개변수를 바꾸는 재귀는 지원 범위를
  벗어납니다.

[CheckRose.agda](../../tests/CheckRose.agda)에는 항등 및 합성 증명과 경로 생성자를
쓰는 예제를 옮겼습니다. [CheckAckermann.agda](../../tests/CheckAckermann.agda)는
세 방정식과 1행부터 3행까지를 검사합니다. 둘 다
[`./dev test --agda`](bootstrap.md#독립적인-수학-검증)로 실행하세요. 이 독립
검증에서도 jihoop 검사기 구현은 신뢰해야 하는 부분으로 남습니다.
