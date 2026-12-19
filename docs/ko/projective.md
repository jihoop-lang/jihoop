# 사영직선과 체흐 코호몰로지

1차 형식이 **2차** 코호몰로지의 원소를 줄 수 있습니다. 사영직선에서는
두 차트를 비교할 때 차수가 하나 더 생깁니다.
[예제](../../examples/projective.jhp)를 실행해 어떤 동치류가 남는지 살펴봅시다.

```sh
out/jihoop run examples/projective.jhp
```

```text
P^1 over F2,  u = 1/t
overlap form      class in H^2
0                 0
dt/t              [dt/t]
dt                0
dt/t + dt         [dt/t]
du                0
dt/t + du         [dt/t]
dt + du           0
dt/t + dt + du    [dt/t]
```

## 두 차트와 겹치는 부분

아핀 직선 하나에는 좌표 $t$를, 다른 하나에는 $u$를 씁니다.
두 좌표가 가역원인 부분에서 $tu=1$이 되도록 두 직선을 이어 봅시다.
체 위에서는 $u=0$인 점이 무한원점이 됩니다.
가환환 $R$ 위에서 좌표환과 제한 사상은 다음과 같습니다.

$$
R[t]\longrightarrow R[t,t^{-1}]\longleftarrow R[u].
$$

[`projectiveLeftChart`와 `projectiveRightChart`](../../lib/libmath/projective/charts.jhp)는
대응하는 두 공간 사상이 열린 몰입임을 증명합니다.
가운데 환은 국소화로 만듭니다. 이 환의 원소는 유일하게

$$
c+t\,x(t)+u\,y(u)
$$

꼴로 쓸 수 있습니다. 상수 하나와 보통 다항식 두 개로 덧셈군을 분해한
것입니다. 곱셈을 하면 세 부분이 서로 섞일 수 있습니다. 다음 증명에서는
세 성분을 합쳐 한 원소를 만든 후 다시 분해해 원래 값을 얻습니다.
각 예제를 별도 파일에 저장해 `jihoop check --offline demo.jhp`로 검사하세요.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/laurent/split.jhp" { LaurentParts, laurentCombine, laurentParts, partsCombine }

theorem readBack[R: Type](K: CommRing(R), z: LaurentParts(K)) ->
    Path(LaurentParts(K), laurentParts(K, laurentCombine(K, z)), z) {
    partsCombine(K, z)
}
```

## 차트를 붙여 얻은 스킴

두 아핀 직선과 원점을 뺀 공통 부분에 [스킴 붙이기](gluing.md)를 적용합니다.
그 결과는 [스킴](../../lib/libmath/projective/scheme.jhp)과 두 차트 사상,
교집합이 지정한 부분과 정확히 일치한다는 증명, 그리고 `Bool`을 지표로
하는 아핀 덮개입니다. 임의의 작은 가환환을 밑환으로 쓸 수 있습니다.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/scheme.jhp" { Scheme }
import "@libmath/gluing/affinecover.jhp" { AffineCover }
import "@libmath/projective/scheme.jhp" { projectiveCover, projectiveScheme }

def line[R: Type](K: CommRing(R)) -> Scheme { projectiveScheme(K) }

def charts[R: Type](K: CommRing(R)) -> AffineCover(fst(line(K)), Bool) {
    projectiveCover(K)
}
```

두 차트의 사영은 겹치는 부분에서 일치하므로 하나의
[사영](../../lib/libmath/projective/projection.jhp)
$\mathbb P^1_R\to\operatorname{Spec}R$을 줍니다.
각 차트에서 좌표를 0으로 놓으면 영점과 무한원점이라는
[서로 만나지 않는 두 단면](../../lib/libmath/projective/marked.jhp)이 생깁니다.
[차트를 바꾸는 사상](../../lib/libmath/projective/swap.jhp)은 이 두 단면을 서로 바꾸고,
겹치는 부분에서는 역수를 취합니다. 두 번 적용하면 항등사상이 됩니다.

### 환에 값을 갖는 점

