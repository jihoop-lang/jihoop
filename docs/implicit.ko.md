# 암시적 인자와 경로의 타입 추론

[English](implicit.md) · [언어 안내서](language.ko.md) · [실행 예제](../examples/implicit.jhl)

대괄호 안에 선언한 매개변수는 호출할 때 생략할 수 있습니다. 타입뿐 아니라
뒤에 나오는 타입에 쓰이는 값도 추론할 수 있습니다.

```jhl
def id[A: Type](x: A): A = x
def sym[A: Type, x: A, y: A](p: Path(x, y)): Path(y, x) =
    path i => papp(p, rev(i))

theorem explicit(A: Type, x: A, y: A, p: Path(A, x, y)):
    Path(sym(p), sym[A, x, y](p)) = refl

theorem involution[A: Type, x: A, y: A](p: Path(x, y)):
    Path(sym(sym(p)), p) = refl
```

`p: Path(A, x, y)`가 주어지면 `p`의 타입에서 `sym`에 필요한 세 인자를
모두 알아낼 수 있습니다. 직접 지정하려면 대괄호에 세 인자를 모두 적으세요.
소괄호로 선언한 인자는 선언한 순서대로 전달합니다.

경로의 한쪽 끝에서 타입 `A`를 알아낼 수 있으면 `Path(A, x, y)`를
`Path(x, y)`로 줄일 수 있습니다. 예를 들어 `Path(refl, refl(true))`에서는
오른쪽 끝에서 `Path(Bool, true, true)`를 추론합니다. 양쪽 끝 모두
기대 타입이 필요하면 `A`를 명시하세요. 경로를 따라 타입이 변할 때는
기존처럼 `PathP(p, x, y)`를 씁니다.

## 매개변수 타입 추론 요청하기

```jhl
def flip(on: _) = not(on)
lemma twice(on: _): Path(flip(flip(on)), on) by decide
def main(): Bytes = if flip(true) then "lamp true\n" else "lamp false\n"
```

`lamp.jhl`에 저장하고 `out/jihoop run lamp.jhl`을 실행하면 `lamp false`를
출력합니다. `on: _`는 선언을 검사할 때 타입을 추론해 달라는 뜻입니다.
호출할 때는 여전히 인자를 넘겨야 합니다. `not`이 `Bool`을 받으므로
`flip`의 매개변수는 `Bool`입니다. 검사한 `flip`의 타입으로 `twice`의
`on`도 `Bool`임을 알 수 있습니다.

고차 함수와 다형성을 쓰지 않는 `def`나 `lemma`에서는 `Bool`, `U64`, `Bytes` 또는 이 타입들의
리스트를 추론할 수 있습니다. 연산자와 함수의 타입, 조건식, 지역 정의,
타입 표기가 단서가 됩니다. `def sameValue(x: _, y: _) = x == y`처럼
타입을 결정할 수 없는 선언은 거부합니다. 한쪽에 `Bool`이나 `U64`를
적으면 두 인자의 타입을 모두 알 수 있습니다. 레코드, 자료형, `theorem`,
`opaque`, 다형 선언에는 매개변수 타입을 적어야 합니다. 재귀 정의는
결과 타입을 명시하고 어떤 인자가 줄어드는지 검사할 수 있게 작성해야 합니다.

## 기대 타입 활용하기

```jhl
def id[A: Type](x: A): A = x
def values[A: Type](): List[A] = nil[A]()
def numbers(): List[U64] = values()
def apply(f: U64 -> U64, x: U64): U64 = f(x)
theorem answer(): Path(apply(id, 42), 42) = refl
```

`numbers`의 결과 타입을 보면 `values`의 `A`는 `U64`여야 합니다.
`apply`의 첫 번째 매개변수 타입에 따라 `id`에는 `U64 -> U64`가 필요합니다.
기대 타입 없이 함수 이름만 쓰면 대괄호 안의 매개변수까지 포함한 전체
의존 함수 타입이 유지됩니다.

Jihoop은 먼저 주어진 인자에서 알 수 있는 타입을 사용한 뒤 선언에 적힌
결과 타입을 기대 타입과 맞춰 봅니다. 중첩된 경로, 리스트, 의존 함수와
쌍의 구조를 비교하고 바깥 형태가 다를 때는 투명한 타입 별칭을 펼칠 수
있습니다. 추론한 인자를 선언 순서대로 다시 검사하고 호출 전체의 타입을
확인합니다. 이때 내부에 묶인 지역 이름이 바깥의 암시적 인자로 새어 나갈
수 없습니다.

