# 군, 환, 체

부호 있는 감김수는 원의 기본군 π₁(S¹)을 정수와 동일시합니다.

$$
\operatorname{wind} : \pi_1(S^1)\overset{\cong}{\longrightarrow}\mathbb Z
$$

감김수를 2로 나눈 나머지를 구하면 루프가 원을 홀수 번 도는지 알 수 있습니다. 두
연산은 모두 군 연산을 보존합니다. 저장소 최상위 디렉터리에서 증명을 검사하고
원소가 두 개인 체의 덧셈표와 곱셈표를 출력해 보세요.

```sh
./dev
out/jihoop check lib/libmath/algebra.jhp
out/jihoop check lib/libmath/topology/loopparity.jhp
out/jihoop run examples/orientation.jhp
out/jihoop run examples/f2.jhp
```

군, 환, 체와 몫 라이브러리는 [algebra.jhp](../../lib/libmath/algebra.jhp)로
불러옵니다. [topology.jhp](../../lib/libmath/topology.jhp)에는 일반적인 기본군과 원,
토러스, 구면 및 8자 공간에 대한 계산이 들어 있습니다. 일부만 필요하다면 각 모듈을
개별적으로 불러오세요.

정의에는 [큐비컬 영역](cubical.md)의 의존 쌍, 함수와 경로를 씁니다. 아래 각 예제는
별개의 파일입니다. 하나씩 `demo.jhp`로 저장하고 `jihoop check demo.jhp`를
실행하세요.

정규부분군에 의한 몫, G / ker f ≅ im f와 ℤ/2ℤ ≅ (𝔽₂, +) 예제는
[집합 절단과 몫](quotients.md)을 참고하세요. 환 준동형, 아이디얼, 국소화와 환의
스펙트럼은 [대수기하학과 스킴](geometry.md)에서 다룹니다.

## 고정된 바탕 타입 위의 군

