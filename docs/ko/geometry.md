# 대수기하학과 스킴

서로 독립인 두 좌표가 있는 환으로 시작합시다. 𝔽₂ × 𝔽₂의 스펙트럼에는 각 사영에
대응하는 점이 하나씩, 총 두 점이 있습니다. 한 단면은 두 점에서 서로 다른 값을 가질
수 있습니다. [예제](../../examples/scheme.jhp)는 두 값을 붙이고 두 차트 사상을
따라 결과를 당겨 옵니다.

```sh
out/jihoop check lib/libmath/geometry.jhp
out/jihoop run examples/scheme.jhp
```

```text
Spec(F2 x F2)
a       D(a)    glue(L,R)
(0,0)   {}      (0,0)
(1,0)   {L}     (1,0)
(0,1)   {R}     (0,1)
(1,1)   {L, R}  (1,1)
```

두 번째 행을 `a = (1,0)`으로 읽어 보세요. 이 원소는 왼쪽 점에서만 가역입니다. 이와
별개로 왼쪽 차트에는 상수 함수 1을, 오른쪽 차트에는 0을 놓습니다. 두 함수는
교집합이 비어 있으므로 그 위에서 일치합니다. 마지막 열은 붙인 단면을 두 점에서
평가한 결과입니다.

아래 `jihoop` 블록은 각각 별개의 파일입니다. 하나씩 `demo.jhp`로 저장하고
`jihoop check demo.jhp`를 실행하세요. 설치된 모듈은 오프라인에서도 불러올 수
있습니다.

```jihoop check
import "@libmath/geometry/scheme.jhp" { GlobalSections }
import "@libmath/geometry/spectrum.jhp" { Spec }
import "@libmath/geometry/twopoints.jhp" { F2Pair, twoPoints, twoRing }
import "@libmath/geometry/twosections.jhp" { glueBits, readGlobal, twoGlobalSections, twoScheme }

theorem pointLabels : Equiv(Spec(twoRing), Bool) { twoPoints }

theorem readBoth(l: Bool, r: Bool)
    -> Path(F2Pair, readGlobal(glueBits(l, r)), (l, r)) { refl }

theorem recoverAll : Equiv(GlobalSections(twoScheme), F2Pair) {
    twoGlobalSections
}
```

첫 증명과 마지막 증명은 **모든** 점과 전역 단면을 다룹니다. 두 불 값 입력에서 직접
계산하는 것은 `readBoth`뿐입니다.

## 아이디얼과 국소화

[commutative.jhp](../../lib/libmath/commutative.jhp)는 [환 라이브러리](algebra.md)에
단위원을 보존하는 사상, 아이디얼, 곱, 몫과 국소화를 추가합니다.
`C : CommRing(A)`는 `A` 위의 환 구조를 줍니다. 연산이 가환성 증명 없이 환만 받으면
`fst(C)`를 쓰세요.

```jihoop check
import "@libmath/commutative.jhp" {
    CommRing, Ideal, IsUnit, QuotRing, awayHom, awayRing, awayUnit, residue, residueKernel,
    ringZero
}

theorem killed[A: Type](C: CommRing(A), P: A -> Type, I: Ideal(C, P), x: A)
    -> Equiv(Path(QuotRing(C, P), residue(C, P, x),
        residue(C, P, ringZero(fst(C)))), P(x)) {
    residueKernel(C, P, I, x)
}

theorem invert[A: Type](C: CommRing(A), f: A)
    -> IsUnit(awayRing(C, f), fst(awayHom(C, f))(f)) {
    awayUnit(C, f)
}
```

- [아이디얼](../../lib/libmath/algebra/ideal.jhp)은 환의 원소를 곱해도 닫혀 있는 덧셈
  부분군입니다. `prePrime`은 환 준동형을 따라 소 아이디얼을 당겨 옵니다.
- [몫환](../../lib/libmath/algebra/quotring.jhp)은 덧셈 잉여류를 사용합니다.
  `liftResidue`는 아이디얼을 0으로 보내는 준동형을 몫 위에 정의합니다.
  `residueExt`는 대표원에서 두 사상을 비교해 유일성을 증명합니다.
