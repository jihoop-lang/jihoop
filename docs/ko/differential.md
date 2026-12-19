# 미분과 접공간

두 직선이 교차하는 점에서 양쪽 방향으로 동시에 움직일 수 있을까요?
$xy=0$의 해를 아주 조금 움직여 보면 교점에서 특별한 일이 일어납니다.
원소가 두 개인 체에서 [예제](../../examples/node.jhp)를 실행해 봅시다.

```sh
out/jihoop run examples/node.jhp
```

```text
xy = 0 over F2,  d(xy) = y dx + x dy
point   gradient   tangent vectors          dim
(0,0)   (0,0)      (0,0) (1,0) (0,1) (1,1)   2
(1,0)   (0,1)      (0,0) (1,0)               1
(0,1)   (1,0)      (0,0) (0,1)               1
```

## 한 점에서의 움직임

좌표를 조금 움직인 결과를 $(a+\varepsilon u,b+\varepsilon v)$로 쓰고
$\varepsilon^2=0$이라는 규칙을 둡니다. 이런 수를 **이원수**라고 합니다.
두 좌표를 곱하면 다음과 같습니다.

$$
(a+\varepsilon u)(b+\varepsilon v)=ab+\varepsilon(bu+av).
$$

점이 곡선 위에 있으려면 $ab=0$이어야 합니다. 접벡터가 되려면
$bu+av=0$도 만족해야 합니다. 원점에서는 네 벡터 모두 가능합니다.
특히 $(1,1)$은 접벡터가 됩니다. 점 $(1,1)$이 곡선 밖에 있는데도 말입니다.
반면 $(1,0)$에서는 수평 성분만 자유롭게 정할 수 있습니다.

각 코드 블록을 별도의 파일에 저장해 `jihoop check --offline demo.jhp`로
검사하세요. 여기서 `Bool`에 체 구조를 주는 값이 `f2CommRing`입니다.
아래 두 동치는 각 점에서 몫환의 접벡터를 주는 모든 미분을 분류합니다.

```jihoop check
import "@libmath/algebra/f2.jhp" { and2, f2CommRing }
import "@libmath/algebra/localring.jhp" { oneUnit }
import "@libmath/algebra/module.jhp" { regularModule }
import "@libmath/differential/node.jhp" { NodeTangent }
import "@libmath/differential/nodeaxes.jhp" { nodeOriginTangents, nodeXTangents }
import "@libmath/foundations/product.jhp" { Prod }

def Tangent(a: Bool, b: Bool, p: Path(Bool, and2(a, b), false)) -> Type {
    NodeTangent[Bool, Bool](f2CommRing, regularModule(f2CommRing), a, b, p)
}

theorem crossing : Equiv(Tangent(false, false, refl), Prod(Bool, Bool)) {
    nodeOriginTangents[Bool, Bool](f2CommRing, regularModule(f2CommRing), refl)
}

theorem horizontal : Equiv(Tangent(true, false, refl), Bool) {
    nodeXTangents[Bool, Bool](f2CommRing, regularModule(f2CommRing), true, oneUnit(f2CommRing), refl)
}
```

[`nodeaxes.jhp`](../../lib/libmath/differential/nodeaxes.jhp)에서는
임의의 가환환과 임의의 가군을 써서 움직임을 나타낼 수 있습니다.
일반 환에서 원점 밖의 축에 대해 위 계산을 적용하려면 0이 아닌 좌표가
**가역원**이어야 합니다.

## 다항식 계산

[`@libmath/polynomial.jhp`](../../lib/libmath/polynomial.jhp)의
`Polynomial(R, K, X)`는 `X`의 원소를 변수로 갖는 자유 가환 대수입니다.
`K : CommRing(R)`는 `R`의 연산과 그 법칙을 담고 있습니다.
변수가 하나라면 `Univariate(K)`와 `polyT(K)`를 쓰세요.
변수에 대입할 값을 정하면 다항식 전체의 평가 사상이 결정됩니다.

