# 컴파일러와 명령줄

## 드라이버

[진입점](../../compiler/main.jhp)은 합 타입 `Command`를 매칭합니다. [드라이버](../../compiler/driver.jhp)는
선택한 동작에 앞서 번역 단위 전체를 불러오고 검사합니다. 아래 경로는 저장소 최상위
디렉터리를 기준으로 합니다.

| 예제 | 동작 |
| --- | --- |
| `out/jihoop --help` | 사용법을 보여 줍니다. |
| `out/jihoop --version` | 컴파일러 버전을 출력합니다. |
| `out/jihoop doc` | 문서를 읽는 순서로 나열합니다. |
| `out/jihoop doc language` | 언어 가이드를 출력합니다. |
| `out/jihoop search sum types` | 영문 문서에서 “sum types”가 든 페이지를 찾습니다. |
| `out/jihoop check examples/tree.jhp` | 선언, 본문과 컴파일 타임 식을 검사합니다. |
| `out/jihoop check --lib lib/std/option.jhp` | `main` 함수가 없어도 라이브러리를 검사합니다. |
| `out/jihoop check examples/kernel.jhp` | 런타임 진입점이 없는 증명 파일을 검사합니다. |
| `out/jihoop check --explain examples/verified_search.jhp` | [기호 증명과 실패한 분기](symbolic.md#증명-실패-이해하기)를 표준 오류로 출력합니다. |
| `out/jihoop check --cubical-stats tests/kernel.jhp` | 선언별 작업량과 합계를 표준 오류로 출력합니다. |
| `out/jihoop emit-core examples/choice.jhp` | 진입점에서 도달 가능한 함수들의 명령어를 출력합니다. |
| `out/jihoop build examples/hello.jhp -o out/hello` | 네이티브 실행 파일을 만듭니다. |
| `out/jihoop cc examples/c/hello.c -o out/hello-c` | [C 소스를 컴파일](c.md)해 네이티브 실행 파일을 만듭니다. |
| `out/jihoop cc -E examples/c/arithmetic.c` | 헤더를 포함하고 매크로를 확장한 뒤 C 토큰을 출력합니다. |
| `out/jihoop translate-c examples/c/arithmetic.h -o out/arithmetic.jhp` | 편집할 수 있는 [헤더 가져오기](c.md#c-헤더-가져오기) 목록을 만듭니다. |
| `out/jihoop build -c examples/c/quote.jhp -o out/quote.o` | 공개 함수를 리눅스 ELF 오브젝트로 내보냅니다. |
| `out/jihoop ar rcs out/libquote.a out/quote.o` | [정적 라이브러리](c.md#정적-라이브러리-만들고-링크하기)를 만들거나 갱신합니다. |
| `out/jihoop run examples/c/shop.c -Lout -lquote` | 위 라이브러리를 C 프로그램에 링크하고 실행합니다. |
| `out/jihoop run examples/hello.jhp -- world` | 현재 호스트에서 결과를 실행합니다. |
| `out/jihoop run --offline examples/packages/src/main.jhp` | 로컬 의존성을 찾아 프로젝트를 실행합니다. |

[프로젝트와 패키지](packages.md)에서는 소스 인자를 생략하면 `jihoop.jihoop`에
선언한 진입점을 사용합니다. [패키지 해석기](../../compiler/pkg/resolve.jhp)는
소스를 읽기 전에 매니페스트와 프로젝트 잠금 파일을 불러옵니다. Git 다운로드를
금지하려면 `--offline`을, 미리 준비하려면 `jihoop fetch`를 사용하세요.
해석기가 `PATH`에서 찾은 경로로 Git을 실행하므로 Git을 감싼 셸 스크립트는
`$0`으로 자기 파일의 위치를 확인할 수 있습니다. 프로젝트 빌드에서는
`-o`도 생략할 수 있습니다.

`build`는 목적지 옆에 임시 파일을 쓰고 성공하면 이름을 바꿉니다. 입력 파일을
목적지로 지정할 수 없습니다. `run`은 `argv[0]`에 소스 경로를 넣습니다.
리눅스에서는 `memfd_create`와 `execveat`를 사용합니다.
[macOS와 Windows](targets.md#macos와-windows)에서는 임시 실행 파일로
자식 프로세스를 시작하고 자식이 종료되면 파일을 지웁니다. 실행이 제한된 환경에서는
`build`로 저장한 바이너리를 실행하세요. 소스나 입출력 오류의 종료 상태는 1, 사용법
오류는 2입니다. `run`이 성공하면 실행한 프로그램의 종료 상태를 그대로 전달합니다.

`check --lib`는 단일 라이브러리나 프로젝트 진입점을 받습니다. 일반 함수 본문,
상수와 증명을 검사합니다. 진입점을 선언했다면 시그니처가 유효해야 합니다.
매개변수화된 모듈의 멤버는 모두 검사합니다. 제네릭 런타임 함수의 본문은
특수화할 때 검사합니다. `check`만 써도 `main` 없는 증명 라이브러리를
검사할 수 있습니다. `--lib`는 `check`에서만 사용할 수 있습니다.

소스 오류는 파일, 행 번호, 1부터 시작하는 바이트 단위 열 번호로 시작합니다.
컴파일러는 원래 소스 줄에서 길이를 제한해 발췌하고 해당 토큰을 캐럿으로
표시합니다. 탭을 보존하고 폭이 넓은 문자와 결합 문자의 터미널 표시 폭을
추정합니다. 복합 이모지 시퀀스는 터미널마다 다르게 보일 수 있습니다. 예를 들어
`out/jihoop check tests/missing.jhp`를 실행하면 다음과 같이 출력합니다.

```text
tests/missing.jhp:4:5: error: non-exhaustive match, missing None
  |     match x {
  |     ^
```

## 소스 서식 정리

```sh
jihoop fmt examples/slices.jhp
jihoop fmt --check examples/slices.jhp examples/verified_search.jhp
jihoop fmt --write main.jhp
```

`fmt`는 파일 하나를 정리해 표준 출력으로 보냅니다. 표준 입력을 읽으려면
`-`를 사용하세요. `--check`는 정리가 필요한 파일 경로를 출력하고 차이가 하나라도
있으면 1을 반환합니다. 네이티브 호스트에서 `--write`는 변경된 파일을 하나씩 교체합니다.
쓰기 가능하고 링크 수가 하나인 일반 파일만 지원하며 심볼릭 링크는 거부합니다.
리눅스와 macOS에서는 유닉스 접근 권한을 보존하고 특수 모드 비트가 있으면
거부합니다. Windows에서는 읽기 전용 파일과 재분석 지점을 거부합니다. 교체하면
파일 ID가 바뀝니다. 추가 메타데이터를 유지하려면 표준 출력을 사용하세요.

[포매터](../../compiler/format.jhp)는 중첩 단계마다 네 칸을 들여쓰고 연산자 간격을
조정합니다. 한 줄 주석 끝의 공백을 지우고 문장 사이에 빈 줄을 최대 한 줄만
남깁니다. 리터럴 표기, 중첩 블록 주석과 토큰 사이의 줄바꿈은 보존합니다.
계약 조항은 `invariant: *Expr` 같은 필드와 구분해 들여쓰고
`zeroed([8]*i64)`의 포인터 배열 타입은 붙여 씁니다.
괄호 짝을 확인하고 출력 결과를 다시 토큰화한 뒤에 씁니다. 구문, 타입, 증명을
검사하려면 `jihoop check`를 따로 실행하세요. 파일 하나를 정리할 때 다른 모듈을
불러오거나 패키지를 내려받지 않습니다.

## 검사 세션

리눅스에서 `--watch`를 쓰면 처음 한 번 검사한 뒤 소스, 타깃별 파일,
매니페스트와 잠금 파일의 변경을 감지합니다. 수정한 파일을 저장하면 다음
검사 결과가 나옵니다. Ctrl+C로 세션을 끝냅니다.

```sh
out/jihoop check --watch --offline examples/modules/switch.jhp
```

검사 시점을 직접 정하는 도구에는 `--incremental`을 쓰세요. 처음 한 번 검사하고
표준 입력으로 줄 바꿈이 올 때마다 다시 검사합니다. 입력이 끝나면 종료합니다.
아래 명령은 같은 증명을 두 번 검사합니다.

```sh
printf '\n' | out/jihoop check --incremental --cubical-stats examples/modules/switch.jhp
```

[검사 세션](../../compiler/incremental.jhp)은 모듈 수를 표준 오류로 출력합니다.
매번 의존성을 다시 해석하고 소스 바이트, 포함한 조각과 실제로 선택한 모듈을
비교합니다. 프로그램 전체가 그대로라면 직전 결과를 바로 쓸 수 있습니다.
파일을 바꾸면 그 모듈과 그 모듈에 의존하는 모듈을 다시 검사합니다. 다른 모듈의
시그니처, 타입과 검사한 증명은 재사용할 수 있습니다. 변경이 있으면 `main`이나
`_start`를 등록한 모듈을 새로 검사하고 런타임 함수를 다시 하위 코드로
변환합니다. 작업량 한도와 통계에는 각 검사에서 새로 수행한 작업을 반영합니다.

캐시는 프로세스 메모리에만 유지합니다. 과거 데이터를 보관하는 메모리가
무한히 늘어나지 않도록 바뀐 입력과 결과가 128 MiB 더 쌓이면 다음 검사를 처음부터
시작합니다. 리눅스에서는 오류가 난 작업 프로세스를 버리고 다음 요청에서 새로
시작합니다. macOS, Windows, WASI의 `--incremental`은 첫 오류에서 종료합니다. 전체 그래프를
처음부터 검증하려면 일반 `check`를 쓰세요.

## 큐비컬 작업량 한도

`check`, `build`, `run`과 `emit-core`는 다음 옵션을 받습니다. 일반 출력은 여전히
표준 출력으로 갑니다. `run`에 옵션을 전달할 때는 프로그램 인자를 구분하는 `--`
앞에 쓰세요.

| 옵션 | 기본값 | 동작 |
| --- | --- | --- |
| `--cubical-stats` | 꺼짐 | 각 선언이나 하위 코드 변환 단계가 끝날 때 한 줄씩 출력하고 변환 후 요약을 표시합니다. |
| `--cubical-budget N` | 4000000 | 정의, 정리, 불투명 선언, 타입 헤더, 생성자, 모듈, 멤버 특수화, 함수 검증 또는 런타임 코드 변환 하나당 작업량을 제한합니다. |
| `--cubical-total N` | 16000000 | 불러온 파일과 하위 코드 변환을 포함한 번역 단위 전체의 작업량을 제한합니다. |

한도에는 9223372036854775807 이하의 양의 십진 정수를 씁니다. 의존하는 선언에는
별도 한도가 주어집니다. 호출하는 쪽은 남아 있던 한도로 계속하고 전체 한도에는 두
작업량을 정확히 한 번씩 합산합니다. 증명 작성과 재검사는 한 선언의 한도를
공유합니다. 한도를 소진하면 검사 중단 단계, 선언과 관련 옵션이 오류에 표시됩니다.

```sh
out/jihoop check --cubical-stats examples/modules/switch.jhp
out/jihoop check --cubical-budget 6000000 --cubical-total 24000000 tests/kernel.jhp
```

각 행에는 단계, 이름, 카운터와 소스 위치가 있습니다. 작업량은 항 할당, 치환과
정규형 비교 같은 커널 연산을 셉니다. 컴파일러 버전이나 모듈을 불러오는 순서에 따라
값이 바뀔 수 있습니다.

[스위치 예제](../../examples/modules/switch.jhp)에서 `Switch::initial`의
`theorem` 행은 일반적인 증명을 검사한 비용입니다. `Signal::initial`의
`specialize` 행은 해당 인스턴스의 인자를 치환한 비용입니다. 프로그램을 수정하지
않고 다시 검사하면 작업량과 새로 만든 항의 수가 모두 0일 수 있습니다.

| 카운터 | 의미 |
| --- | --- |
| `work` | 해당 선언이나 단계에서 사용한 작업 단위 수 |
| `nodes` | 생성한 항의 수. 합계에는 초기 구간의 두 끝점도 포함됩니다. |
| `equality_hits` | 캐시에서 재사용한 성공한 비교 횟수 |
| `substitution_hits` | 캐시에서 재사용한 치환 횟수 |
| `replayed` | 독립적으로 다시 검사한 바깥 증명 스크립트 수. 중첩된 단계는 이를 포함하는 증명에 속합니다. |

마지막 행은 카운터의 합계입니다. 논리 선언과 검증 함수가 없는 프로그램은 커널을 쓰지 않으며
모두 0으로 표시합니다.

## 터미널에서 문서 읽기

`jihoop doc`으로 [문서 색인](README.md)의 짧은 이름을 확인하세요. 이름, Markdown
파일명 또는 목록의 제목을 따옴표로 감싸서 전달합니다. 기본 영문 문서에서 다음 세
명령은 같은 페이지를 출력합니다.

```sh
jihoop doc tactics
jihoop doc tactics.md
jihoop doc "Proof tactics"
```

[문서 읽기 프로그램](../../compiler/docs.jhp)은 원본 Markdown을 표준 출력에
씁니다. 긴 문서에는 `jihoop doc language | less`를 써 보세요.
`jihoop doc README`는 전체 색인과 예제 표를 보여 줍니다.

`jihoop search sum types`는 줄이 바뀌어도 하나의 구절을 그대로 검색합니다. ASCII
영문자는 대소문자를 구분하지 않습니다. `|>` 같은 기호와 `-O3` 같은 컴파일러 옵션도
검색됩니다. 일치하는 페이지는 여는 명령과 함께 한 번씩 나타납니다. 본문보다
제목에서 일치한 결과가 우선이며 일치하는 줄에는 행 번호가 표시됩니다. 알 수 없는
문서나 검색 결과가 없는 경우는 상태 1, 검색어가 빠지면 2를 반환합니다.

두 명령은 처음 쓸 때부터 오프라인으로 동작합니다. 로컬 파일을 읽으며 문서를
내려받거나 캐시하지 않습니다. 리눅스에서는
[설치 프로그램](https://jihoop-lang.github.io/jihoop/#install)이 컴파일러와 표준
라이브러리, 문서와 [jproof](pcc.md)를 함께 설치합니다. 다시 실행하면 모두
갱신됩니다. 다른 프로그램이 이미 `jproof`를 쓰면 해당 명령을 그대로 두고
설치한 검사기의 경로를 표시합니다.

기본적으로 실행 파일이 심볼릭 링크여도 실제 `bin/`이나 `out/` 위치를 기준으로
`../docs/`를 찾습니다. `README.md`와 연결된 문서들이 있는 다른 디렉터리를
사용하려면 `JIHOOP_DOCS`를 지정하세요. 색인을 읽을 수 없으면 경로가 포함된 오류를
표시합니다. 개별 문서가 빠져도 목차와 다른 문서는 읽을 수 있습니다.

리눅스에서 소스를 내려받은 디렉터리에서는
`JIHOOP_DOCS=docs/ko out/jihoop doc start`로 한국어 문서를 엽니다.
[한국어 색인](README.md)에는 설치한 파일을 사용하는 방법도 있습니다. 한국어
제목으로는 `jihoop doc "증명 전술"`을 쓸 수 있습니다.

WASI에서는 `node scripts/wasi.cjs --dir . out/jihoop.wasm doc language`로
`docs/`가 있는 디렉터리를 미리 엽니다. WASI에서는 이 로컬 파일만 사용합니다.

## 소스 파일에서 실행 파일까지

### 1. 소스를 토큰으로 나누기

[lex.jhp](../../compiler/lex.jhp)는 바이트 문자열을 읽고 중첩해서 불러온 파일도
토큰으로 나눕니다. 토큰은 소스 위치를 유지합니다. 7바이트 이하의 이름과 구두점은
토큰의 숫자 필드와 저장 공간을 공유합니다. 여덟 번째 바이트에는 끝을 표시하는 0을
넣을 수 있습니다.

[modules.jhp](../../compiler/modules.jhp)가 가져오기 의존 그래프를 만듭니다.
모듈마다 토큰열과 이름 표가 있습니다. `include`는 현재 토큰열에 비공개
조각을 붙입니다. `import`는 별도 모듈을 가리키며, 선택한 공개 이름이나
모듈 별칭을 등록합니다. 다시 공개해도 원래 선언을 가리킵니다.

### 2. 선언 읽기와 증명 검사

[decl.jhp](../../compiler/decl.jhp)는 의존 모듈을 먼저 처리합니다. 각 모듈에서
선언을 모은 다음 함수 시그니처를 읽고 데이터 배치를 계산합니다. [model.jhp](../../compiler/model.jhp)는 공통 타입, 범위와
기호표를 정의합니다.

[namespaces.jhp](../../compiler/namespaces.jhp)는 파일 안에 선언한 모듈과
그 공개 멤버를 수집합니다. [signatures.jhp](../../compiler/signatures.jhp)는
타입 멤버에 구현의 공개 타입을 대입한 뒤 필요한 함수 타입과 실제 선언을
비교합니다. 매개변수는 시그니처에 적은 이름만 공개합니다.
[module_templates.jhp](../../compiler/module_templates.jhp)는 모듈에 인자를
적용할 때마다 별도의 토큰열에서 이름을 해석합니다. 이름은 템플릿을 정의한
범위에서 찾고, 진단에서는 인자를 적용한 파일에 따라 인스턴스를 구분합니다.
Core에는 일반 함수와 호출이 남습니다.

[증명 모듈 검사기](../../compiler/cubical/modules.jhp)는
매개변수의 타입을 순서대로 검사하고 본문 전체에서 그 문맥을 공유합니다.
모듈에 인자를 적용하면 검사한 인자를 멤버의 타입과 값에 치환합니다.
불투명 멤버는 매개변수를 적용한 중립 항으로 남아 서로 다른 인자를 구분합니다.

[큐비컬 선언](cubical.md)은 별도의 구문 트리를 유지합니다.
[definition.jhp](../../compiler/cubical/definition.jhp)는 쓰지 않는 선언을 포함해 의존 그래프 전체를
검사합니다. 증명에서 검증 함수를 참조하면 그 시점에 Core 본문과 증명 항을 생성합니다. `opaque` 선언에서는 먼저 본문을 타입과 대조한 뒤 이후 참조에 전역
기호와 우주 인자로 식별하는 중립 값을 줍니다. 정규화기는 여전히 타입으로 경로의
끝점을 줄일 수 있습니다.

[우주 매개변수](../../compiler/cubical/levels.jhp)는 선언마다 새로 만듭니다. 각
우주 식에는 수로 나타낸 하한과 변수별 오프셋을 ID 오름차순으로 저장합니다.
최댓값을 구할 때 목록을 합치면서 변수마다 더 큰 오프셋을 유지합니다. 치환은 대체할
식을 이동하고 합쳐서 일반적인 변환 검사가 표준형을 비교할 수 있도록 합니다.
[인자 추론](../../compiler/cubical/apply.jhp)은 후보 수준을 인스턴스화한
시그니처와 대조합니다.

[증명 전술](../../compiler/cubical/tactic.jhp)은 스크립트를 구문으로 정교화하면서
분기마다 별도의 커서를 줍니다. [증명 재검사](../../compiler/cubical/proof.jhp)는
원래 가정에서 시작해 얻은 구문이 원래 목표를 만족하는지 검사합니다. 경로 증명은
검사된 추상화와 합성 상자로 펼쳐집니다.
[다시 쓰기](../../compiler/cubical/rewrite.jhp)는 운반을 구성하며 타입족과 인자를
다시 검사합니다.

[정규형](../../compiler/cubical/term.jhp)은 자유 변수의 정확한 집합을 희소한
64비트 블록으로 캐시합니다. 공유된 증명에 치환할 변수가 없다는 것을 알면 바로
건너뜁니다. 바인더는 검사기가 다른 자식들을 추가하기 전에 본문에서 자기 ID를
제거합니다. 크기가 제한된 공유 표가 원래 항, 변수와 대체 항을 키로 치환을
캐시합니다. 반복되는 중립 적용과 사영은 연산과 피연산자가 정확히 같으면 노드를
공유합니다. 변환 검사는 상대편에서 쓰이지 않는 바인더를 재사용합니다. 크기가
제한된 캐시는 정확한 항의 쌍으로 성공한 비교를 기록합니다. 충돌은 항목을 내보낼
뿐입니다. 실패하면 비교 중 처음 달랐던 부분 항까지의 경로를 기록합니다.

[우주에서의 합성](../../compiler/cubical/universe.jhp)은 상자의 옆면 타입족을
보관합니다. 덕분에 운반이 밑면으로 사영하고 치환 후 지정된 면을 복원할 수
있습니다.

[고차 귀납 선언](../../compiler/cubical/higher.jhp)은 타입 형성자를 등록하고 의존
관계 순으로 생성자를 검사합니다. 재귀 경로 필드는 인스턴스화한 경로 타입을 필드
목록에 저장합니다. [제거자](../../compiler/cubical/eliminate.jhp)는 새로운 차원
아래에서 경로에 점별로 사상을 적용합니다. 운반은 이미 옮긴 끝점과 맞도록 경로
합성을 사용합니다.

[중첩 귀납법](../../compiler/cubical/nested.jhp)은 컨테이너의 매개변수를 하나씩
검사하고 재귀 타입을 포함하는 적용마다 별도의 메서드 집합을 할당합니다.
[귀납적 인덱스](../../compiler/cubical/inductive.jhp)는 앞서 나온 타입족을 사용할
수 있습니다. 의존 동기를 인스턴스화할 때 가설과 이미 검사한 메서드로 그 상을
계산합니다.

[동기 검사기](../../compiler/cubical/motive.jhp)는 상호 귀납 블록의 각 구성원에
결과 타입족을 지정합니다. [패턴 검사기](../../compiler/cubical/pattern.jhp)는 각
차원의 두 면에서 메서드를 비교합니다.
[인덱스 강제 변환](../../compiler/cubical/index.jhp)은 운반과 제거에서도 인덱스의
선을 전달합니다.

### 3. 식을 하위 코드로 변환하기

[expr.jhp](../../compiler/expr.jhp)와 [control.jhp](../../compiler/control.jhp)는
식, 패턴, 문장과 블록을 검사하고 하위 코드로 변환합니다.
[generic.jhp](../../compiler/generic.jhp)는 타입족과 순서가 있는 타입 인자를
기준으로 같은 적용을 한 번만 저장합니다. 함수 인스턴스는 각 콜백의 선언도
인자 순서대로 기록합니다. 같은 타입과 콜백을 넘기는 재귀 호출은 인스턴스를
공유합니다. 인자를 검사할 때 일부만 알려진 합 타입으로도 생성자 검사를
안내할 수 있습니다. 컴파일러는 페이로드를 추론한 뒤 콜백과 결과에서 빠진
매개변수를 채우고 완성된 타입을 등록합니다.
[cubical/lower.jhp](../../compiler/cubical/lower.jhp)는 유한한 일차 `def` 함수
호출에 일반 Core 명령어를 생성합니다.

아직 검사하지 않은 모든 `verified fn`도 최적화 전에 [검증](../../compiler/cubical/verify.jhp)합니다.
[계약 검사기](../../compiler/cubical/contract.jhp)가 각 입력에 대해 성립해야 할 명제를 만들면
[증명 생성기](../../compiler/cubical/certificate.jhp)가 Core 계산 결과를 패턴 매칭 식으로
변환합니다. 커널이 이 식을 검사하고 `decide`로 만든 증명을 다시 확인합니다.
`--cubical-stats`에서 `verify` 단계의 `replayed` 횟수를 확인할 수 있습니다.

### 4. 상수 평가하기

[core.jhp](../../compiler/core.jhp)는 명령어를 정의하고 상수 평가 후에도 도달
가능한 함수를 찾습니다. [eval.jhp](../../compiler/eval.jhp)는 `const`와
`comptime`을 위해 한도가 있는 인터프리터에서 이 명령어들을 실행합니다. 두 경로는
인자 배치와 제어 흐름을 공유합니다. 워드 단위 필드에는 슬롯 복사를 씁니다.
더 작은 필드와 인덱스로 고른 원소에는 인터프리터 프레임 안의 바이트 오프셋을
씁니다. `bounds` 명령은 오프셋 계산 전에 동적 인덱스를 검사합니다. 상수
평가 뒤에는 이런 접근이 런타임 코드에서 정확한 크기의 읽기와 쓰기로 바뀝니다.

[10진수 변환기](../../compiler/precision.jhp)와
[실수 평가기](../../compiler/float.jhp)는
[표준 라이브러리](../../lib/std/internal/binary.jhp)와 정수 연산을
공유합니다. 비정규수까지 binary32 또는 binary64로 직접 반올림합니다.
상수 SIMD 연산은 레인마다 선언한 너비로 계산합니다. 상수 평가에 런타임
함수 주소나 간접 호출을 쓸 수 없습니다.

### 5. Core 최적화하기

`-O3`에서는 [Core 최적화기](optimization.md)가 도달 가능한 함수를 다시 쓰고 루프를
분석하며 도달 가능성을 다시 계산합니다. 슬롯 분석에는
[임시 아레나](../../lib/std/arena.jhp)를 재사용합니다. 아레나를 초기화하면 추가 블록을
해제하고 첫 블록에서 사용한 부분을 0으로 채웁니다. 각 백엔드는 빌드용 아레나를
별도로 사용하며 함수 사이에서 초기화합니다.

### 6. 기계어 또는 WebAssembly 출력하기

[native.jhp](../../compiler/native.jhp)가 x86-64 명령어를 선택합니다.
[정수 인코더](../../compiler/tinyasm/encoder.jhp),
[부동소수점 인코더](../../compiler/tinyasm/float.jhp)와
[SIMD 인코더](../../compiler/tinyasm/simd.jhp)가 tinyasm 명령어를 출력합니다. [어셈블러](../../compiler/tinyasm/assembler.jhp)는 상대 호출과 분기를
수정합니다. [ELF 작성기](../../compiler/tinyasm/elf.jhp)는 텍스트와
상수 데이터를 메모리에서 합칩니다. macOS와 Windows의
[이미지 생성기](../../compiler/tinyasm/desktop.jhp)는 내부 참조를 해결하고
시스템 함수 가져오기 표와 주소 재배치에 필요한 포인터 목록을 만듭니다.
[Mach-O](../../compiler/tinyasm/macho.jhp)와 [PE32+](../../compiler/tinyasm/pe.jhp)는
같은 아키텍처의 리눅스 타깃과 명령어 인코더를 공유합니다.

리눅스 [진입점 선택 코드](../../compiler/entry.jhp)는 사용자가 정의한 `_start`를
우선합니다. 없으면 `main`의 시그니처에 맞는
[libjihoop 시작 함수](../../lib/libjihoop/crt.jhp)를 추가합니다. 일반 파서,
타입 검사기와 최적화기가 이 소스를 프로그램과 함께 처리합니다.
[인라인 어셈블리](../../compiler/asm.jhp)는 부수 효과가 있는 Core 명령어
하나가 됩니다. 입력 슬롯 범위와 선택적인 결과 슬롯을 가집니다.
[명령어 인코더](../../compiler/tinyasm/inline.jhp)는 레지스터 피연산자를 검사하고
타깃 기계어를 만듭니다. 백엔드는 입력을 레지스터에 배치하고 지정된 결과를 복사합니다.

[arm.jhp](../../compiler/arm.jhp)는 ELF 작성기를 공유하며 AArch64 백엔드를
제공합니다. [Wasm 생성기](../../compiler/wasm/)도 같은 중간 명령어를 받습니다.
[타깃과 교차 컴파일](targets.md)을 참고하세요.

## 변환 결과 살펴보기

`out/jihoop emit-core examples/choice.jhp`를 실행하세요. 소스 식
`comptime score(Some(39))`가 `main` 안에서 명령어 하나로 바뀌었습니다. 현재 슬롯
번호를 사용한 결과입니다.

```text
%1 = const 40
```

런타임 값 `extra`는 여전히 `argc`에 의존합니다. 태그와 페이로드가 연속된 두 워드를
차지합니다. 남은 호출은 둘 다 읽습니다.

```text
%14 = call score %12 2
```

슬롯은 가상의 64비트 워드입니다. 최적화한 코드는 슬롯을 네이티브 레지스터, Wasm
지역 변수 또는 압축된 프레임 위치에 둘 수 있습니다. 호출에는 대상 함수와 첫 인자
슬롯, 인자 워드 수를 명시합니다. `copy`와 `return`도 워드 수를 셉니다. `load`와
`store`는 바이트 수를 셉니다. `unless`는 조건이 0이면 라벨로 점프합니다. 패턴
매칭은 일반 검사와 분기를 사용합니다. 대괄호 안의 타입 인자나 콜백 이름은 특수화를
식별하며 인자 슬롯을 차지하지 않습니다.

Core의 `function`은 타입이 지정된 함수 주소를 구합니다. `invoke`는 주소와
연속된 인자 워드를 읽습니다. [호출 배치](../../compiler/foreign.jhp)는 인자별로
레지스터 종류와 스택 위치를 기록합니다.
[네이티브 어댑터](../../compiler/tinyasm/indirect.jhp)는 C 콜백을 받을 때
이 정보를 반대 방향으로 사용합니다. `float`와 `simd`는 출력에 원래의 타입과
연산이 나옵니다. `jihoop emit-core examples/samples.jhp`로 확인하세요.

## 네이티브 표현

- 레코드는 각 필드의 자연 정렬을 따릅니다. 합 타입은 64비트 태그로 시작하며 가장
  큰 페이로드를 담을 공간이 뒤따릅니다. 페이로드 필드는 워드 단위로 공간을
  차지합니다.
- 배열 원소는 메모리에 순서대로 놓이고 유니온 필드는 오프셋 0을 공유합니다.
  스칼라는 한 워드에 담고 부호 있는 정수는 부호를 확장합니다. SIMD 값은
  두 워드입니다. [C 호출](targets.md#리눅스에서-c-호출하기)에서는 선언한
  각 스칼라 타입에 맞춰 플랫폼 ABI를 따릅니다.
- x86-64에서 첫 여섯 인자 워드는 System V의 정수 인자 레지스터를 씁니다. 나머지는
  스택에 놓습니다. 호출은 16바이트 스택 정렬을 유지합니다. 결과가 두 워드 이하면
  RAX와 RDX를 쓰고 더 크면 호출자가 R10으로 전달한 목적지를 씁니다. 내부
  ABI입니다.
- 리눅스 출력은 `0x400000`에 고정된 ELF64 실행 파일입니다. 헤더와 리터럴은 읽기 전용입니다.
  C 전역 변수나 블록 안의 정적 변수가 있으면 쓰기 가능한 데이터를 별도 페이지에
  둡니다. 코드는 읽고 실행할 수 있으며 스택은 실행할 수 없습니다.
  실행 세그먼트의 시작에는 [`_start`](targets.md#리눅스-프로세스-진입점)가
  있습니다. 요청하면 초기 스택 포인터를 받으며 복귀할 호출자는 없습니다.
- 리눅스에서 실행 가능한 로더 호출이 있으면 glibc 인터프리터와 재배치 표, GNU RELRO로
  보호되는 로더 페이지를 추가합니다. 나머지 프로그램은 정적으로 빌드합니다.

[tinyasm](../../compiler/tinyasm/)의 정수 인코더, 분기 보정 코드와 ELF 작성기는
tinyasm 리비전 `9cb46cd`(Apache-2.0)를 바탕으로 이식했습니다.

## 현재 한도

컴파일러는 소스 파일 하나당 최대 16 MiB와 48단계의 중첩 가져오기를 허용합니다.
타입 인자는 64단계까지 중첩할 수 있습니다. 펼친 타입 적용 이름은 1 MiB 이하로
제한됩니다. 식의 깊이는 최대 128이며 한 함수의 가상 슬롯은 최대 1 MiB를
차지합니다. 네이티브 재귀는 프로세스 스택에도 의존합니다. 기본 생성기는 스택
슬롯을 사용합니다. [최적화](optimization.md)는 직접 켜야 합니다. 디버그 정보는
지원하지 않습니다. 컴파일 타임 자원 한도와 포인터 규칙은
[언어 가이드](language.md)를 참고하세요.