우주 수준만 매개변수로 받는 값에서도 생략한 타입을 찾을 수 있습니다.

```jhl
def Objects.{u=0}(): Type(u+1) = Sigma(A: Type(u), A)
def Family.{o,h}(O: Type(o)): Type(max(o,h+1)) = O -> Type(h)
def canonical.{u=0}(): Family.{u+1,u}(Objects.{u}()) = λ x => fst(x)
def View.{o,h}[O: Type(o)](f: Family.{o,h}(O)): Type(max(o,h)) = Sigma(x: O, f(x))
def small(): Type(1) = View(canonical)
def large(): Type(2) = View.{2,1}(canonical)
```

`small`에서는 `canonical`의 타입을 바탕으로 `O = Objects.{0}()`와 두
우주 수준 `1, 0`을 추론합니다. `large`에서는 두 수준을 명시했으므로
`canonical.{1}()`이 필요합니다. 다른 인자와 기대 타입으로도 수준이
정해지지 않을 때만 선언에 적힌 기본값을 사용합니다.

주어진 타입에 매개변수가 나타나지 않거나 방정식을 풀어야 한다면 대괄호
인자를 모두 명시하세요. 예를 들어 기대 타입을 알 수 없는 곳에서도
`values[Bool]()`을 쓸 수 있습니다. 타입이나 경로의 끝점이 어긋나면 검사에
실패합니다. 레코드와 자료형 선언에는 명시적 매개변수를 사용합니다.
재귀 호출에서는 첫 번째 값 인자가 작아짐을 보여야 합니다. 그 값이
암시적 매개변수라면 재귀 호출의 대괄호 안에 직접 적으세요.

## 함수에 인자를 나누어 전달하기

```jhl
def add(x: U64, y: U64): U64 = x + y
def plus(x: U64): U64 -> U64 = λ y => x + y
def run(f: U64 -> U64 -> U64): U64 = f(40, 2)
theorem increment(): Path(42, 42) = let inc = add(1) in refl(inc(41))
theorem twice(): Path(plus(40, 2), run(add)) = refl
```

`add(1)`은 첫 인자를 고정하고 두 번째 인자를 받는 함수를 돌려줍니다.
`plus(40, 2)`는 `plus(40)`을 호출한 뒤 그 결과에 `2`를 전달합니다.
지역 함수에도 `f(x, y)`와 `f(x)(y)`를 모두 쓸 수 있습니다. 각 인자의
타입은 앞서 전달한 인자에 따라 결정됩니다. `id[U64]`처럼 대괄호
인자만 지정할 수도 있습니다. 아무 인자도 전달하지 않고 함수를 값으로
쓸 때는 이름만 적습니다.

`p`가 경로라면 `p(i)`는 `papp(p, i)`와 같습니다. `Path`와 `PathP`에서
모두 사용할 수 있습니다. `path i => p(~i)`에서 `~i`는 차원의 방향을
뒤집습니다. 차원 변수는 선언된 범위 안에서만 유효하고 일반 함수의
인자로 전달할 수 없습니다.

## 타입에 쓰이는 지역 정의

```jhl
def witness(x: Bool): Sigma(y: Bool, Path(y, x)) = (x, refl)
theorem projected(x: Bool): Path(x, x) = let p = witness(x) in snd(p)
theorem answer(): Path(42, 42) = let n = 40 + 2 in refl(n)
```

`snd(p)`의 타입은 `Path(fst(p), x)`입니다. 타입 검사기는 지역 변수
`p`의 정의를 펼쳐 `fst(witness(x))`를 `x`로 계산합니다. 지역에서
정의한 타입과 함수, 경로의 경계에 쓰인 값에도 같은 규칙이 적용됩니다.
`let`으로 묶은 이름은 본문에서만 유효하고, 실행할 때는 계산한 값을
여러 곳에서 공유할 수 있습니다.

## 예제 실행하기

```sh
out/jihoop prove examples/implicit.jhl
printf 'Hello' | out/jihoop run examples/implicit.jhl
```

[예제](../examples/implicit.jhl)는 경로의 타입에서 입력값을 추론합니다.
프로그램은 `Hello!`와 줄바꿈을 출력합니다. 경로의 증명을 지워도 입력값은
실행 중에 그대로 사용할 수 있습니다.
