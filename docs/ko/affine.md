# 아핀 좌표 복원하기

환의 원소 $a$는 $\operatorname{Spec} A$ 위의 정칙함수를 정합니다.
각 점의 줄기에서 이 함수의 값은 분수 $a/1$입니다. 이 분수들을 알면
원래의 $a$를 알아낼 수 있을까요? 모든 정칙함수를 이렇게 쓸 수 있을까요?

[국소환](geometry.md#국소환-복원하기)에서는 닫힌 점에서 싹을 읽으면 됩니다.
$A$에 0이 아닌 멱영원이 있어도 이 방법은 유효합니다. 일반적인 환에서는
어떤 소필터가 존재하는지에 관한 가정을 명시하고 복원합니다. 아래 코드
블록을 하나씩 저장해 `jihoop check --offline demo.jhp`로 검사하세요.

## 거듭제곱이 아이디얼에 들어가는 조건

점 $p$는 분모로 쓸 수 있는 원소들을 소필터로 기록합니다.
따라서 $p\in D(f)$는 $f$를 분모로 쓸 수 있다는 뜻입니다. 어떤
거듭제곱 $f^n$이 아이디얼 $I$에 속하면 $D(f)$의 모든 점에서 $I$의
원소 하나를 분모로 쓸 수 있습니다. 특히 이 아이디얼의 영점 집합 $V(I)$에서
$f$가 사라집니다.

이 방향과 $V(I)=V(\sqrt I)$는 구성적으로 증명합니다.
작은 타입에 값을 갖는 아이디얼에 대해 역방향을 증명할 때는 작은
명제의 배중률과 **$A$의 원소들에 대한 정렬 순서**를 받습니다.
[분리 정리](../../lib/libmath/descent/separation.jhp)는 $f$의 거듭제곱을
하나도 포함하지 않는 아이디얼을 같은 성질의 소아이디얼로 확장합니다.
그 여집합인 소필터는 $D(f)$와 $V(I)$에 모두 속하는 점이 됩니다.

```jihoop check
import "@libmath/descent.jhp" *

theorem zeros[A: Type](C: CommRing(A), em: ExcludedMiddle, w: WellOrder(A),
    P: A -> Type, I: Ideal(C, P), f: A) ->
    Equiv(Radical(C, P, f), VanishesOn(C, P, f)) {
    radicalOfLocus(C, em, w, P, I, f)
}
```

## 전역 함수와 기본 열린집합

단면 $s$를 고정합니다. 환의 원소 $r$ 중에서 $rs$가 환의 원소로 표현되는
것들을 모으면 아이디얼이 됩니다. [분모를 모으는 논증](../../lib/libmath/affine/recovery.jhp)으로
이 아이디얼이 모든 점의 소필터와 만남을 보입니다. $f=1$에 위 조건을
적용하면 아이디얼에 $1$이 들어가므로 $s$ 자체가 환의 원소에서 옵니다.
소멸자를 이용하면 이 원소가 유일하다는 것도 알 수 있습니다.

여기서는 아이디얼 소속 조건에 `Type1`에 사는 단면들의 등식이 들어갑니다.
[`RadicalDetection(C)`](../../lib/libmath/affine/radical.jhp)는 이런 큰 술어도
다룹니다. 거듭제곱의 존재는 명제를 증명할 때만 사용합니다.
`orderedRadicalDetection`은 앞서 쓴 두 가정에 `PropositionalResizing`을
더해 이 원리를 증명합니다. 이 가정은 `Type1`의 명제를 동치인 작은 명제로
나타낼 수 있게 해 줍니다. 검사기가 전역으로 가정하는 원리는 없습니다.

```jihoop check
import "@libmath/affine.jhp" *

def functions[A: Type](C: CommRing(A), em: ExcludedMiddle, w: WellOrder(A),
    resize: PropositionalResizing) ->
    RingEquiv(A, Global(affineSpace(C)), C, globalRing(affineSpace(C))) {
    orderedAffineSections(C, em, w, resize)
}

def onBasic[A: Type](C: CommRing(A), h: RadicalDetection(C), f: A) ->
    RingEquiv(Away(C, f), PrincipalSections(C, f), awayRing(C, f), principalSectionRing(C, f)) {
    principalSectionEquiv(C, h, f)
}
```

두 번째 동치는 $A[1/f]$와 $\Gamma(D(f),\mathcal O)$를 동일시합니다.
[제한 사상](../../lib/libmath/affine/principalrestriction.jhp)은 항등과 합성을
보존합니다. $D(fg)\subseteq D(f)$에서 분수가 $a/f^n\mapsto ag^n/(fg)^n$으로
바뀐다는 식은 별도 가정 없이 [단면에서 직접](../../lib/libmath/affine/principalproduct.jhp)
증명됩니다.

## 사상의 방향이 바뀌는 이유

$\operatorname{Spec} A$에서 $\operatorname{Spec} B$로 가는 사상이 주어지면
각 좌표 $b/1$을 전역 함수로 당겨 오고 이를 $A$의 원소로 복원합니다.
따라서 출발점에서만 복원이 필요합니다. `RecoversGlobals`는 환에서 전역
함수로 가는 표준 사상에 양방향 역함수가 있다는 조건입니다.

```jihoop check
import "@libmath/affine/maps.jhp" { RecoversGlobals, affineMapsEquiv }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/geometry/scheme.jhp" { SchemeMorphism, affineScheme }

def readMaps[A: Type, B: Type](C: CommRing(A), D: CommRing(B), c: RecoversGlobals(C)) ->
    Equiv(RingHom(B, A, D, C), SchemeMorphism(affineScheme(C), affineScheme(D))) {
    affineMapsEquiv[B, A](D, C, c)
}
```

양쪽 모두에서 좌표를 복원할 수 있으면 [`affineMapIsoCriterion`](../../lib/libmath/affine/mapsiso.jhp)으로
주어진 사상이 동형인지 판정할 수 있습니다. 복원 자료가 있는 환들의
범주에서는 [`recoveredSpecFullyFaithful`](../../lib/libmath/affine/mapsfunctor.jhp)이
반변 함자의 충만충실성을 증명합니다. [밑환을 고정한 경우](../../lib/libmath/affine/mapspoints.jhp)
아핀 공간의 $A$값 점은 $A$의 원소를 좌표로 갖는 튜플입니다. 예를 들어
$\mathbb F_2\times\mathbb F_2$에서 아핀 직선의 값은
[네 개](../../tests/affinemapspoints.jhp)이며 두 사영은 각각 한 비트를 읽습니다.

## 방정식으로 닫힌 부분스킴 정의하기

$A$의 아이디얼 $I$로 몫을 취하면 닫힌 몰입
$\operatorname{Spec}(A/I)\to\operatorname{Spec} A$가 생깁니다.
그 상은 부분공간 위상을 갖는 $V(I)$이고 줄기 사이의 사상은 전사입니다.
$\operatorname{Spec} A$로 가는 사상이 이 닫힌 부분스킴을 거칠 필요충분조건은
$I$의 원소를 모두 당겨 왔을 때 **영단면**이 되는 것입니다.
이 보편 성질은 임의의 국소환 달린 공간을 출발점으로 삼을 수 있습니다.

```jihoop check
import "@libmath/closed.jhp" *

def solutions[A: Type](C: CommRing(A), P: A -> Type, I: Ideal(C, P), X: LocallyRingedSpace) ->
    Equiv(LRMorphism(X, affineSpace(quotientRing(C, P, I))), SolutionMaps(C, P, X)) {
    closedUniversal(C, P, I, X)
}
```

## 점만 보면 놓치는 정보

멱영원을 모두 없애도 두 스펙트럼은 위상동형입니다. 배중률도 필요 없습니다.
특히 제곱이 0인 변수 $\varepsilon$을 추가해도 밑공간의 위상은 그대로입니다.

```jihoop check
import "@libmath/descent.jhp" *
import "@libmath/affine/infinitesimal.jhp" { dualSchemeObstruction }
import "@libmath/algebra/dualextension.jhp" { dualExtension }
import "@libmath/algebra/localring.jhp" { IsLocal }
import "@libmath/algebra/radical.jhp" { IsReduced }
import "@libmath/geometry/isomorphism.jhp" { SchemeIso }
import "@libmath/geometry/scheme.jhp" { affineScheme }

def reduction[A: Type](C: CommRing(A)) ->
    Homeomorphism(zariski(reducedRing(C)), zariski(C)) { reducedHomeomorphism(C) }

theorem different[A: Type](C: CommRing(A), c: IsLocal(C), h: IsReduced(C)) ->
    SchemeIso(affineScheme(C), affineScheme(dualExtension(C))) -> Empty {
    dualSchemeObstruction(C, c, h)
}
```

$A$가 축약 국소환이면 전역 함수환을 복원해 두 스킴을 구별할 수 있습니다.
$\mathbb F_2$ 위의 [두꺼운 점](../../tests/reducedspec.jhp)에는 0이 아닌 단면
$\varepsilon$이 있습니다. 모든 점이 $V(\varepsilon)$에 속해도 항등사상은
$\varepsilon$으로 정의한 [부분스킴을 거칠 수 없습니다](../../tests/closeduniversal.jhp).
방정식을 단면에서 검사해야 하는 이유입니다.

다음으로 [아핀 차트를 붙여](gluing.md) 스킴을 만듭니다. 고전적인 배경은
Stacks Project의 [아핀 스킴](https://stacks.math.columbia.edu/tag/01HR)과
[아핀 스킴으로 가는 사상](https://stacks.math.columbia.edu/tag/01I1)을 참고하세요.
