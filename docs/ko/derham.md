# 드람 코호몰로지와 호지 필트레이션

미분값이 0이 아니어도 그 값이 나타내는 동치류는 0일 수 있습니다.
원소가 두 개인 체 위의 [이중수 예제](../../examples/differential.jhp)를
실행해 봅시다. 프로그램은 $\varepsilon$을 `e`로 표시합니다.

```sh
out/jihoop run examples/differential.jhp
```

```text
B = F2[e]/(e^2),  d(a + be) = b de
x     dx    [dx]   [x de]
0     0     0      0
1     0     0      0
e     de    0      e de
1+e   de    0      e de
```

`e`가 있는 행을 보세요. $d\varepsilon$은 $\varepsilon$을 미분해서
얻을 수 있으므로 **완전형식**입니다. $\varepsilon\,d\varepsilon$은
**닫힌 형식**이지만 어떤 원소를 미분해도 얻을 수 없습니다. 두 번째 열에
가능한 미분값이 다 있는데 이 형식은 한 번도 등장하지 않습니다.

## 미분에서 복합체로

환 준동형 $R\to A$를 하나 고정합니다. 함수에서 시작해
[켈러 미분](differential.md)으로 넘어간 다음 여럿을 외적으로 결합합니다.
이렇게 해서 상대 [드람 복합체](https://stacks.math.columbia.edu/tag/0FKF)를 만듭니다.

$$
A\xrightarrow{d}\Omega^1_{A/R}\xrightarrow{d}
\Omega^2_{A/R}\xrightarrow{d}\cdots
$$

기본 연산은 [`@libmath/derham.jhp`](../../lib/libmath/derham.jhp)로
불러오세요. 각 예제는 별도 파일로 저장해 `jihoop check`로 검사합니다.
0차에서 외미분을 계산하면 처음의 보편 미분이 나옵니다. 어느 차수에서든
외미분을 두 번 하면 0이 됩니다.

```jihoop check
import "@libmath/derham.jhp" *

module FormsOf[R: Type, A: Type](K: CommRing(R), C: CommRing(A), h: RingHom(R, A, K, C)) {
    def X : Nat -> Type { Forms[R, A](K, C, h) }
    def d : (n: Nat) -> X(n) -> X(suc(n)) { exteriorD[R, A](K, C, h) }

    theorem start(a: A) -> Path(Kahler[R, A](K, C, h),
        d(zero, a), differential(R, A, C, fst(h), a)) { refl }

    theorem twice(n: Nat, x: X(n)) -> Path(X(suc(suc(n))), d(suc(n), d(n, x)),
        unit(fst(fst(formsModule[R, A](K, C, h, suc(suc(n))))))) {
        exteriorSquared[R, A](K, C, h, n, x)
    }
}
```

`Cochain(X)`에는 아벨군들, 덧셈을 보존하는 미분들, $d^2=0$이라는
증명이 들어 있습니다. 따라서 모든 완전형식은 닫혀 있습니다. 코호몰로지는
두 닫힌 형식의 차이가 완전형식일 때 두 형식을 같은 것으로 봅니다.

$$
H^n_{\mathrm{dR}}(A/R)=\ker(d^n)/\operatorname{im}(d^{n-1}).
$$

0차에서는 앞에서 들어오는 상을 0으로 둡니다.
[몫](../../lib/libmath/cohomology/complex.jhp)을 만들 때 상에 속한다는
조건을 명제로 절단하므로, 두 동치류가 같음을 보일 때 특정 원시형식을
지정할 필요가 없습니다. `ClosedForm`은 형식과 그 형식이 닫혀 있다는
증명의 쌍입니다. `deRhamClass`는 이 쌍을 `DeRhamH`로 보냅니다.
미분은 밑환에 대해 선형이므로 각 차수의 코호몰로지에
[`deRhamModule`](../../lib/libmath/derham/scalars.jhp)로 가군 구조를 줄 수 있습니다.

## 외적과 당김

1차 형식을 자기 자신과 외적하면 0입니다. 표수가 2일 때에는 부호를
바꿔도 값이 그대로이므로 이 성질을 따로 증명해야 합니다.
[`wedgeSquareZero`](../../lib/libmath/derham/pairing.jhp)는 계수를
곱하고 더해서 만든 1차 형식에도 적용됩니다.

```jihoop check
import "@libmath/algebra/group.jhp" { unit }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/derham/forms.jhp" { Forms, formsModule }
import "@libmath/derham/pairing.jhp" { wedgeSquareZero }
import "@libmath/derham/wedge.jhp" { wedge }
import "@libmath/differential/kahler.jhp" { Kahler }

theorem alternating[R: Type, A: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), x: Kahler[R, A](K, C, h)) -> {
    let n = suc(zero)
    Path(Forms[R, A](K, C, h, suc(n)), wedge[R, A](K, C, h, n, n, x, x),
        unit(fst(fst(formsModule[R, A](K, C, h, suc(n))))))
} {
    wedgeSquareZero[R, A](K, C, h, x)
}
```

[두 번째 외대수 거듭제곱](../../lib/libmath/derham/square.jhp)은 교대
쌍선형 사상을 표현합니다. 고차 미분형식에는
[재귀적인 보편 성질](../../lib/libmath/derham/universal.jhp)이 있습니다.
첫 형식의 차수가 $p$일 때
[곱의 미분법](../../lib/libmath/derham/productrule.jhp)은 다음과 같습니다.

$$
d(\alpha\wedge\beta)=d\alpha\wedge\beta+(-1)^p\alpha\wedge d\beta.
$$

이 법칙 덕분에 외적으로 동치류의 곱을 정의할 수 있습니다.
다음 등식은 대표원을 넣으면 계산으로 확인됩니다.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/data/nat.jhp" { Nat, plusNat }
import "@libmath/derham/cohomology.jhp" { ClosedForm, DeRhamH, deRhamClass }
import "@libmath/derham/cup.jhp" { closedWedge, deRhamCup }

theorem multiply[R: Type, A: Type](K: CommRing(R), C: CommRing(A), h: RingHom(R, A, K, C),
    p: Nat, q: Nat, x: ClosedForm[R, A](K, C, h, p), y: ClosedForm[R, A](K, C, h, q)) -> {
    let c = deRhamClass[R, A](K, C, h)
    let n = plusNat(p, q)
    Path(DeRhamH[R, A](K, C, h, n), deRhamCup[R, A](K, C, h, p, q, c(p, x), c(q, y)),
        c(n, closedWedge[R, A](K, C, h, p, q, x, y)))
} { refl }
```

| 연산 | 파일 |
| --- | --- |
| 결합 법칙과 등급 교환 법칙 | [`wedgeAssoc`](../../lib/libmath/derham/associative.jhp)와 [`wedgeComm`](../../lib/libmath/derham/commutative.jhp) |
| 환 준동형을 따른 당김과 미분의 호환성 | [`pullDeRham`](../../lib/libmath/derham/pullcomplex.jhp) |
| 당김과 외적의 호환성 | [`pullwedge.jhp`](../../lib/libmath/derham/pullwedge.jhp) |
| 동치류 위에 유도되는 사상 | [`pullDeRhamCohomology`](../../lib/libmath/derham/pullcohomology.jhp) |
| 다른 코체인 복합체에서도 쓸 수 있는 곱 | [`cupProduct`](../../lib/libmath/cohomology/cup.jhp) |

## 세 가지 계산

이중수 환 $B=R[\varepsilon]/(\varepsilon^2)$의 관계식을 미분하면
$2\varepsilon\,d\varepsilon=0$입니다. 완전형식으로 나누면 1차 형식의
상수 계수가 사라집니다. 남은 계수는 2의 배수만큼 달라도 같은 값을 나타냅니다.
[`dualDeRhamTable`](../../lib/libmath/derham/dualresult.jhp)은 임의의
밑환에서 다음과 같이 덧셈군을 계산합니다.

$$
H^0=R,\qquad H^1=R/2R,\qquad H^n=0\quad(n\ge 2).
$$

```jihoop check
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/algebra/ring.jhp" { CommRing, additive }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/derham/dualresult.jhp" { DualDeRhamH, dualDeRhamGroup, dualDeRhamTable }
import "@libmath/differential/dualcoordinates.jhp" { ModuloTwo, moduloTwoRing }

theorem first[R: Type](K: CommRing(R)) -> {
    let n = suc(zero)
    GroupIso(DualDeRhamH(K, n), ModuloTwo(K), dualDeRhamGroup(K, n), additive(fst(moduloTwoRing(K))))
} {
    dualDeRhamTable(K, suc(zero))
}
```

다음 두 예제에서는 밑환에서 $2=0$이라고 가정합니다.

* 아핀 직선 $R[t]$에서 0차와 1차 코호몰로지는 모두 형식적 미분의
  핵과 동형입니다. 1차에서
  [`polyHOne`](../../lib/libmath/derham/polylineclasses.jhp)은
  $[f\,dt]$를 $f'$로 보내고 역함수는 $g$를 $[tg\,dt]$로 보냅니다.
  [비교 정리](../../lib/libmath/derham/polylinecomplex.jhp)가 이 두 항짜리
  복합체를 미분형식 복합체와 연결합니다.
* $R[x,y]/(x^2,y^2)$에서 0차, 1차, 2차의 덧셈군은 차례로 $R$, $R^2$,
  $R$입니다. 1차의 두 생성원은 $x\,dx$와 $y\,dy$로 나타냅니다.
  2차의 생성원은 $xy\,dx\wedge dy$입니다.
  [1차](../../lib/libmath/derham/planehone.jhp),
  [2차](../../lib/libmath/derham/planehtwo.jhp),
  [나머지 차수](../../lib/libmath/derham/planeends.jhp)의 증명을 참고하세요.

[평면 예제](../../examples/plane.jhp)를 실행하면 원소가 두 개인 체에서
2차 형식의 계수로 가능한 열여섯 가지를 모두 볼 수 있습니다.

```sh
out/jihoop run examples/plane.jhp
```

## 호지 필트레이션이 측정하는 것

형식을 최소 차수에 따라 묶어 봅시다. $F^p$ 단계에서는 $n\ge p$인
차수의 형식은 그대로 두고, 그보다 낮은 차수는 0으로 만듭니다.
미분은 이 하한을 한 단계 올립니다.
[호지 필트레이션](https://stacks.math.columbia.edu/tag/0FM7)은
각 차수의 미분형식에서 얻는 코호몰로지와 드람 코호몰로지를 비교하는
출발점입니다.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/data/nat.jhp" { Nat, suc }
import "@libmath/data/natorder.jhp" { beforeSuccessor }
import "@libmath/derham/filtration.jhp" { HodgeStep, hodgeBelow }
import "@libmath/foundations/contractible.jhp" { IsContr }

theorem beforeCutoff[R: Type, A: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), n: Nat) -> IsContr(HodgeStep[R, A](K, C, h, suc(n), n)) {
    hodgeBelow[R, A](K, C, h, suc(n), n, beforeSuccessor(n))
}
```

여기서는 전역 미분형식의 복합체 하나를 다루므로 첫 페이지에서 0이
아닐 수 있는 행도 하나입니다.
[`hodgeFirstPage`](../../lib/libmath/derham/firstpage.jhp)는 그 행이
미분까지 포함해 원래 복합체와 동형임을 보입니다. 그 행의 코호몰로지를
구하면 [두 번째 페이지](../../lib/libmath/derham/hodge.jhp)가 됩니다.
[동치류 위의 필트레이션](../../lib/libmath/derham/filtered.jhp)은
단계가 동치류의 차수 이하이면 군 전체이고, 더 높으면 자명합니다.

아핀 차트가 두 개이면 겹치는 부분에서 차수가 하나 더 생깁니다.
[사영직선](projective.md)에서 그 효과를 볼 수 있습니다. 이 대수적 계산은
해석적인 호지 분해, 호지 추측, 일반적인 퇴화 정리의 증명까지 다루지는 않습니다.
