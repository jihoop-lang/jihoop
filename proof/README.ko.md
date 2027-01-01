# 네이티브 컴파일러 증명

[English](README.md)

Jihoop은 Linux x86-64와 ARM64, Windows x64, Apple Silicon을 대상으로
**스칼라 프로그램 16개와 전등 제어 함수**의 오브젝트 코드를 검사합니다.
아래 명령어 모델에서 가능한 모든 입력값을 다룹니다. 컴파일러가 정한
깊이 안에서 식 트리를 중간 표현으로 바꾸는 과정도 구조적 귀납법으로
증명합니다. 별도의 스택 모델에서는 스칼라 함수 16개를 합성합니다.

저장소 루트에서 검사기를 빌드하고 실제 컴파일러 소스, 워드 라이브러리,
증명 파일을 한꺼번에 검사합니다.

```sh
./bootstrap/stage1
out/jihoop prove -- compiler/*.jhl lib/word.jhl proof/*.jhl
```

지원하는 호스트 하나에서 네 대상의 증명을 모두 검사할 수 있습니다.
컴파일러 전체의 정확성 증명은 아직 남아 있습니다.

## 소스에서 결과까지

[산술 프로그램](scalar_source.jhl)은 `def main(x:U64,y:U64):U64=x+y`의
연산자를 바꿉니다. 대상은 `+`, `-`, `*`, `/`, `%`, `<<`, `>>`, `&`, `|`, `^`입니다.
[분기 프로그램](scalar_branch.jhl)은
`def main(x:U64,y:U64)=if x<y then 1 else 0`의 비교 연산자를 바꿉니다.
대상은 `==`, `!=`, `<`, `>=`, `<=`, `>`입니다. 이 여섯 프로그램에서는
컴파일러가 반환 타입을 `U64`로 추론하는 과정도 확인합니다.

| 단계 | 증명하는 내용 |
| --- | --- |
| [파싱](single.jhl) | 컴파일러의 `parse`가 예상한 선언을 만들고 입력 끝에 정확히 도달합니다. `declarations`를 한 단계 펼쳐 스캐너와 `readDecl`을 따로 검사합니다. |
| [타입 검사](scalar_source.jhl) | `verify`가 파싱한 파일을 받아 예상한 매개변수, 반환 타입, 본문을 가진 선언을 냅니다. |
| [중간 표현 변환](scalar_lowering.jhl) | 증명용 드라이버에서 `entryDefinitions`, `boundary`, `lowerProgram`, `nativeOrder`, `objectProgram`, `xObjectFunctions`를 호출합니다. 결과 목록에는 피연산자의 슬롯이 맞는 인자 두 개짜리 함수가 정확히 하나 있습니다. |
| [산술 코드 생성](scalar_machine.jhl) | `scalarXCorrect`와 `scalarACorrect`가 소스 텍스트와 x86-64 및 AArch64에서 생성한 함수의 모델상 반환값을 연결합니다. |
| [분기 코드 생성](scalar_branch_machine.jhl) | `testXCorrect`와 `testACorrect`가 비교, 분기 조건의 방향, 점프 거리와 두 분기의 반환값까지 확인합니다. |

대상 기계 모델은 `xCollect` 또는 `aCollect`가 함수 본문을 정확히 하나
만들었고 런타임 서비스 마스크가 0인지 확인합니다. 프레임 설정부터 인자
로드 순서, 연산, 프레임 복원, 반환까지 본문 전체를 독립적으로 명시한
바이트와 비교합니다. 인식하지 못한 이미지는 `InvalidScalar`, 정상적으로
0을 반환한 함수는 `ReturnedScalar(0)`입니다.

소스와 대상의 의미는 부호 없는 64비트 연산을 사용합니다. 덧셈, 뺄셈,
곱셈은 하위 64비트를 취하고 시프트 횟수에는 하위 6비트를 사용합니다.
제수가 0이면 몫과 나머지는 모두 0입니다. 모델은 각 명령어 열이 이런
의미를 갖는다고 가정합니다. x86-64의 0 나눗셈 방지 분기와 AArch64의
나머지 선택도 이 가정에 포함됩니다. 시작할 때 인자는 약속한 스택 슬롯에
올바르게 들어 있어야 합니다.

## 오브젝트 코드 다시 읽기

