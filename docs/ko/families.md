# 상호 귀납과 인덱스가 있는 고차 귀납 타입

인덱스가 있는 타입족에서는 생성자에 따라 결과 타입이 달라집니다. `mutual` 블록을 쓰면 여러 타입족이 서로를 참조할 수 있습니다.

## 매개변수와 인덱스

```jihoop check
hit Nat { zero: Nat, suc(n: Nat): Nat }

hit Vec(A: Type) : Nat -> Type {
    nil: Vec(A, zero)
    cons(n: Nat, x: A, xs: Vec(A, n)): Vec(A, suc(n))
}

def size[A: Type, n: Nat](xs: Vec(A, n)) -> Nat {
    match xs { nil => zero, cons(_, _, _) with (k) => suc(k) }
}

theorem lengthLaw[A: Type, n: Nat](xs: Vec(A, n)) -> Path(Nat, size(xs), n) {
    match xs return { Vec(m, v) => Path(Nat, size(v), m) } {
        nil => refl
        cons(_, _, _) with (ih) => path i => suc(ih(i))
    }
}
```

괄호 안의 매개변수는 모든 경우에 동일합니다. `nil(Bool)`처럼 각 생성자의 앞쪽
인자로 전달합니다. 콜론 뒤의 인자는 인덱스입니다. 결과의 인덱스는 생성자가
정합니다. 여기서 `cons`는 꼬리의 길이를 일반 필드로 받아 길이가 그보다 하나 큰
벡터를 반환합니다.

`return` 절은 패턴 매칭의 결과 타입을 기술합니다. 이를 *동기(motive)*라고도
부릅니다. 먼저 인덱스를 바인딩하고 그 인덱스에서의 값을 바인딩합니다. 매개변수
`A`는 이미 범위 안에 있습니다. `nil`에서 검사기는 `zero`와 `nil(A)`를 대입합니다.
`cons`에서는 귀납 가설 `ih`가 꼬리에 대한 법칙을 증명합니다. 이 경로에 `suc`를
적용하면 전체 벡터에 필요한 법칙을 얻습니다.

단일 타입족에서 대상과 인덱스가 모두 서로 다른 변수이면 검사기가 기대 타입에서
의존적인 동기를 추론할 수 있습니다. 인덱스를 일반화할 때는 매개변수와 다른 지역
가설의 타입이 보존되어야 합니다.

### 길이가 정해진 벡터에 패턴 매칭하기

지역 변수의 인덱스가 상수나 계산식 하나이고 기대 타입이 변수와 인덱스를 모두 참조하면
검사기가 반환 절을 추론할 수 있습니다. 예를 들어 `xs: Vec(A, suc(n))`이고
목표가 `Path(Nat, size(xs), suc(n))`이면
`return { Vec(m, v) => Path(Nat, size(v), m) }`을 만듭니다.
`suc(n)` 전체를 `m`으로 바꾸고 원래 `n`은 그대로 둡니다. 인덱스가
`zero`여도 `size` 정의 안에 있는 기저 사례의 `zero`는 바뀌지 않습니다.

검사기는 임의의 인덱스에서 제안된 타입을 검사하고 모든 생성자와 경계 조건을
확인한 다음, `xs`에서의 결과가 기대 타입과 일치하는지 확인합니다. `xs`에
의존하는 지역 가설이 있으면 매칭 결과의 타입을 고정합니다. `induction xs`로
가설을 일반화할 수 있습니다. 같은 상수가 매개변수로도 쓰이는 등 다른 타입족이
필요할 때는 `return`을 직접 적으세요.

[벡터 증명 예제](../../examples/indexed_induction.jhp)는 길이가 `zero`,
`suc(n)`, `plus(n, m)`인 경우를 다룹니다. 항등 함수를 매핑하면 원래 벡터가
되고 두 매핑을 하나로 합칠 수 있으며 매핑이 이어 붙이기에 대해 분배된다는
사실도 증명합니다. 빈 벡터를 끝에 붙이면 길이가 `plus(n, zero)`가 됩니다.
`appendNil`은 `plusZero(n)`을 따라 원래 벡터로 돌아가는 의존 경로를 만듭니다.
`transfer`는 항등 매핑에 대한 증명을 재사용해 벡터에 관한 증거를 옮깁니다.

```sh
out/jihoop build jproof --offline
out/jihoop check --lib --cubical-proof out/vectors.jcube examples/indexed_induction.jhp
out/jihoop check --lib --cubical-goals out/vectors.jgoals examples/indexed_induction.jhp
out/jproof out/vectors.jcube out/vectors.jgoals
```

### 의존 인자를 범위 안에 유지하기

`_`를 쓰면 이름이 가려집니다. 그 값은 여전히 목표나 다른 필드의 타입에
나타날 수 있습니다. 아래 예에서 `x`의 타입은 `F(i)`입니다. `fn x`를
`fn _`로 바꾸면 `i`에 따라 경우를 나눌 때 목표가 이름 없는 값을 참조하게
됩니다. 인수에 이름을 붙이면 `induction`이 이 인수를 일반화하고 각 경우에
다시 도입할 수 있습니다.

```jihoop check
theorem same(F: Bool -> Type, i: Bool) -> (x: F(i)) -> Path(F(i), x, x) {
    fn x => by { induction i; refl }
}
```

### 패턴 매칭에서 누산값 바꾸기

`match n generalizing m`을 쓰면 재귀 결과에 새로운 `m`을 전달할 수 있습니다.
각 분기는 `m`을 다시 인자로 받습니다. 결과 타입을 지정하고 일반화할 지역 변수의
이름을 공백으로 구분해 적으세요.