- [분수](../../lib/libmath/algebra/fraction.jhp)는 분자와 허용된 분모의 쌍입니다. 두
  대표원은 공통으로 확장할 수 있을 때 일치합니다. 각 분수의 분자와 분모에 같은
  허용 인수를 곱하되 양쪽에 곱하는 인수는 달라도 됩니다. `fractionEffective`는
  몫에서의 등식으로부터 그런 확장이 존재한다는 사실을 복원합니다.
- [국소화](../../lib/libmath/algebra/localization.jhp)는 환을 구성하고 모든 분모를
  가역으로 만듭니다. [liftLocalization](../../lib/libmath/algebra/loclift.jhp)은
  분모를 가역원으로 보내는 준동형을 확장합니다. `locLiftBeta`와
  `localizationExt`는 계산 및 유일성 법칙을 줍니다.
  [Away(C, f)](../../lib/libmath/algebra/away.jhp)는 `f`의 거듭제곱을 씁니다.

예를 들어 (0,1)/1의 분자와 분모에 (1,0)을 곱하면 (0,0)/(1,0)이 됩니다. 왼쪽 점의
줄기에서는 유효한 확장입니다. 원래 환에서 (1,0)을 약분하면 거짓인 등식을 얻게
됩니다. [killedOnLeft](../../tests/scheme.jhp)와
[일반적인 국소화 관계](https://stacks.math.columbia.edu/tag/00CM)를 참고하세요.

## 점과 배중률의 역할

[점](../../lib/libmath/geometry/spectrum.jhp) `p : Spec(C)`는 술어 `S = fst(p)`와
`PrimeFilter(C, S)`의 증명으로 구성됩니다. `S(f)`는 `p`에서 `f`를 분모로 쓸 수
있다는 직접적인 증거입니다. 소속 여부는 명제이고 1은 속하며 0은 속하지 않습니다.
곱이 속할 필요충분조건은 두 인수가 모두 속하는 것이며, 합이 속하면 적어도 한 항이
속합니다. [Or](../../lib/libmath/foundations/disjunction.jhp)는 합 타입에 명제 절단을
취한 것입니다.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing, times }
import "@libmath/foundations/product.jhp" { Prod }
import "@libmath/geometry/prime.jhp" { DecidablePoints, DecidablePrimes, primeCorrespondence }
import "@libmath/geometry/spectrum.jhp" { Spec, basicOpen, basicOpenMul }

theorem productOpen[A: Type](C: CommRing(A), f: A, g: A)
    -> Path(Spec(C) -> Type, basicOpen(C, times(fst(C), f, g)),
        fn p => Prod(basicOpen(C, f, p), basicOpen(C, g, p))) {
    basicOpenMul(C, f, g)
}

