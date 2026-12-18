# 귀납적 귀납 타입

귀납적 귀납 정의는 타입과 그 타입을 인덱스로 하는 타입족을 함께 만듭니다. 예를
들어 현재 문맥에서 유효한 타입으로 타이핑 문맥을 확장할 수 있습니다. 이때 함수
타입의 공역은 확장한 문맥에서 유효해야 합니다.

```sh
./dev
out/jihoop check lib/libmath/inductive.jhp
out/jihoop run examples/context.jhp
out/jihoop run examples/context.jhp -- x
```

[예제](../../examples/context.jhp)는 입력에 따라 비트나 함수를 선택하는 타입이
붙은 항을 해석합니다. 첫 줄에는 `true`를 출력합니다. 둘째 줄에서는 선택한 함수를
명령줄에서 받은 비트에 적용합니다.

아래 예제는 하나씩 `demo.jhp`로 저장하고 `jihoop check demo.jhp`로 검사할 수 있습니다.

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

```jihoop check
import "@libmath/data/context.jhp" { Ctx, El, Env, Ty, emptyCtx, extend, piTy }
import "@libmath/foundations/unit.jhp" { One }

theorem emptyMeaning : Path(Type, Env(emptyCtx), One) { refl }

theorem contextMeaning(g: Ctx, a: Ty(g))
    -> Path(Type, Env(extend(g, a)), Sigma(env: Env(g), El(a, env))) { refl }

theorem functionMeaning(g: Ctx, a: Ty(g), b: Ty(extend(g, a)), env: Env(g))
    -> Path(Type, El(piTy(g, a, b), env), (x: El(a, env)) -> El(b, (env, x))) { refl }
```

[context.jhp](../../lib/libmath/data/context.jhp)는 문맥 `g`에서 타입이 `a`인 항을
위해 세 번째 타입족 `Tm(g, a)`를 추가합니다. 불 값, 의존 함수, 약화와 명시적
치환이 있는 작은 대상 언어입니다. 세 해석에 모두 같은 동시 귀납법을 씁니다.

빈 환경은 [단위 타입](../../lib/libmath/foundations/unit.jhp)입니다. `EnvUnit`과
`startEnv`는 각각 `One`과 `star`의 투명한 별칭입니다. 매개변수가 없는 `def`의
본문이 귀납 타입이나 생성자의 이름을 직접 가리키면 반환 절이나 패턴에서도 별칭으로
쓸 수 있습니다. 모든 경우를 다뤘는지 검사할 때 원래 이름과 별칭은 같은 분기로
셉니다.

| 반환 절 | 해석 |
| --- | --- |
| `Ctx(_) => Type` | 문맥은 환경들의 타입을 줍니다. |
| `Ty(_, _) with (E) => E -> Type` | 타입은 해석된 문맥 `E` 위의 타입족을 줍니다. |
| `Tm(_, _, _) with (E, A) => (env: E) -> A(env)` | 항은 각 환경에서 해석된 타입의 값을 줍니다. |

`return` 절의 일반 바인더에는 인덱스를 먼저 쓰고 대상을 씁니다. 선택적인 `with`
바인더는 같은 상호 귀납 블록에 속하는 인덱스의 귀납 결과를 인덱스 순으로 받습니다.
생성자 메서드에서 `with`는 평소처럼 재귀 필드마다 결과 하나를 바인딩합니다. 뒤쪽
필드의 결과는 앞쪽 결과를 쓸 수 있습니다.

다음은 두 타입족의 해석 전체입니다. `arrow`에서 결과 `B`는 `A`의 값으로 확장한
환경을 받습니다. 이 정의역은 공역의 인덱스에서 `snoc` 메서드로 계산합니다.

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

## 고차 셀

인덱스 타입의 경로는 올의 해석을 바꿀 수 있습니다.
[world.jhp](../../lib/libmath/topology/world.jhp)의 `spin`은 `hub`에서의 루프이고 그
상은 `ua(colorSwap)`입니다. 타입 `State(w)`의 인덱스는 지금 만들고 있는
세계입니다. 한편 생성자 `shift(w, s)`는 상태를 사용합니다.

```jihoop check
import "@libmath/topology/world.jhp" { Fiber, State, World, hub, readState, ride, shift }

theorem change(s: State(hub)) -> Path(Bool, readState(ride(s)), !readState(s)) {
    refl
}

theorem higherIndex(w: World, s: State(w))
    -> Path(Type, Fiber(shift(w, s)), Path(Fiber(w), readState(s), readState(s))) {
    refl
}
```

[인덱스 강제 변환 규칙](../../compiler/cubical/index.jhp)은 동기를 따라 기저의
결과를 운반합니다. 동기는 각 위치에서 그 위치의 인덱스의 상을 봅니다. 이
예제에서는 그 계산으로 두 값이 맞바뀝니다.

## 적용 범위와 신뢰

- 헤더는 앞서 나온 타입 형성자에 원래 매개변수를 적용한 결과를 인덱스 타입으로
  직접 쓸 수 있습니다. 매개변수는 상호 귀납의 범위 밖에 남습니다. 헤더에서 생성자,
  뒤에 나오는 타입족이나 자기 자신을 참조할 수 없습니다. 상호 귀납 타입족이 들어
  있는 함수의 정의역이나 타입 연산자 밑에 임의로 나타나는 경우도 허용되지
  않습니다.
- 생성자 시그니처의 귀납적 인덱스는 앞서 나온 재귀 필드와 사용할 수 있는 생성자로
  구성해야 합니다. 예를 들어 `Ty(extend(g, a))`는 `g`와 `a`의 결과 및 `extend`
  메서드를 씁니다. 임의의 중립 함수에 `g`를 전달하면 이런 메서드가 없습니다. 일반
  인덱스에는 [인덱스가 있는 타입족 규칙](families.md)을 그대로 적용합니다.
  [중첩 필드](nested.md)도 해당 범위 안에서 지원합니다.
- 제거 규칙은 다른 타입족의 메서드와 고차 셀의 경계를 포함해 모든 메서드를
  검사합니다. 통상적인 [정규화 한도](cubical.md#적용-범위와-신뢰)가 적용됩니다.
  임의의 상호 재귀 정의를 지원하지는 않습니다.
- [CheckInductive.agda](../../tests/CheckInductive.agda)는 두 예제를 독립적으로
  옮긴 파일입니다. [`./dev test --agda`](bootstrap.md#독립적인-수학-검증)로
  실행하세요. 해석의 적용 규칙은 두 시스템 모두 반사성으로 증명됩니다. Cubical
  Agda 2.8.0에서는 임의의 상태를 운반할 때 중립 항으로 남을 수 있습니다.
  번역에서는 루프의 앞부분을 따라가서 얻은 유니밸런스 위의 경로를 사영해
  `rideAny`를 증명합니다. 여기서 검증한 것은 수학적 명제입니다. jihoop 구현과 더
  강한 계산 규칙 자체는 검증 대상으로 남습니다.

문맥과 타입 예제 및 일반 인덱스와 귀납적 인덱스의 차이는
[Nordvall Forsberg와 Setzer의 *Inductive-inductive Definitions* 1절과 3절](https://personal.cis.strath.ac.uk/fredrik.nordvall-forsberg/papers/indind_csl2010.pdf)을
참고하세요.
