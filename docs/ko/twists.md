# 사영직선의 꼬임과 유수 쌍대성

[사영직선](projective.md) 위의 정칙함수는 두 차트가 겹치는 곳에서
일치해야 합니다. 꼬임 $\mathcal O(n)$의 단면에서는 두 차트가 서로 다른
기저를 씁니다. 한쪽의 함수에 $t^n$을 곱해야 다른 쪽과 일치합니다.

예를 들어 $\mathcal O(1)$의 단면을 첫 차트에서 $a+bt$, 둘째 차트에서
$b+au$로 쓸 수 있습니다. $u=t^{-1}$이므로 $b+au$에 $t$를 곱하면
$a+bt$가 됩니다. 두 계수 $a,b$는 서로 독립적으로 정할 수 있습니다.

## 어떤 거듭제곱이 남을까

가환환 $R$ 위에서 [두 차트의 체흐 복합체](../../lib/libmath/twist/complex.jhp)에
0이 아닐 수 있는 미분은 하나뿐입니다.

$$
R[t]\oplus R[u] \longrightarrow R[t,t^{-1}],
\qquad (x,y)\longmapsto -x(t)+t^n y(t^{-1}).
$$

첫째 항은 지수가 $0$ 이상인 단항식을, 둘째 항은 지수가 $n$ 이하인
단항식을 만듭니다. 두 범위 모두에 속하는 지수는 일치하는 쌍을 만들어
0차 동치류를 줍니다. 어느 쪽에도 속하지 않는 지수는 1차 동치류를 줍니다.
$n=-1$이면 두 범위가 겹치거나 빠지는 지수 없이 맞닿습니다.

| 꼬임 | 첫 차트로 본 $H^0$의 기저 | 겹치는 부분에서 본 $H^1$의 기저 |
| --- | --- | --- |
| $\mathcal O(2)$ | $1,t,t^2$ | 없음 |
| $\mathcal O(1)$ | $1,t$ | 없음 |
| $\mathcal O$ | $1$ | 없음 |
| $\mathcal O(-1)$ | 없음 | 없음 |
| $\mathcal O(-2)$ | 없음 | $t^{-1}$ |
| $\mathcal O(-3)$ | 없음 | $t^{-2},t^{-1}$ |

## 정리 읽기

`Slot(m) -> R`은 계수 $m$개를 모은 타입입니다. `One`에는 자명군 구조가
있습니다. `CohomologyIs`는 양방향 사상을 갖춘 덧셈군의 동형을 제공합니다.
각 코드 블록을 따로 저장해 `jihoop check --offline demo.jhp`로 검사하세요.

```jihoop check
import "@libmath/twist.jhp" *

theorem sections[R: Type](K: CommRing(R), n: Nat) ->
    CohomologyIs[TwistTerms(K), Slot(suc(n)) -> R](nonnegativeTwist(K, n),
        zero, functionGroup(additive(fst(K)), Slot(suc(n)))) {
    nonnegativeTwistTable(K, n, zero)
}

theorem positiveDegree[R: Type](K: CommRing(R), n: Nat, q: Nat) ->
    CohomologyIs[TwistTerms(K), One](nonnegativeTwist(K, n), suc(q), fst(oneAbelian)) {
    nonnegativeTwistTable(K, n, suc(q))
}
```

`negativeTwist(K, m)`의 매개변수 `m`은 꼬임 $\mathcal O(-m-1)$을
나타냅니다. $m=0$이면 모든 차수에서 코호몰로지가 사라집니다.
$m>0$이면 1차에만 $m$개의 계수가 남습니다. 바로 $t^{-m},\ldots,t^{-1}$의 계수입니다.

```jihoop check
import "@libmath/twist.jhp" *

theorem missingPowers[R: Type](K: CommRing(R), m: Nat) ->
    CohomologyIs[TwistTerms(K), Slot(m) -> R](negativeTwist(K, m), suc(zero),
        functionGroup(additive(fst(K)), Slot(m))) {
    negativeTwistTable(K, m, suc(zero))
}

theorem boundary[R: Type](K: CommRing(R), q: Nat) ->
    CohomologyIs[TwistTerms(K), One](negativeTwist(K, zero), q, fst(oneAbelian)) {
    minusOneTwistTable(K, q)
}
```

[`twistSectionValue`와 `twistOverlapValue`](../../lib/libmath/twist/values.jhp)는
대표원에서 이 좌표를 계산합니다. [왕복 테스트](../../tests/twistsvalues.jhp)는
각 계수 목록으로 대표원을 만든 뒤 원래의 목록을 복원합니다.
[`upperTwistIso`와 `lowerTwistIso`](../../lib/libmath/twist/linear.jhp)는
코호몰로지의 스칼라 작용에 대해 이 동형이 $R$-선형임을 증명합니다.