$A$값 점이란 밑공간 위에서 $\operatorname{Spec}A\to\mathbb P^1_R$로 가는
사상입니다. 아래에서 세는 것은 이런 사상들입니다. 스킴의 밑위상공간에는
일반점 같은 점도 있습니다.

| 값을 취하는 대수 $A$ | 사상을 나타내는 차트 좌표 |
| --- | --- |
| [0인지 판정할 수 있는 체](../../lib/libmath/projective/fieldpoints.jhp) | $a\in A$에 대한 $[a:1]$과 $[1:0]$ |
| [가역원을 판정할 수 있는 국소환](../../lib/libmath/projective/localpoints.jhp) | $a\in A$에 대한 $[a:1]$과 $b\in\mathfrak m_A$에 대한 $[1:b]$ |

$b$가 가역원이면 첫 차트의 $a=b^{-1}$과 중복되므로 두 번째 차트에서는
극대 아이디얼에 있는 원소만 셉니다. $\mathbb F_2$값 점은 세 개이고 이원수환에
값을 갖는 점은 여섯 개입니다. $\varepsilon$을 0으로 보내면 각 점 위에
정확히 두 점이 있습니다. 무한원점 위의 두 점은 $[1:0]$과
$[1:\varepsilon]$입니다. [테스트](../../tests/projectivelocal.jhp)에서 사상의
각 섬유가 `Bool`과 동치임을 증명합니다.

### 전역 함수

$f(t)=g(t^{-1})$이면 로랑 분해의 유일성에 따라 양의 차수와 음의 차수 부분이
모두 사라집니다. 따라서 일치하는 다항식 쌍이 이루는 환은 $R$과 동형입니다.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringequiv.jhp" { RingEquiv }
import "@libmath/projective/constants.jhp" { MatchingPolynomials, constantPairEquiv, matchingPolynomialRing }

def constants[R: Type](K: CommRing(R)) ->
    RingEquiv(R, MatchingPolynomials(K), K, matchingPolynomialRing(K)) {
    constantPairEquiv(K)
}
```

스킴에서는 모든 스칼라를 당겨 와서
[전역 단면](../../lib/libmath/projective/globalscalar.jhp)을 만들 수 있습니다.
[`projectiveGlobal`](../../lib/libmath/projective/global.jhp)로
$\Gamma(\mathbb P^1_R,\mathcal O)\cong R$을 증명하려면 아핀 직선 위에서
다항식 좌표를 복원할 수 있고 겹치는 부분에서 로랑 좌표가 단사여야 합니다.
$R[t]$에 대한 [`RadicalDetection` 가정](affine.md) 하나로 두 조건이 모두
따라옵니다. [전체 비교 증명](../../tests/projectiverecovery.jhp)에는 배중률,
$R[t]$의 정렬 순서, 명제 크기 조정을 쓰는 버전도 있습니다.

### 아핀 스킴이 될 수 없는 이유

같은 좌표 가정이 성립하고 $1\ne 0$인 밑환 $R$을 생각합시다.
전역 함수는 모두 상수이므로 아핀 직선에서 들어오는 두 차트 사상으로
각각 당겨 와도 같은 함수가 됩니다. 그런데 두 사상은 원점을 서로 만나지
않는 두 단면으로 보냅니다. 도착 스킴이 아핀이면 전역 함수를 똑같이 당기는
두 사상이 일치해야 하므로 모순입니다.
[`projectiveNonAffine`](../../lib/libmath/projective/nonaffine.jhp)은 밑환의
소아이디얼 하나를 따로 고르지 않고 이 논증을 완성합니다.
[테스트](../../tests/projectivenonaffine.jhp)는 붙여 만든 스킴에 이 논증을 적용합니다.

두 차트의 함수를 비교하는 규칙을 바꾸면 단면 공간도 달라집니다.
[선다발과 전역 단면](bundles.md)에서는 $x(t)=t^n y(t^{-1})$을 만족하는
전역 단면을 구합니다.

## 단면 비교하기

순서가 정해진 두 열린집합에서 겹치는 부분으로 단면을 제한하는 사상을
각각 $f$, $g$라 합시다. 정규화한 체흐 복합체에서 0이 아닐 수 있는
사상은 하나입니다.

$$
A\oplus B\longrightarrow W,\qquad (a,b)\longmapsto -f(a)+g(b).
$$

0차에서는 제한한 값이 일치하는 쌍을 구합니다. 1차에서는 겹치는 부분의
단면을 두 제한값의 차이로 나눕니다. 다음 증명은 두 차트의 단면군이 서로
달라도 이 사상의 핵을 어떻게 기술하는지 보여 줍니다.

```jihoop check
import "@libmath/cech.jhp" *

