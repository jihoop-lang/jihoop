# 선다발과 전역 단면

[사영직선](projective.md) 위에 있는 $\mathcal O(1)$의 한 단면이
한 차트에서는 $2+3t$, 다른 차트에서는 $3+2u$로 보일 수 있습니다.
같은 단면을 나타내는지 확인하려면 $u=t^{-1}$을 대입하고
첫 번째 차트의 기저로 바꾸면 됩니다.

$$
t(3+2t^{-1})=2+3t.
$$

곱해 준 $t$가 기저의 변화를 기록합니다. 이 인자를 이용해 선다발을 만들고,
그 단면을 읽어 [꼬임의 계산](twists.md)과 비교해 봅시다.

## 열린집합 위의 기저

층은 열린집합마다 단면들을 주고 이들을 더 작은 열린집합으로 제한할 수 있게 합니다.
한 열린집합을 덮는 조각마다 단면을 골랐을 때, 겹치는 곳에서 서로 일치하면
전체에서 이 단면들을 이어 붙이는 방법은 정확히 하나입니다.
[`IsSheafOnOpens`](../../lib/libmath/sheaves/condition.jhp)는 작은 타입으로 지표를 매긴
덮개에 대해 이 조건을 표현합니다. [빈 덮개 테스트](../../tests/sheavesdescent.jhp)를 보면
공집합 위의 단면이 왜 하나뿐이어야 하는지 알 수 있습니다.

[가군층](../../lib/libmath/sheaves/module.jhp)에서는 단면끼리 더하고 단면에 함수를
곱할 수 있습니다. **선다발**은 공간을 적당한 열린집합들로 덮었을 때 각 조각에서
기저 벡터 하나를 고를 수 있는 가군층입니다. $V$ 위의
[국소 기저](../../lib/libmath/sheaves/line.jhp)는 선형 동형
$L(U)\simeq\mathcal O(U)$을 모든 $U\subseteq V$에 대해 줍니다.
이 사상은 단면을 기저에 대한 계수로 보냅니다. 단면을 먼저 제한하고 계수를
읽어도, 계수를 먼저 읽고 제한해도 결과가 같습니다.

두 기저 $e$, $f$가 각각 $V$, $W$ 위에 있다고 합시다. 교집합에서
$f=ge$라고 쓰면 같은 단면 $xe=yf$의 두 계수는 $x=gy$를 만족합니다.
[`frameFactor`](../../lib/libmath/sheaves/transition.jhp)는 **두 번째** 기저 벡터를
첫 번째 기저로 쓴 계수를 구합니다. 기저의 순서를 바꾸면 그 계수의 역수가 됩니다.
기저가 세 개일 때는 [`frameCocycle`](../../lib/libmath/sheaves/cocycle.jhp)이
세 열린집합의 교집합에서 $g_{12}g_{23}=g_{13}$임을 증명합니다.

## 선다발 만들기

$V$와 $W$로 공간을 덮고 그 교집합에 가역 함수 $g$를 하나 정합니다.
더 작은 열린집합 $U$에서는 함수 두 개를 $U\cap V$와 $U\cap W$에서
각각 고릅니다. 이 두 함수는 $x=gy$를 $U\cap(V\cap W)$에서 만족해야 합니다.
[`LineSections`](../../lib/libmath/line/sections.jhp)는 두 함수와 이 조건의 증명을
저장합니다. 이 쌍들을 [이어 붙일](../../lib/libmath/line/gluing.jhp) 때는
$U$의 덮개 위에서 첫 번째 좌표끼리, 두 번째 좌표끼리 붙인 뒤 각 조각에서
등식을 확인합니다.

[`transitionSheaf`](../../lib/libmath/line/sheaf.jhp)는 모든 $g$에 대해 작동합니다.
첫 번째 조각에서 기저를 얻으려면 $x$로부터 $y$를 복원해야 합니다.
이때 $g^{-1}$이 필요합니다. 두 번째 조각에서는 $x=gy$를 그대로 씁니다.

각 예제를 별도 파일에 저장해 `jihoop check --offline demo.jhp`로 검사하세요.

```jihoop check
import "@libmath/line.jhp" *

def makeBundle(T: Space, O: RingSheaf(T), V: Open(T), W: Open(T), c: CoversPair(T, V, W),
    g: RingSections(T, O, intersectOpen(T, V, W)), h: InverseTransition(T, O, (V, (W, g)))) ->
    LineBundle(T, O) {
    transitionBundle(T, O, (V, (W, g)), h, c)
}
```

## 양방향 확인하기

