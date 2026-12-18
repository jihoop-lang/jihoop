# 집합 절단과 몫

두 구성 모두 일반적인 고차 귀납 구문으로 씁니다. 각 예제를 따로 `demo.jhp`로
저장하고 `jihoop check demo.jhp`를 실행하세요.

한 번에 불러오려면 집합 절단과 집합 몫에는 [hit.jhp](../../lib/libmath/hit.jhp)를,
몫군, 제1동형정리와 부호 있는 정수의 홀짝성에는
[algebra.jhp](../../lib/libmath/algebra.jhp)를 사용하세요. 아래 예제에서는 의존
관계가 잘 드러나도록 더 작은 모듈을 씁니다.

## 집합 절단

[명제 절단](../../lib/libmath/foundations/truncation.jhp)은 임의의 두 점을 잇는
경로를 줍니다. [집합 절단](../../lib/libmath/foundations/settrunc.jhp)은 끝점이 같은
임의의 두 경로 사이의 경로를 줍니다. 예를 들어 `SetTrunc(Bool)` 안에서 `true`와
`false`는 여전히 구별됩니다. 절단에서 나가는 함수로 원래 비트를 복원할 수
있습니다.

```jihoop check
import "@libmath/foundations/sets.jhp" { boolSet }
import "@libmath/foundations/settrunc.jhp" { SetTrunc, inc0, setTruncRec, squash0 }

def recover(t: SetTrunc(Bool)) -> Bool {
    setTruncRec[Bool, Bool](fn b => b, boolSet, t)
}

theorem keep(b: Bool) -> Path(Bool, recover(inc0(Bool, b)), b) { refl }

theorem collapseLoop(x: SetTrunc(Bool), p: Path(SetTrunc(Bool), x, x))
    -> Path(Path(SetTrunc(Bool), x, x), p, refl) {
    squash0(Bool, x, x, p, refl)
}
```

임의의 집합 `B`에 대해 `setTruncUniversal(A, B, s)`는 `SetTrunc(A) -> B`인 함수와
`A -> B`인 함수 사이의 동치를 줍니다. 순방향 사상은 대표원에 제한하고 역방향은
`setTruncRec`로 확장합니다. `A` 자체가 집합이면 `setTruncEquiv`가 `SetTrunc(A)`와
`A`의 동치를 보입니다.

## 재귀 경로 필드

생성자는 앞에 나온 직접 재귀 필드 사이의 경로를 받을 수 있습니다. 다음 예제에서는
정사각형에서의 계산을 직접 적습니다.

```jihoop check
import "@libmath/foundations/sets.jhp" { IsSet }
import "@libmath/foundations/settrunc.jhp" { SetTrunc, inc0, squash0 }

def mapOut[A: Type, B: Type](f: A -> B, s: IsSet(B), t: SetTrunc(A)) -> B {
    match t {
        inc0(a) => f(a)
        squash0(x, y, p, q, i, j) with (u, v, h, k) => s(u, v, h, k, i, j)
    }
}
```

`u`와 `v`는 `x`와 `y`의 상입니다. 가설 `h`와 `k`는 `p`와 `q`의 상이며 각각 `u`에서
`v`로 가는 경로입니다. 검사기는 네 변을 모두 검증합니다. 첫 번째 축의 `i0`과
`i1`에서는 `h(j)`와 `k(j)`를, 두 번째 축에서는 `u`와 `v`를 기대합니다.

의존 동기 `P`에 대해 `p`의 가설은 타입 `PathP(path j => P(p(j)), u, v)`를
갖습니다. 라이브러리의 `setTruncInd`는 각 `P(x)`가 집합이면 동작합니다. 집합으로
가는 의존 경로가 명제라는 사실을 이용해 정사각형을 채웁니다.
[테스트](../../tests/settrunc.jhp)에는 절단한 원의 수축과 점 생성자에 루프를
저장하는 별개의 타입이 있습니다.