```jihoop check
import "@libmath/polynomial.jhp" *

theorem evaluateGenerator[R: Type](K: CommRing(R), a: R)
    -> Path(R, polyValue(K, a, polyT(K)), a) { refl }

theorem slope[R: Type](K: CommRing(R), a: R, f: Univariate(K))
    -> Path(R, snd(polyJet(K, a, ringOne(fst(K)), f)),
        polyValue(K, a, differentiate(K, f))) {
    polyJetDerivative(K, a, f)
}
```

`polyJet`은 다항식에 이원수를 대입합니다. 두 번째 정리는
$\varepsilon$의 계수를 $f(a+\varepsilon)$에서 읽어 냅니다.
`polyTaylor`에서는 움직일 방향도 자유롭게 정할 수 있습니다.
`derivativePower`와 `derivativeCompose`는 각각 거듭제곱의 미분법과
연쇄 법칙을 증명합니다.

변수가 두 개라면 `false`를 $x$에, `true`를 $y$에 대응시켜 봅시다.
$x^2+xy$를 $x$로 편미분한 뒤 $(0,1)$을 대입하면 1입니다.
다음 증명에서는 두 생성원에서의 값을 정해 미분을 만들고 결과를 계산합니다.

```jihoop check
import "@libmath/algebra/f2.jhp" { f2CommRing }
import "@libmath/polynomial.jhp" *

def P : Type { Polynomial(Bool, f2CommRing, Bool) }
def C : CommRing(P) { polyRing(f2CommRing, Bool) }
def x : P { polyVar(Bool, f2CommRing, Bool, false) }
def y : P { polyVar(Bool, f2CommRing, Bool, true) }

def partial(f: P) -> P {
    let values = fn (i: Bool) => if i { ringZero(fst(C)) } else { ringOne(fst(C)) }
    fst(fst(polyDerive[Bool, P](f2CommRing, Bool, regularModule(C), values)))(f)
}

theorem atPoint : Path(Bool, polyEval[Bool, Bool](f2CommRing, Bool, f2CommRing,
    idRingHom(f2CommRing), fn i => i,
    partial(plus(fst(C), times(fst(C), x, x), times(fst(C), x, y)))), true) { refl }
```

`polyUniversal`과 `polyDerivations`는 변수의 타입에 제약을 두지 않습니다.
여러 방정식으로 몫환을 만들 때는 방정식들과 이들이 아이디얼을 생성한다는
증명을 함께 줍니다. [`quotientJacobian`](../../lib/libmath/differential/jacobiankernel.jhp)은
몫환 위의 가군에 값을 갖는 미분을 야코비 행렬의 핵에 속하는 벡터와
대응시킵니다. [방정식 두 개를 쓴 테스트](../../tests/jacobian.jhp)에서 두
생성원이 주는 조건을 확인할 수 있습니다.

## 켈러 미분

