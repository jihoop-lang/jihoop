# Jihoop의 인덱스가 있는 타입 족

[English](indexed.md) · [언어 안내서](language.ko.md) · [구조적 귀납법](induction.ko.md)

[벡터 예제](../examples/indexed.jhl)는 두 원소의 값을 각각 1씩 늘린 뒤 첫 원소를
읽고, 결과가 42라는 사실을 증명합니다.

```sh
out/jihoop prove examples/indexed.jhl
out/jihoop run examples/indexed.jhl
```

## 다른 함수에 타입 족 넘기기

`out/jihoop run examples/slots.jhl`은 `42`를 출력합니다.
[슬롯 예제](../examples/slots.jhl)의 `Slot(A, true)`는 `A` 타입의 값이 있어야
만들 수 있습니다. `read`의 결과 타입은 이 인덱스에 따라 달라집니다.
`true`일 때는 저장한 값을, `false`일 때는 불리언을 돌려줍니다.
`Ready(Slot, U64)`와 `Available(Slot(U64))`는 모두 `Slot(U64, true)`로
계산됩니다. `filled(U64, 42)`를 `idle(U64)`로 바꾸면 `load`에 인자를
넘길 때 타입 오류가 납니다.

## 매치의 결과 타입 정하기

```jhl
pub data Nat = zero | suc(n: Nat)

pub hit Vec(A: Type): Nat -> Type {
    VNil: Vec(A, zero)
    VCons(k: Nat, head: A, rest: Vec(A, k)): Vec(A, suc(k))
}

pub def size[A: Type, n: Nat](xs: Vec(A, n)): Nat =
    match xs {
        VNil => zero,
        VCons(_, _, _) with (k) => suc(k)
    }

pub theorem lengthLaw[A: Type, n: Nat](xs: Vec(A, n)): Path(Nat, size(xs), n) =
    match xs return { Vec(k, v) => Path(Nat, size(v), k) } {
        VNil => refl,
        VCons(_, _, _) with (ih) => path i => suc(ih(i))
    }
```

`A`는 모든 생성자에서 같은 값을 유지하는 매개변수입니다. `VNil(Bool)`처럼
생성자를 호출할 때 첫 인자로 넘깁니다. 길이는 인덱스입니다. 각 생성자가
결과의 인덱스를 정하고, 재귀 필드마다 다른 인덱스를 사용할 수 있습니다.

`return`에서는 길이 `k`와 그 길이의 벡터 `v`를 차례로 바인딩합니다.
`VNil`의 증명 목표는 `Path(Nat, size(VNil(A)), zero)`가 됩니다.
`VCons` 분기에서 `ih`는 길이가 하나 짧은 꼬리 벡터에 대한 증명입니다.
이 경로의 각 지점에 `suc`를 적용하면 귀납 단계가 완성됩니다.

`return`을 생략하면 검사기는 기대 타입에서 인덱스와 값을 추상화할 수 있습니다.
새 변수를 도입해 그 결과가 올바른 타입 족인지 검사하고, 원래 인자를 대입했을 때
기대 타입과 일치하는지 다시 확인합니다. 인덱스에 따라 결과 타입이 달라질 때는
`return`을 직접 쓰는 편이 좋습니다. 예제의 `head`는 길이가 `suc(n)`인
벡터만 받습니다. 결과 타입 족은 길이가 0이면 `Bool`, 양수이면 `A`입니다.
길이가 정해져 있어도 두 분기를 모두 검사합니다.

`lengthLaw`의 본문은 `by { induction xs; simp }`로 쓸 수도 있습니다.
예제의 `mappedLength`에서는 이 두 전술로 `map`이 길이를 보존함을 증명합니다.
`induction`은 `xs`와 그 길이 `n`을 함께 추상화합니다. 인덱스는 균일
매개변수와 독립적인 지역 변수여야 합니다. `suc(n)`처럼 길이가 정해져
있으면 `match`를 직접 작성하세요. 원래 길이의 다른 벡터를 임의의
길이에서도 사용할 수 있다고 가정한 결과 타입 족은 검사기가 거부합니다.

## 타입이 변하는 경로 채우기

두 길이를 잇는 경로를 따라 벡터의 타입도 바뀝니다. `fill`을 쓰면 이
변화에 따라 값이 움직이는 경로를 만들 수 있습니다. 다음 예제는
임의의 타입 경로에 대해 작동합니다.

```jhl
theorem line[A: Type, B: Type](p: Path(Type, A, B), x: A):
    PathP(path i => p(i), x, transport(path i => p(i), x)) = fill(i => p(i), x, {})
```

