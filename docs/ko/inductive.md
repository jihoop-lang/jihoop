# 귀납적 귀납 타입

귀납적 귀납 정의는 타입과 그 타입을 인덱스로 하는 타입족을 함께 만듭니다. 예를
들어 현재 문맥에서 유효한 타입으로 타이핑 문맥을 확장할 수 있습니다. 이때 함수
타입의 공역은 확장한 문맥에서 유효해야 합니다.

## 문맥과 타입 만들기

```jihoop check
mutual {
    hit Ctx {
        empty: Ctx
        extend(g: Ctx, a: Ty(g)): Ctx
    }
    hit Ty : Ctx -> Type {
        bit(g: Ctx): Ty(g)
        pi(g: Ctx, a: Ty(g), b: Ty(extend(g, a))): Ty(g)
    }
}

def booleanFunction : Ty(empty) {
    pi(empty, bit(empty), bit(extend(empty, bit(empty))))
}
```

의존하는 순서에 맞춰 타입 형성자를 선언하세요. `Ty`의 헤더에서는 `Ctx`를 쓸 수
있습니다. 생성자는 두 타입족을 모두 참조할 수 있습니다. 검사기는 `pi`에서 `b`의
인덱스를 검사할 때 `extend`의 메서드를 쓸 수 있도록 생성자 순서를 정합니다.
`booleanFunction`의 마지막 인자를 `bit(empty)`로 바꾸면 바인딩 하나가 모자라 타입
오류가 납니다.

## 인덱스 해석하기

`return` 절에는 인덱스 다음에 매칭 대상을 적습니다. 같은 `mutual` 블록에서
정의한 인덱스의 귀납 결과는 `with`로 바인딩합니다. 생성자 분기에서는 재귀
필드마다 결과가 하나씩 주어집니다. `snoc`가 환경에 값을 하나 추가하므로
`arrow`의 `B`는 확장된 환경을 받습니다.

```jihoop check
hit One { star: One }
mutual {
    hit Con {
        nil: Con
        snoc(g: Con, a: T(g)): Con
    }
    hit T : Con -> Type {
        boolean(g: Con): T(g)
        arrow(g: Con, a: T(g), b: T(snoc(g, a))): T(g)
    }
}

def environments(g: Con) -> Type {
    match g return { Con(_) => Type, T(_, _) with (E) => E -> Type } {
        nil => One
        snoc(_, _) with (E, A) => Sigma(env: E, A(env))
        boolean(_) => fn _ => Bool
        arrow(_, _, _) with (_, A, B) => fn env => (x: A(env)) -> B((env, x))
    }
}

theorem oneBit : Path(Type, environments(snoc(nil, boolean(nil))), Sigma(env: One, Bool)) {
    refl
}
```

## 변수가 있는 함수 타입 재검사하기

[타입 문법 예제](../../examples/typed_syntax.jhp)는 문맥과 함수의 정의역,
공역이 모두 변수여도 해석할 수 있습니다. 같은 버전의 `jproof`로 재검사합니다.

```sh
out/jihoop check --cubical-proof out/syntax.jcube examples/typed_syntax.jhp
out/jihoop check --cubical-goals out/syntax.jgoals examples/typed_syntax.jhp
out/jproof out/syntax.jcube out/syntax.jgoals
```

검사기는 `Ty`의 선언부에 있는 `Ctx`에서 추가 가설 `E`를 유도합니다.
`arrow`를 검사할 때 앞서 검사한 `extend` 분기로 `extend(g, a)`의 상을
계산합니다. 따라서 `B`는 환경과 값의 쌍을 받아야 합니다. `B((env, x))`를
`B(env)`로 바꾸면 구체적인 타입을 해석하기 전부터 검사가 실패합니다.

## 적용 범위와 신뢰

- 헤더는 앞서 나온 타입 형성자에 원래 매개변수를 적용한 결과를 인덱스 타입으로
  직접 쓸 수 있습니다. 매개변수는 상호 귀납의 범위 밖에 남습니다. 헤더에서 생성자,
  뒤에 나오는 타입족이나 자기 자신을 참조할 수 없습니다. 상호 귀납 타입족이 들어
  있는 함수의 정의역이나 타입 연산자 밑에 임의로 나타나는 경우도 허용되지
  않습니다.
- 생성자 시그니처의 귀납적 인덱스는 앞서 나온 재귀 필드와 사용할 수 있는 생성자로
  구성해야 합니다. 예를 들어 `Ty(extend(g, a))`는 `g`와 `a`의 결과 및 `extend`
  메서드를 씁니다. [가지 함수](../../tests/branch_indices.jhp) `f`가 있으면 귀납 가설에
  `b`를 적용해 `f(b)`의 상도 구합니다. 임의의 중립 함수에 `g`를 전달하면
  이런 메서드가 없습니다. 일반
  인덱스에는 [인덱스가 있는 타입족 규칙](families.md)을 그대로 적용합니다.
  [중첩 필드](nested.md)도 해당 범위 안에서 지원합니다.
- 제거 규칙은 다른 타입족의 메서드와 고차 셀의 경계를 포함해 모든 메서드를
  검사합니다. 통상적인 [정규화 한도](cubical.md#적용-범위와-신뢰)가 적용됩니다.
  임의의 상호 재귀 정의를 지원하지는 않습니다.
[libmath](https://jihoop-lang.github.io/libmath/docs/ko/inductive/)에서 이 문법으로 의존 함수 적용을 해석하고 고차 셀을 다루는 예제를 볼 수 있습니다.