[오브젝트 판독기](object_text.jhl)는 선언 하나를 담은 소스에 컴파일러의
`compileEntry`를 호출합니다. 진단 없이 컴파일이 성공했는지 확인한 뒤
ELF, COFF, Mach-O 헤더의 일부 필드를 검사하고, 기록된 위치와 길이로
코드 영역을 추출합니다.

- [`scalarObjectCorrect`](scalar_object.jhl)는 C 호출 규약을 처리하는
  진입 코드와 함수의 상대 위치를 담은 표를 바이트 단위로 확인합니다.
  대상과 연산자를 조합한 64가지 경우에 나머지 바이트가 앞에서 얻은
  함수 본문과 같음을 증명합니다. 따라서 본문 모델의 결과는 모든 `U64`
  입력 쌍에 대해 소스의 결과와 같습니다.
- [`lampCorrect`](lamp_machine.jhl)는 [전등 예제](../examples/kernel/lamp.jhl)의
  `light`를 다룹니다. 모델은 코드 영역 전체를 인식하고 두 조건 분기를
  해석합니다. C에서 전달하는 세 워드의 값이 무엇이든, 0이 아닌 값을
  참으로 해석해 `light`를 호출한 결과와 같습니다. [별도 검사](../tests/formats/objects.md)에서는
  증명에 쓰인 두 선언이 예제와 같은지 비교하고 CLI로 의존성까지 포함한
  전체 모듈을 컴파일해 코드 영역이 일치하는지도 확인합니다.

## 중첩된 식 전체를 함수 하나로 변환하기

[`checkedLowering`](scalar_depth.jhl)은 위의 16가지 연산, 변수 `x`와 `y`,
임의의 `U64` 상수로 만든 모든 이항 식 트리를 다룹니다. 전제 조건은
`fitsLowering(e, 8192) == true`입니다. 8192는 [`lowerProgram`](../compiler/lower.jhl)이
함수 본문 하나에 허용하는 재귀 호출의 깊이입니다. 피연산자 목록을
방문하는 호출도 포함합니다. 전체 노드 개수는 8192개를 넘어도 됩니다.

증명은 인자가 두 개인 `main`의 본문으로 `expressionTerm(e)`가 만든
`Term`을 받습니다. 임의의 환경과 두 입력값에 대해, 생성한 함수를
중간 표현(IR) 모델에서 실행한 결과가 `expressionValue(e, x, y)`와
같음을 증명합니다.

- [`expressionLowering`](scalar_tree.jhl)은 식 트리에 대한 귀납법으로
  실제 `lower`, `lowerArgs`, `lowerNode`를 검사합니다. 오류가 없는 컴파일
  계획을 입력하면 각 단계가 계획 전체를 그대로 유지하고 명세에 맞는
  중간 표현을 만듭니다.
- [`expressionFunctions`](scalar_program.jhl)는 `lowerProgram`과
  `nativeOrder`를 검사합니다. 결과 목록에는 매개변수 두 개와 슬롯 두 개를
  갖고 본문이 `expressionIR`과 일치하는 함수가 정확히 하나 있습니다.
- [`loweredProgramCorrect`](scalar_ir.jhl)는 독립적인 IR 해석기를 적용합니다.
  해석기는 생성된 함수 목록, 입력값, 허용 깊이만 받습니다. 피연산자 순서,
  인덱스, 연산 코드와 비교식 양쪽 분기의 상수를 확인하고, 오류와
  정상적으로 0을 반환한 경우를 구별합니다.
- [`proveDepth`](scalar_depth.jhl)는 깊이 검사에 성공했다는 사실로부터
  컴파일러의 각 단계에서 남은 깊이가 0이 아님을 보이는 경로를 만듭니다.

`nestedGate()`는 `if x + y < x * 13 then 1 else 0`을 나타냅니다.
깊이가 8이면 검사에 실패하고 컴파일러가 멈춥니다. 깊이가 9이면 충분합니다.
다음 명령으로 깊이 검사와 중간 표현의 명세를 확인하세요. 입력이 2와 4일 때
앞의 두 질의는 차례대로 `true`와 `ReturnedScalar(1)`을 출력합니다.
마지막 질의는 Windows용 전등 함수의 코드 영역 크기인 `139`바이트를 출력합니다.

