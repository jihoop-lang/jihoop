# 초한기수

자연수 두 개로 만든 순서쌍에는 하나도 빠짐없이 번호를 붙일 수 있습니다.
그렇다면 0과 1로 이루어진 모든 무한 수열에도 자연수로 번호를 붙일 수 있을까요?
[기수 라이브러리](../../lib/libmath/cardinal.jhp)는 순서쌍을 열거하는 방법을 증명하고,
무한 이진 수열의 목록을 어떻게 만들어도 그 목록에서 빠지는 수열을 구성합니다.

저장소에서 [대각선 예제](../../examples/cardinal.jhp)를 실행해 보세요.

```sh
./dev
out/jihoop check lib/libmath/cardinal.jhp
out/jihoop run examples/cardinal.jhp -- 010 100 110
```

```text
row 0     010
row 1     100
row 2     110
diagonal  000
missing   111
```

행의 수와 각 행의 길이만 같으면 원하는 이진수 표를 넣어 볼 수 있습니다.
마지막 줄은 $i$번째 자리에서 $i$번째 행과 다릅니다. 따라서 어느 행과도
일치하지 않습니다. 무한한 표에서도 같은 논법이 성립합니다.

아래 예제는 각각 독립된 파일입니다. 증명을 `demo.jhp`로 저장하고
`jihoop check demo.jhp`를 실행하거나 예제 옆의 검사 버튼을 누르세요.

## 자연수 두 벌과 격자

`aleph0`은 `Nat`의 크기입니다. 자연수 두 벌을 짝수 자리와 홀수 자리에
번갈아 넣으면 자연수 한 벌과 전단사를 이룹니다. 격자에는 두 좌표의 합이
작은 순서대로 번호를 붙입니다. 합이 같으면 첫 좌표가 작은 쪽을 먼저
방문하므로 순서는 $(0,0),(0,1),(1,0),(0,2),(1,1),(2,0),\ldots$입니다.

$$
\operatorname{pair}(x,y) = x + \frac{(x+y)(x+y+1)}{2}
$$

[순서쌍 증명](../../lib/libmath/cardinal/pairing.jhp)은 이 식으로 매긴 번호와
대각선을 따라 걸으며 얻은 순서쌍을 비교합니다. `pairUnpair`와
`unpairPair`는 어느 방향으로 왕복하든 원래 입력으로 돌아옴을 증명합니다.

```jihoop check
import "@libmath/cardinal/arithmetic.jhp" { cardAdd, cardMul }
import "@libmath/cardinal/countable.jhp" { CountablyInfinite, aleph0, aleph0Add, aleph0Mul }
import "@libmath/cardinal/pairing.jhp" { pairNat, unpairNat, unpairPair }
import "@libmath/data/nat.jhp" { Nat, suc, zero }
import "@libmath/foundations/product.jhp" { Prod }

theorem secondDiagonal : Path(Prod(Nat, Nat),
    unpairNat(suc(suc(suc(zero)))), (zero, suc(suc(zero)))) { refl }

theorem grid(x: Nat, y: Nat)
    -> Path(Prod(Nat, Nat), unpairNat(pairNat(x, y)), (x, y)) {
    unpairPair(x, y)
}

theorem twoLists : CountablyInfinite(cardAdd(aleph0, aleph0)) { aleph0Add }
theorem allPairs : CountablyInfinite(cardMul(aleph0, aleph0)) { aleph0Mul }
```

`finiteCard(n)`은 [자리가 정확히 n개인 타입](../../lib/libmath/data/slots.jhp)의
크기입니다. `finiteLTAleph0(n)`은 $n<\aleph_0$을 증명합니다.
$\aleph_0$에 유한 기수를 더하거나, 양의 유한 기수를 곱하거나, 양의 유한
기수를 지수로 거듭제곱해도 크기가 같습니다. 지수가 0일 때는 주의해야
합니다. 공집합에서 출발하는 함수는 정확히 하나이므로 $0^0$을 포함해
어떤 기수의 0제곱도 1입니다.

## 크기가 같다는 뜻