`{}`는 옆면이 없다는 뜻입니다. 경로는 `x`에서 시작해 이를 운반한
값에서 끝납니다. `p: Path(A, x, y)`에 대해
`fill(i => A, x, { i1 = i1 => p(i) })`처럼 옆면도 줄 수 있습니다.
차원 변수 `i`는 타입 족과 각 옆면의 본문에서만 유효합니다. 시작값과
면 조건에서는 바깥 이름을 사용합니다. 검사기는 각 옆면이 시작값에서
출발하는지, 겹치는 면이 일치하는지, 결과 경로의 끝점이 선언과 맞는지
확인합니다.

## 인덱스를 따라 한 바퀴 돌기

[`libmath`의 `lambda` 브랜치](https://github.com/jihoop-lang/libmath/tree/lambda)를
`../libmath`에 내려받았다면 라이브러리 파일을 검사하고
[이중 덮개 예제](../examples/libmath-sheets.jhl)를 실행해 보세요.
예제는 `@libmath/topology/sheets.jhl`을 가져옵니다. `--package` 옵션으로
이 접두사에 대응하는 로컬 디렉터리를 지정합니다.

```sh
out/jihoop prove ../libmath/data/vector.jhl
out/jihoop prove ../libmath/foundations/identity.jhl
out/jihoop prove ../libmath/topology/sheets.jhl
out/jihoop run --package libmath ../libmath examples/libmath-sheets.jhl </dev/null
printf 'blue\n' | out/jihoop run --package libmath ../libmath examples/libmath-sheets.jhl
```

두 실행 결과는 각각 `red blue red`와 `blue red blue`입니다. 시작 색은
표준 입력으로 정합니다. 한 단계마다 라이브러리의 `turnSheet`를 사용해
인덱스의 루프를 따라 점을 운반합니다. 라이브러리는 이 운반의 결과를
`dye`로 읽으면 색이 어떻게 바뀌는지 증명합니다. 예제에서는 한 바퀴와
두 바퀴를 돈 뒤의 색을 확인합니다.

인덱스가 있는 경로 생성자는 차원 변수가 움직일 때마다 해당 인덱스에
맞는 타입으로 분기 본문을 검사합니다. 정사각형은 네 개의 변 전체에서
경로가 일치해야 합니다.
점 생성자를 경로 생성자보다 먼저 선언하고, 분기에서는 일반 필드 뒤에
차원 변수를 쓰세요. 이 단일 인덱스 문법의 재귀 필드는 해당 타입 족을
직접 사용해야 하며 모든 매개변수의 값을 그대로 유지해야 합니다.

인덱스만 바뀌는 운반의 결과를 바로 매치하면 네이티브 컴파일러는
매치의 본문을 펼쳐 동작을 계산할 수 있습니다. 중간에 지역 `let`이
있어도 됩니다. 타입 검사를 통과한 프로그램도 실행 파일로 변환되지 않을 수
있습니다. 예를 들어 결과를 읽는 함수가 `opaque`이면 컴파일러는 그 본문으로
운반의 동작을 계산할 수 없어 빌드를 거부할 수 있습니다.

## 거부되는 예제 확인하기

다음 프로그램은 서로 다른 인덱스의 값을 비교하려 합니다.
`wrong.jhl`에 저장하고 `out/jihoop check wrong.jhl`을 실행해 보세요.

```jhl
hit Tag: Bool -> Type { mk(i: Bool): Tag(i) }
def wrong(b: Bool, x: Tag(b), y: Tag(b)): Path(Tag(b), x, y) =
    match x return { Tag(k, z) => Path(Tag(k), z, y) } { mk(i) => refl }
```

검사기는 `y`에서 `expected Tag(k), found Tag(b)`를 보고합니다. 결과 타입
족은 모든 인덱스 `k`에서 성립해야 하지만 `y`의 타입은 여전히 원래 인덱스
`b`에 의존합니다. 한 인자에 대한 반사성을 증명하려면 `return` 절에
`Path(Tag(k), z, z)`를, 함수의 결과 타입에 `Path(Tag(b), x, x)`를 쓰세요.

`out/jihoop test tests/regression/indexed-*`를 실행하면 통과해야 할 예제와
거부해야 할 예제를 함께 검사합니다. [인덱스가 움직이는 정사각형](../tests/regression/indexed-moving-square.jhl),
[함수의 입력 타입 안에 숨긴 재귀 참조](../tests/regression/indexed-negative-alias.reject),
[서로 다른 인덱스의 값을 잇는 잘못된 경로](../tests/regression/indexed-path-endpoint.reject)가
포함됩니다. [운반 테스트](../tests/regression/indexed-transport-projection.reject)에서는
타입 매개변수를 임의의 루프를 따라 운반한 뒤 그 안의 값이 원래와 같다는
주장을 `refl`만으로는 증명할 수 없다는 점을 확인합니다.