```sh
cat compiler/*.jhl lib/word.jhl proof/*.jhl > out/word-proofs.jhl
out/jihoop eval 'fitsLowering(nestedGate(), 9)' out/word-proofs.jhl
out/jihoop eval 'evalIR(9, expressionIR(nestedGate()), 2, 4)' out/word-proofs.jhl
out/jihoop eval 'len(lampText(WinX))' out/word-proofs.jhl
```

이 귀납 증명은 파싱과 타입 검사 뒤에 시작해 중간 표현에서 끝납니다.
중첩된 식 전체에 대한 네이티브 코드 생성의 정확성은 아직 증명하지 않았습니다.

## 함수 합성

[합성 증명](scalar_composition.jhl)의 식은 `ReadX`, `ReadY`,
`ConstantWord`와 16가지 연산의 이항 적용으로 구성합니다. `emitSchedule`은
스택에서 실행할 명령 순서를 만듭니다. 각 `Invoke`에는 소스 프로그램
하나를 따로 컴파일해 얻은 기계어 이미지가 들어 있습니다. 실행할 연산은
그 이미지의 바이트만 보고 결정합니다.

`scheduleCorrect`는 식 트리를 평가하면 기존 스택 위에 결과를 하나 쌓은
뒤 주어진 나머지 명령을 실행하게 된다는 것을 구조적 귀납법으로 증명합니다.
`scalarComposition`은 빈 스택에서 시작해 결과 하나를 얻는 경우입니다.
이 명령 순서는 증명용 모델입니다. 실제 컴파일러가 중첩된 식 전체를
네이티브 함수 하나로 바꾸는 과정은 이 정리의 범위 밖입니다.

## 레지스터로 결과를 반환하는 최적화

[명령어 선택 증명](selection.jhl)은 함수 이름과 인덱스가 임의인 여덟
가지 중간 표현 트리에서 시작합니다. 독립 실행 환경을 위한 `xFunction`과
`aFunction`의 결과를 서비스 마스크까지 검사합니다. 올림 조건을
`sum < x`에서 `sum <= x`로 바꾸면 함수 이름이 `addCarry`여도 해당 최적화를
거부해야 합니다. 입력이 둘 다 0이면 바뀐 조건이 잘못된 올림을 내기
때문입니다.

| 연산 | 모델에서 관찰하는 결과 |
| --- | --- |
| ADD, ADC, SUB, SBB | 합 또는 차와 올림 또는 빌림 |
| MUL | 부호 없는 곱의 하위 워드와 상위 워드 |
| ROL, ROR | 두 번째 피연산자의 하위 6비트만큼 회전한 값 |
| BSWAP | 바이트 순서를 뒤집은 값 |

[x86-64 모델](x86.jhl), [연산 법칙](laws.jhl), [인코더 증명](emission.jhl)은
RAX, RCX와 필요에 따라 RDX를 입력으로 사용합니다. 결과는 RAX와 RDX에
들어갑니다. ADC와 SBB의 입력 비트는 `BT RDX,0`으로 설정합니다.
`SETB DL`과 `MOVZX EDX,DL`로 출력 플래그를 읽습니다.
[AArch64 모델](aarch64.jhl)은 X0, X1과 필요에 따라 X2를 입력으로 사용하고
X0과 X1로 결과를 반환합니다. 뺄셈에서 C는 빌림이 없음을 뜻합니다.
`CMP XZR,X2`는 입력 비트를 뒤집어 SBCS에 전달하고 `CSET LO`는 빌림을
다시 얻습니다.

[x86-64](../compiler/x64select.jhl)와
[AArch64](../compiler/a64select.jhl) 인코더의 출력은 예상한 바이트와
정확히 일치해야 합니다. 예를 들어 `emittedAction`은 정사각형을 채우는
큐비컬 연산으로 x86-64 인코딩 경로와 디코더 왕복 증명을 합성합니다.
이 경로에 레지스터 상태 전이 함수를 적용하면 임의의 입력 레지스터 값에
대해 생성한 함수와 [워드 연산](../lib/word.jhl)을 연결할 수 있습니다.

x86-64 모델과 연산 법칙만 따로 검사할 수도 있습니다.

```sh
out/jihoop prove -- proof/x86.jhl proof/laws.jhl
```

## 잘못된 변경을 잡는지 확인하기

