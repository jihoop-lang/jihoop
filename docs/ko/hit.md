# 고차 귀납 타입

`hit` 선언에서는 점, 경로와 고차 셀을 지정할 수 있습니다. 경로마다 경계가 있고 패턴 매칭의 결과는 그 경계와 일치해야 합니다.

## 원 정의하기

각 예제를 `demo.jhp`로 따로 저장하고 `jihoop check demo.jhp`를 실행하세요.

```jihoop check
hit Circle {
    base: Circle
    loop: Path(Circle, base, base)
}

def reverse(x: Circle) -> Circle {
    match x { base => base, loop(i) => loop(~i) }
}

theorem reverseTwice(x: Circle) -> Path(Circle, reverse(reverse(x)), x) {
    match x { base => refl, loop(_) => refl }
}
```

`loop(i0)`과 `loop(i1)`은 모두 `base`로 줄어듭니다. 차원 `i`가 자유 변수일 때는 항
`loop(i)`에 방향이 남습니다. `reverseTwice`의 루프 분기에서는 차원 반전 두 번이
서로 상쇄됩니다.

의존 매칭에서는 기대 결과가 매칭 대상 변수를 참조할 수 있습니다. 검사기는 각
생성자에 맞게 결과를 특수화하고 본문을 검사합니다. 뒤에 오는 인자가 그 변수에
의존한다면 매칭 전에 그 인자들을 결과 함수 안으로 옮기세요.

## 정사각형 전체 검사하기

토러스에는 점 하나, 루프 두 개와 정사각형 하나가 있습니다.
정사각형 `tile`의 가로 두 변은 `lon`이고 세로 두 변은 `lat`입니다.
네 꼭짓점은 모두 같은 점 `origin`입니다.

첫 번째 원으로 사영해 봅시다. 가로 두 변은 `loop`를 따라가고 세로 두 변은
`base`에 머무릅니다.

```jihoop check
hit Circle { base: Circle, loop: Path(Circle, base, base) }
hit Torus {
    origin: Torus
    lon: Path(Torus, origin, origin)
    lat: Path(Torus, origin, origin)
    tile: PathP(path i => Path(Torus, lon(i), lon(i)), lat, lat)
}

def first(t: Torus) -> Circle {
    match t {
        origin => base
        lon(i) => loop(i)
        lat(j) => base
        tile(i, j) => loop(i)
    }
}
```

위의 선언에서 `tile`의 타입은
`PathP(path i => Path(Torus, lon(i), lon(i)), lat, lat)`입니다. `i`를 어느 끝에
고정해도 `lat(j)`를 얻습니다. `j`를 고정하면 `lon(i)`를 얻습니다. 마지막 경우에
`loop(j)`를 반환해 보세요. 네 꼭짓점은 여전히 `base`로 가지만 열린 변에서 일치하지
않아 검사기가 이 사상을 거부합니다.

## 매개변수와 귀납 가설

매개변수는 생성자의 앞쪽에 명시하는 인자입니다. 패턴은 필드와 차원만 바인딩합니다.
각 재귀 필드는 필드 순서대로 귀납 가설을 하나씩 제공하며 `with (...)`로 받을 수
있습니다.

```jihoop check
def IsProp(A: Type) -> Type { (x: A) -> (y: A) -> Path(A, x, y) }

hit Mere(A: Type) {
    wrap(x: A): Mere(A)
    squash(x: Mere(A), y: Mere(A)): Path(Mere(A), x, y)
}

def lift[A: Type, B: Type](f: A -> B, proof: IsProp(B), t: Mere(A)) -> B {
    match t {
        wrap(x) => f(x)
        squash(x, y, i) with (u, v) => proof(u, v, i)
    }
}
```

점을 만들려면 `wrap(Bool, true)`라고 씁니다. `squash`에서 `u`와 `v`는 두 재귀
인자에 대한 결과입니다. 메서드는 왼쪽 끝점에서 `u`를, 오른쪽 끝점에서 `v`를
반환해야 합니다. `B`가 명제라는 증명이 이 경로를 줍니다. 양쪽 끝에서 `u`만
반환하면 두 번째 조건을 놓치게 됩니다.

## 우주 수준

아래 상자에는 타입 자체를 포함해 어떤 타입의 값이든 넣을 수 있습니다.
`pack(Type, Bool)`에서 매개변수 `Type`은 `Type1`에 속하므로 상자의 타입은
`Box.{1}(Type)`입니다. 상자를 여는 함수도 입력에서 같은 수준을 추론합니다.

```jihoop check
hit Box.{u}(A: Type.{u}) : Type.{u} {
    pack(x: A): Box(A)
}

def unpack.{u}[A: Type.{u}](b: Box.{u}(A)) -> A {
    match b { pack(x) => x }
}

theorem large : Path(Type, unpack(pack(Type, Bool)), Bool) { refl }
```

타입족은 선언한 우주에서 끝나며 기본값은 `Type`입니다. 수준 매개변수에 어떤 값을
넣어도 필드와 인덱스의 타입은 선언한 수준을 넘을 수 없습니다. 예를 들어
`hit T : Type1 { tag(A: Type): T }`에는 작은 타입을 담을 수 있습니다.
결과를 `Type`으로 바꾸면 같은 수준의 필드에 우주 자체를 담게 되어 거부됩니다.
서로 다른 두 우주의 필드를 쓰려면 결과에 `Type.{max(u, v)}`를 지정하세요.