이 구성을 두 방향에서 확인할 수 있습니다.

- 함수에서 시작하면 [`installedFactor`](../../lib/libmath/line/factor.jhp)가
  새로 만든 선다발의 두 기저에서 그 함수를 복원합니다.
  [테스트](../../tests/linebundle.jhp)는 `false`와 `true`에 해당하는 기저를 꺼내 검사합니다.
- 가군층과 두 기저에서 시작하면 [`framedSheafIso`](../../lib/libmath/framed/iso.jhp)가
  두 기저 사이의 전이 함수로부터 원래 가군층을 복원합니다. 한 방향으로는
  단면을 두 조각에 제한해 좌표를 읽습니다. 반대 방향으로는 좌표와 주어진 기저로
  두 국소 단면을 만들고 이어 붙입니다. 두 사상은 모두 선형이고 제한과 호환됩니다.

```jihoop check
import "@libmath/sheaves.jhp" *

def reconstruct(T: Space, O: RingSheaf(T), L: SheafOfModules(T, O), V: Open(T), W: Open(T),
    e: LineFrame(T, O, L, V), f: LineFrame(T, O, L, W), c: CoversPair(T, V, W)) ->
    SheafModuleIso(T, O, L, transitionSheaf(T, O, frameTransition(T, O, L, V, W, e, f))) {
    framedSheafIso(T, O, L, V, W, e, f, c)
}
```

[서로 만나지 않는 두 아핀 점](../../tests/framedpoints.jhp)에서는 두 계수가
독립적인 비트입니다. 기저를 바꾸면서 계수가 달라지는 예로는
[기저에 함수를 곱하는 테스트](../../tests/sheavesframe.jhp)가 있습니다.
여기서는 $t$를 $D(t)$ 위에서 곱합니다. 밑이 되는 체 $\mathbb F_2$에서
0이 아닌 원소는 $1$뿐입니다. 이원수 $t=1+\varepsilon$에서 값을 읽으면
전이 함수가 $1$과 다르면서 여전히 가역임을 볼 수 있습니다.

## 단면에서 다항식 쌍으로

사영직선의 표준 차트에서 [`ProjectiveChartRings`](../../lib/libmath/charts/rings.jhp)는
세 함수환을 $R[t]$, $R[u]$, $R[t,t^{-1}]$과 각각 동일시하고 두 제한 사상이
어떻게 대응하는지도 기록합니다. 기저 변환에 로랑 다항식환의 가역원 $a$를
사용합시다. 그러면 전역 단면 하나가 다음 등식을 만족하는 다항식 쌍을 줍니다.

$$
x(t)=a\,y(t^{-1}).
$$

이것이 바로 [일치하는 쌍](../../lib/libmath/twist/classes.jhp)입니다.
[`twistGlobalWithValues`](../../lib/libmath/line/projective.jhp)는 양쪽 차트의 값이
어떻게 대응하는지 증명하고 역방향 구성도 제공합니다.
이 쌍을 0차 체흐 코호몰로지의 동치류로 보내는 사상에도 역함수가 있습니다.

```jihoop check
import "@libmath/charts.jhp" *

def compare[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), a: Laurent(K)) ->
    Equiv(TwistGlobals(K, T, O, V, W, h, a), Cohomology[TwistTerms(K)](twistComplex(K, a), zero)) {
    twistGlobalCech(K, T, O, V, W, h, a)
}
```

## 가역원에서 선다발 만들기

지금까지 쓴 단면의 일치 조건은 어떤 로랑 다항식을 넣어도 의미가 있습니다.
선다발을 얻으려면 두 차트가 공간 전체를 덮고 전이 함수가 가역이라는
증명도 함께 줍니다.

```jihoop check
import "@libmath/line/atlas.jhp" { projectiveTwistBundle }
import "@libmath/algebra/localring.jhp" { IsUnit }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/charts/rings.jhp" { ProjectiveChartRings }
import "@libmath/geometry/ringsheaf.jhp" { RingSheaf }
import "@libmath/geometry/space.jhp" { Open, Space }
import "@libmath/laurent/core.jhp" { Laurent, laurentRing }
import "@libmath/sheaves/line.jhp" { LineBundle }
import "@libmath/line/cover.jhp" { CoversPair }

def fromLaurentUnit[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), c: CoversPair(T, V, W), a: Laurent(K), u: IsUnit(laurentRing(K), a)) ->
    LineBundle(T, O) {
    projectiveTwistBundle(K, T, O, V, W, h, c, a, u)
}
```

## 붙여 만든 스킴 위의 계산

