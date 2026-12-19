# 열린 몰입을 따라 스킴 붙이기

점이 두 개인 공간을 두 벌 준비하고 양쪽의 첫 점을 하나로 합치면
세 점이 생깁니다. 스킴을 붙이려면 공통점에서 싹들이 이루는 환을 정하고
어떤 단면이 정칙인지도 알아야 합니다. [두 점 예제](../../tests/gluescheme.jhp)에서는
$\operatorname{Spec}(\mathbb F_2\times\mathbb F_2)$ 두 벌을 붙이고,
공유하지 않은 점이 다른 차트와 합쳐지지 않는다는 것을 증명합니다.

## 공통 열린집합의 두 사상

열린 몰입 $j:Z\to X$와 $k:Z\to Y$에서 출발합니다.
[`glueSchemes`](../../lib/libmath/gluing/scheme.jhp)는 스킴 $S$와 두 열린 몰입
$l:X\to S$, $r:Y\to S$, 그리고 `GlueDiagram`의 증명을 돌려줍니다.
$X$ 두 벌을 $U$를 따라 붙이려면 같은 열린 몰입을 두 번 넣으면 됩니다.
아래 코드 블록을 각각 별도 파일에 저장해 `jihoop check --offline demo.jhp`로
검사하세요.

```jihoop check
import "@libmath/gluing.jhp" *

def doubled(X: Scheme, U: Scheme, j: OpenImmersion(fst(U), fst(X))) ->
    SchemeGluing(U, X, X, j, j) {
    glueSchemes(U, X, X, j, j)
}

def underlying(X: Scheme, U: Scheme, j: OpenImmersion(fst(U), fst(X))) ->
    Scheme { fst(doubled(X, U, j)) }
```

[`GlueDiagram`](../../lib/libmath/gluing/diagram.jhp)에는 다음 세 사실이 담깁니다.

1. $l$과 $r$의 상이 $S$를 덮습니다.
2. 두 합성 $lj$와 $rk$는 줄기 위에서의 작용까지 포함해 사상으로서 같습니다.
3. 두 차트에서 고른 점이 $S$에서 같아지면 그 두 점에 동시에 대응하는
   $Z$의 점이 있습니다.

각 점을 [두 개의 부분 좌표](../../lib/libmath/gluing/points.jhp)로 표현합니다.
한쪽 차트의 점은 겹치는 부분에서만 다른 쪽 좌표를 갖습니다.
두 차트의 열린집합을 보낸 상들로 [위상](../../lib/libmath/gluing/space.jhp)을 만들고,
서로 일치하는 싹들로 [줄기의 환](../../lib/libmath/gluing/stalkring.jhp)을 만듭니다.
점을 포함하는 차트를 하나 잡으면 이 환이 차트의 줄기와 동형이므로 국소환입니다.
[국소 생성원](../../lib/libmath/gluing/generators.jhp)으로 정칙성을 정의하고,
두 차트가 국소적으로 아핀이라는 사실을 붙인 공간으로 옮깁니다.

## 붙인 공간에서 나가는 사상

$S\to T$를 주려면 $X\to T$와 $Y\to T$를 주고 $Z$에 제한했을 때
두 사상이 일치함을 보이면 됩니다. 이를 밀어내기 사각형의 보편 성질이라고 합니다.
이 정리는 국소환 달린 공간에서도 성립합니다. 스킴 `S`의 국소환 달린 공간은
`fst(S)`로 꺼냅니다.

```jihoop check
import "@libmath/gluing.jhp" *

theorem maps(Z: LocallyRingedSpace, X: LocallyRingedSpace, Y: LocallyRingedSpace,
    j: OpenImmersion(Z, X), k: OpenImmersion(Z, Y), S: LocallyRingedSpace,
    l: OpenImmersion(X, S), r: OpenImmersion(Y, S), d: GlueDiagram(Z, X, Y, j, k, S, l, r),
    T: LocallyRingedSpace) -> Equiv(LRMorphism(S, T), MatchingMorphisms(Z, X, Y, j, k, T)) {
    glueUniversal(Z, X, Y, j, k, S, l, r, d, T)
}
```