theorem byComplement[A: Type](C: CommRing(A))
    -> Equiv(DecidablePrimes(C), DecidablePoints(C)) {
    primeCorrespondence(C)
}
```

통상적인 `PrimeIdeal(C, P)`는 진아이디얼과 함의 `P(fg) → P(f) ∨ P(g)`를
요구합니다. 이 정의와 곱셈계 `outsidePrime`의 구성은 모두 구성적으로 동작합니다.
추가 단계가 필요한 것은 `S(f) = ¬ P(f)`로 둘 때입니다. `¬ P(f+g)`로부터 `f`와
`g`가 동시에 속하는 경우를 배제할 수 있습니다. 그러나 `¬ P(f) ∨ ¬ P(g)`를 얻으려면
일반적으로 정보가 더 필요합니다.
[아이디얼의 바깥](../../lib/libmath/geometry/prime.jhp)을 다루는 `outsideSum`은
`P(f)`의 판정만 받습니다. `f`가 속하면 `g`는 밖에 있어야 하고, 그렇지 않으면 첫
번째 선택지가 성립합니다.

`primePoint`는 주어진 소 아이디얼의 소속 판정 절차를 받습니다. `vanishingIdeal`은
점의 필터 바깥에 있는 원소들의 아이디얼을 언제나 구성합니다. `vanishingPrime`은
필터 소속 여부를 판정할 수 있을 때 소 아이디얼임을 증명합니다.
`primeCorrespondence`는 판정 데이터까지 포함해 양방향 왕복을 검사합니다. 전역적인
배중률을 가정하지 않습니다. [체](../../lib/libmath/geometry/fieldspec.jhp)에서는 0이
아닌 모든 원소가 가역원이므로 임의의 두 점이 일치합니다. 국소적인 합 법칙을 보이고
점을 구성하는 데는 0인지 판정할 수 있으면 충분합니다.

## 기저 열린집합에서 층까지

[Space](../../lib/libmath/geometry/space.jhp)에는 `Type1`에 속하는 점들의 집합, 가장
큰 원소와 이항 교집합이 있는 작은 기저, 작은 소속 명제가 있습니다. 열린집합은 그
안의 각 점의 기저 근방을 하나씩 포함합니다. `unionOpen`은 작은 열린집합족을
받습니다. [zariski(C)](../../lib/libmath/geometry/zariski.jhp)는 환의 원소를
인덱스로, `D(f)`를 기저 열린집합으로 씁니다. `closedLocus`는 `I`의 원소 `f`에 대한
`D(f)`들의 합집합에 속하지 않는다는 조건으로 `V(I)`를 표현합니다.

$$
D(f)\cap D(g)=D(fg),\qquad
V(I)=\operatorname{Spec}(C)\setminus\bigcup_{f\in I}D(f).
$$

```jihoop check
import "@libmath/algebra/localring.jhp" { IsLocal }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/gluing.jhp" { MatchingFamily, sheafEquiv }
import "@libmath/geometry/sheaf.jhp" { Section, Sheaf }
import "@libmath/geometry/space.jhp" { Open, OpenCover, Space }
import "@libmath/geometry/spectrum.jhp" { Spec }
import "@libmath/geometry/stalk.jhp" { stalkLocal, stalkRing }
import "@libmath/geometry/structure.jhp" { RegularFunctions, fractionSection }
import "@libmath/geometry/zariski.jhp" { distinguished }

def regularFraction[A: Type](C: CommRing(A), a: A, s: A)
    -> RegularFunctions(C, distinguished(C, s)) {
    fractionSection(C, a, s)
}

theorem localAtPoint[A: Type](C: CommRing(A), p: Spec(C))
    -> IsLocal(stalkRing(C, p)) {
    stalkLocal(C, p)
}

theorem fromPieces(T: Space, H: Sheaf(T), U: Open(T), I: Type,
    V: I -> Open(T), c: OpenCover(T, U, I, V))
    -> Equiv(Section(T, H, U), MatchingFamily(T, H, I, V)) {
    sheafEquiv(T, H, U, I, V, c)
}
```

`p`에서의 [줄기](../../lib/libmath/geometry/stalk.jhp)는 `pointDen(C, p)`에 관해
국소화합니다. 분수가 가역원일 필요충분조건은 분자가 필터에 속하는 것입니다. 이를
합 법칙과 함께 쓰면 `stalkLocal`을 얻습니다.
[국소환](../../lib/libmath/algebra/localring.jhp)에는 1 ≠ 0이고 합이 가역원이면 한
항이 가역원이라는 법칙이 필요합니다.

[층](../../lib/libmath/geometry/sheaf.jhp)은 싹의 값들의 집합과 열린집합 위의 작은
공식 모음으로 표현합니다. 모든 싹에는 대표원이 있습니다. 한 점에서 대표원이
일치하면 어떤 근방에서도 일치합니다. `U` 위의 단면은 `U`의 각 점에 싹을 할당하며
국소적으로 어떤 공식 하나와 일치합니다.
[sameGerm](../../lib/libmath/geometry/germs.jhp)과 `germValue`는 싹의 동등성과 단면의
국소적 일치를 비교합니다. [구조층](../../lib/libmath/geometry/structure.jhp)은 `D(s)`
위의 공식 `a/s`를 사용합니다. 한 점에서 분수들의 공통 확장이 있으면 그 근방에서의
등식에 필요한 분모를 얻을 수 있습니다.

[OpenCover](../../lib/libmath/geometry/space.jhp)는 점마다 그 점을 덮는 인덱스가
존재한다는 사실만 요구합니다. 서로 양립하는 국소 단면이 주어지면 그 점에서 가능한
싹의 값은 유일합니다. 따라서 [glueSections](../../lib/libmath/geometry/gluing.jhp)는
특정 인덱스를 고르지 않고도 단면을 구성할 수 있습니다. `sheafEquiv`는
`restrictCover`와 붙이기를 짝짓고 `glueRestricts`와 `glueUnique`로 두 왕복 법칙을
증명합니다.

[openCategory](../../lib/libmath/geometry/presheaf.jhp)는 열린집합을 대상으로, 포함을
사상으로 삼습니다. `sectionPresheaf`는 층과 같은 제한 사상을 쓰므로
[요네다 보조정리](yoneda.md)를 바로 적용할 수 있습니다.

```jihoop check
import "@libmath/category/presheaf.jhp" { NatTrans }
import "@libmath/category/yoneda.jhp" { representable, yoneda }
import "@libmath/geometry/presheaf.jhp" { openCategory, sectionPresheaf }
import "@libmath/geometry/sheaf.jhp" { Section, Sheaf }
import "@libmath/geometry/space.jhp" { Open, Space }