현재 재귀 경로 필드는 인덱스 없는 단일 타입족에 선언 당시의 매개변수를 적용한
경우만 허용합니다. 양 끝점은 모두 같은 생성자에 앞서 나온 직접 재귀 필드여야
합니다. 임의의 함수, 재귀 인자로 받는 고차 경로, 재귀 경로 필드가 있는 컨테이너는
이 규칙의 범위 밖입니다. 일반 고차 셀은 [검사기 한도](cubical.md#적용-범위와-신뢰)
안에서 여전히 임의의 차원을 가질 수 있습니다.

구성과 귀납 원리는
[Cubical Agda의 집합 절단 정의](https://agda.github.io/cubical/Cubical.HITs.SetTruncation.Base.html)와
[독립 검증](../../tests/CheckSetTrunc.agda)을 참고하세요.

## 집합 몫

작은 관계 `R : A -> A -> Type`에 대한
[Quotient](../../lib/libmath/foundations/quotient.jhp)에는 생성자가 세 개 있습니다.
`classOf`는 동치류를 만들고, `relate`는 관계를 증명하는 증거마다 경로를 주며,
`squashQ`는 평행한 경로를 동일시합니다. 경로는 뒤집거나 이을 수 있으므로 주어진
관계가 대칭적이지도 추이적이지도 않아도 됩니다.

대표원에서 집합으로 가는 사상을 몫 위에 정의할 수 있는 필요충분조건은 관계가 있는
대표원들을 같은 값으로 보내는 것입니다. 예를 들어 첫 비트가 같은 쌍들을 동일시한
뒤 둘째 비트를 잊어 봅시다.

```jihoop check
import "@libmath/foundations/quotient.jhp" { Quotient, classOf, quotRec }
import "@libmath/foundations/sets.jhp" { boolSet }

def Bits : Type { Sigma(x: Bool, Bool) }
def sameFirst(a: Bits, b: Bits) -> Type { Path(Bool, fst(a), fst(b)) }
def readFirst : Quotient(Bits, sameFirst) -> Bool {
    quotRec[Bits, Bool](sameFirst, boolSet, fn a => fst(a), fn a => fn b => fn p => p)
}

theorem readPair(x: Bool, y: Bool) ->
    Path(Bool, readFirst(classOf(Bits, sameFirst, (x, y))), x) { refl }
```

여기서 `snd`를 쓰려면 둘째 비트 사이의 경로가 필요합니다. 첫 비트가 같아도 둘째
비트는 다를 수 있습니다. 검사기가 거부하는 경계는
[실패 테스트](../../tests/quotient_bad.jhp)를 참고하세요.

`quotientUniversal`은 몫 위의 함수와 대표원 위의 함수에 양립성 증명을 붙인 쌍이
동치임을 증명합니다. 값과 증거 모두 해당 생성자에서 계산됩니다. `quotInd`는
의존적인 집합족을 다룹니다. 명제족이라면 `quotProp`이 관계와 정사각형의 경우를
자동으로 채웁니다.

[같다는 관계로 몫을 취하면](../../lib/libmath/foundations/quotient.jhp) 집합 절단을
복원합니다. `A`에 고차 경로가 있더라도 대표원에 대한 귀납법으로 두 합성이 모두
항등함수임을 보입니다.

```jihoop check
import "@libmath/foundations/quotient.jhp" { classOf, eqRel, quotientByEquality }
import "@libmath/foundations/settrunc.jhp" { SetTrunc, inc0 }

theorem samePoints(A: Type, a: A)
    -> Path(SetTrunc(A), fst(quotientByEquality(A))(classOf(A, eqRel(A), a)), inc0(A, a)) {
    refl
}
```

귀납 규칙과 두 동치에 대한 독립 검증은
[Cubical Agda의 정의](https://agda.github.io/cubical/Cubical.HITs.SetQuotients.Base.html)와
[CheckQuotient.agda](../../tests/CheckQuotient.agda)를 참고하세요.

## 몫군

[quotgroup.jhp](../../lib/libmath/algebra/quotgroup.jhp)의 `Stable(A, G, R)`은 `R`의
증거에 적용할 세 연산을 묶습니다. 왼쪽에서 곱하기, 오른쪽에서 곱하기와 역원
취하기가 관계를 보존해야 합니다. 그러면 사영 `classHom`이 곱을 보존한다는 사실은
계산으로 성립합니다.

```jihoop check
import "@libmath/algebra/group.jhp" { Group, mul }
import "@libmath/algebra/quotgroup.jhp" { Stable, quotGroup }
import "@libmath/foundations/quotient.jhp" { Quotient, classOf }

theorem classProduct(A: Type, G: Group(A), R: A -> A -> Type,
    C: Stable(A, G, R), x: A, y: A)
    -> Path(Quotient(A, R),
        mul(quotGroup(G, R, C), classOf(A, R, x), classOf(A, R, y)),
        classOf(A, R, mul(G, x, y))) { refl }
```

`quotRec2`는 인자를 하나씩 처리해 몫 위에 곱을 정의합니다.
[전사성](../../lib/libmath/foundations/surjection.jhp)은 각 올을 명제 절단하면 원소가
있다는 뜻입니다. `classOnto`는 사영에 대해 이를 증명합니다. 군의 법칙은 명제이므로
각 동치류에서 대표원을 하나씩 고르지 않고도
[대표원 위에서 검사](../../lib/libmath/algebra/descent.jhp)할 수 있습니다.

`quotHom`은 관계와 양립하는 준동형을 몫 위에 정의합니다. `quotHomExt`는
동치류에서의 일치로 유일성을 보장합니다. `quotGroupUniversal`은 이를 합쳐
준동형이라는 증명까지 포함하는 타입의 동치를 줍니다.

## 두 동치류는 언제 같을까?

`R`이 명제에 값을 갖는 동치 관계일 때
[유효성](../../lib/libmath/foundations/effective.jhp)은 `relate`의 역을 줍니다. `a`를
고정하고 술어 `R(a, -)`를 생각합시다. 관계가 있는 두 입력에 대해 대칭성과
추이성으로 두 명제 사이의 양방향 사상을 얻습니다. 유니밸런스는 이 사상들을 경로로
바꿉니다. 작은 명제들의 타입 `Props`는 `Type1`에 속하는 집합입니다. 보통의 몫
재귀자는 목표가 어느 [우주 수준](cubical.md#우주-매개변수)에 있어도 쓸 수
있습니다. 그래서 `quotPredicate`는 `quotRec.{1}[A, Props]`를 적용해 몫 위에 술어를
정의합니다. 이제 동치류 사이의 경로를 따라 반사성을 운반하면 `R(a, b)`를 얻습니다.

```jihoop check
import "@libmath/foundations/effective.jhp" { EquivalenceRel, Props, propsSet, quotientPath }
import "@libmath/foundations/quotient.jhp" { Quotient, Respects, classOf, quotRec }

theorem descendAtClass[A: Type](R: A -> A -> Type, P: A -> Props,
    h: Respects.{1}(A, Props, R, P), a: A)
    -> Path(Props, quotRec.{1}[A, Props](R, propsSet, P, h, classOf(A, R, a)), P(a)) { refl }

theorem recoverRelation(A: Type, R: A -> A -> Type, E: EquivalenceRel(A, R),
    a: A, b: A, p: Path(Quotient(A, R), classOf(A, R, a), classOf(A, R, b))) -> R(a, b) {
    fst(quotientPath[A](R, E, a, b))(p)
}
```

일반적인 관계에서는 여러 증거를 이어도 동치류 사이의 경로가 생길 수 있습니다.
`quotientPath`에 추가 가정이 필요한 이유입니다.

## 정규부분군과 제1동형정리

[부분군](../../lib/libmath/algebra/subgroup.jhp)은 항등원을 포함하고 곱과 역원에 대해
닫힌 명제 값 술어입니다. `Normal`은 켤레에 대해서도 닫혀 있다는 조건을 추가합니다.
임의의 부분군에 대해 [cosetPath](../../lib/libmath/algebra/cosets.jhp)는 왼쪽
잉여류가 같은지 여부를 x⁻¹y의 소속 여부로 특징짓습니다. 왼쪽에서 곱하면 이 차이는
그대로입니다. 오른쪽에서 z를 곱하면 z⁻¹에 의한 켤레가 됩니다. 따라서 정규성이
있으면 잉여류 위에 곱을 정의할 수 있습니다.

G에서 H로 가는 준동형 f에 대해
[kernelNormal](../../lib/libmath/algebra/groupkernel.jhp)은 항등원으로 가는 원소들이
정규부분군을 이룸을 증명합니다. 반대로 `projectionKernel`은 정규부분군의 사영의
핵에서 그 부분군을 정의한 술어를 복원합니다.

[제1동형정리](../../lib/libmath/algebra/firstiso.jhp)의 사상은 x의 동치류를 f(x)로
보냅니다. 두 상이 같으면 x⁻¹y는 핵에 속하므로 동치류 위에서 단사입니다. 이 유도
사상의 올은 명제입니다. 전사인 경우에는 f의 올에 원소가 존재한다는 사실만으로
유일한 역상인 동치류를 얻을 수 있습니다.

```jihoop check
import "@libmath/algebra/cosets.jhp" { coset }
import "@libmath/algebra/firstiso.jhp" { firstIso }
import "@libmath/algebra/group.jhp" { Group }
import "@libmath/algebra/grouphom.jhp" { GroupHom }
import "@libmath/algebra/groupkernel.jhp" { Kernel }
import "@libmath/foundations/surjection.jhp" { Surjective }

theorem onRepresentative(A: Type, B: Type, G: Group(A), H: Group(B),
    h: GroupHom(A, B, G, H), onto: Surjective(A, B, fst(h)), a: A)
    -> Path(B, fst(fst(firstIso[A, B](G, H, h, onto)))(
        coset(G, Kernel[A, B](G, H, h), a)), fst(h)(a)) { refl }
```

임의의 준동형에 대해 [firstIsoImage](../../lib/libmath/algebra/image.jhp)는
$G/\ker f \cong \operatorname{im} f$를 증명합니다. 상에 속한다는 것은 올의 명제
절단으로 정의합니다. [대각선 테스트](../../tests/firstiso.jhp)는 b를 𝔽₂의 덧셈군
두 개의 곱에서 (b, b)로 보냅니다. (true, false)가 상에 속하지 않음을 증명하고
상과의 동형을 검사합니다.

## 2를 법으로 하는 정수

[부호 있는 나눗셈](../../lib/libmath/algebra/halves.jhp)은 모든 정수 x를 2k 또는 2k +
1로 복원합니다. 예를 들어 −3 = 2(−2) + 1입니다. 두 배 한 뒤 반으로 나누면 원래
수가 된다는 증명으로 k의 유일성을 얻습니다.
[modtwo.jhp](../../lib/libmath/algebra/modtwo.jhp)는 짝수 부분군을 두 배 사상의 상 및
홀짝성 사상의 핵과 동일시합니다. 그리고 다음 군 동형을 증명합니다.

$$
\mathbb Z/2\mathbb Z \cong (\mathbb F_2,+).
$$

```jihoop check
import "@libmath/algebra/modtwo.jhp" { ModTwo, fromDouble, modTwo, modTwoPath }
import "@libmath/algebra/parity.jhp" { oddInt }
import "@libmath/data/integer.jhp" { Above, Below, Int, down }
import "@libmath/data/nat.jhp" { suc, zero }

def m3 : Int { Below(suc(suc(zero))) }
def p5 : Int { Above(suc(suc(suc(suc(suc(zero)))))) }

theorem agree : Path(ModTwo, modTwo(m3), modTwo(p5)) {
    fromDouble(m3, p5, (down(p5), refl))
}

theorem readClass(x: Int)
    -> Path(Bool, transport(path i => fst(modTwoPath(i)), modTwo(x)), oddInt(x)) { refl }
```

`agree`의 증명은 5 − (−3)의 절반으로 4를 제시합니다. 임의의 정수에 대해
`modTwoEquality(x, y)`는 동치류 사이의 경로와 k 및 2k = y − x라는 증명의 쌍 사이의
동치를 줍니다. 서로 다른 대표원을 동일시하려면 명시적 증명이 필요할 수 있습니다.
예를 들어 `refl`만으로는 0과 2의 동치류를 동일시할 수 없습니다.

```sh
out/jihoop check lib/libmath/algebra/image.jhp
out/jihoop run examples/modtwo.jhp
```

[CheckFirstIso.agda](../../tests/CheckFirstIso.agda)는 핵 관계를 직접 써서 전사인
경우의 정리를 독립적으로 검사합니다.
[CheckModTwo.agda](../../tests/CheckModTwo.agda)는 부호 있는 정수의 홀짝성,
나눗셈의 증거와 얻은 군 경로를 따른 운반을 검사합니다. 손으로 옮긴 파일은
[선택적 Agda 검사](bootstrap.md#독립적인-수학-검증)로 검증합니다.
