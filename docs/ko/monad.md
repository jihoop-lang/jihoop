# 모나드와 클라이슬리 합성

[Writer 예제](../../examples/monad.jhp)에서는 버튼을 누를 때마다 두 가지를
돌려줍니다. 값은 상태를 뒤집은 횟수가 홀수인지 나타내고, 로그는 전등에 내릴 명령을
담습니다. 먼저 꺼진 전등으로, 그다음에는 켜진 전등으로 실행해 보세요.

```sh
./dev
out/jihoop check lib/libmath/category/monad.jhp
out/jihoop check lib/libmath/category/kleisli.jhp
out/jihoop run examples/monad.jhp
out/jihoop run examples/monad.jhp -- on
```

처음 실행한 결과입니다.

```text
start off
buttons      lamp  flips
on   flip    off   odd
flip on      on    odd
flip flip    off   even
on   off     off   even
```

첫 두 줄에서 상태를 뒤집은 횟수는 같습니다. 하지만 전등을 켠 뒤 뒤집으면 꺼지고,
뒤집은 뒤 켜면 켜지므로 로그가 다릅니다. 두 번 뒤집으면 처음 상태로 돌아갑니다.
그래서 인자를 주면 세 번째 줄의 결과가 바뀝니다.

아래 예제는 각각 독립된 파일입니다. 하나를 `demo.jhp`로 저장하고
`jihoop check demo.jhp`를 실행해 보세요.

## 단위와 곱

[작은 범주](yoneda.md#화살표와-제한) `C`에서
[Monad(C)](../../lib/libmath/category/monad.jhp)는 자기 함자 `T : C → C`, 두
자연변환과 세 가지 법칙을 한데 묶습니다. 단위 `η : Id ⇒ T`는 값을 `T` 한 겹으로
감쌉니다. 곱 `μ : T ∘ T ⇒ T`는 두 겹을 한 겹으로 합칩니다. `x`에서의 성분은 각각
`eta(C, M, x)`와 `mu(C, M, x)`입니다.

모든 사상 `f : x → y`에 대해 자연성으로 다음 식이 성립합니다.

$$
\begin{aligned}
T(f)\circ\eta_x &= \eta_y\circ f,\\
T(f)\circ\mu_x &= \mu_y\circ T(T(f)).
\end{aligned}
$$

[Transformation](../../lib/libmath/category/functor.jhp)은 성분들의 모임과 자연성
증명을 쌍으로 묶습니다. 첫 번째 식은 단위의 가환 사각형을 나타냅니다.
`unitSquare`는 `x`에서 `T(y)`로 가는 두 합성이 같음을 보입니다.

```diagram square
x --η(x)--> T(x) --T(f)--> T(y)
x --f--> y --η(y)--> T(y)
```

각 경로를 따라가는 순서가 `compose`의 인자 순서입니다. jihoop에서
`compose(C, x, y, z, f, g)`는 `g ∘ f`를 뜻합니다.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, compose }
import "@libmath/category/monad.jhp" { Monad, eta, monadMap, monadObj, monadUnit }

theorem unitSquare[O: Type](C: Category(O), M: Monad(C), x: O, y: O, f: Hom(C, x, y))
    -> Path(Hom(C, x, monadObj(C, M, y)),
        compose(C, x, monadObj(C, M, x), monadObj(C, M, y), eta(C, M, x), monadMap(C, M, x, y, f)),
        compose(C, x, y, monadObj(C, M, y), f, eta(C, M, y))) {
    snd(monadUnit(C, M))(x, y, f)
}
```

두 번째 사각형의 증명은 `snd(monadMultiplication(C, M))(x, y, f)`입니다. 세 법칙은
각 대상에서 사상 사이의 경로로 주어집니다.

| 증명 | 등식 | 뜻 |
| --- | --- | --- |
| `monadLeftUnit` | μ(x) ∘ η(T x) = id(T x) | 바깥에 한 겹을 더하고 합치면 원래대로 돌아옵니다. |
| `monadRightUnit` | μ(x) ∘ T(η(x)) = id(T x) | 안쪽에 한 겹을 더하고 합치면 원래대로 돌아옵니다. |
| `monadAssoc` | μ(x) ∘ μ(T x) = μ(x) ∘ T(μ(x)) | 세 겹을 어느 쪽부터 합쳐도 결과가 같습니다. |

항등 모나드의 두 자연변환은 모든 성분이 항등사상입니다. 두 단위 법칙은 범주의 항등
법칙으로 증명합니다. 결합 법칙의 양변은 처음부터 같은 합성입니다.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, catId }
import "@libmath/category/monad.jhp" { eta, identityMonad }

theorem trivialUnit[O: Type](C: Category(O), x: O)
    -> Path(Hom(C, x, x), eta(C, identityMonad(C), x), catId(C, x)) { refl }
```

## 곱에서 bind로