theorem matchSections[A: Type, B: Type, W: Type](G: AbelianGroup(A),
    H: AbelianGroup(B), L: AbelianGroup(W), f: GroupHom(A, W, fst(G), fst(L)),
    g: GroupHom(B, W, fst(H), fst(L)), z: Prod(A, B)) ->
    Equiv(Path(W, fst(cechDifference[A, B, W](G, H, L, f, g))(z), unit(fst(L))),
        Path(W, fst(f)(fst(z)), fst(g)(snd(z)))) {
    cechMatches[A, B, W](G, H, L, f, g, z)
}
```

[`sectionPairIso`](../../lib/libmath/cech/sections.jhp)는 환의 층에서
단면을 두 열린집합 위의 값이 일치하는 단면 쌍과 대응시킵니다.
작은 아벨군의 복합체에 대해서는
[`cechTotal`](../../lib/libmath/cech/total.jhp)이 내부 미분까지 고려합니다.
양의 전체 차수 $n$에서 코체인은 각 차트의 $n$차 성분 두 개와
겹치는 부분의 $n-1$차 성분 하나로 이루어집니다. 미분은 다음과 같습니다.

$$
D(a,b,w)=(da,db,-f(a)+g(b)-dw).
$$

0차에서는 겹치는 부분의 성분을 생략합니다. 마지막 미분 앞에 음수 부호를
붙여야 $D^2=0$이 됩니다. 이 구성은 공통의 도착 복합체를 가진 임의의
두 코체인 사상에 적용됩니다.

## 유수가 나타나는 이유

겹치는 부분에서 $d\log t=dt/t$를 1차 형식의 기저로 택합니다.
좌표 변환을 미분하면 $d\log u=-d\log t$가 됩니다.
다음 증명은 임의의 밑환에서 성립합니다. 첫 예제에서는 두 부호가 같은
값을 주지만 [4를 법으로 하는 정수환 테스트](../../tests/laurent.jhp)에서는
두 부호를 구분할 수 있습니다.

```jihoop check
import "@libmath/algebra/group.jhp" { inverse }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/laurent/forms.jhp" { LaurentForms, dlogT, laurentFormsModule }
import "@libmath/laurent/formslog.jhp" { dlogInverse, dlogU }

theorem changeOfVariable[R: Type](K: CommRing(R)) ->
    Path(LaurentForms(K), dlogU(K), inverse(fst(fst(laurentFormsModule(K))), dlogT(K))) {
    dlogInverse(K)
}
```

$x(t)\,dt$의 계수는 이 기저에서 $t\,x(t)$입니다.
$y(u)\,du$의 계수는 $-u\,y(u)$입니다. 두 차트에서 온 형식들을
제거하면 지수가 양수인 항과 음수인 항이 모두 사라집니다.
겹치는 부분의 함수를 미분해도 이 기저에서 상수항은 0입니다.
결국 $d\log t$ 앞의 상수만 남습니다. 원래 형식에서 $t^{-1}dt$의
계수인 이 값을 **유수**라고 부릅니다.

```jihoop check
import "@libmath/projective.jhp" *

theorem residueOfClass[R: Type](K: CommRing(R), c: R, x: Univariate(K), y: Univariate(K))
    -> Path(R, lineResidue(K, overlapClass(K, (c, (x, y)))), c) { refl }