정방향은 두 차트에 제한합니다. 역방향은 사상을 구성하고 양쪽 차트에
제한한 결과를 증명합니다. 두 가지 붙이기 결과에 이 정리를 적용하면
[`glueIso`](../../lib/libmath/gluing/uniqueness.jhp)를 얻습니다. 두 차트 사상을
보존하는 동형은 유일합니다. [항등사상을 따라 붙이는 예](../../tests/gluepushout.jhp)에서
이를 확인할 수 있습니다.

## 겹치는 부분으로 들어가는 사상

같은 사각형은 당김 사각형이기도 합니다. $W\to Z$를 주는 것은
$W\to X$와 $W\to Y$를 주고 $S$로 가는 두 합성이 같음을 보이는 것과 동치입니다.
[`intersectionIso`](../../lib/libmath/gluing/intersection.jhp)는 $Z$를
$l(X)\cap r(Y)$ 위의 열린 부분스킴과 동일시합니다.

```jihoop check
import "@libmath/geometry/immersion.jhp" { OpenImmersion }
import "@libmath/geometry/morphism.jhp" { LRMorphism }
import "@libmath/geometry/ringsheaf.jhp" { LocallyRingedSpace }
import "@libmath/gluing/diagram.jhp" { GlueDiagram }
import "@libmath/gluing/intersectionpullback.jhp" { IntersectionMaps, intersectionUniversal }

theorem overlap(W: LocallyRingedSpace, Z: LocallyRingedSpace,
    X: LocallyRingedSpace, Y: LocallyRingedSpace, j: OpenImmersion(Z, X), k: OpenImmersion(Z, Y),
    S: LocallyRingedSpace, l: OpenImmersion(X, S), r: OpenImmersion(Y, S),
    d: GlueDiagram(Z, X, Y, j, k, S, l, r)) ->
    Equiv(LRMorphism(W, Z), IntersectionMaps(W, X, Y, S, l, r)) {
    intersectionUniversal(W, Z, X, Y, j, k, S, l, r, d)
}
```

## 전역 함수

$S$의 함수 하나는 $Z$에서 일치하는 두 함수로 표현됩니다.
이 동형은 덧셈과 곱셈, 곱셈의 항등원을 모두 보존합니다.

$$
\Gamma(S,\mathcal O)\ \cong\
\Gamma(X,\mathcal O)\times_{\Gamma(Z,\mathcal O)}\Gamma(Y,\mathcal O).
$$

```jihoop check
import "@libmath/gluing.jhp" *

def functions(Z: LocallyRingedSpace, X: LocallyRingedSpace, Y: LocallyRingedSpace,
    j: OpenImmersion(Z, X), k: OpenImmersion(Z, Y), S: LocallyRingedSpace,
    l: OpenImmersion(X, S), r: OpenImmersion(Y, S), d: GlueDiagram(Z, X, Y, j, k, S, l, r)) ->
    RingEquiv(Global(S), MatchingGlobal(Z, X, Y, j, k), globalRing(S), matchingGlobalRing(Z, X, Y, j, k)) {
    globalGlueRingEquiv(Z, X, Y, j, k, S, l, r, d)
}
```

좌표로 환을 계산하려면 여기에 [아핀 좌표 복원](affine.md)을 적용합니다.
국소환 $A$에 대해 $\operatorname{Spec} A\to S$가 주어지면 닫힌 점의 상을
포함하는 차트가 있습니다. 이 차트의 역상은 스펙트럼 전체입니다.
따라서 [`byLocalCharts`](../../lib/libmath/gluing/localcharts.jhp)를 이용하면
두 차트 각각을 거치는 경우에 명제를 따로 증명할 수 있습니다.
겹치는 부분에서 어느 차트를 먼저 쓸지 정할 필요도 없습니다.

[사영직선](projective.md)은 아핀 직선 두 개를 $u=1/t$라는 좌표 변환으로 붙여
만듭니다. 여기서 다룬 구성은 두 열린 몰입을 받습니다. 여러 차트를 한꺼번에
붙이는 고전적인 구성은 [Stacks Project의 스킴 붙이기](https://stacks.math.columbia.edu/tag/01JA)를
참고하세요.