계산 `f : x → T y`의 [클라이슬리 확장](../../lib/libmath/category/kleisli.jhp)
`bind(C, M, x, y, f)`는 사상 `f* = μᵧ ∘ T(f) : T x → T y`입니다. `f`에 함자를
적용하면 한 겹이 더 생기고 곱으로 두 겹을 합칩니다.

| 증명 | 등식 |
| --- | --- |
| `unitBind` | f* ∘ ηₓ = f |
| `bindUnit` | (ηₓ)* = id(T x) |
| `bindBind` | g* ∘ f* = (g* ∘ f)* |

첫 번째 증명은 자연성으로 단위와 `f`의 순서를 바꾼 뒤 `monadLeftUnit`을
적용합니다. 두 번째는 `monadRightUnit`입니다. 세 번째에서는 먼저 `muBind`가 곱의
자연성과 `monadAssoc`를 이용해 `g* ∘ μᵧ = (g*)*`를 보입니다. 여기에 함자성을
적용하면 됩니다.

범주 `kleisli(C, M)`의 대상은 `C`와 같습니다. `x`에서 `y`로 가는 사상은 계산
`x → T y`이고 항등사상은 `ηₓ`이며, `f` 다음에 `g`를 합성하면 `g* ∘ f`입니다. 세
확장 법칙으로 범주의 법칙을 증명합니다. 예를 들어 다음 경로는 `f` 앞에 항등 계산을
넣어도 결과가 같음을 보입니다.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, compose }
import "@libmath/category/kleisli.jhp" { kleisli, unitBind }
import "@libmath/category/monad.jhp" { Monad, eta, monadObj }

theorem start[O: Type](C: Category(O), M: Monad(C), x: O, y: O, f: Hom(C, x, monadObj(C, M, y)))
    -> Path(Hom(C, x, monadObj(C, M, y)),
        compose(kleisli(C, M), x, x, y, eta(C, M, x), f), f) {
    unitBind(C, M, x, y, f)
}
```

## 임의의 모노이드로 만드는 Writer

곱 `·`와 항등원 `e`가 있는 로그의 [모노이드](algebra.md) `W`와 값의 집합 `A`를
택합니다. [Writer](../../lib/libmath/category/writer.jhp)는 자연수를 인덱스로 하는
작은 범주를 사용합니다. 대상은 집합 `A`, `W × A`, `W × (W × A)` 등이고 사상은 이들
사이의 모든 함수입니다. 다음 인덱스로 가면 로그가 하나 늘어납니다. 이 타입족은
`T`에 대해 닫혀 있으며 모든 집합을 담는 작은 타입이 필요하지 않습니다.

$f(a)=(v,b)$일 때 연산은 다음과 같습니다.

$$
\begin{aligned}
T(g)(w,a) &= (w,g(a)),\\
\eta(a) &= (e,a),\\
\mu(u,(v,a)) &= (u\cdot v,a),\\
\operatorname{bind}(f)(u,a) &= (u\cdot v,b).
\end{aligned}
$$

모나드 법칙을 증명할 때는 값을 고정하고 모노이드의 두 항등 법칙과 결합 법칙을
로그에 적용합니다. 바깥 로그가 먼저 옵니다. 전등 예제의 모노이드는 불 값 위의
함수들로 이루어지며 곱은 `f · g = g ∘ f`입니다. 교환 법칙을 가정할 필요가
없습니다.

이번에는 논리곱으로 모든 단계가 성공했는지 기록해 봅시다. 한 단계가 실패하면 다음
단계가 성공하더라도 합친 로그는 거짓입니다.

```jihoop check
import "@libmath/algebra/f2.jhp" { f2Mul }
import "@libmath/category/category.jhp" { Category }
import "@libmath/category/kleisli.jhp" { bind }
import "@libmath/category/monad.jhp" { Monad }
import "@libmath/category/writer.jhp" { writerCategory, writerMonad }
import "@libmath/data/nat.jhp" { Nat, zero }
import "@libmath/foundations/product.jhp" { Prod }
import "@libmath/foundations/sets.jhp" { boolSet }

def C : Category(Nat) { writerCategory[Bool, Bool](f2Mul, boolSet) }
def M : Monad(C) { writerMonad[Bool, Bool](f2Mul, boolSet) }
def step(b: Bool) -> Prod(Bool, Bool) { (true, !b) }

theorem remember(b: Bool) -> Path(Prod(Bool, Bool),
    bind(C, M, zero, zero, step, (false, b)), (false, !b)) { refl }
```

[jihoop 테스트](../../tests/monad.jhp)는 세 모나드 법칙에서 로그에 관한 등식을
추출합니다. [반례](../../tests/monad_bad.jhp)를 보면 두 단위 법칙만으로는 충분하지
않은 이유를 알 수 있습니다. [CheckMonad.agda](../../tests/CheckMonad.agda)는
Cubical Agda의 안전 모드로 클라이슬리 합성과 Writer를 독립적으로 검사합니다.
명령과 범위는 [독립적인 수학 검증](bootstrap.md#독립적인-수학-검증)을 참고하세요.