theorem sectionsAt(T: Space, H: Sheaf(T), U: Open(T))
    -> Equiv(NatTrans.{1, 1, 1}(openCategory(T), representable(openCategory(T), U),
        sectionPresheaf(T, H)), Section(T, H, U)) {
    yoneda(openCategory(T), U, sectionPresheaf(T, H))
}
```

환의 층에 대해 [sectionRing](../../lib/libmath/geometry/sectionring.jhp)은 각 단면
타입 위에 `CommRing`을 줍니다. `restrictRingHom`은 환 연산을 보존하며
`sectionEvaluation`은 단면을 줄기로 보냅니다.
[ringPresheaf](../../lib/libmath/geometry/ringpresheaf.jhp)는 같은 제한 사상을 묶어
`openCategory(T)`의 반대 범주에서 `ringCategory.{1}`로 가는 함자를 만듭니다.

## 스킴과 열린 부분스킴

[국소환 달린 공간](../../lib/libmath/geometry/ringsheaf.jhp)에는 각 줄기가 국소환인
환의 층이 있습니다. [열린 몰입](../../lib/libmath/geometry/immersion.jhp)은 점 위에서
단사인 열린 사상이며 줄기 위에 동치를 유도하는 사상입니다. 아핀 차트는
`affineSpace(C)`에서 출발하는 열린 몰입입니다.
[스킴](../../lib/libmath/geometry/scheme.jhp)은 모든 점에 아핀 근방이 있는 국소환
달린 공간입니다. `schemeFromAtlas`에는 각 점에서 명시적으로 고른 차트를
전달합니다.

```jihoop check
import "@libmath/algebra/away.jhp" { awayRing }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/isomorphism.jhp" { SchemeIso }
import "@libmath/geometry/openscheme.jhp" {
    MapsInto, distinguishedAffine, openScheme, openUniversal, principalIso
}
import "@libmath/geometry/scheme.jhp" {
    IsAffine, Scheme, SchemeMorphism, affineScheme, schemeSpace
}
import "@libmath/geometry/space.jhp" { Open }
import "@libmath/geometry/zariski.jhp" { distinguished }

def basicScheme[A: Type](C: CommRing(A), f: A) -> Scheme {
    openScheme(affineScheme(C), distinguished(C, f))
}

theorem basicAffine[A: Type](C: CommRing(A), f: A)
    -> IsAffine(basicScheme(C, f)) {
    distinguishedAffine(C, f)
}

def identifyOpen[A: Type](C: CommRing(A), f: A)
    -> SchemeIso(affineScheme(awayRing(C, f)), basicScheme(C, f)) {
    principalIso(C, f)
}