`SetObject`는 작은 타입과 그 타입이 집합이라는 증명의 쌍입니다.
그 크기는 `cardinality(X)`로 씁니다. `s`가 `IsSet(A)`의 증명이면
`card(A, s)`로 써도 됩니다. 두 기수가 같을 필요충분조건은 두 집합 사이에
전단사가 존재한다는 것입니다. [명제 절단](quotients.md)은 전단사의
존재만 기록하므로 여기서 특정 전단사를 꺼낼 수는 없습니다.

```jihoop check
import "@libmath/cardinal/basic.jhp" { Cardinal, cardPath, cardinalEquality, cardinality }
import "@libmath/category/category.jhp" { SetObject }
import "@libmath/foundations/truncation.jhp" { Trunc }

theorem fromBijection(X: SetObject, Y: SetObject, e: Equiv(fst(X), fst(Y)))
    -> Path(Cardinal, cardinality(X), cardinality(Y)) {
    cardPath(X, Y, e)
}

theorem fromSize(X: SetObject, Y: SetObject,
    p: Path(Cardinal, cardinality(X), cardinality(Y)))
    -> Trunc(Equiv(fst(X), fst(Y))) {
    fst(cardinalEquality(X, Y))(p)
}
```

어떤 전단사가 쓰였는지 잊는다는 생각은
[호모토피 타입 이론 교재의 10.2절](https://homotopytypetheory.org/wp-content/uploads/2013/03/hott-online-611-ga1a258c.pdf#page=358)에서도
살펴볼 수 있습니다. 여기서 `SetObject`는 `Type1`에 속해 `SetTrunc`에
넣을 수 없습니다. [구현](../../lib/libmath/cardinal/basic.jhp)에서는 작은 명제를
값으로 갖는 모든 질문에 대해 집합이 주는 답을 기록합니다. 그중 하나가
어떤 집합과 `X` 사이에 동치가 존재하는지 묻는 질문입니다. `fromSize`의
증명은 바로 이 질문을 이용합니다. `Cardinal`은 `Type2`에 속하며
`cardinalSet`은 이 타입이 집합임을 증명합니다.

`Type1`의 명제에는 `cardInd`, 작은 명제에는 `cardProp`, 등식에는
`cardLaw`를 쓰면 실제 집합으로 주어진 기수에 대해 증명하는 문제로
바뀝니다. `mapCard`와 `combineCards`는 집합의 연산을 기수에 옮깁니다.
`cardTrans`는 질문에 대한 답의 경로를 합성해 기수 등식을 잇습니다.

| 표현 | 뜻 |
| --- | --- |
| `CardLE(x, y)` | 크기가 $x$인 집합에서 크기가 $y$인 집합으로 가는 단사가 존재함 |
| `CardLT(x, y)` | 위 방향으로 단사가 존재하고 반대 방향으로는 존재하지 않음 |
| `CardOnto(x, y)` | 첫 집합에서 둘째 집합으로 가는 전사가 존재함 |
| `cardAdd(x, y)`, `cardMul(x, y)` | 분리합과 데카르트 곱의 크기 |
| `cardPow(x, y)` | $x^y$, 곧 둘째 집합에서 첫 집합으로 가는 함수들의 집합의 크기 |
| `cardSum(I, X)`, `cardProduct(I, X)` | 집합족의 의존 합과 의존 곱의 크기 |

`AtMostCountable(x)`는 $x\le\aleph_0$, `CountablyInfinite(x)`는
$x=\aleph_0$, `DedekindInfinite(x)`는 $\aleph_0\le x$를 뜻합니다.

## 첫 무한 기수

`FiniteCardinal(x)`는 자연수와 `x`가 그 유한 기수와 같다는 증명의 쌍입니다.
비둘기집 원리로 이 자연수가 유일함을 보입니다. `finiteAdd`, `finiteMul`,
`finitePow`는 유한 기수에서 세 연산이 자연수 산술과 일치함을 증명합니다.

배중률 아래에서 `finiteIffBelowAleph0`는 유한하다는 것과 $x<\aleph_0$이
동치임을 보입니다. 자연수 집합에서 정렬 집합으로 가는 단사가 없다면
그 정렬 집합을 자연수의 유한한 시작 구간 안에 넣을 수 있습니다. 양방향으로
단사가 생길 때까지 상계를 낮추면 정확한 크기를 얻습니다. 따라서 정렬 가능한
무한 집합에는 항상 자연수 집합에서 출발하는 단사가 있습니다.

```jihoop check
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/finiteorder.jhp" { FiniteCardinal }
import "@libmath/cardinal/infinity.jhp" { aleph0Least }
import "@libmath/cardinal/order.jhp" { CardLE }
import "@libmath/cardinal/successor.jhp" { WellOrderable }
import "@libmath/foundations/empty.jhp" { Empty }

theorem leastInfinite(em: ExcludedMiddle, x: Cardinal,
    w: WellOrderable(x), infinite: FiniteCardinal(x) -> Empty) -> CardLE(aleph0, x) {
    aleph0Least(em, x, w, infinite)
}
```

## 목록에서 빠지는 수열

`rows`의 행과 열을 모두 `A`로 표시합니다. `cantorDiagonal(rows)`는 대각선의
각 비트를 뒤집어 만든 술어입니다. `diagonalMisses`는 이 술어가 특정 행과
같다고 가정한 뒤 그 행의 번호를 양쪽에 대입해 모순을 이끌어 냅니다.

```jihoop check
import "@libmath/cardinal/cantor.jhp" { CardOnto, cantorDiagonal, diagonalMisses }
import "@libmath/cardinal/continuum.jhp" { continuum, continuumNotEnumerable }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/data/nat.jhp" { Nat }
import "@libmath/foundations/empty.jhp" { Empty }

theorem missed(rows: Nat -> Nat -> Bool, n: Nat)
    -> Path(Nat -> Bool, rows(n), cantorDiagonal(rows)) -> Empty {
    diagonalMisses(rows, n)
}

theorem noList : CardOnto(aleph0, continuum) -> Empty {
    continuumNotEnumerable
}
```

두 행으로 직접 시험해 보세요. `false`가 첫 행, `true`가 둘째 행입니다.
현재 두 행은 `01`과 `11`입니다. `bitAt`을 바꾸고 출력이 새 행들과
어디서 달라지는지 살펴보세요.

```jihoop run
import "@std/io.jhp" { print, println }
import "@libmath/cardinal/cantor.jhp" { cantorDiagonal }

def bitAt(r: Bool, c: Bool) -> Bool { if r { true } else { c } }

def outside(i: Bool) -> Bool { cantorDiagonal[Bool](bitAt, i) }

fn main() {
    print(if outside(false) { "1" } else { "0" })
    println(if outside(true) { "1" } else { "0" })
}
```

`continuum`은 무한 이진 수열의 집합의 크기인 $\mathfrak c=2^{\aleph_0}$입니다.
짝수 자리와 홀수 자리를 나누거나 순서쌍에 번호를 매기면 고전 논리의 가정 없이
$\mathfrak c^2=\mathfrak c$와 $\mathfrak c^{\aleph_0}=\mathfrak c$를
증명할 수 있습니다. 구성적으로 `A -> Bool`은 소속 여부를 판정할 수 있는
부분집합을 나타냅니다. 배중률을 가정하면 모든 부분집합에 특성 함수가 있습니다.

## 알레프와 베트

두 계열 모두 $\aleph_0$에서 출발합니다.
알레프 계열에서 `cardSucc`는 하르톡스 구성을 이용해 다음 정렬 가능한 기수로 나아갑니다.

```diagram flow
ℵ₀ --cardSucc--> ℵ₁ --cardSucc--> ℵ₂
```

[하르톡스 정리](https://people.maths.ox.ac.uk/bays/teaching/b1set/B1.2.pdf#page=30)에서
찾는 것은 주어진 집합으로 가는 단사가 없는 최소 순서수입니다.
[정렬 코드](../../lib/libmath/cardinal/ordercode.jhp)는 소속 여부를 판정할 수 있는
부분집합 위의 정렬 순서를 나타냅니다. 양방향으로 순서를 보존하는 엄격한
증가 함수가 있으면 두 코드를 몫에서 동일시합니다. 이 몫에서 원래 집합으로
가는 단사가 있다면, 각 원소 앞의 시작 구간을 이용해 몫의 정렬 순서에서 자기
자신으로 가면서 치역에 엄격한 상계가 있는 증가 함수를 얻게 됩니다.
[하르톡스 증명](../../lib/libmath/cardinal/hartogs.jhp)은 이게 불가능함을 보이고
최소성까지 증명합니다.

`ExcludedMiddle`은 작은 명제에 대한 배중률입니다. 이 가정 아래
`cardSuccLT`는 정렬 가능한 기수에서 다음 기수가 더 큼을 증명합니다.
`cardSuccLeast`는 원래 집합으로 가는 단사가 없는 정렬 가능한 기수 가운데
다음 기수가 최소임을 보입니다. `cardSuccGap`은 그 사이에 어떤 기수도
있을 수 없음을 보입니다.

베트 계열은 매번 앞 기수를 지수로 삼아 2를 거듭제곱합니다. 따라서
$\beth_1=\mathfrak c$는 정의만으로 성립합니다. `bethDistinct`는 고전 논리의
가정 없이 이웃한 두 기수가 다름을 증명합니다. `bethStep`은 배중률을
받아 단사의 존재와 부재까지 증명합니다.

```jihoop check
import "@libmath/cardinal/aleph.jhp" { aleph, aleph1, aleph1Least }
import "@libmath/cardinal/basic.jhp" { Cardinal, cardinality }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/beth.jhp" { beth, bethDistinct }
import "@libmath/cardinal/countable.jhp" { AtMostCountable, aleph0 }
import "@libmath/cardinal/growth.jhp" { alephLT }
import "@libmath/cardinal/order.jhp" { CardLE, CardLT }
import "@libmath/cardinal/wellorder.jhp" { WellOrdered }
import "@libmath/data/nat.jhp" { Nat, suc, zero }
import "@libmath/foundations/empty.jhp" { Empty }

theorem leastUncountable(em: ExcludedMiddle, W: WellOrdered,
    uncountable: AtMostCountable(cardinality(fst(W))) -> Empty)
    -> CardLE(aleph1, cardinality(fst(W))) {
    aleph1Least(em, W, uncountable)
}

theorem skipOne(em: ExcludedMiddle)
    -> CardLT(aleph0, aleph(suc(suc(zero)))) {
    alephLT(em, zero, suc(suc(zero)), refl)
}

theorem nextPower(n: Nat) -> Path(Cardinal, beth(n), beth(suc(n))) -> Empty {
    bethDistinct(n)
}
```

## 무한 기수의 산술

`cardAddMonoid`와 `cardMulMonoid`는 결합 법칙과 항등원을 제공합니다.
`cardPowAdd`는 분리합 위의 함수를 나누고 `cardPowPow`는 인자를 두 번
받는 함수를 순서쌍 위의 함수로 바꿉니다. `cardPowMonoExponent`는 단사를
따라 함수를 확장할 때 밑이 양수라는 증명과 배중률을 사용합니다.

배중률을 주면 [슈뢰더–베른슈타인 증명](../../lib/libmath/cardinal/bernstein.jhp)이
양방향의 단사로 동치를 만듭니다.
[마르틴 에스카르도의 논법](https://homotopytypetheory.org/2020/01/26/the-cantor-schroder-bernstein-theorem-for-%E2%88%9E-groupoids/)을
이용해 어느 점에 정방향 단사를 적용하고 어느 점에서 반대 방향 단사를
거슬러 갈지 정합니다. `cardLEAntisym`은 이로부터 기수의 등식을 얻습니다.

정렬 가능한 두 무한 기수의 합과 곱은 둘 중 큰 기수와 같습니다.
`infiniteAddMax`와 `infiniteMulMax`가 이 두 등식을 증명합니다.
[제곱 법칙](../../lib/libmath/cardinal/square.jhp)의 핵심은 순서쌍에서 더 큰
좌표를 먼저 비교하고, 그 값이 같으면 사전식으로 비교하는 것입니다.

```jihoop check
import "@libmath/cardinal.jhp" {
    Cardinal, ExcludedMiddle, Nat, aleph, aleph0, aleph1, alephInfinite, alephOrdered, cardAdd,
    cardPow, cardTwo, infiniteAdd, selfPower, suc, zero
}

theorem addCountable(em: ExcludedMiddle)
    -> Path(Cardinal, cardAdd(aleph1, aleph0), aleph1) {
    let h = alephInfinite(em, suc(zero))
    infiniteAdd(em, aleph1, aleph0, alephOrdered(em, suc(zero)), h, h)
}

theorem allEndomaps(em: ExcludedMiddle, n: Nat)
    -> Path(Cardinal, cardPow(aleph(n), aleph(n)), cardPow(cardTwo, aleph(n))) {
    selfPower(em, aleph(n), alephOrdered(em, n), alephInfinite(em, n))
}
```

## 연속체 가설

`ContinuumHypothesis`는 $\mathfrak c=\aleph_1$이라는 명제입니다.
라이브러리는 이 명제의 참과 거짓을 어느 쪽도 가정하지 않습니다.
배중률 아래 연속체 가설이 성립하면 두 기수 사이에 다른 기수가 들어갈 수
없습니다. 역방향인 `chFromGap`에는 이진 수열의 집합을 정렬할 수 있다는
가정이 추가로 필요합니다.

```jihoop check
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/continuum.jhp" { continuum }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/hypothesis.jhp" { ContinuumHypothesis, chNoIntermediate }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/foundations/empty.jhp" { Empty }

theorem noGapUnderCH(em: ExcludedMiddle, ch: ContinuumHypothesis,
    x: Cardinal, lo: CardLT(aleph0, x), hi: CardLT(x, continuum)) -> Empty {
    chNoIntermediate(em, ch, x, lo, hi)
}
```

`GCHAt(x)`는 $2^x=x^+$라는 명제입니다. 정렬 가능한 모든 무한 기수에서
이 명제가 성립한다고 가정하면 `gchBethAleph`가 모든 유한 지수에서
$\beth_n=\aleph_n$임을 증명합니다. 이 가정은 정리의 인자로 받습니다.
가산 선택 공리를 함께 주면 `gchBethAlephOmega`로 첫 극한에서도 두 기수가
같음을 보일 수 있습니다.

## 극한과 쾨니히 정리

`alephOmega`와 `bethOmega`는 가산 분리합으로 만듭니다. 각 원소에는
단계 번호와 그 단계의 값이 함께 들어 있습니다. 단계 번호를 붙이면
각 유한 단계에서 분리합으로 가는 단사를 얻습니다. 배중률을 가정하면
바로 다음 단계를 이용해 분리합이 각 단계보다 더 크다는 것을 보일 수 있습니다.

$$
\aleph_\omega=\sum_{n<\omega}\aleph_n
\qquad
\beth_\omega=\sum_{n<\omega}\beth_n
$$

`alephOmegaLeast`는 분리합이 정렬 가능한 모든 상계 이하임을 증명합니다.
각 단계가 상계보다 엄격히 작으므로 그 단계의 시작 구간을 목표 정렬 안에
넣을 때 가능한 최소 경계를 잡을 수 있습니다. 이 경계들이 모든 단계의
단사를 한꺼번에 정해 줍니다. `bethOmegaLeast`에서는 각 단계의 정렬이
주어지지 않으므로 단사들을 동시에 고르는 데 `CountableChoice`를 씁니다.
단사들과 단계 번호를 곱해도 커지지 않는 상계가 이미 있다면
`bethOmegaBound`를 바로 쓸 수 있습니다.

[쾨니히의 대각선 논법](../../lib/libmath/cardinal/koenig.jhp)은 각 좌표에서
함수의 상에 속하지 않는 값을 찾는 방법을 받습니다. 좌표 $n$에서
번호가 $n$인 모든 행을 피하면 전체 표에 없는 수열 하나를 얻게 됩니다.
베트 극한에서는 바로 다음 단계의 이진 술어를 이용해 빠진 값을 구성합니다.
여기에는 배중률이 필요 없습니다.

```jihoop check
import "@libmath/cardinal/aleph.jhp" { alephOmega }
import "@libmath/cardinal/arithmetic.jhp" { cardPow }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/beth.jhp" { bethOmega }
import "@libmath/cardinal/cantor.jhp" { CardOnto }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/koenig.jhp" { bethOmegaNoEnumeration }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/cardinal/orderedkoenig.jhp" { alephOmegaPowLT }
import "@libmath/foundations/empty.jhp" { Empty }

theorem missingAtLimit : CardOnto(bethOmega, cardPow(bethOmega, aleph0)) -> Empty {
    bethOmegaNoEnumeration
}

theorem moreSequences(em: ExcludedMiddle)
    -> CardLT(alephOmega, cardPow(alephOmega, aleph0)) {
    alephOmegaPowLT(em)
}
```

각 집합에 정렬 순서가 주어지고 배중률을 가정하면 `koenigLT`는
$\sum_i x_i < \prod_i y_i$를 증명합니다. 각 좌표에서 $x_i<y_i$가
성립한다는 조건 아래 목표 집합에서 빠진 최소 원소를 이용합니다.
`bethOmegaPowLT`는 위의 이진 술어 논법으로 베트 극한에서의 엄격한
부등식을 얻습니다.

## 극한 기수와 강극한 기수

어떤 무한 기수보다 작은 기수의 따름기수가 언제나 원래 기수보다 작으면
그 무한 기수를 극한 기수라고 합니다. 작은 기수를 지수로 삼아 2를
거듭제곱해도 언제나 원래 기수보다 작으면 강극한 기수라고 합니다.
배중률 아래에서 정렬 가능한 강극한 기수는 극한 기수입니다.
`aleph0StrongLimit`은 유한 기수의 거듭제곱 법칙을 씁니다.
`alephOmegaLimit`은 첫 알레프 극한보다 작은 기수는 어떤 유한 단계보다도
작다는 사실을 이용합니다.

베트 계열의 분리합 전체를 정렬할 수 있다면 그 정렬을 각 단계에 제한할 수
있습니다. 이때 `bethOmegaLeastOrdered`에는 가산 선택 공리가 필요 없습니다.
$x<\beth_\omega$이면 $x<\beth_n$인 단계를 찾을 수 있으므로
$2^x\le\beth_{n+1}<\beth_\omega$가 성립합니다.

```jihoop check
import "@libmath/cardinal/arithmetic.jhp" { cardPow, cardTwo }
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/beth.jhp" { bethOmega }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/cardinal/stronglimit.jhp" { bethOmegaStrongLimit }
import "@libmath/cardinal/successor.jhp" { WellOrderable }

theorem belowBethLimit(em: ExcludedMiddle, w: WellOrderable(bethOmega),
    x: Cardinal, h: CardLT(x, bethOmega)) -> CardLT(cardPow(cardTwo, x), bethOmega) {
    snd(bethOmegaStrongLimit(em, w))(x, h)
}
```

## 첫 극한을 넘어서

지수가 $\alpha$인 기수 `x`에서 `alephAdvance(x, k)`와 `bethAdvance(x, k)`는
해당 계열의 지수에 $\omega^k$를 더합니다. 깊이가 0이면 한 단계 나아갑니다.
깊이가 1이면 유한 번 나아간 결과들의 극한을 취합니다. 깊이가 하나씩 늘어날
때마다 이전 연산을 가산 번 반복합니다. `alephSeries(x, k, n)`과
`bethSeries(x, k, n)`은 다음 극한에 이르기 전의 각 항을 나타냅니다.

```jihoop check
import "@libmath/cardinal/aleph.jhp" { alephOmega }
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/hierarchy.jhp" { alephAdvance, alephSeriesLT }
import "@libmath/cardinal/natorder.jhp" { omegaOrder }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/cardinal/successor.jhp" { cardSucc, orderedSize }
import "@libmath/data/nat.jhp" { suc, zero }

theorem omegaPlusOne : Path(Cardinal,
    alephAdvance(alephOmega, zero), cardSucc(alephOmega)) { refl }

theorem omegaBeforeOmegaSquared(em: ExcludedMiddle)
    -> CardLT(alephOmega, alephAdvance(aleph0, suc(suc(zero)))) {
    alephSeriesLT(em, aleph0, suc(zero), suc(zero), orderedSize(omegaOrder))
}
```

연산을 적용하는 순서가 중요합니다. 예를 들어 $\omega$만큼 나아간 다음
$1$만큼 나아가면 지수는 $\omega+1$이 됩니다. 이 연산들을 유한 번
합성해 $\omega^\omega$ 미만의 지수를 표현할 수 있습니다. 라이브러리는
이 연산과 그 상계에 관한 증명을 제공합니다. 임의의 순서수 표기를 읽는
파서나 임의의 두 기수가 같은지 판정하는 기능은 없습니다.

## 모듈과 검증

전체를 불러오려면 `@libmath/cardinal.jhp`를 쓰세요. 아래 경로는
`@libmath/cardinal/`을 기준으로 합니다.

| 모듈 | 제공하는 내용 |
| --- | --- |
| [basic.jhp](../../lib/libmath/cardinal/basic.jhp), [order.jhp](../../lib/libmath/cardinal/order.jhp) | 기수, 동등성과 비교 |
| [laws.jhp](../../lib/libmath/cardinal/laws.jhp), [power.jhp](../../lib/libmath/cardinal/power.jhp), [exponent.jhp](../../lib/libmath/cardinal/exponent.jhp) | 산술과 단조성 |
| [finitearithmetic.jhp](../../lib/libmath/cardinal/finitearithmetic.jhp), [infinity.jhp](../../lib/libmath/cardinal/infinity.jhp) | 유한 기수의 산술, 비둘기집 원리와 첫 무한 기수 |
| [countable.jhp](../../lib/libmath/cardinal/countable.jhp), [sequences.jhp](../../lib/libmath/cardinal/sequences.jhp) | 가산성, 칸토어 공간과 베르 공간 |
| [successor.jhp](../../lib/libmath/cardinal/successor.jhp), [maximum.jhp](../../lib/libmath/cardinal/maximum.jhp) | 따름기수, 비교, 무한 기수의 산술 |
| [growth.jhp](../../lib/libmath/cardinal/growth.jhp), [hypothesis.jhp](../../lib/libmath/cardinal/hypothesis.jhp) | 알레프와 베트 계열, 연속체 가설과 일반화 연속체 가설 |
| [stronglimit.jhp](../../lib/libmath/cardinal/stronglimit.jhp) | 공종 수열, 극한 기수와 강극한 기수 |
| [hierarchy.jhp](../../lib/libmath/cardinal/hierarchy.jhp), [orderedkoenig.jhp](../../lib/libmath/cardinal/orderedkoenig.jhp) | 반복 극한과 상계, 쾨니히 부등식 |

[사용 예제](../../tests/cardinal.jhp)는 라이브러리가 제공하는 연산으로 증명을
작성합니다. [유한 계산 테스트](../../tests/cardinal.py)는 별도로 대각선을 따라가며
열거 순서를 비교하고, 한 변의 길이가 3 이하인 모든 이진 정사각형 표에
대해 프로그램을 실행합니다. [Cubical Agda로 옮긴 증명](../../tests/CheckCardinal.agda)은
기수 동등성의 의미, 가산 집합의 두 전단사와 베트 극한까지의 구성적 대각선
논법을 독립적으로 확인합니다. [하르톡스 검증](../../tests/CheckHartogs.agda)은
정렬 코드의 몫 위에서 귀납법이 성립하고, 몫 자체와 그 모든 시작 구간을
같은 코드족으로 나타내면 모순이 생김을 보입니다. 실행 방법은
[부트스트랩과 테스트](bootstrap.md)를 참고하세요.
