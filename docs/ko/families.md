# 상호 귀납과 인덱스가 있는 고차 귀납 타입

타입족은 인덱스마다 서로 다른 타입을 줄 수 있습니다. 상호 귀납 블록에서는 여러
타입족이 서로를 참조할 수 있습니다. [grove.jhp](../../lib/libmath/data/grove.jhp)는
두 기능을 함께 씁니다. 나무는 숲을 담고 숲은 나무를 담을 수 있으며 둘 다 노드 수를
추적합니다.

저장소 최상위 디렉터리에서 컴파일러를 빌드하고 예제를 실행해 보세요.

```sh
./dev
out/jihoop check lib/libmath/families.jhp
out/jihoop run examples/grove.jhp
out/jihoop run examples/sheets.jhp
```

숲 예제는 `mixed`, `mixed`, `green`을 출력합니다. 잎 두 개를 맞바꿔도 색 검사
결과는 같습니다. 나무를 다시 칠하면 초록색이 됩니다. 이중 덮개 예제는 0바퀴,
1바퀴, 2바퀴를 돈 뒤 각각 `red`, `blue`, `red`를 출력합니다. 반대쪽 시트에서
시작하려면 `-- blue`를 붙이세요.

아래 각 예제를 `demo.jhp`로 따로 저장하고 `jihoop check demo.jhp`로 검사할 수 있습니다.

## 매개변수와 인덱스

```jihoop check
import "@libmath/data/nat.jhp" { Nat, suc, zero }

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
가설의 타입이 보존되어야 합니다. 더 복잡한 경우에는 `return`을 쓰세요.
[벡터 라이브러리](../../lib/libmath/data/vector.jhp)에 두 가지 형식이 모두 있으며
인자의 길이가 꼭 `suc(n)`이어야 하는 `vecHead` 연산도 있습니다.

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

## 두 기능 결합하기

[나무와 숲의 타입족](../../lib/libmath/data/grove.jhp)에는 루트에서의 루프와 크기가
같은 이웃 나무를 맞바꾸는 경로가 있습니다. 아래 매칭의 결과는 원래 크기의
나무입니다. 자식들에 대한 재귀 가설은 더 작은 크기의 숲입니다.

```jihoop check
import "@libmath/data/grove.jhp" { Forest, Tree, bare, grow, node, swapTrees, twist }
import "@libmath/data/nat.jhp" { Nat }

def invert[n: Nat](t: Tree(Bool, n)) -> Tree(Bool, n) {
    match t return { Tree(k, _) => Tree(Bool, k), Forest(k, _) => Forest(Bool, k) } {
        node(k, a, _) with (xs) => node(Bool, k, !a, xs)
        twist(k, a, _, i) with (xs) => twist(Bool, k, !a, xs, i)
        bare => bare(Bool)
        grow(k, m, _, _) with (x, xs) => grow(Bool, k, m, x, xs)
        swapTrees(k, m, _, _, _, i) with (u, v, xs) => swapTrees(Bool, k, m, u, v, xs, i)
    }
}
```

[실행 예제](../../examples/grove.jhp)는 모든 라벨을 검사합니다. `swapTrees`
메서드에서는 두 불 값의 검사 순서가 결과에 영향을 주지 않음을 증명하는 경로를
사용합니다.

## 경로를 따라 인덱스 옮기기

[이중 덮개](../../lib/libmath/topology/sheets.jhp)는 `Sheet : Circle -> Type`을
선언합니다. 두 점 `red`와 `blue`는 `base` 위에 있습니다. 경로 `rise`의 타입은
`PathP(path i => Sheet(loop(i)), red, blue)`입니다. 다른 경로 `fall`도 `loop` 위에
있으며 양 끝점이 뒤바뀌어 있습니다.

```jihoop check
import "@libmath/foundations/cubical.jhp" { sym }
import "@libmath/topology/circle.jhp" { base, loop }
import "@libmath/topology/sheets.jhp" { Sheet, blue, dye, red, undyeDye }

def lap(z: Sheet(base)) -> Sheet(base) {
    transport(path i => Sheet(loop(i)), z)
}

theorem observed : Path(Bool, dye(lap(red)), false) { refl }
theorem lifted : Path(Sheet(base), lap(red), blue) { sym(undyeDye(lap(red))) }
```

함수 `dye`는 불 값의 부정에 `ua`를 적용해 얻은 타입족으로 가는 사상입니다. 이
예제에서는 관찰할 비트를 직접 계산합니다. `Sheet`의 점 사이의 경로에는 역법칙을
사용합니다. 라이브러리는 원 위의 각 점에 대해
`sheetEquiv(x) : Equiv(Sheet(x), Color(x))`를 증명합니다.

다른 예는
[인덱스가 있는 동일성 타입](../../lib/libmath/foundations/identity.jhp)입니다. 생성자
`same(A, x)`는 인덱스 `x`에 있습니다. 귀납법으로 `Id(A, x, y)`가 `Path(A, x, y)`와
동치임을 증명합니다.
[루프에 적용한 예제](../../lib/libmath/topology/idloops.jhp)에서는
`Id(Circle, base, base)`를 정수와 동일시합니다. `pathToId(loop)`와
`same(Circle, base)`가 같다면 한 바퀴와 0바퀴가 같아집니다. `idDistinct` 정리는
그런 등식에서 임의의 작은 타입의 원소를 이끌어 냅니다.

## 계산과 적용 범위

- 상호 귀납 그룹의 모든 타입은 매개변수의 타입과 순서가 같습니다. 이름은 달라도
  됩니다. 인덱스 타입은 각자 다를 수 있습니다. 의존적인 인덱스는
  `(x: A) -> Path(A, x, x) -> Type`으로 씁니다. 각 인덱스 타입과 생성자 필드는
  작아야 합니다.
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

## 독립 검증

[CheckFamilies.agda](../../tests/CheckFamilies.agda)는 상호 귀납으로 정의한 나무와
숲의 사상 및 항등 법칙, 이중 덮개 동치, 동일성 및 루프에 관한 논증을 손으로 옮긴
파일입니다. 내장 모듈과 앞선 두 번역만 사용합니다. Agda 2.8.0과 파일에 지정한
`--safe --cubical` 옵션으로 검사합니다.

```sh
mkdir -p out/agda
cp tests/CheckUa.agda tests/CheckHit.agda tests/CheckFamilies.agda out/agda/
(cd out/agda && agda --no-libraries --ignore-interfaces CheckFamilies.agda)
```

두 검사기의 계산 규칙은 다를 수 있습니다. 예를 들어 jihoop에서는 `turnColor(z)`를
`refl`로 증명할 수 있습니다. Agda 2.8.0에서는 `z`가 변수이면 운반이 더 계산되지
않습니다. 번역에서는 두 점의 경우를 각각 증명하고 역법칙으로 일반적인 결과를
얻습니다. 이 검사는 수학적 내용에 독립적인 근거를 제공합니다. 번역과 jihoop 검사기
자체의 정확성은 형식적으로 증명되지 않았습니다.