theorem mapsToOpen(X: Scheme, Y: Scheme, U: Open(schemeSpace(Y)))
    -> Equiv(SchemeMorphism(X, openScheme(Y, U)), MapsInto(X, Y, U)) {
    openUniversal(X, Y, U)
}
```

[principalChart](../../lib/libmath/geometry/principal.jhp)는 Spec(A[1/f])에서
출발하고 상이 D(f)인 열린 몰입을 줍니다.
[점 위의 사상](../../lib/libmath/geometry/awaypoint.jhp)은 국소화에서 D(f)의 한 점의
국소환으로 가는 사상을 만들어 그 점을 확장합니다.
[줄기 위의 사상](../../lib/libmath/geometry/awaystalk.jhp)에는 역함수가 있습니다.
[affineBasis](../../lib/libmath/geometry/openscheme.jhp)는 지정한 임의의 열린 근방
안에서 이런 주 열린집합을 이용해 차트를 세분합니다. 이로써 `openScheme(X, U)`가
스킴임을 증명합니다. `openSections`는 이 스킴의 전역 단면을 `U` 위의 단면과
동일시합니다.

[immersionIso](../../lib/libmath/geometry/isomorphism.jhp)의 역함수는 지정한
열린집합으로의 전사성을 씁니다. 각 점의 유일한 원상을 취하고
[줄기 위의 사상](../../lib/libmath/geometry/inversestalk.jhp)을 뒤집습니다. 정칙성을
검사하기 위해 [reflectRegular](../../lib/libmath/geometry/reflection.jhp)는 후보
단면과 그 싹의 국소 대표원을 당겨 온 뒤 비교합니다. 열린 사상은 이렇게 얻은 근방을
열린 근방으로 보내며 줄기에서의 단사성으로 당겨 오기 전에도 그곳에서 같음을 알 수
있습니다. `chartIso`는 이를 차트와 그 상 위의 열린 부분스킴에 적용합니다.
`principalIso`는 이 결과를 D(f)에 특수화합니다.

## 사상과 전역 단면

[사상](../../lib/libmath/geometry/morphism.jhp)은 점 위에서 연속이며 정칙 단면을
보존하는 국소환 준동형으로 싹을 당겨 옵니다. `pullRingMap`과 `pullRestrict`는 환
연산 및 제한과 양립함을 보입니다. 항등 법칙과 결합 법칙은 사상 전체 사이의 경로로
성립합니다. [schemeCategory](../../lib/libmath/geometry/schemecategory.jhp)는 이
법칙들을 사용합니다. [specFunctor](../../lib/libmath/geometry/specfunctor.jhp)는 작은
환을 그 아핀 스킴으로 보내고 사상의 방향을 뒤집습니다. `globalSectionsFunctor`는
스킴을 `Type1`에 속하는 전역 단면환으로 보내며 역시 사상의 방향을 뒤집습니다.

```jihoop check
import "@libmath/geometry.jhp" {
    CommRing, GlobalSections, RingHom, Scheme, SchemeMorphism, affineMap, affineScheme,
    affineUniversal, globalRing
}

def inducedSchemeMap[A: Type, B: Type](C: CommRing(A), D: CommRing(B), h: RingHom(A, B, C, D))
    -> SchemeMorphism(affineScheme(D), affineScheme(C)) {
    affineMap[A, B](C, D, h)
}