```jihoop check
hit Nat { zero: Nat, suc(k: Nat): Nat }

def total(n: Nat, m: Nat) -> Nat {
    match n generalizing m {
        zero => m
        suc(_) with (go) => go(suc(m))
    }
}
```

[벡터 예제](../../examples/indexed_induction.jhp)의 `reverseOnto(xs, ys)`는
`xs`의 원소를 하나씩 `ys`의 맨 앞에 붙입니다. 누산 벡터의 길이 `m`을 일반화하면
`ys: Vec(A, m)`도 함께 일반화됩니다. `cons` 분기에서는
`go(suc(m), cons(A, m, x, ys))`로 재귀 호출을 합니다. 새 벡터에 이전 길이를
넘기면 인덱스 검사에서 거부됩니다. `reverseSize`의 증명은
`cases xs generalizing m`으로 귀납 가설에 같은 두 인자를 전달합니다.

검사기는 간접적으로 의존하는 지역 변수까지 모아서 선언 순서대로 전달합니다.
패턴 변수는 이 인자들과 다른 이름을 쓰세요. 매칭 대상은 지역 변수여야 하고
그 타입의 매개변수는 고정됩니다. 동기를 직접 지정할 때는 `return`을 따로 쓰세요.

## 동시 귀납법

```jihoop check
mutual {
    hit Left {
        start: Left
        toLeft(x: Right): Left
        leftEdge: Path(Left, start, toLeft(end))
    }
    hit Right {
        end: Right
        toRight(x: Left): Right
        rightEdge: Path(Right, end, toRight(start))
    }
}

def copy(x: Left) -> Left {
    match x return { Left(_) => Left, Right(_) => Right } {
        start => start
        toLeft(_) with (r) => toLeft(r)
        leftEdge(i) => leftEdge(i)
        end => end
        toRight(_) with (l) => toRight(l)
        rightEdge(i) => rightEdge(i)
    }
}

theorem copyEdge : Path(Path(Left, start, toLeft(end)), path i => copy(leftEdge(i)), leftEdge) {
    refl
}
```

검사기는 생성자를 검사하기 전에 두 타입 형성자를 모두 등록합니다. 각 변에는 다른
타입에서 선언한 점이 필요합니다. 검사기는 이 의존 관계를 먼저 따라가며 생성자의
시그니처끼리 순환하면 거부합니다. 타입 형성자를 통한 재귀는 허용합니다.

동시 매칭에는 그룹의 모든 생성자를 다루는 절이 있어야 합니다. 타입마다 동기를
하나씩 주거나 공통된 상수 결과를 쓸 때는 반환 절을 생략합니다. 절과 메서드의
순서는 자유입니다. `with` 뒤의 가설은 필드 순서대로 재귀 필드에 대응합니다. 예를
들어 `toLeft`는 `Right`에 대한 결과를 받습니다. 경로나 고차 셀의 메서드는 모든
면에서 경계에 대한 메서드와 일치해야 합니다.

## 계산과 적용 범위

- 상호 귀납 그룹의 모든 타입은 매개변수의 타입과 순서가 같습니다. 이름은 달라도
  됩니다. 인덱스 타입은 각자 다를 수 있습니다. 의존적인 인덱스는
  `(x: A) -> Path(A, x, x) -> Type`으로 씁니다. 각 인덱스 타입과 생성자 필드는
  [결과 우주](hit.md#우주-수준)의 수준을 넘을 수 없습니다. 상호 귀납 블록에서는
  우주 매개변수의 개수와 순서, 결과 수준이 같아야 합니다.
- 직접 재귀 필드는 원래 매개변수로 그룹 안의 어느 타입이든 쓸 수 있습니다.
  인덱스는 앞서 나온 비재귀 필드를 참조할 수 있습니다. 결과 인덱스는 셀의 차원에
  따라서도 달라질 수 있습니다. [귀납적 귀납 블록](inductive.md)에서는 앞서 나온
  타입을 같은 블록의 타입족 인덱스로 쓸 수도 있습니다. 사용자 정의 컨테이너 안의
  재귀 필드는 [중첩 재귀](nested.md)를 참고하세요.
  [검사기 한도](cubical.md#적용-범위와-신뢰) 안에서 그룹마다 타입은 최대 128개,
  생성자는 합쳐서 최대 128개입니다.
- 인덱스를 고정해도 매칭의 모든 메서드를 검사합니다. 인덱스를 단일화해 경우를
  제외하지 않습니다. 특히 `Id`의 양 끝점을 고정했다고 해서 모든 루프를 `same`과
  동일시하는 귀납법을 쓸 수는 없습니다.
  [동기 검사기](../../compiler/cubical/motive.jhp)는 추론 중에 반복되는 인덱스와
  매개변수를 고정합니다.
- [인덱스 강제 변환](../../compiler/cubical/index.jhp)은 인덱스의 선을 보존합니다.
  이에 대한 귀납법은 대응하는 동기의 선을 따라 결과를 운반합니다. 인덱스 타입이
  매개변수에 의존하지 않으면 매개변수를 먼저 옮긴 다음 인덱스의 선을 다시 따라갈
  수 있습니다. 의존한다면 각 인덱스에 대해 앞선 인덱스들 위의 정사각형을 채웁니다.
  이 계산은
  [Cavallo와 Harper의 논문 3.3절과 4절](https://www.cs.cmu.edu/~rwh/papers/higher/paper.pdf#page=14)의
  아이디어와 이 프로젝트의 드모르간 구간 및 합성 규칙을 사용합니다. 일부 운반과
  형식적 상자는 기호로 남습니다.

[libmath의 타입족 예제](https://jihoop-lang.github.io/libmath/docs/ko/families/)에서는 두 기능을 결합하고 이중 덮개 위에서 인덱스를 옮깁니다.