임시 복사본에서 모든 매개변수의 슬롯을 한 칸씩 밀어 보세요.
`scalarLowering`이 `refl endpoints differ`로 실패합니다.

```sh
cat compiler/*.jhl lib/word.jhl proof/*.jhl > out/word-proofs.jhl
sed 's/Binding(first(ps).name, slot(i))/Binding(first(ps).name, slot(i + 1))/' \
    out/word-proofs.jhl > out/word-mutant.jhl
out/jihoop prove -- out/word-mutant.jhl
```

아래 변경도 원본 복사본에 하나씩 적용하면 각각 검사에 실패합니다.

| 원래 코드 | 변경할 코드 | 실패 원인 |
| --- | --- | --- |
| `xRegister(0x29, 0, 1)` | `xRegister(0x29, 1, 0)` | 뺄셈 피연산자 순서가 바뀜 |
| `aChooseReg(0, 0, 31, aNe())` | `aChooseReg(0, 0, 31, aEq())` | 나머지 선택 조건이 반대가 됨 |
| `if same(op, "<") then xBelow()` | `if same(op, "<") then xAtMost()` | `<`가 `<=`로 바뀜 |
| `xRegister(opcode, 0, 1)` | `xRegister(opcode, 1, 0)` | x86-64 최적화 경로에서 레지스터 피연산자 순서가 바뀜 |
| `aBool(1, if sub then aLo() else aHs())` | `aBool(1, if sub then aHs() else aLo())` | AArch64의 올림과 빌림 플래그가 반대가 됨 |
| `Operands(cons(item.code, rest.parts), rest.after)` | `Operands(rest.parts, rest.after)` | `lowerArgs`에서 피연산자 하나가 누락됨 |
| `Fun(g.gName, n, body.plan.width, body.code)` | `Fun(g.gName, n + 1, body.plan.width, body.code)` | `lowerProgram`에서 인자 개수가 달라짐 |
| `if same(op, "-") then ReturnedScalar(x - y)` | `if same(op, "-") then ReturnedScalar(y - x)` | IR 해석기의 뺄셈 피연산자 순서가 바뀜 |
| `runGate(image, arm, left, right)` | `runGate(image, arm, right, left)` | 스택 순서가 바뀌어 `i0`에서 경로의 끝점이 달라짐 |

## 아직 증명하지 않은 부분

증명 검사기, 기본 워드와 바이트 연산의 의미, 호출 규약, 명령어 모델을
신뢰합니다. 모델은 인식한 바이트 열이 어떻게 동작하는지 가정합니다.
CPU의 개별 실행 단계와 CLI, 모듈 로더, 오브젝트 메타데이터 전체,
링커, 운영체제는 검증 범위 밖입니다. 일반적인 명령어 선택, 메모리
할당, 컴파일러 자체 소스의 컴파일 정확성도 아직 증명하지 않았습니다.

### 곱의 상위 워드를 구하는 수식

[자연수 증명](../lib/product.jhl)은 임의의 양의 기수 b에 대해 다음 식을
독립적으로 유도합니다. `split(v)`는 v를 b로 나눈 나머지와 몫을 줍니다.

```text
(pl, ph) = split(xl × yl)
(ql, qh) = split(xh × yl + ph)
(rl, rh) = split(xl × yh + ql)
lo       = pl + b × rl
hi       = xh × yh + qh + rh
```

커널은 `lo + b² × hi`가 곱과 같고 `lo < b²`임을 확인합니다. `digitAt`은
각 나눗셈에 범위 증명과 원래 값을 복원하는 증명을 제공합니다.
`exactProduct`의 첫 번째 매개변수는 b − 1이므로 0으로 나눌 수 없습니다.

```sh
out/jihoop prove -- lib/bits.jhl lib/bits_laws.jhl lib/product.jhl
```

b = 2³²일 때 기계 연산 라이브러리와 명령어 모델은 같은 상위 워드 수식을
씁니다. 각 자릿값이 b보다 작으면 교차 곱에 이전 올림을 더한 값은
최대 (b − 1)² + (b − 1)이므로 64비트 레지스터에 들어갑니다.
비트 연산이 이 자연수 분해를 구현한다는 사실은 중간 레지스터의
범위를 포함해 정식으로 증명해야 합니다.