theorem intoAffine[A: Type](C: CommRing(A), X: Scheme)
    -> Equiv(SchemeMorphism(X, affineScheme(C)),
        RingHom(A, GlobalSections(X), C, globalRing(fst(X)))) {
    affineUniversal(C, fst(X))
}
```

[Coordinates](../../lib/libmath/geometry/coordinates.jhp)는 오른쪽에 있는 환 준동형의
타입입니다. `makeCoordinates`는 점별 증명을 단면 전체의 등식으로 바꿉니다.
`evaluateAt`은 준동형을 한 점에서의 값매김과 합성합니다.
[globalLaws와 globalMap](../../lib/libmath/geometry/global.jhp)은 전역 단면 위에서 환
법칙의 증명을 꺼내거나 제공하는 역할을 합니다. 표준 환 사상 `globalElement(C)`는
`a`를 `a/1`로 보냅니다.
[affineUniversal](../../lib/libmath/geometry/affineuniversal.jhp)은 출발 공간이
임의의 국소환 달린 공간일 때 성립합니다. 한 방향으로는 표준 단면을 당겨 옵니다.
다른 방향으로는 각 줄기의 가역원들의 역상이 Spec(A)의 한 점을 줍니다.
[가역원이 되는 곳이 열려 있다는 사실](../../lib/libmath/geometry/unitopen.jhp)로
연속성을 보이고 [국소화](../../lib/libmath/geometry/coordinatepull.jhp)로 줄기 위의
사상을 만듭니다.

## 국소환 복원하기

환이 국소환이면 가역원들이 한 점 `closedPoint(C, l)`을 이룹니다. 이 점을 포함하는
모든 기저 열린집합의 인덱스가 가역원이므로 이 점의 모든 근방은 공간 전체입니다. 그
점에서 싹이 같은 두 전역 단면은 모든 곳에서 일치합니다. 가역원에 관해 국소화해도
환이 그대로이므로 이 싹에서 값을 구하면 `globalElement(C)`의 역함수를 얻습니다.
이로써 [임의의 국소환](../../lib/libmath/geometry/localspec.jhp)에 대해 동치를
증명합니다.

```jihoop check
import "@libmath/algebra/localring.jhp" { IsLocal }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/affine.jhp" { affineSpace }
import "@libmath/geometry/global.jhp" { GlobalLaws, globalElementLaws }
import "@libmath/geometry/localspec.jhp" { localGlobalSections }
import "@libmath/geometry/scheme.jhp" { GlobalSections, affineScheme }

theorem localRecovery[A: Type](C: CommRing(A), l: IsLocal(C))
    -> Equiv(A, GlobalSections(affineScheme(C))) {
    localGlobalSections(C, l)
}

theorem localOperations[A: Type](C: CommRing(A), l: IsLocal(C))
    -> GlobalLaws(C, affineSpace(C), fst(localGlobalSections(C, l))) {
    globalElementLaws(C)
}
```

일반적인 환에서 공통 분자를 구하는 데 필요한 가정은 [아핀 좌표 복원하기](affine.md)에서
다룹니다. 두 차트로 스킴을 만드는 방법은 [열린 몰입을 따라 스킴 붙이기](gluing.md)를
참고하세요.

## 0이 아닌 멱영원이 있는 점

같은 네 쌍 위에서 곱셈을 바꿔 봅시다. `(a,b)`를 $a+b\varepsilon$으로 읽고
$\varepsilon^2=0$이라고 둡니다. 𝔽₂ 위의
[이원수](../../lib/libmath/algebra/dual.jhp)에서는 제곱하면 `(a,0)`이 됩니다. a가
0이면 이 원소는 멱영원이고 어떤 분모 필터에도 속하지 않습니다. a가 1이면
가역원입니다. 따라서 [스펙트럼](../../lib/libmath/geometry/fatpoint.jhp)에는 점이
정확히 하나 있습니다.

```jihoop check
import "@libmath/algebra/dual.jhp" { dualRing }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/geometry/affine.jhp" { structureRingSheaf }
import "@libmath/geometry/fatpoint.jhp" {
    fatPoint, fatZero, infinitesimal, infinitesimalNonzero, infinitesimalSquare, onlyDualPoint,
    originDual
}
import "@libmath/geometry/ringsheaf.jhp" { sectionMul }
import "@libmath/geometry/scheme.jhp" { GlobalSections }
import "@libmath/geometry/space.jhp" { whole }
import "@libmath/geometry/spectrum.jhp" { Spec }
import "@libmath/geometry/zariski.jhp" { zariski }

theorem onePoint(p: Spec(dualRing)) -> Path(Spec(dualRing), originDual, p) {
    onlyDualPoint(p)
}

theorem survives : Path(GlobalSections(fatPoint), infinitesimal, fatZero) -> Empty {
    infinitesimalNonzero
}