## 단면을 곱하기

체흐 코호몰로지의 동치류에 단면을 곱하면 두 꼬임의 지수가 더해지고
체흐 차수는 그대로입니다. 예를 들어 단면 $(t,1)$은 $\mathcal O(1)$에 속합니다.
이를 $[u^2]\in H^1(\mathcal O(-3))$에 곱하면
$[u]\in H^1(\mathcal O(-2))$를 얻습니다. $tu^2=u$이기 때문입니다.
[단항식 테스트](../../tests/twistsmonomials.jhp)에서는 이 계산과
0차 동치류 두 개의 곱을 확인합니다.

[`twistAction`](../../lib/libmath/twist/action.jhp)은 복합체 사이의 사상에서
내려오므로 어느 대표원을 골라도 결과가 같습니다.
테스트는 [쌍선형성](../../tests/twistsbilinear.jhp)과
[단위원의 작용 및 결합 법칙](../../tests/twistsaction.jhp)을 확인합니다.
[선다발과 전역 단면](bundles.md)에서는 붙여 만든 스킴의 단면을
0차 동치류로 보내는 방법을 살펴봅니다.

## 쌍대성이 성립하는 이유

$\mathcal O(m-1)$의 단면과 $\mathcal O(-m-1)$의 1차 동치류를 짝짓습니다.
단면의 첫 차트 다항식 $x$에 로랑 대표원 $w$를 곱한 뒤 $t^{-1}$의 계수를
꺼냅니다.

$$
\langle x,[w]\rangle=[t^{-1}](xw).
$$

$m=2$인 경우 $x=a+bt$, $w=ct^{-2}+dt^{-1}$로 쓰면 결과는 $ad+bc$입니다.
일반적인 $m$에서는 $1,t,\ldots,t^{m-1}$과 $t^{-m},\ldots,t^{-1}$의 기저 원소들이
역순으로 짝을 이룹니다. 행렬의 반대각선에는 1이, 나머지 자리에는 0이 들어갑니다.
어느 밑환에서나 이 행렬은 자기 자신의 역행렬입니다.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing, ringOne }
import "@libmath/data/nat.jhp" { Nat }
import "@libmath/data/slots.jhp" { Slot }
import "@libmath/twist/representatives.jhp" { blockOverlap, blockSection }
import "@libmath/twist/reverse.jhp" { reverseSlot }
import "@libmath/twist/trace.jhp" { traceProduct }
import "@libmath/twist/tracebasis.jhp" { blockTraceNormalized }
import "@libmath/twist/vectors.jhp" { blockBasis }

theorem partners[R: Type](K: CommRing(R), m: Nat, i: Slot(m)) -> Path(R,
    traceProduct(K, fst(fst(blockSection(K, m, blockBasis(K, m, i)))),
        blockOverlap(K, m, blockBasis(K, m, reverseSlot(m, i)))), ringOne(fst(K))) {
    blockTraceNormalized(K, m, i)
}
```

[`twistSerrePairing`](../../lib/libmath/twist/serre.jhp)은 양쪽 가군을
각각 상대편의 선형 쌍대 가군과 동일시하는 두 동형을 구성합니다.
[유수 공식](../../lib/libmath/twist/traceformula.jhp)은 이 쌍대성이 모든
대표원에서 위 계수 계산과 일치함을 보입니다.
[통합 테스트](../../tests/twistsserre.jhp)는 두 방향의 사상과 유수 공식을
함께 검사합니다.

```sh
out/jihoop check --offline --cubical-total 32000000 tests/twistsserre.jhp
```

같은 쌍대성을 얻는 다른 방법은 두 동치류를 먼저 곱하고
[`twistTraceIso`](../../lib/libmath/twist/traceiso.jhp)가 주는 선형 트레이스 사상
$H^1(\mathcal O(-2))\to R$을 적용하는 것입니다.
[곱과 쌍대성의 비교](../../tests/twistsproduct.jhp)는 이 등식이 임의의 두
동치류에 대해 성립함을 증명합니다.

여기서 $H^q$는 위에 표시한 두 차트 도표의 코호몰로지입니다.
양의 차수에서 유도 함자로 정의한 층 코호몰로지와 비교하려면 추가 정리가 필요합니다.
고전적인 계산은 [Stacks Project의 사영공간 절](https://stacks.math.columbia.edu/tag/01XS)을
참고하세요.