환 준동형 $R\to A$가 주어졌다고 합시다. $A$-가군 $M$에 값을 갖는
상대 미분은 덧셈을 보존하고 밑환에서 온 원소를 0으로 보내며 곱의 미분법을
따릅니다. 미분의 값이 어느 가군에 속하든 공통으로 쓸 수 있도록 이 규칙을
한 가군에 모읍니다. 생성원은 $da$라는 기호이고, 곱의 미분법에 해당하는
관계식은 $d(ab)=a\,db+b\,da$입니다.
[Stacks Project의 미분 절](https://stacks.math.columbia.edu/tag/00RM)도 참고하세요.

```jihoop check
import "@libmath/differential.jhp" *

theorem constant[R: Type, A: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), r: R) ->
    Path(Kahler[R, A](K, C, h), differential(R, A, C, fst(h), fst(h)(r)),
        formZero(R, A, C, fst(h))) {
    dBase(R, A, C, fst(h), r)
}

theorem factor[R: Type, A: Type, M: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), V: Module(A, M, C), e: Derivation[R, A, M](K, C, h, V), a: A)
    -> Path(M, fst(fst(kahlerLift[R, A, M](K, C, h, V, e)))(
        differential(R, A, C, fst(h), a)), fst(fst(e))(a)) { refl }
```

두 번째 증명은 선형으로 확장한 사상을 생성원에 적용해 값을 계산합니다.
[`kahlerEquiv`](../../lib/libmath/differential/represent.jhp)는 유일성까지
보입니다. 미분 가군에서 출발하는 선형 사상과 상대 미분을 일대일로
대응시킵니다.

```jihoop check
import "@libmath/differential.jhp" *

theorem classify[R: Type, A: Type, M: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), V: Module(A, M, C)) ->
    Equiv(LinearMap[A, Kahler[R, A](K, C, h), M](C, kahlerModule[R, A](K, C, h), V),
        Derivation[R, A, M](K, C, h, V)) {
    kahlerEquiv[R, A, M](K, C, h, V)
}
```

## 방정식과 환의 변경

두 가지 오른쪽 완전열로 방정식을 추가할 때 미분 가군이 어떻게 바뀌는지
설명할 수 있습니다. $R\to A\to B$에 대한
[`transitivityExact`](../../lib/libmath/differential/transitivity.jhp)에서
중간 환에서 온 미분은 마지막 가군에서 0이 됩니다.

$$
B\otimes_A\Omega^1_{A/R}\longrightarrow\Omega^1_{B/R}
\longrightarrow\Omega^1_{B/A}\longrightarrow 0.
$$

$B=A/I$일 때 [`conormalExact`](../../lib/libmath/differential/conormal.jhp)는
방정식의 미분을 기록합니다. 첫 화살표는 관계식 $f$의 동치류를
$1\otimes df$로 보냅니다.

$$
I/I^2\longrightarrow B\otimes_A\Omega^1_{A/R}
\longrightarrow\Omega^1_{B/R}\longrightarrow 0.
$$

두 정리 모두 첫 화살표의 단사성을 가정하지 않습니다.
[`BaseChange`](../../lib/libmath/algebra/extension.jhp)가 스칼라 확장을 구현합니다.
`transitivityIso`와 [`conormalIso`](../../lib/libmath/differential/conormaliso.jhp)는
각각의 여핵과 마지막 가군 사이의 동형을 줍니다.

| 질문 | 시작할 곳 |
| --- | --- |
| 미분을 써서 제곱이 0인 아이디얼을 가진 확장으로 사상을 어떻게 들어 올릴까요? | [`derivationLifts`](../../lib/libmath/differential/sections.jhp) |
| 한 점의 여접 가군은 어떻게 구할까요? | [`pointCotangentIso`](../../lib/libmath/differential/pointfiber.jhp)가 미분 가군의 섬유를 그 점에서 사라지는 함수의 아이디얼을 제곱으로 나눈 몫과 대응시킵니다 |
| 접벡터는 여접 가군과 어떻게 연결될까요? | [`pointTangentEquiv`와 `pointLiftEquiv`](../../lib/libmath/differential/pointtangent.jhp) |
| 분모를 가역원으로 만들면 어떻게 될까요? | [`localizationForms`, `awayForms`와 `stalkForms`](../../lib/libmath/differential/locforms.jhp)가 국소화와 스칼라 확장을 비교합니다 |
| 열린집합에 제한한 뒤 미분해도 될까요? | [`deriveRestriction`](../../lib/libmath/differential/regular.jhp)이 스펙트럼 위 정칙함수에 대해 증명합니다 |

이제 미분을 여러 개 결합해 [고차 미분형식과 드람 코호몰로지](derham.md)를
만들 수 있습니다. 분해를 사용한 관련 계산은 [유도 대수기하학](derived.md)에서 다룹니다.