theorem squareVanishes : Path(GlobalSections(fatPoint),
    sectionMul(zariski(dualRing), structureRingSheaf(dualRing), whole(zariski(dualRing)),
        infinitesimal, infinitesimal), fatZero) {
    infinitesimalSquare
}
```

ε의 싹은 둘째 좌표를 유지합니다. 같은 단면을 잉여 사상 Spec(𝔽₂) →
Spec(𝔽₂[ε]/(ε²))을 따라 당겨 오면 0이 됩니다. `infinitesimalResidue`가 이를
검사합니다. 점이 하나뿐인 공간에서도 구조층이 국소환에 싹의 값을 기록하는 이유를
여기서 볼 수 있습니다.

같은 ε으로 [접벡터](differential.md)도 표현할 수 있습니다. 좌표에 a + bε을
대입하면 값 a를 유지하면서 방향 b를 기록합니다. 𝔽₂ 위의
[드람 코호몰로지 계산](derham.md)에서는 ε dε가 0이 아닌 동치류를 나타냅니다.
두 아핀 차트가 겹치는 부분의 기여는 [사영직선](projective.md)에서 볼 수 있습니다.

[유도 자기교차](derived.md#유도-자기교차)는 이원수 위에서 이 점을 자기 자신과
교차시킬 때 어떤 일이 생기는지 계산합니다. 통상적인 절단에는 점이 하나 있으며
함수환은 모든 양의 차수에서 0이 아닌 호모토피군을 갖습니다.

## 범위와 검증

라이브러리는 점을 사용합니다. 소 아이디얼의 존재나 열린 덮개에서의 선택 함수를
가정하지 않습니다. `Near`, `Regular`와 `LocallyAffine`의 증거에는 `Type1`의
데이터가 들어갈 수 있습니다. 단순한 존재는 임의의 **작은 명제**로의 제거로
표현합니다. 이 인터페이스들은 특정 증거를 선택해 꺼내거나 우주 크기 조절을
가정하지 않습니다.

[두 점의 경우](../../lib/libmath/geometry/twopoints.jhp) 멱등원 (1,0)과 (0,1)을
더하면 1이고 곱하면 0입니다. 대응하는 두 열린집합은 전체를 덮으며 서로소입니다.
따라서 각 점의 라벨은 유일하며 `twoDiscrete`는 모든 작은 부분집합이 열려 있음을
증명합니다.
[twoStalks와 twoGlobalSections](../../lib/libmath/geometry/twosections.jhp)는 두
줄기를 각각 𝔽₂와, 전역 단면을 𝔽₂ × 𝔽₂와 동일시합니다.
[두 차트](../../lib/libmath/geometry/twocharts.jhp)는 사영에서 얻습니다. 어느 차트도
혼자서 공간 전체를 덮지 못합니다.

임의의 `A`에 대해 `A → Γ(Spec A)`가 동치라는 주장까지 증명한 것은 아닙니다.
비교하려면 Stacks Project의
[아핀 스킴](https://stacks.math.columbia.edu/tag/01HR),
[열린 몰입](https://stacks.math.columbia.edu/tag/01HD),
[주 열린집합](https://stacks.math.columbia.edu/tag/01I3)과
[아핀 스킴으로 가는 사상](https://stacks.math.columbia.edu/tag/01I1)을 참고하세요.
다른 구성적 접근법으로는 자리스키 격자를 쓰는
[Zeuner와 Mörtberg의 아핀 스킴 형식화](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TYPES.2022.14)가
있습니다.

## 독립 검증

[CheckGeometry.agda](../../tests/CheckGeometry.agda)는 기저 열린집합의 곱 법칙을
증명하고 원소 두 개 위의 불 함수환의 점을 분류하며 교차곱 관계로 줄기를
계산합니다. 양립하는 싹 할당의 존재성과 유일성 및 두 점에서의 붙이기 계산도
검사합니다. 일반적인 스킴의 구성과 국소 정칙성에 대한 논증은 jihoop에서
검사합니다. 독립 계산은 [`./dev test --agda`](bootstrap.md#독립적인-수학-검증)로
실행하세요.