`Group(A)`는 임의의 [우주 수준](cubical.md#우주-매개변수)에 있는 타입 `A` 위의
연산과 증명을 묶습니다. 군 인자가 연산을 선택하므로 여러 구조가 같은 바탕 타입을
공유할 수 있습니다. 정수의 경우 `mul`은 덧셈이고 `inverse`는 부호 반전입니다.

```jihoop check
import "@libmath/algebra/group.jhp" { inverse, undoLeft }
import "@libmath/algebra/intgroup.jhp" { integerGroup, negInt }
import "@libmath/data/integer.jhp" { Above, Below, Int, addInt }
import "@libmath/data/nat.jhp" { suc, zero }

theorem undoShift(x: Int, y: Int) -> Path(Int, addInt(negInt(x), addInt(x, y)), y) {
    undoLeft(integerGroup, x, y)
}

theorem minusOne : Path(Int, inverse(integerGroup, Above(suc(zero))), Below(zero)) {
    refl
}
```

첫 번째 사영은 구조를 한 겹 벗깁니다. 예를 들어 `fst(integerAbelian)`은
`integerGroup`이고 `fst(integerGroup)`은 그 덧셈 모노이드입니다.
[group.jhp](../../lib/libmath/algebra/group.jhp)는 생성자 `makeMonoid`와 `makeGroup`,
양쪽 소거 법칙을 제공합니다.

| 구조 | 이 단계에서 추가하는 데이터와 법칙 |
| --- | --- |
| `Semigroup(A)` | 이항 연산, `A`가 집합이라는 증명과 결합 법칙 |
| `Monoid(A)` | 항등원과 양쪽 항등 법칙 |
| `Group(A)` | 역원 함수와 양쪽 역원 법칙 |
| `AbelianGroup(A)` | 교환 법칙 |

[monoid.jhp](../../lib/libmath/algebra/monoid.jhp)는 처음 두 단계와 사영 `monoidSet`,
`productAssoc`, `identityLeft`, `identityRight`를 제공합니다.
[sets.jhp](../../lib/libmath/foundations/sets.jhp)는 `IsSet(A)`를 같은 끝점을 갖는
임의의 두 경로가 같다는 뜻으로 정의합니다.
[intset.jhp](../../lib/libmath/data/intset.jhp)는 경로를 정규화해 부호 있는 정수가
집합임을 증명합니다. [intInd](../../lib/libmath/data/integer.jhp)는 0에서 시작해
양방향으로 한 걸음씩 나아갑니다.
[intgroup.jhp](../../lib/libmath/algebra/intgroup.jhp)는 덧셈이 두 방향의 걸음과
가환한다는 성질로 각 덧셈 사상이 평행이동임을 보여 결합 법칙을 증명합니다.

## 준동형과 동형

[GroupHom](../../lib/libmath/algebra/grouphom.jhp)은 함수와 모든 입력 쌍에서 곱셈을
보존함을 증명하는 경로를 묶습니다. 이는
[PreservesOp](../../lib/libmath/algebra/operation.jhp)의 한 예입니다. 합성과 역함수에
대한 증명은 환의 두 연산에도 적용됩니다. `homUnit`과 `homInverse`는 소거 법칙으로
나머지 두 법칙을 이끌어 냅니다. `GroupIso(A, B, G, H)`에는 양방향 준동형과 두 왕복
법칙이 들어 있습니다. [makeGroupIso](../../lib/libmath/algebra/hom.jhp)는 순방향의
법칙과 두 왕복 법칙으로 역함수가 준동형이라는 법칙을 유도합니다.

[groupCategory](../../lib/libmath/category/groupcategory.jhp)와
[ringCategory](../../lib/libmath/category/ringcategory.jhp)는 모두
[structuredCategory](../../lib/libmath/category/structured.jhp)를 사용합니다.
입력으로 함수가 보존해야 하는 것, 보존한다는 사실이 명제인 이유, 항등사상과
합성에서 어떻게 동작하는지를 지정합니다.
[요네다 예제](yoneda.md#요네다-매장)에서는 이를 ℤ에서 𝔽₂의 덧셈군으로 가는 홀짝성
준동형에 적용합니다.

```jihoop check
import "@libmath/algebra/grouphom.jhp" { homInverse }
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/algebra/intgroup.jhp" { integerGroup, negInt }
import "@libmath/data/integer.jhp" { Int, addInt }
import "@libmath/foundations/cubical.jhp" { concat, sym }
import "@libmath/topology/circle.jhp" { base }
import "@libmath/topology/pi1.jhp" { circlePi1, circlePi1Iso, turnsAdd }
import "@libmath/topology/winding.jhp" { Loops, turns, winding }

def windingIso : GroupIso(Loops, Int, circlePi1, integerGroup) { circlePi1Iso }

theorem reverseWinding(p: Loops) -> Path(Int, winding(sym(p)), negInt(winding(p))) {
    homInverse[Loops, Int](circlePi1, integerGroup, fst(windingIso), p)
}

theorem twoTurns(x: Int, y: Int)
    -> Path(Loops, turns(addInt(x, y)), concat(turns(x), base, turns(y))) {
    turnsAdd(x, y)
}
```

[loopgroup.jhp](../../lib/libmath/topology/loopgroup.jhp)는 경로 잇기의 항등원,
역원과 결합 법칙을 증명합니다. 한 점의 루프 위에 직접 군을 만들려면 `loopGroup`에
루프 공간이 집합이라는 증명을 줘야 합니다.
[pi1.jhp](../../lib/libmath/topology/pi1.jhp)는
[loopSpace](../../lib/libmath/topology/winding.jhp)를 따라 `intSet`을 역방향으로
운반해 원에서의 증명을 얻습니다. 이 방법은 일반적인 집합 절단 없이도 동작합니다.
군 연산은 그대로 경로 잇기이며
[windingConcat](../../lib/libmath/topology/winding.jhp)이 순방향의 준동형 법칙을
증명합니다.

## 군 사이의 경로

`Groups`는 작은 타입과 그 위의 군 구조를 쌍으로 묶습니다. 라이브러리는 이런 임의의
두 쌍에 대해 [군의 유니밸런스](../../lib/libmath/algebra/grouppath.jhp)를 증명합니다.
순방향 사상 `pathIso`는 바탕 타입의 경로를 따라 원소를 운반합니다. 역함수
`groupPath`는 바탕 동치에 `ua`를 적용하고 준동형 법칙으로 운반된 곱셈을 주어진
곱셈과 동일시합니다. 항등원과 역원은 곱셈으로 정해지며 군의 법칙은 명제입니다.
이로써 `ua` 위에 구조들의 경로를 얻습니다.

```jihoop check
import "@libmath/algebra/group.jhp" { Group }
import "@libmath/algebra/grouppath.jhp" { Groups, groupUnivalence }
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/data/integer.jhp" { Above, Below, Int }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/topology/pi1.jhp" { changeSign, circleGroupPath }
import "@libmath/topology/winding.jhp" { Loops, winding }

theorem groupPaths(A: Type, B: Type, G: Group(A), H: Group(B))
    -> Equiv(Path(Groups, (A, G), (B, H)), GroupIso(A, B, G, H)) {
    groupUnivalence[A, B](G, H)
}

theorem carryLoop(p: Loops)
    -> Path(Int, transport(path i => fst(circleGroupPath(i)), p), winding(p)) {
    refl
}

theorem flipOne : Path(Int, transport(path i => fst(changeSign(i)), Above(suc(zero))), Below(zero)) {
    refl
}
```

두 왕복 법칙은 서로 다른 사실을 사용합니다. `groupIsoEta`에서는 `ua`의 순방향과
역방향 계산 법칙에 의해 두 사상이 일치합니다. `groupEta`에서는 `uaEta`가 주어진
바탕 타입의 경로를 복원합니다. 고정된 바탕 타입 위의 군 구조는 이항 연산에 단사로
들어가므로 집합을 이룹니다. 따라서 주어진 바탕 타입의 경로 위에 구조들의 경로가
존재하면 유일합니다.

**모든** 군의 타입에는 자명하지 않은 루프가 있습니다.
[방향 예제](../../examples/orientation.jhp)에서 정수 덧셈군의 자기동형 `z` ↦
`-z`는 루프 `changeSign`을 줍니다. 이를 따라 1을 운반하면 −1입니다.
`signNontrivial`은 이 루프를 수축할 수 있다면 −1 = 1이 된다고 증명합니다. 원을
반대 방향으로 도는 것부터 시작하려면
`out/jihoop run examples/orientation.jhp -- reverse`를 실행하세요.

## 직접곱과 토러스의 기본군

[직접곱](../../lib/libmath/algebra/product.jhp)은 비의존 쌍 타입 `Prod(A, B)`를
사용합니다. 연산, 역원과 그 법칙은 각 좌표에 작용합니다. `firstHom`과
`secondHom`은 각 인자로 사영합니다. 동치 `productUniversal`은 곱으로 가는 준동형을
두 사영과 합성한 쌍으로 보내며 역함수는 `pairHom`입니다.

[torusgroup.jhp](../../lib/libmath/topology/torusgroup.jhp)는 다음을 증명합니다.

$$
\pi_1(T^2)\cong \pi_1(S^1)\times\pi_1(S^1)\cong\mathbb Z\times\mathbb Z.
$$

[토러스의 분해](../../lib/libmath/topology/torus.jhp)를 따라 루프를 사영하고 각
원에서 부호 있는 회전 수를 셉니다. 반대 방향으로는 두 회전 수가 정하는 루프를
동시에 실행합니다. 두 왕복 법칙에 의해 두 정수는 경로를 무시하면 루프를 유일하게
정합니다. 루프 공간이 집합이라는 사실도 따라오므로 `loopGroup`을 직접 적용할 수
있습니다.

```jihoop check
import "@libmath/data/integer.jhp" { Above, Below }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/foundations/cubical.jhp" { concat, sym }
import "@libmath/topology/torus.jhp" { lat, lon, origin }
import "@libmath/topology/torusgroup.jhp" { Lattice, TorusLoops, sameWinding, torusGroupPath }

def route : TorusLoops { concat(concat(lon, origin, lon), origin, sym(lat)) }

theorem location : Path(Lattice, transport(path i => fst(torusGroupPath(i)), route),
    (Above(suc(suc(zero))), Below(zero))) { refl }

theorem commute : Path(TorusLoops, concat(lon, origin, lat), concat(lat, origin, lon)) {
    sameWinding(concat(lon, origin, lat), concat(lat, origin, lon), refl)
}
```

`out/jihoop run examples/torus.jhp`를 실행하면 이 경로에서는 `(2, -1)`을,
정사각형의 경계를 한 바퀴 돌면 `(0, 0)`을 얻습니다.
[CheckTorusGroup.agda](../../tests/CheckTorusGroup.agda)는 동형과 운반 계산을
독립적으로 검사합니다.

## 기점이 있는 임의의 타입의 기본군

작은 타입 A와 점 x에 대해
[fundamentalGroup](../../lib/libmath/topology/fundamental.jhp)은
`Pi1(A, x) = SetTrunc(Path(A, x, x))`를 사용합니다. 원소는 루프의
호모토피류입니다. 곱셈은 대표원을 이어 붙이고 역원은 대표원을 뒤집습니다.
[집합 절단](quotients.md)으로 각 군 법칙이 명제가 되므로 루프에 고차 경로가 있어도
대표원에 대한 귀납법으로 충분합니다.

```jihoop check
import "@libmath/algebra/group.jhp" { mul }
import "@libmath/foundations/cubical.jhp" { concat }
import "@libmath/topology/fundamental.jhp" { Pi1, fundamentalGroup, loopClass }

theorem multiply(A: Type, x: A, p: Path(A, x, x), q: Path(A, x, x))
    -> Path(Pi1(A, x),
        mul(fundamentalGroup(A, x), loopClass(A, x, p), loopClass(A, x, q)),
        loopClass(A, x, concat(p, x, q))) { refl }
```

A에서 B로 가는 사상 f는 x와 f(x)에서 `pi1Hom(f, x)`를 유도합니다. `pi1Id`와
`pi1Compose`는 이 구성이 항등사상과 합성을 보존함을 보입니다. 루프 공간이 집합일
때 `forgetTruncation`은 앞서 본 `loopGroup`으로 가는 동형입니다.

[pi1Product](../../lib/libmath/topology/pi1product.jhp)는 π₁(A × B) ≅ π₁(A) × π₁(B)를
증명합니다. 한쪽 방향은 두 유도 사영을 쓰고 다른 방향은 점별로 루프를 쌍으로
묶습니다. [torusproduct.jhp](../../lib/libmath/topology/torusproduct.jhp)의
`torusProductAgreement`는 토러스를 분해한 뒤 이 정리를 적용하면 모든 동치류에서
앞과 같은 두 감김수를 얻는다고 증명합니다. 예를 들어 대각선으로 한 바퀴 돌면 두
방향으로 각각 한 번씩 감깁니다.

```jihoop check
import "@libmath/data/integer.jhp" { Above }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/topology/circle.jhp" { Circle, base, loop }
import "@libmath/topology/fundamental.jhp" { loopClass, pi1Map }
import "@libmath/topology/torus.jhp" { Torus, pairTorus }
import "@libmath/topology/torusgroup.jhp" { Lattice }
import "@libmath/topology/torusproduct.jhp" { pairedWinding }

def diagonal(x: Circle) -> Torus { pairTorus(x, x) }

theorem degrees : Path(Lattice,
    pairedWinding(pi1Map(diagonal, base, loopClass(Circle, base, loop))),
    (Above(suc(zero)), Above(suc(zero)))) { refl }
```

[2차원 구면](../../lib/libmath/topology/sphere.jhp)에는 점 하나와 경계가 상수인
정사각형 하나가 있습니다. 극점에서 출발하는 경로를 집합 절단한 타입족에는 극점의
상수 경로로 주어지는 단면이 있습니다. 집합에 값을 갖는 귀납법으로 정사각형을
채웁니다. 경로 귀납법에 이어 동치류에 대한 귀납법을 적용하면 모든 동치류가 이
단면과 일치함을 보일 수 있습니다. 극점에서
[π₁(S²) ≅ 1](../../lib/libmath/topology/spheregroup.jhp)을 얻습니다.

```jihoop check
import "@libmath/topology/fundamental.jhp" { Pi1, loopClass }
import "@libmath/topology/sphere.jhp" { Sphere, pole }
import "@libmath/topology/spheregroup.jhp" { sphereConnected }

theorem allClasses(t: Pi1(Sphere, pole))
    -> Path(Pi1(Sphere, pole), loopClass(Sphere, pole, refl), t) {
    snd(sphereConnected(pole))(t)
}
```

이 명제는 루프의 **동치류**에 관한 것입니다. S² 자체의 수축을 주지는 않습니다.
[CheckFundamental.agda](../../tests/CheckFundamental.agda)는 군의 구성, 유도 사상,
곱과 구면에 관한 논증을 독립적으로 검사합니다.

## 아벨군이 아닌 기본군

[8자 공간](eight.md)에는 한 점에서 만나는 루프 두 개가 있습니다. 기본군은 두
생성자 위의 [자유군](../../lib/libmath/algebra/freegroup.jhp)입니다.
`eightUniversal`은 이 군에서 나가는 준동형을 목표 군의 임의의 원소 쌍과
동일시합니다. [토러스로 가는 사상](../../lib/libmath/topology/abelianization.jhp)은
두 감김수를 기록하며 아벨군으로 가는 준동형에 대해 보편적입니다.

## 환과 체

[환](../../lib/libmath/algebra/ring.jhp)은 같은 타입 위에 덧셈 아벨군과 곱셈
모노이드를 갖습니다. 양쪽 분배 법칙도 포함합니다. `makeCommRing`은 곱셈의 교환
법칙으로 왼쪽 분배 법칙에서 오른쪽 분배 법칙을 유도합니다. 어느 쪽에서 곱하든 덧셈
준동형이 되므로 앞선 결과로 곱셈이 0과 덧셈 역원을 보존함도 증명합니다.

[ringFromLaws](../../lib/libmath/algebra/commlaws.jhp)는 연산, 집합이라는 증명, 결합
법칙, 교환 법칙, 왼쪽 항등원, 왼쪽 덧셈 역원과 왼쪽 분배 법칙으로 가환환을
만듭니다. [단면](../../lib/libmath/geometry/sectionring.jhp)에서는 나머지 법칙을
유도해 `ringFromEvidence`에 전달합니다.
[국소화](../../lib/libmath/algebra/localization.jhp)에는 이미 법칙이 모두 있으므로
`ringFromEvidence`를 직접 씁니다. [RingHom](../../lib/libmath/algebra/ringhom.jhp)의
두 바탕 타입은 서로 다른 우주에 있어도 됩니다. 덧셈 부분이 `GroupHom`이므로
`homUnit`과 `homInverse`에서 `mapZero`와 `mapNeg`가 따라옵니다.

[체](../../lib/libmath/algebra/field.jhp)는 1과 0이 다르다는 증명과 0이 아닌 각
원소의 역수에 대한 증거를 추가합니다. `Nonzero(R, x)`는 `x`에서 0으로 가는 경로를
받아 빈 타입의 원소를 만듭니다. `fieldUnits(F)`는 0이 아닌 원소의 부분 타입이
곱셈에 대해 아벨군임을 증명합니다.

```jihoop check
import "@libmath/algebra/f2.jhp" { F2, characteristicTwo, trueNonzero }
import "@libmath/algebra/field.jhp" { fieldRing, reciprocal }
import "@libmath/algebra/ring.jhp" { plus }

theorem oneOverOne : Path(Bool, reciprocal(F2, true, trueNonzero), true) { refl }

theorem double(x: Bool) -> Path(Bool, plus(fieldRing(F2), x, x), false) {
    characteristicTwo(x)
}
```

[𝔽₂](../../lib/libmath/algebra/f2.jhp)에서 0은 `false`, 1은 `true`이며 덧셈은 XOR,
곱셈은 AND입니다. `oneOverOne`에서 `true` 대신 `false`를 전달하면 `trueNonzero`가
다른 명제를 증명하므로 실패합니다.

## 루프에서 비트로

[parity.jhp](../../lib/libmath/algebra/parity.jhp)는 정수에서 𝔽₂의 덧셈군으로 가는
준동형 `parityHom`을 정의합니다.
[loopparity.jhp](../../lib/libmath/topology/loopparity.jhp)는 이를 감김수와
합성합니다. 두 번째 사영에 든 증명은 반사성으로 계산되는 닫힌 루프 항은 물론
변수가 남은 열린 항에도 적용됩니다.

```jihoop check
import "@libmath/algebra/f2.jhp" { xor2 }
import "@libmath/foundations/cubical.jhp" { concat, sym }
import "@libmath/topology/circle.jhp" { base, loop }
import "@libmath/topology/loopparity.jhp" { loopParity }
import "@libmath/topology/winding.jhp" { Loops }

def oddTurns(p: Loops) -> Bool { fst(loopParity)(p) }

theorem oddAppend(p: Loops, q: Loops)
    -> Path(Bool, oddTurns(concat(p, base, q)), xor2(oddTurns(p), oddTurns(q))) {
    snd(loopParity)(p, q)
}

theorem onceBack : Path(Bool, oddTurns(sym(loop)), true) { refl }
theorem twiceAround : Path(Bool, oddTurns(concat(loop, base, loop)), false) { refl }
```

[tests/algebra.jhp](../../tests/algebra.jhp)는 이 계산을 런타임에서 호출할 수 있는
불 함수로 감쌉니다. 결과는 `out/jihoop emit-core tests/algebra.jhp`로 확인하세요.

## 독립 검증

[CheckAlgebra.agda](../../tests/CheckAlgebra.agda)는 원의 군 동형과 두 원소로 된
체를 옮긴 파일입니다. [CheckGroupPath.agda](../../tests/CheckGroupPath.agda)는 이
파일을 불러와 군의 유니밸런스의 두 왕복 법칙과 상수가 아닌 부호 반전 루프를
검사합니다. Cubical Agda 2.8.0으로
[`./dev test --agda`](bootstrap.md#독립적인-수학-검증)를 실행하세요.

손으로 옮긴 번역으로 수학적 논증을 검사합니다. jihoop 검사기와 정규화 규칙은
여전히 신뢰해야 하는 구현에 속합니다.