선언과 상호 귀납 블록 내부의 재귀 참조는 선언한 수준을 유지합니다. 외부에서는
`Box.{1}`처럼 수준을 명시하거나 앞에 오는 타입 인자에서
[수준을 추론](cubical.md#우주-매개변수)하게 할 수 있습니다. 제약이 없는 수준은
0입니다. 생성자는 타입족의 수준을 물려받고 패턴 매칭은 대상의 타입에서 수준을
알아냅니다. [큰 타입족 예제](../../examples/large_families.jhp)는 경로 생성자가 있는
절단, 다른 우주로 가는 함수와 경로 위의 계산을 보여 줍니다.

## 재귀 경로와 정사각형

생성자는 셀 전체를 인자로 받을 수 있습니다. `p: Path(X, x, y)`가 있으면
귀납법으로 `x`와 `y`의 상과 그 상을 잇는 경로를 얻습니다.
`s: Path(Path(X, x, y), p, q)`에서는 `p`와 `q`의 상을 잇는 정사각형을
얻습니다. 이 정사각형의 `(i, j)`에서의 값은 `s(i, j)`에 귀납법을 적용한
결과입니다.

저장소에서 `jihoop check examples/higher_fields.jhp`를 실행하세요.
[캔버스 예제](../../examples/higher_fields.jhp)는 임의의 정사각형을 각 점에서
다시 읽습니다. 메서드의 `square(i, j)`에서 인자의 순서를 바꾸면 경계 오류가
발생합니다. 두 번째 예제의 경로는 같은 타입족의 **서로 다른** 올을 잇습니다.
귀납 가설은 중간 인덱스마다 동기를 적용한 타입 위의 `PathP`입니다.

재귀 인자의 열린 면은 각각 앞선 직접 재귀 필드나 그 필드에 가지 인자나 차원을 적용한
값으로 계산되어야 합니다. 타입족의 매개변수와 우주 수준을 유지해야 하며
인덱스에는 기존 [구조적 제약](families.md)이 적용됩니다. 같은 상호 귀납 블록의
다른 타입에서 경로를 가져올 수도 있습니다. 재귀 경로에서 불리언으로 가는 함수
같은 음의 출현은 여전히 거부합니다.

## 계산과 적용 범위

- 각 생성자는 중첩된 `Path`나 `PathP` 안에서도 원래 매개변수를 적용한 해당 타입족을 반환해야 합니다. 필드는
  앞선 비재귀 필드에 의존할 수 있습니다. 직접 재귀 필드는 그 타입족이나
  [상호 귀납 블록](families.md)의 다른 구성원에 새 인덱스를 줄 수 있습니다.
  `Bool -> Tree` 같은 [가지 함수](w-types.md)는 가지마다 귀납 가설을 줍니다.
  [중첩 재귀](nested.md)는 `List(Tree(A))` 같은 필드도 지원합니다.
  [집합 절단](https://jihoop-lang.github.io/libmath/docs/ko/quotients/#재귀-경로-필드)은 경로 필드의 한 가지 용례입니다.
  그룹마다 최대 128개 생성자를 허용합니다.
- 경계는 앞선 생성자, 재귀 입력, 형식적인 인덱스 강제 변환과 이 항들의 동질 합성을
  쓸 수 있습니다. 상호 귀납 블록에서 검사기는 의존 관계 순으로 생성자를
  정렬합니다. 경로를 포함한 모든 생성자에 메서드가 필요하며 순서는 자유입니다. 각
  필드를 바인딩한 뒤 경로 한 겹마다 차원을 하나씩 바인딩합니다. 쓰지 않는
  바인더에는 `_`를 씁니다. 빈 매칭이나 첫 메서드가 재귀적인 경우에는 기대 결과
  타입이나 `return` 절이 필요합니다.
- [제거](../../compiler/cubical/eliminate.jhp)는 열린 셀과 동질 상자에서
  계산됩니다. 재귀자는 밑면과 옆면에 사상을 적용한 뒤 고정된 목표 타입에서
  `hcomp`를 만듭니다. 의존 제거자는 원래의 채움 항을 따라 동기 안에서 `comp`를
  씁니다. 매칭을 검사할 때 이 선택을 기록합니다. 기존 의존 제거자의 동기를 상수로
  특수화해도 `comp` 규칙은 유지됩니다. 두 특수화 순서와 합성 경로를 면에 쓰는
  정육면체는 [경로 필드 테스트](https://github.com/jihoop-lang/libmath/blob/main/tests/pathfields.jhp)를 참고하세요.
- [합성](../../compiler/cubical/hitbox.jhp)은 매개변수의 변화를 따라 의존 관계
  순으로 필드를 옮깁니다. 계산한 끝점이 들어간 면에는 보정용 상자가 필요할 수
  있습니다. 규칙은
  [Coquand, Huber와 Mörtberg의 논문 3.2~3.4절](https://arxiv.org/abs/1802.01170)을
  따릅니다. 빈 상자를 포함한 형식적 상자가 정규형에 남을 수 있습니다. `Nat`처럼 점
  생성자와 이산 필드만 있는 닫힌 타입에는 이산 자료의 상수 합성 규칙을 씁니다.
- 컴파일러는 논리 영역에서만 고차 귀납 타입을 허용합니다. 내부 고차 계산이
  정규화되면 일반 코드에서 불 값이나 페이로드가 없는 합 타입을 다루는 검사된
  정의를 호출할 수 있습니다.
  [큐비컬 검사기의 한도와 신뢰 가정](cubical.md#적용-범위와-신뢰)이 적용됩니다.

[libmath의 원과 토러스](https://jihoop-lang.github.io/libmath/docs/ko/hit/)에서 이 문법으로 감김수를 계산하는 과정을 볼 수 있습니다.