```

이 계산은 실제 코호몰로지의 몫을 거칩니다.
[`overlapEquality`](../../lib/libmath/projective/residue.jhp)는 겹치는 부분의
두 형식이 같은 동치류를 나타내는 것과 유수가 같은 것이 동치임을 증명합니다.

## 호지 표 읽기

먼저 형식의 차수 $p$를 고정하고 체흐 차수 $q$에 따라 코호몰로지를
계산합니다. 함수 열에서는 값이 일치하는 쌍이 상수로 결정되고, 겹치는
부분의 모든 함수가 제한값의 차이로 표현됩니다. 1차 형식 열에서 값이
일치하는 쌍은 0뿐이고, 여핵은 유수로 측정합니다.

| 체흐 차수 | `p = 0` 함수 | `p = 1` 1차 형식 | `p ≥ 2` |
| --- | --- | --- | --- |
| `q = 0` | `R` | 0 | 0 |
| `q = 1` | 0 | `R` | 0 |
| `q ≥ 2` | 0 | 0 | 0 |

첫 미분 $d_1$은 오른쪽으로 한 칸 이동합니다. 각 화살표의 출발점과
도착점 중 하나는 0입니다.
[`lineFirstDifferentialZero`](../../lib/libmath/projective/page.jhp)는
이 사실로부터 첫 미분이 0임을 증명합니다. `lineSecondPage(K,p,q)`는
그 미분의 코호몰로지를 계산한 결과를 줍니다. 체흐 차수 1에 있는 1차
형식의 전체 차수는 $1+1=2$입니다.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing, additive }
import "@libmath/cech/diagonal.jhp" { CohomologyIs }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/projective/page.jhp" { LineFirst, lineFirstPage, lineSecondPage }

theorem diagonal[R: Type](K: CommRing(R)) ->
    CohomologyIs[LineFirst(K, suc(zero)), R](lineFirstPage(K, suc(zero)), suc(zero), additive(fst(K))) {
    lineSecondPage(K, suc(zero), suc(zero))
}
```

[전체 복합체 계산](../../lib/libmath/projective/line.jhp)은 가운데 차수의
완전성까지 직접 증명합니다. 다음은 임의의 밑환에서 얻는 덧셈군의 동형입니다.

$$
H^0=R,\qquad H^1=0,\qquad H^2=R,\qquad H^n=0\quad(n\ge 3).
$$

```jihoop check
import "@libmath/projective.jhp" *

theorem middle[R: Type](K: CommRing(R)) ->
    CohomologyIs[LineTerms(K), One](lineComplex(K), suc(zero), fst(oneAbelian)) {
    lineDeRhamTable(K, suc(zero))
}
```

## 세 복합체의 비교

| 표현 | 구성 | 비교 |
| --- | --- | --- |
| 미분형식과 당김 | [`fullProjectiveDeRham`](../../lib/libmath/projective/exterior.jhp) | [`projectiveComparison`](../../tests/laurentcomparison.jhp) |
| 다항식환과 그 국소화 위의 두 항짜리 복합체 | [`projectiveDeRham`](../../lib/libmath/projective/model.jhp) | [`projectiveDeRhamTable`](../../lib/libmath/projective/result.jhp) |
| 로랑 다항식의 계수 | [`lineComplex`](../../lib/libmath/projective/linemodel.jhp) | [`lineComparison`](../../lib/libmath/projective/comparison.jhp) |

첫 번째와 세 번째 복합체는 각각 가운데 복합체와 코체인 복합체로서
동형입니다. 미분형식 복합체와의 비교 및 모든 차수에 대한 결과
`fullProjectiveTable`을 한 파일에서 검사할 때에는 아래와 같이 전체
작업량 한도를 높입니다. 개별 라이브러리 파일은 기본 한도로 검사합니다.

```sh
out/jihoop check --offline --cubical-total 48000000 tests/laurentcomparison.jhp
```

이 계산은 두 차트와 겹치는 부분의 좌표환을 사용합니다. 이렇게 만든
복합체와 일반적인 층 초코호몰로지를 비교하는 정리는 별도로 필요합니다.
스킴에 대한 고전적인 결과는
[Stacks Project의 사영공간 절](https://stacks.math.columbia.edu/tag/0FMG)을
참고하세요. 대수 하나에서의 계산은 [드람 코호몰로지](derham.md)에서 다룹니다.
전이 함수를 바꾸었을 때의 결과는 [꼬임과 쌍대성](twists.md)에서 살펴봅니다.