[표준 차트 구성](../../tests/chartsmodel.jhp)은 $R[t]$에 대한
[아핀 좌표 복원](affine.md)을 사용합니다.
`RadicalDetection(polyRing(K, One))`은 아이디얼 $I$와 기본 열린집합 $D(f)$에
대한 가정입니다. 이 열린집합의 각 점에서 사라지지 않는 $I$의 원소가 하나씩
있으면 $f$의 어떤 거듭제곱이 그 아이디얼에 속합니다. [국소화 정리](../../lib/libmath/charts/recovery.jhp)로
로랑 다항식환에 필요한 결과도 얻습니다. 위에서 덮개와 전이 함수가 주어졌을 때
선다발을 만드는 과정에는 이 가정이 필요 없습니다.

이 차트에서 [`projectiveTwistBundle`](../../lib/libmath/line/atlas.jhp)에
$a=t^n$을 쓰면 $\mathcal O(n)$이 됩니다. $n\geq 0$이면 일치 조건에 의해
첫 번째 다항식의 $0,\ldots,n$차 계수에서 두 번째 다항식이 결정됩니다.
$n<0$이면 오른쪽의 지수는 모두 음수이고 왼쪽의 지수는 모두 0 이상입니다.
따라서 두 다항식 모두 0입니다.

| $n$ | $a$ | $\Gamma(\mathbb P^1_R,\mathcal O(n))$ | Jihoop |
| --- | --- | --- | --- |
| $n\geq 0$ | $t^n$ | $R^{n+1}$ | [`nonnegativeGlobals`](../../lib/libmath/line/nonnegative.jhp) |
| $n=-m-1$ | $u^{m+1}$ | $0$ | [`negativeGlobals`](../../lib/libmath/line/negative.jhp) |

표는 타입 사이의 동치를 나타냅니다. `CoefficientBlock(R, suc(n))`은
순서대로 나열한 계수를 저장하고 `One`은 유일한 영 단면을 나타냅니다.
꼬임의 차수가 0 이상인 경우와 음수인 경우를 별도 파일에서 확인합시다.
먼저 `upperWeight(K, suc(n))`이 나타내는 꼬임의 계수를 꺼냅니다.

```jihoop check
import "@libmath/line/nonnegative.jhp" { nonnegativeGlobals }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/charts/rings.jhp" { ProjectiveChartRings }
import "@libmath/data/nat.jhp" { Nat, suc }
import "@libmath/geometry/ringsheaf.jhp" { RingSheaf }
import "@libmath/geometry/space.jhp" { Open, Space }
import "@libmath/twist/block.jhp" { CoefficientBlock }
import "@libmath/twist/weight.jhp" { upperWeight }
import "@libmath/line/projective.jhp" { TwistGlobals }

theorem coefficients[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), n: Nat) ->
    Equiv(TwistGlobals(K, T, O, V, W, h, upperWeight(K, suc(n))), CoefficientBlock(R, suc(n))) {
    nonnegativeGlobals(K, T, O, V, W, h, n)
}
```

다음으로 `lowerWeight(K, m)`의 단면 공간이 원소 하나뿐인 타입과
동치임을 확인합니다.

```jihoop check
import "@libmath/line/negative.jhp" { negativeGlobals }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/charts/rings.jhp" { ProjectiveChartRings }
import "@libmath/data/nat.jhp" { Nat }
import "@libmath/foundations/unit.jhp" { One }
import "@libmath/geometry/ringsheaf.jhp" { RingSheaf }
import "@libmath/geometry/space.jhp" { Open, Space }
import "@libmath/twist/weight.jhp" { lowerWeight }
import "@libmath/line/projective.jhp" { TwistGlobals }

theorem zeroOnly[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), m: Nat) ->
    Equiv(TwistGlobals(K, T, O, V, W, h, lowerWeight(K, m)), One) {
    negativeGlobals(K, T, O, V, W, h, m)
}
```

[통합 증명](../../tests/projectivelinebundle.jhp)은 `projectiveScheme(K)`에서
시작해 실제로 만든 선다발의 가군층에서 두 공식을 확인합니다. 0차 체흐
코호몰로지와의 대응도 함께 검사합니다. [꼬임의 표](twists.md)에서 양의 차수는
두 차트의 체흐 복합체로 계산한 결과입니다. 이 차수에서 유도 함자로 정의한
일반적인 층 코호몰로지와의 비교 정리는 아직 라이브러리에 없습니다.

```sh
out/jihoop check --offline --cubical-total 64000000 tests/projectivelinebundle.jhp
```
