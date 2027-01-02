# 릴리스 노트

## 0.35.0

[설치 프로그램](https://jihoop-lang.github.io/jihoop/?lang=ko#install)으로
컴파일러와 표준 라이브러리, 설명서를 함께 받을 수 있습니다.
[GitHub 릴리스](https://github.com/jihoop-lang/jihoop/releases/tag/v0.35.0)에는
컴파일러 단독 파일 다섯 개와 체크섬이 있습니다. 이 파일로 표준 라이브러리를
사용하려면 같은 0.35.0 버전을 준비하세요.

### 검사 규칙을 바꾸기 전에 패턴 비교하기

```sh
jihoop regex example --ko '#[0-9]{2}'
jihoop regex compare --ko '#[0-9]{2,4}' '#[0-9]{3,5}'
```

첫 명령은 `"#00"`을 출력합니다. 두 번째 명령은 새 규칙에서 거부되는
가장 짧은 티켓 번호 `#00`과 새로 허용되는 가장 짧은 번호 `#00000`을 찾습니다.
두 규칙이 다르므로 종료 코드는 1입니다. [전체 입력 일치를 비교](regex-analysis.md)하거나
치환 템플릿을 검사하고 `jihoop regex prove`로 증명서를 내보낼 수 있습니다.
지원하는 패턴에 `--cubical`을 사용하면 변환된 오토마타에 관한 증명을 생성합니다.
이 증명은 패턴에서 오토마타로의 변환이 정확하다고 가정합니다.

### 새 표준 라이브러리 모듈 사용하기

- **유니코드 텍스트를 검색하세요.** [`std.regex`](regex.md)는 이름 있는 캡처,
  겹치는 검색, 콜백 치환, 패턴 집합, 토큰 분리와 바이트 스트림을 지원합니다.
  `\p{Hangul}`로 유니코드 18 속성을, `\X`로 문자소 하나를 찾으세요.
  [NFC 정규화 검색](regex-nfc.md)은 원본 바이트 위치를 돌려줍니다.
  [전후방 탐색](regex-lookaround.md)은 전체 입력을 받는 별도 API로 제공합니다.
- **구조체로 읽으세요.** [`static_extract`](regex-static.md)는 빌드할 때
  리터럴 패턴과 캡처 이름을 검사합니다. 실행할 때는 [캡처한 값](regex-extract.md)을
  숫자, 날짜와 선택 필드로 변환합니다. [편집기](compiler.md#정규식-편집)에서
  이름을 자동 완성하고 대응하는 필드 선언으로 이동할 수 있습니다.
- **날짜와 큰 정수를 다루세요.** [`std.date`](api.md#날짜와-시각)로 그레고리력
  날짜와 UTC 오프셋이 있는 시각을 읽으세요. [`std.bigint`](api.md#임의-정밀도-정수)는
  부호 있는 정수와 부호 없는 정수의 연산을 지원합니다. `json.as_bigint`로
  JSON에 적힌 큰 정수를 십진수 그대로 읽을 수 있습니다.

x86-64 또는 AArch64 Linux에서는 `v0.35.0`을 체크아웃한 뒤
[티켓을 구조체로 읽는 예제](../../examples/script/regex_extract.jhp)를 실행해 보세요.

```sh
./bootstrap/stage1
out/jihoop examples/script/regex_extract.jhp
out/jihoop doc --ko regex
```

## 0.34.0

[설치 프로그램](https://jihoop-lang.github.io/jihoop/?lang=ko#install)을 사용하면
컴파일러와 라이브러리, 설명서를 함께 받을 수 있습니다.
[GitHub 릴리스](https://github.com/jihoop-lang/jihoop/releases/tag/v0.34.0)에는
컴파일러 단독 파일과 체크섬이 있습니다. 같은 버전의 라이브러리를 사용하세요.
x86-64 또는 AArch64 Linux에서는 `v0.34.0`을 체크아웃한 저장소에서
직접 빌드하고 현재 셸의 경로에 추가할 수도 있습니다.

```sh
./bootstrap/stage1
export PATH="$PWD/out:$PATH"
jihoop --version
```

- **저장 전 코드를 검사하세요.** `jihoop check --stdin-file src/main.jhp`의
  표준 입력으로 코드를 보내면 프로젝트의 import 경로와 증명 조건을 유지합니다.
  저장한 파일은 `jihoop fix src/main.jhp`로 [패치를 미리 볼 수 있습니다](compiler.md#수정-제안-미리-보고-적용하기).
  [편집기의 모두 수정](compiler.md#현재-파일의-오류-모두-수정)도 현재 문서를 검사한 뒤 수정안을 제시합니다.
- **한글과 이모지를 한 글자씩 편집하세요.** [대화형 입력](compiler.md#대화형-입력)에서
  자모를 조합한 글자나 이어진 이모지를 한 번에 건너뛰거나 지울 수 있습니다.
  [`std.grapheme.clusters`](../../examples/script/graphemes.jhp)는 입력을 복사하지 않고
  같은 단위로 문자열을 순회합니다.
- **여러 함수를 거쳐도 범위를 추적합니다.** 컴파일러가 [중첩 루프와 함수 호출](optimization.md#범위-검사)을
  따라 값의 범위를 확인합니다. `jihoop check --timings examples/verified_common_prefix.jhp`로
  [두 슬라이스가 처음으로 다른 위치](verified-workflows.md#처음으로-다른-위치-찾기)를
  증명할 때 단계별로 걸리는 시간을 확인하세요.
- **프로젝트의 서식과 테스트 결과를 확인하세요.** 네이티브 환경에서
  `jihoop fmt --check --recursive src tests`로 하위 디렉터리까지 검사합니다.
  테스트할 때 `--report-junit tests.xml --report-json results.json`을
  함께 쓰면 [JUnit XML과 JSON](testing.md#테스트-결과-저장하기)을 한 번에 저장합니다.
- **컴파일러를 업데이트하세요.** 설치된 라이브러리와 저장소에서 메모리 할당기가
  의존하는 코드의 버전이 달라도 `jihoop tool update jihoop`로 컴파일러를 다시 빌드할
  수 있습니다.
- **표준 라이브러리를 활용하세요.** [JSON 원소를 반복해서 조회](api.md#json-읽기)할 때는
  `json.collect`로 색인을 만들 수 있습니다. [WASI](targets.md#webassembly)에서
  `std.time`은 호스트의 시계와 타이머를 사용합니다. Node 실행기에서 사용할 수
  있으며 브라우저 플레이그라운드는 아직 지원하지 않습니다.

[벤치마크](benchmarks.md)에서 편집기 요청, 컴파일러 검사, 연속된 정수 키를
쓰는 `match`, 텍스트 검색과 JSON 처리 시간을 비교할 수 있습니다.
작은 입력에서 시간이 더 걸린 경우도 포함해 측정값과 재현 명령을 실었습니다.

## 0.33.0 — 복구 계열

Jihoop은 `v0.29.0`과 이후 호환 유지보수 커밋 네 개를 기반으로 기존
`.jhp` 시스템 프로그래밍 및 증명 언어를 다시 지원합니다. `.jhl` 언어와
[0.30](https://github.com/jihoop-lang/jihoop/releases/tag/v0.30.0),
[0.31](https://github.com/jihoop-lang/jihoop/releases/tag/v0.31.0),
[0.32](https://github.com/jihoop-lang/jihoop/releases/tag/v0.32.0)의 설계는
과거 릴리스로 보존합니다. 호환되지 않는 문법을 자동으로 받아들이지는 않습니다.
컴파일러에 동봉된 라이브러리를 사용하세요. 새 GC나 필수 효과 표기는 없습니다.

- 자체 호스팅 컴파일러, 수동 메모리, 네이티브 타깃(Jihoox JX64와 UEFI 포함),
  내장 큐비컬 및 정수 검증을 유지합니다.
- Aleph 이전 정적 분석 개선과 Jihoox에 필요한 좁은 폭 x86-64 바이트·워드
  메모리 명령을 보존합니다.
- [복구 통합 검사](../../RECOVERY.ko.md) 및 [최초 최댓값 검증 예제](../../examples/verified_argmax.jhp)를
  추가합니다. 프로그램 실행과 지원되는 증명의 재검사, 잘못된 계약과 정리의
  거부를 검사합니다. 전체 컴파일러 또는 임의 바이너리를 증명하는 것은 아닙니다.
- 기존 오프라인 릴리스 절차로 새 리눅스 시드와 컴파일러 배포 파일 다섯 개를
  재현합니다.

## 0.29.0

### Jihoox에서 Jihoop 프로그램 실행하기

`--target jihoox`로 빌드하면 [JX64 실행 파일](targets.md#jx64-실행-파일-배치)이
생깁니다. 같은 소스 버전의 컴파일러와 라이브러리를 사용하고
[Jihoox 부팅 파일](https://github.com/jihoop-lang/jihoox/blob/main/README.ko.md#워크스페이스에서-부팅하기)
두 개를 함께 다시 빌드하세요. 이전 커널은 ELF만 읽을 수 있습니다.
새 커널에서도 호환되는 정적 ELF 프로그램을 실행할 수 있습니다.
펌웨어 빌드에는 계속 `--target uefi`를 쓰세요.

`fn main(args: []str)`으로 프로그램 이름 뒤에 오는 인수를 받으세요.
진입점을 직접 작성할 때는 `libjihoop.jihoox`에서 `Launch`를 가져와
`fn _start(launch: *Launch)`를 정의합니다. Jihoox 실행 파일에 필요한
[서비스](targets.md#서비스-요청하기)를 `--services console,files`처럼 지정할 수
있습니다. 기본값은 `all`입니다.

Jihoox 프롬프트에서 프로그램의 진입점을 살펴보고 실행 중인 커널을
다시 빌드해 보세요. 한 줄씩 입력하고 `build.` 뒤에서 **Tab**을 누르면
사용할 수 있는 기능이 보입니다.

```jihoop
kernel.inspect("/hello").entry
let build = kernel.rebuild()
build.status()
build.wait().code
```

게스트 안에서 프로젝트를 테스트하고 빌드할 때는
[`kernel.test(dir)`와 `kernel.build(dir)`](targets.md#프로그램-검사와-작업-실행)를 쓰세요.
`kernel.launch(path, args)`는 공백이 든 문자열이나 빈 문자열도 그대로 전달합니다.

### 프롬프트에서 이름 자동완성하기

`jihoop repl`과 Jihoox의 새 프롬프트에서 `p`를 쓰고 **Tab**을 누르면
`print`가 완성됩니다. `path`를 정의한 뒤 다시 시도하면 후보가 보입니다.
긴 목록은 이름 사이에서 줄을 바꿉니다. 두 프롬프트는 `std.repl.complete_prompt`를
사용합니다. 소스 편집기에서는 계속 `std.repl.complete`를 쓸 수 있습니다.

## 0.28.0

[소스 태그](https://github.com/jihoop-lang/jihoop/tree/v0.28.0)만 있고
배포 파일은 게시되지 않았습니다. 0.29.0에는 아래 변경 사항이 포함되며
Jihoox 실행 파일 형식이 JX64로 바뀌었습니다.

### 대화형 입력에서 코드 자동완성하기

터미널에서 [`jihoop repl`](compiler.md#대화형-입력)을 실행하고
`fn twice(n) = n + n`을 입력하세요. 다음 줄에서 `twi`를 쓰고 **Tab**을
누르면 `twice`가 완성됩니다. `(`를 붙이고 **Tab**을 다시 누르면
매개변수가 보입니다. 이어서 `21)`을 쓰고 Enter를 누르면 `42`가 나옵니다.

Tab으로 모듈 이름과 가져온 공개 이름, 소스에서 타입을 알 수 있는 필드,
명령과 파일 경로도 완성할 수 있습니다. **Ctrl+R**로 최근 32줄을 검색하거나
줄 끝에서 **오른쪽 방향키**로 제안을 받아들이세요. `NO_COLOR`를 설정하면
구문 색상이 꺼집니다. 파이프를 연결하면 기존처럼 한 줄씩 읽습니다.

다른 프로그램에서도 `std.repl`로 자동완성, 입력 기록과 여러 줄 입력을
구현할 수 있습니다. `jihoop repl --check`는 코드를 실행하지 않고 입력의
종류를 판별합니다.

### Jihoox와 UEFI용 프로그램 빌드하기

Jihoop 저장소에서 사용자 프로그램과 펌웨어 애플리케이션을 빌드해 보세요.

```sh
out/jihoop build --offline --target jihoox examples/hello.jhp -o out/hello.jihoox
out/jihoop build --offline --target uefi examples/native/uefi.jhp -o out/hello.efi
```

- [Jihoox](targets.md#x86-64-jihoox)는 정적 x86-64 ELF 프로그램을
  실행합니다. 게스트 컴파일러의 기본 대상은 `x86_64-jihoox`입니다.
  `std.thread`로 작업 스레드를 만들고 `std.process`나 `std.task`로
  자식 프로세스를 실행하세요. RAM 파일, 시계와 콘솔의 키 입력도 지원합니다.
- [UEFI](targets.md#x86-64-uefi) 애플리케이션은 `efi_main`에서 시작합니다.
  `libjihoop.uefi`로 파일, 그래픽, 펌웨어 시계와 메모리 맵에 접근하고
  커널로 제어를 넘길 수 있습니다. 컴파일러는 재배치 가능한 PE32+ 이미지를
  만들며 인라인 어셈블리에서 x86-64 장치 입출력을 지원합니다.

### 그 밖의 변경

- Linux와 Jihoox에서 `std.thread.cpu_count()`로 사용할 수 있는 CPU 수를,
  `std.thread.current_cpu()`로 현재 실행 중인 CPU 번호를 확인합니다.
  x86-64의 `std.atomic.exchange`는 한 워드의 값을 교체하고 이전 값을 반환합니다.
- 설치된 런타임 라이브러리와 새 버전의 라이브러리가 달라도 컴파일러가
  자체 업데이트를 할 수 있도록 고쳤습니다.

## 0.27.0

### 편집기에서 프로젝트 탐색하기

`import`와 `include`의 경로를 클릭해 소스 파일을 열 수 있습니다.
편집기에서 대상별 소스 파일을 열거나 닫으면 [언어 서버](compiler.md#언어-서버)가
해당 파일에 의존하는 정의 위치와 진단을 갱신합니다.

몇 줄만 선택해도 주변 블록의 들여쓰기를 반영해 서식을 정리합니다. 필요한
공백만 고치며 선택 밖의 줄은 유지합니다. 호출 관계를 나눠 받도록 요청하는
편집기에는 호출 위치를 한 번에 최대 4,096개씩 보냅니다. 한 번에 전체 응답을
받는 편집기도 그대로 사용할 수 있습니다.

### 간접 의존성을 로컬에서 확인하기

앱이 `gui`를 사용하고 `gui`가 다시 `image`를 사용하는 경우 두 라이브러리의
변경을 커밋한 뒤 앱 디렉터리에서 다음 명령을 실행해 보세요.

```sh
jihoop fetch --local gui/image ../image --local gui ../gui
jihoop path gui/image
jihoop fetch --locked --offline
```

[패키지 관리자](packages.md)가 상위 패키지의 선언을 읽어 하위 패키지를
찾습니다. 커밋을 지정하면 잠금 파일을 새로 만들 수 있습니다. 브랜치나 태그를
사용할 때는 일치하는 잠금 항목이 필요합니다. 두 `--local` 옵션은 순서에
관계없이 동작합니다.

### 그 밖의 변경

- 빌린 값을 패턴으로 구분하는 정상 코드를 수명 검사기가 잘못 거부하던
  경우를 고쳤습니다. 작게 묶인 필드를 다시 읽을 때도 범위 정보를 유지하며
  별칭을 통해 쓰면 관련 정보를 무효화합니다.
- 큰 배열이 있는 함수가 분기할 때 기호 실행에 필요한 작업량을 줄였습니다.
  저장 공간과 작업량의 기존 상한은 유지합니다.
- 빌드, `fmt --write`, 작업의 파일 교체에서 임시 파일을 만들 때 대상 이름을
  늘리지 않으므로 긴 파일 이름도 쓸 수 있습니다.
- 문서·도구·테스트 검색은 유니코드 공백으로 검색어를 나눕니다.
  표준 라이브러리에 `std.text.unicode_space`를 추가했습니다.
- 웹 실습에서 언어를 바꾸거나 브라우저의 뒤로 가기와 앞으로 가기를
  사용해도 편집 내용이 남습니다. 주소에는 실습 단계와 언어만 들어갑니다.

## 0.26.0

### 실행 전에 범위와 나눗셈 증명하기

**기존 코드에 영향을 주는 변경입니다.** 배열 인덱스와 슬라이스 범위,
뷰를 만들 때 필요한 포인터 조건, 클로저가 비어 있지 않음을 증명하지
못하면 컴파일을 중단합니다. 정수 나눗셈과 나머지 연산에서는 0으로 나누는
경우와 부호 있는 나눗셈의 오버플로도 배제합니다. `-O0`과 `-O3` 모두
기본으로 적용하며 스크립트, `eval`, 프로젝트 작업, 테스트와 C에 연결하는
Jihoop 코드도 같은 규칙을 따릅니다.

예를 들어 명령행 인자 수는 원소 두 개짜리 배열의 범위를 넘을 수 있습니다.
그때 돌려줄 값을 정하고 유효한 경우에만 원소를 읽으세요.

```jihoop check
fn main(argc: i64) -> i64 {
    let values = [7, 42]
    if argc < 0 || argc >= values.len { return 0 }
    values[argc]
}
```

직접 작성한 분기는 그대로 쓰고 컴파일러는 원소를 읽기 전에 검사를
덧붙이지 않습니다. `out/jihoop emit-core examples/static_bounds.jhp`와
`out/jihoop emit-core --runtime-checks examples/static_bounds.jhp`를
비교해 보세요. 기본 Core에는 `bounds`, `index`, `endpoint`가 남지 않습니다.

리눅스 x86-64에서 Jihoop 0.26.0이 자체 소스인 `compiler/main.jhp`를
컴파일할 때 위 세 명령의 개수를 합한 결과입니다. 반복 실행 횟수와 관계없이
중간 코드에 나타난 명령 하나를 한 번씩 셌습니다.

| Core | `--runtime-checks` | 기본 설정 |
| --- | ---: | ---: |
| `-O0` | 1,184 | 0 |
| `-O3` | 967 | 0 |

아래 명령에서 `--runtime-checks`를 빼면 기본 설정을 확인할 수 있습니다.
최적화한 Core를 보려면 `-O0`을 `-O3`로 바꾸세요.

```sh
out/jihoop emit-core --offline -O0 --runtime-checks compiler/main.jhp |
  awk '/^  (bounds|index|endpoint) %/ { n++ } END { print n + 0 }'
```

### 기존 프로젝트 옮기기

- 먼저 `jihoop check`를 실행하세요. [범위 증명](safety.md#컴파일할-때-범위-증명하기)은
  분기와 반복문, 인자와 결과의 범위를 추적합니다. 증명하지 못하는 입력을
  직접 처리하거나 모든 호출자가 증명할 수 있는 전제조건을 선언하세요.
- 기존 코드를 옮기는 동안에는 `--runtime-checks`를 명시해 실행할 수 있습니다.
  `build`와 `run`에서는 `--runtime-errors`로
  [소스 위치가 포함된 진단](compiler.md#실행하다가-오류가-났을-때)을 받을 수 있습니다.
- Wasm의 기본 [스택 배치](optimization.md#webassembly-코드-생성)는
  한도 검사 분기 없이 프레임을 격리합니다. 선형 메모리 스택 사용량의 상한까지
  요구하려면 `--static-safety`를 명시하세요. 네이티브 스택 용량, 원시 메모리의
  유효성, C 코드의 동작과 호스트 호출의 성공 여부는 보장 범위 밖입니다.

## 0.25.0

### 평소 쓰던 빌드 명령으로 더 작은 실행 파일 만들기

리눅스 x86-64에서 `out/jihoop build examples/hello.jhp -o out/hello`를
실행해 보세요. 전체 실행 파일이 0.24.0의 5,595바이트에서 818바이트로
줄었습니다. `-O3`에서는 4,520바이트에서 550바이트로 줄었습니다.
동일한 0.24.0 컴파일러 소스를 빌드했을 때 다섯 타깃의 파일 크기는
기본 설정에서 약 62–75%, `-O3`에서 약 30–45% 줄었습니다.
[파일 크기와 측정 명령](optimization.md#코드-크기)을 참고해
`bench/code_size.jhp`의 `--files` 옵션으로 내 프로그램도 비교해 보세요.

기본 빌드에서는 디버거가 이름 있는 변수를 프레임의 고정된 위치에서 찾을 수
있습니다. 이름 없는 값은 레지스터, Wasm 지역 변수나 피연산자 스택에 둘 수
있습니다. 두 설정 모두 단락 평가의 분기를 합치고 계산 결과를 바로 쓰며
연속된 워드를 한꺼번에 초기화할 수 있습니다.

### 타깃별 변경 사항

- 리눅스에서는 코드, 리터럴과 쓰기 가능한 데이터를 서로 다른 메모리 페이지에
  두면서 파일의 세그먼트 사이에 넣는 패딩을 줄였습니다. 네이티브 실행 파일의
  데이터 끝부분을 0으로 채우는 작업은 로더에 맡길 수 있습니다.
- x86-64는 짧은 분기와 메모리 피연산자를 활용합니다. AArch64는 인자
  레지스터를 재사용하고 프레임의 두 워드를 함께 읽거나 쓰며 더 적은 명령으로
  상수를 불러옵니다.
- Windows는 파일에서 섹션을 512바이트 단위로 정렬합니다. Windows와 macOS는
  `main`이 `argv`를 받지 않으면 인자 변환을 건너뜁니다. macOS에서는 가져오는
  함수와 쓰기 가능한 전역 변수가 모두 없으면 16 KiB 페이지 하나를 생략합니다.
- Wasm에서는 호출할 함수를 알 때 최대 여덟 워드를 직접 넘길 수 있습니다.
  데이터 세그먼트에서 0이 길게 이어지는 구간도 생략할 수 있습니다.

## 0.24.0

### 콜백을 검증하고 증명 재사용하기

이제 `xs |> count(fn x => x > limit)`의 결과가 0 이상이고 슬라이스
길이 이하임을 증명할 수 있습니다. 컴파일러가 캡처한 기준치의 모든 값에
대해 실제 반복문과 조건을 검사합니다. 저장소에서
`out/jihoop check --explain examples/verified_count.jhp`를 실행하면
추론한 범위를 볼 수 있습니다.

[실습 안내서](verified-workflows.md)에서는 정렬된 입력을 순서대로
살펴보던 코드를 이진 탐색으로 바꿉니다. 두 구현이 같은 개수를 돌려준다는
등식을 증명하고, 호출자가 쓰던 `Fin` 인덱스와 범위 증명을 그대로 활용합니다.

### 고차 함수 작성과 검증

- [실행 중에 전달하는 클로저](language.md)는 `fn[N]`으로 값을 복사하거나
  `fn[&N]`으로 호출하는 동안 지역 값을 빌릴 수 있습니다. 함수와 컴파일
  시점 콜백에 `pure`나 `readonly`로 효과를 제한하면 컴파일러가 호출하는
  함수까지 따라가며 검사합니다.
- [제네릭 함수의 계약](symbolic.md)을 특수화별로 검사합니다. 계약과
  루프 불변식에 부호 있는 정수의 술어와 컴파일 시점 콜백을 쓸 수 있습니다.
  [커널](kernel.md)에서는 유한한 레코드, `Option`, `Result`도 증명에 쓸 수 있습니다.
- `std.verified.functional`은 `i64` 슬라이스에서 `map`, `filter`, `find`,
  `count`와 왼쪽 접기를 제공합니다. 순회 증명서에는 각 위치까지 처리한
  결과가 담깁니다. [개수 세기와 필터링 예제](../../examples/count_filter.jhp)에서
  정렬되지 않은 입력에 중복이 있어도 두 연산의 개수가 일치함을 확인하세요.
- [의존적 패턴 매칭과 귀납법](families.md)에서 단계마다 달라지는 누산기를
  일반화할 수 있습니다. [함자 법칙](functors.md)으로 중첩된 자료형에
  항등과 합성 증명을 재사용할 수 있습니다.

### 결과 독립적으로 검사하기

`jproof`로 순회 증명서를 Core와 대조하고 큐비컬 증명을 원래 목표와
비교할 수 있습니다. 지원하는 정수와 비트벡터 프로그램에서는
[최적화 전후의 Core를 비교](optimization.md)해 변환이 결과를 보존하는지
확인하세요. 이 검사는 Core까지 다루며 생성된 기계어는 검증하지 않습니다.

## 0.23.0

### 프로젝트와 생성 코드 검사 시간 단축

컴파일러가 이름이 많은 범위에 색인을 만들고, 분기가 합쳐지거나 큰 레코드를
복사할 때 수명 검사에 드는 작업을 줄였습니다.
[0.22.1과 같은 소스를 검사한 결과](benchmarks.md#개발-버전의-검사-시간) `check --offline` 시간의
중앙값은 Jihoop에서 3.83초에서 1.85초로, Jem에서 2.75초에서 0.99초로
줄었습니다. 필드 2만 개가 있는 레코드에서 측정한 큰 개선 폭은 생성 코드에
해당합니다.

### 편집기와 CI에서 사용하기

- LSP를 지원하는 편집기에서 [코드를 접고 선택 영역을 확장](compiler.md#코드-접기)할
  수 있습니다. 컴파일러를 업데이트한 뒤
  언어 서버를 다시 시작하세요.
- `jihoop check --diagnostics-json main.jhp`로
  [검사 결과를 JSON Lines로 수집](compiler.md#ci에서-검사-결과-읽기)하세요. 기존 설명은 표준 오류에
  그대로 표시됩니다. 실패 여부는 종료 코드로 확인하세요.
- `--shard 1/2`와 `--shard 2/2`로 [테스트를 나누고](testing.md#여러-ci-작업에-테스트-나누기)
  각 작업의 보고서를 따로 저장하세요. `jihoop test --merge-reports one.json two.json > combined.json`으로
  합친 뒤 `--failed-from combined.json`으로 실패한 테스트를 다시 실행할 수
  있습니다. `--fail-fast`를 주면 해당 작업에서 처음 실패할 때 중단합니다.
- `jihoop deps --tree`나 `jihoop deps --json`으로 [고정된 의존성](packages.md#오프라인에서-의존성-그래프-확인하기)을
  오프라인에서 확인하세요.

### 프로그램과 스크립트 작성하기

- [복합 대입](language.md#복합-대입)에 `/=`, `%=`, `&=`, `|=`, `^=`, `<<=`,
  `>>=`가 추가됐습니다. 대입 대상은 한 번만 계산합니다. `u8`을 시프트할
  때도 이동할 비트 수에 계산한 `i64` 값을 쓸 수 있습니다.
- C 컴파일러가 [C11의 타입별 식 선택](c.md#타입에-따라-식-고르기)과 16진
  부동소수점 상수를 지원합니다. 대상 환경에서 크기가 같은 정수 타입도
  변환 순위에 따라 구분합니다.
- `std.json.pointer`로 JSON 값 하나를 고르고 `std.json.encode`로 다시
  인코딩하세요. `std.csv.encode_row`로 CSV 행도 작성할 수 있습니다.
  [JSON과 CSV 예제](script.md#json과-csv-처리하기)에서 사용법을 살펴보세요.

## 0.22.1

0.22 계열을 사용하려면 이 패치 버전을 선택하세요. 0.22.0은 테스트 두 곳에
이전 동작을 기대하는 코드가 남아 있어 패키징 전에 릴리스가 중단됐습니다.
언어와 라이브러리 API는 0.22.0과 같습니다.

트리 증명에서는 자식 포인터가 널일 때 거짓을 반환하는 단락 평가 명령을
검사합니다. 문자열 테스트에서는 컴파일러가 `zeroed(str)[0]`을 거부하는지,
실행 중 선택한 빈 문자열의 첫 바이트를 읽으면 트랩이 발생하는지 각각 확인합니다.

## 0.22.0

### 메모리를 직접 관리하는 코드 옮기기

기존 프로젝트에서 `jihoop check`를 실행하세요. 이제 일반 함수에서도 호출할
함수의 전제조건을 만족해야 합니다. 예를 들어 `xs.len > 0`을 요구하는 함수를
호출하기 전에 빈 슬라이스를 먼저 처리하세요.

컴파일러가 조기 반환으로 인한 누수, 해제한 메모리 사용, 추적 중인 할당 범위를
벗어난 접근을 찾아내면 컴파일을 중단합니다. 메모리는 여전히 프로그래머가 직접
관리합니다. 포인터 연산이나 외부 함수 호출을 거치면 같은 메모리를 가리키는
포인터를 놓칠 수 있습니다. [검사의 보장 범위](safety.md#보장-범위-확인하기)를
확인하세요.

- 지역 아레나를 각 반환 지점에서 해제하던 코드는 `let mem = arena()` 바로
  뒤의 `defer release(mem)` 한 줄로 바꿀 수 있습니다.
  블록을 정상적으로 벗어나면 [미뤄 둔 호출](language.md#블록을-나갈-때-메모리-해제하기)을
  역순으로 실행합니다. 트랩이나 프로세스 종료 시에는 실행하지 않습니다.
  뷰를 반환한다면 호출이 끝난 뒤에도 유지되는 메모리에 데이터를 두세요.
- 길이를 함께 보관하는 쓰기 가능한 슬라이스가 필요하면 `std.arena.alloc_slice`를
  사용하세요.
- `std.io.exit`와 `std.io.fatal`의 반환 타입이 `never`로 바뀌었습니다.
  호출 뒤 실행할 수 없는 문장은 지우세요.

### 증명을 요구할 범위 고르기

모듈에는 `verified module`을 쓰고 입력 파일과 `include`로 합친 파일에는
`--verified`를 사용하세요. 특정 파일이나 디렉터리는 [project.jhp](project.md)의
`verified()`에 지정합니다. `import`로 가져온 모듈은 자체 검증 범위를 따릅니다.
증명이 필요한 곳에서 증명을 완성하지 못하거나 지원하지 않는 연산을 쓰면
컴파일이 중단됩니다. 저장소에서
`jihoop check --verified --explain examples/manual_memory.jhp`를 실행해 보세요.
`jproof`로 [아레나 소유권 이전 증명](safety.md#소유권-이전-증명-재검사하기)도
다시 검사할 수 있습니다.

[`Fin(n)`과 `Vec(i64, n)`](safety.md#호출할-때-인덱스-검사하기)으로 호출할 때
인덱스 범위와 슬라이스 길이를 검사하세요. [`Sigma` 반환 타입](kernel.md#함수에서-증명-사용하기)을
쓰면 큐비컬 증명에서 값과 그 성질의 증명을 함께 쓸 수 있습니다. 실행 파일에서는
값만 반환합니다. `-O3`에서는 입력의 범위나 길이를 명시한 비공개 함수에서
안전성이 증명된 인덱스 검사를 생략할 수 있습니다. 공개 함수와 증명을 첨부하는
Core에는 검사를 유지합니다.

### 보조 프로그램 함께 설치하기

리눅스에서 `jihoop install jwc`로 JWC와 데스크톱 셸을 함께 설치할 수 있습니다.
[보조 프로그램](tools.md#실행에-필요한-파일-포함하기)은 `resources()`에
`companion("src/worker.jhp", "hello-worker")`처럼 선언하세요. `jihoop stage`와
`jihoop install`은 두 프로그램을 같은 타깃으로 빌드합니다. 기본 명령만 외부에 공개됩니다.

새 프로젝트 선언을 쓰기 전에 컴파일러와 표준 라이브러리를 함께 업데이트하세요.
`std.package.Resource`의 모든 경우를 나누어 처리하는 코드에는 `companion`을
추가하세요.

### 간접 의존성 오프라인으로 복원하기

`jihoop deps --cache`로 캐시에 없는 Git 커밋을 확인하세요. 다른 패키지가
선언한 의존성은 이제 `jihoop fetch --locked`에 `--local gui/image ../image`처럼
전체 키로 지정할 수 있습니다. [로컬 Git 저장소 사용법](packages.md#여러-저장소의-변경을-함께-시험하기)을 참고하세요.

## 0.21.1

[AArch64 리눅스](targets.md#네이티브-코드)용 프로그램을 다시 빌드하면
실행 파일이 작아집니다. `jihoop init hello`로 만든 예제는 기본 설정에서
66,768바이트에서 1,488바이트로, `-O3`에서는 65,964바이트에서 684바이트로
줄어듭니다. 새 실행 파일은 페이지 크기가 4, 16, 64 KiB인 리눅스에서 동작합니다.

링커는 입력 오브젝트가 요구하는 정렬을 유지합니다. 코드가 페이지 중간에서
시작해도 함수 포인터와 C 콜백은 최종 코드 주소를 사용합니다.

## 0.21.0

### 프로그램 디버깅과 호출 관계 탐색

리눅스에서 `jihoop build -g examples/tree.jhp -o out/tree`로 빌드하면
디버거로 소스 코드를 한 줄씩 실행할 수 있습니다. 기본 최적화 단계에서는
매개변수와 지역 변수도 확인할 수 있습니다. WASI 모듈은 `-g --target wasm32`로
빌드하면 명령어에 해당하는 Jihoop과 C 소스 줄을 찾을 수 있습니다.
[컴파일러 안내서](compiler.md)에서 예제를 확인하세요.

언어 서버가 타입 정의로 이동하기, 함수 호출 관계 탐색, 코드 안에 타입 힌트
표시하기, 이름의 역할에 따른 구문 강조를 지원합니다. 편집기는 참조 위치를
여러 번에 나눠 받고 UTF-8, UTF-16, UTF-32 중 하나로 위치를 표시할 수 있습니다.

### 변경 사항 확인과 실패한 테스트 재실행

- `jihoop fmt --diff main.jhp`로 파일을 고치기 전에 변경 사항을 확인하세요.
- `jihoop test --report-json results.json`으로 [테스트 결과와 실행 시간](testing.md)을
  저장하세요. 오류를 고친 뒤 `jihoop test --failed-from results.json`을 실행하면
  실패한 테스트만 다시 실행합니다.
- [`jihoop fetch --locked`](packages.md)는 잠금 파일을 변경하지 않고 기록된
  의존성을 검사하고 가져옵니다. `jihoop deps --cache`로 로컬에 저장된 버전을
  확인할 수 있습니다.

### 데이터 읽기와 제네릭 함수 작성

`std.csv`로 따옴표가 있는 필드를 읽고 `std.input.parse_f64`로 소수로 쓴
측정값을 읽을 수 있습니다. JSON 오류에는 바이트 위치와 줄, 열 번호가
표시됩니다. 실습 환경에서 [소수와 CSV 예제](api.md)를 실행해 보세요.

컴파일러가 파이프라인의 다음 단계, 콜백, 식의 결과를 받을 곳의 정보를
더 많이 활용해 타입을 추론합니다. x86-64, AArch64, WebAssembly의 최적화
빌드에서는 메모리 복사와 채우기도 개선했습니다.

## 0.20.1

`jihoop migrate` 명령과 `jihoop init --migrate` 옵션을 제거했습니다.
컴파일러는 프로젝트와 의존성을 찾을 때 [`project.jhp`](project.md)만
프로젝트 선언으로 인식합니다. 기존 `jihoop.jihoop` 파일은 무시합니다.
새 프로젝트는 `jihoop init hello`로 만들 수 있습니다.

## 0.20.0

응용 프로그램과 빌드, 테스트를 모두 Jihoop으로 작성할 수 있습니다.
Jihoop Script, jbuild, jpm에서 하던 작업을 이제 `jihoop` 명령으로 실행합니다.
[컴파일러와 표준 라이브러리](https://jihoop-lang.github.io/jihoop/#install)를
설치한 뒤 작은 프로젝트를 만들어 보세요.

```sh
jihoop init hello
jihoop -C hello test --list
jihoop -C hello ci --offline
```

CI 작업은 프로그램을 검사하고 `-O0`와 `-O3`에서 인사말 테스트를 실행한 뒤
실행 파일을 만듭니다. `hello/ci.jhp`를 편집하면 작업을 바꿀 수 있습니다.

### 0.19에서 이전하기

- `jihoop file.jhp`로 [스크립트](script.md)를 실행합니다. 확장 스크립트를
  포함해 기존 `.jhps` 코드를 앱과 같은 Jihoop 문법으로 옮기세요.
- [project.jhp](project.md)에 의존성을 선언하세요. Git URL에는
  `std.package.git`을, 로컬 경로에는 `path`를 사용합니다.
- jbuild 대상을 [build.jhp와 ci.jhp](tasks.md)로 옮기세요. `pub import`로
  [테스트 그룹](testing.md)을 등록한 뒤 `jihoop test --groups`와
  `jihoop ci`를 실행합니다.
- [jihoop install과 jihoop tool](tools.md)로 소스에서 설치합니다. 새 도구는
  설치 기록을 따로 관리합니다. jpm으로 설치한 명령을 정리하기 전에 해당
  안내의 이전 절차를 확인하세요. `jihoop tool search --ko`로 내장 목록을
  검색하고 `jihoop tool doctor`로 설치 상태를 확인합니다. 기존 jpm의 터미널
  탐색기와 바이너리 설치 프로그램은 보관된 저장소에서 볼 수 있습니다.

## 0.19.0

설치 없이 [첫 수업](https://jihoop-lang.github.io/jihoop/#learn)을 열거나
터미널에서 `jihoop learn --ko`를 실행해 보세요. 한 줄씩 고친 코드를 실제
컴파일러로 실행해 봅니다. 이어서 [도전 문제 여섯 개](https://jihoop-lang.github.io/jihoop/#challenges)를
풀다 보면 원소 세 개를 두 번 뒤집으면 원래 배열로 돌아온다는 사실까지
증명할 수 있어요.

- `jihoop eval '6 * 7'`을 실행하거나 `jihoop repl --ko`에서
  `fn square(n) = n * n`을 정의한 뒤 `[for n in 1..4 => square(n)]`을
  입력해 보세요. [첫 프로그램](start.md)은 `main` 없이도 실행됩니다.
  진입 파일에서 함수 선언과 실행할 문장을 섞어 쓸 수 있습니다.
  [재귀 함수](../../examples/learn/triangles.jhp)도 자신을 부르기 전에
  답이 정해진 경우를 먼저 쓰면 결과 타입을 생략할 수 있습니다.
- [범위와 배열 식](language.md)으로 값을 바꾸거나 `if`로 골라내고,
  `if let`으로 원하는 값만 꺼내세요. 값이 없거나 오류가 났을 때는
  `?`로 호출한 쪽에 알려 줄 수 있습니다. 직접 호출하는 콜백은 지역 값을
  읽을 때 따로 메모리를 할당하지 않습니다.
  실행할 때 정해지는 길이도 `std.slice`의 `filter`와 `transform`으로
  [원본을 유지하며 처리](../../examples/learn/alerts.jhp)할 수 있습니다.
- [표준 입력](api.md)으로 한 줄을 읽고 숫자, 단어, 줄을 나눠 보세요.
  `println(f"score={n}")`으로 바로 출력할 수 있습니다. 나중에 쓸 문자열은
  `format`으로 직접 만든 아레나에 [저장하세요](../../examples/learn/message.jhp).
- `by ?`로 [증명할 목표](tactics.md)를 확인하세요. 유한한 경우를 검사하다
  실패하면 어떤 입력에서 주장이 틀렸는지 볼 수 있습니다. 검증한 함수를
  정리에서 부를 때는 `by contract`를 쓸 수 있고 고정 길이 정수 배열의
  성질도 적을 수 있습니다. 기존 [큐비컬 커널과 독립 검사기](kernel.md)가
  새 표기로 만든 증명도 확인합니다. 변수가 없다고 확신할 수 있는 경우에
  캐시 탐색을 건너뜁니다. 신뢰 규칙과 계산 한도는 그대로입니다.
- `jihoop help --ko run`으로 [명령 하나](compiler.md)의 사용법을 확인하세요.
  오류가 난 줄과 위치가 표시됩니다. `jihoop help --ko JH1002`로 오류 코드를
  찾아보거나 편집기와 웹에서 수정 제안을 써 보세요. 연습 중에는 잘못된
  인덱스와 배열 길이, 나누기에 사용한 값을 볼 수 있습니다. 저장할 실행 파일에
  이 검사와 소스 일부를 넣으려면 `--runtime-errors`를 사용하세요.
- 컴파일할 때 임시 메모리를 재사용하고 바뀌지 않은 명령을 반복해서 검사하는
  일을 줄였습니다. 배열 범위가 증명된 경우에는 실행할 때 검사를 생략합니다.
  일반 최적화 빌드에는 오류 표시용 소스가 들어가지 않습니다.
  [C 컴파일러](c.md)도 `open_memstream`과 `fwrite`를 지원해
  [독립 부트스트랩 변환기](https://github.com/jihoop-lang/jihoop-boot)를 빌드할 수 있습니다.

### 0.18에서 옮겨 오기

- 블록으로 쓴 함수도 마지막 값으로 반환 타입을 추론합니다. 값을 버리려면
  마지막에 `;`을 붙이거나 `-> ()`를 적으세요.
- 큰따옴표로 묶은 문자열의 목록은 `str` 배열로 추론될 수 있습니다.
  C 포인터 두 개를 담는 배열은 `[2]*u8`이라고 적으세요. 뒤쪽 문자열은
  `text[n..]`으로 얻습니다. C 포인터에 바이트 수를 더하려면 포인터
  타입을 명시하세요.
- 새 문법이나 `str`과 이름이 겹치면 바꿔 주세요. 지역 배열을 가리키는
  슬라이스를 돌려주던 함수는 이제 컴파일할 때 오류가 날 수 있습니다.
  배열 자체를 돌려주거나 호출한 쪽에서 저장 공간을 빌리세요.
  일반 포인터의 수명은 여전히 직접 관리해야 합니다.

## 0.18.1

0.18.0 릴리스 검사가 [검증된 라이브러리](../../examples/verified_library.jhp)의
이전 증명 개수를 기대해 배포 파일을 공개하기 전에 중단됐습니다.
안정 삽입 정렬에서는 두 키를 교환할 때 왼쪽 키가 더 크다는 증명이 하나
추가됩니다. `jbuild test obligations/mixed stability/linear`를 실행하면
선형 증명 500개와 힙 경로 25개를 다시 검사하고 안정 순열과 일반 순열의
증명을 비교합니다. 검증 규칙은 그대로입니다.

## 0.18.0

- 독립 검사기 `jproof`로 [큐비컬 정리를 다시 검사](kernel.md#독립적인-큐비컬-증명-재검사)할 수
  있습니다. `--cubical-proof`로 증명서를 내보내고 `--cubical-goals`로
  확인할 명제를 저장하세요. `--theorem`으로 정리 하나를 선택하고
  `--trust-summary`로 사용한 규칙을 볼 수 있습니다.
  [플레이그라운드](https://jihoop-lang.github.io/jihoop/#playground)에서도
  예제 원본의 증명서와 목표를 함께 내려받을 수 있습니다.
- 겹치는 면에 [Glue 시스템](cubical.md)을 작성하고
  [고차 귀납 타입족](hit.md)에 우주 매개변수를 쓸 수 있습니다.
  [중첩 귀납법](nested.md)은 함수 필드 안에 나타나는 재귀 값도 다룹니다.
  바인더 안에서 추론할 수 있는 우주 수준과 숨은 인자도 늘었습니다.
- [증명 전술](tactics.md)로 의존 경로를 구성하고 가설을 다시 쓰거나
  지역 보조정리로 증명을 탐색하세요. 다항식 항등식에는 `ring`, 정수의
  경우 분석에는 `omega`, 비트벡터에는 `bv_decide`를 사용할 수 있습니다.
  `grind`는 이 결과를 등식 추론과 결합합니다.
- 부호 있는 나눗셈과 재귀 호출, 슬라이스의 초기 상태와 반복 불변식을
  이용해 [정수 프로그램을 검증](symbolic.md)할 수 있습니다. 정수
  검사기는 내림으로 얻은 범위를 다시 활용합니다. 반례를 찾으면 경로의
  모든 조건에 대입해 확인한 뒤 보여 줍니다. 탐색에는
  [한도](symbolic.md#한도)가 있습니다.
- [안정 정렬 예제](../../examples/verified_agreement.jhp)로 정렬과 탐색을
  한 번에 호출한 결과와 따로 호출한 결과를 비교해 보세요. 검색 구간의
  양 끝이 같고 유효한 인덱스에서 정렬된 값과 중복 원소의 원래 위치까지
  일치함을 증명합니다.

## 0.17.0

- `jihoop lsp`로 네이티브 [언어 서버](compiler.md#언어-서버)를 실행하세요.
  저장하지 않은 문서와 가져온 파일을 검사하고 정의로 이동하거나 참조를 찾을 수
  있습니다. 커서 위치에서 타입과 증명 목표도 확인할 수 있습니다.
- 코드를 입력하는 동안 자동 완성과 함수 시그니처 안내를 받을 수 있습니다.
  심벌 검색, 문서 내 강조, 이름 변경 전 검사와 서식 정리도 지원합니다.
  검사마다 처음 발견한 컴파일 오류를 표시합니다. 이름을 바꿀 파일은 함께 열어 두세요.
- Jihoop과 Script를 한 세션에서 편집하려면
  [Jihoop Script 0.3.0](https://github.com/jihoop-lang/jihoop-script)의
  `jihoop-script lsp`를 실행하세요. `jihoop lsp`로 시작하는 경우
  `JIHOOP_SCRIPT`로 해당 런타임을 지정할 수 있습니다.

## 0.16.1

- [Git 의존성](packages.md)을 받다가 Git을 실행할 수 없으면 임시 참조 파일과
  미완성 체크아웃을 지웁니다. `git init` 뒤에 `git fetch`를 시작할 수 없는
  경우에도 기존 체크아웃, 매니페스트, 잠금 파일은 그대로 유지합니다.
  `PATH`에서 Git을 찾을 수 있게 설정한 뒤 명령을 다시 실행하세요.

## 0.16.0

- [모듈 시그니처](modules.md#모듈-시그니처)에 필요한 타입과 함수를 적고
  `implements`로 플랫폼별 드라이버를 검사할 수 있습니다.
  `module Pairs(comptime R: Reader)`처럼 모듈을 인자로 받으면
  각 인스턴스에서 선택한 구현을 직접 호출합니다.
- [레코드와 유니온의 필드](modules.md#공개할-이름-정하기)마다 `private`를
  붙일 수 있습니다. 기본값은 공개입니다. 기존 코드에서 `private`,
  `signature`, `implements`를 식별자로 쓰던 곳은 그대로 두세요.
- 일반 인자 뒤에 [컴파일 타임 콜백](language.md#타입과-함수를-인자로-전달하기)을
  여러 개 넘길 수 있습니다. 컴파일러는 모든 콜백을 이용해 타입을 추론하고
  콜백의 순서까지 구분해 생성한 코드를 재사용합니다.
- 리눅스, macOS, Windows에서 [프로세스, 경로, 시간](targets.md#네이티브-프로세스와-경로)을
  같은 API로 다룹니다. 자식 프로세스의 출력을 받거나 작업 디렉터리와
  제한 시간을 지정할 수 있습니다. 타깃 이름은 기존 약칭과 함께
  `aarch64-macos`, `x86_64-windows` 같은 전체 이름도 쓸 수 있습니다.
- 세 운영체제에서 [스레드와 터미널](targets.md#네이티브-스레드와-터미널)을
  지원합니다. 스레드 내부 상태와 저장한 터미널 설정은 비공개입니다.
  내부 필드를 읽던 코드는 `thread.joinable(&task)`와
  `terminal.RawMode`의 `active` 필드를 쓰세요. 논블로킹 파이프에서
  재시도할 수 있는 오류는 `os_retryable_io`로 확인합니다.

## 0.15.0

- [Apple Silicon Mac과 Windows x64](targets.md#macos와-windows)에서
  `jihoop`과 `jproof`를 실행할 수 있습니다.
  [전체 설치 파일](https://jihoop-lang.github.io/jihoop/#install)에
  두 도구와 라이브러리, 오프라인 설명서가 들어 있습니다.
- `--target macos`로 arm64 Mach-O를, `--target windows`로 x64 PE32+를
  교차 컴파일합니다. 컴파일러가 실행 파일을 직접 만듭니다. 운영체제별로
  가져올 코드는 같은 이름의 `.macos.jhp`, `.windows.jhp` 파일에 작성하세요.
- UTF-8 경로와 인자로 프로젝트를 만들고 Git 의존성을 받아 프로그램을
  실행할 수 있습니다. Windows에서 프로젝트를 빌드하면 `out/NAME.exe`가
  생성됩니다. `jihoop cc`의 기본 출력은 Windows에서 `a.exe`, macOS에서 `a.out`입니다.
- [C 소스 빌드](c.md)에서 `long`은 Windows에서 32비트, macOS에서 64비트입니다.
  두 플랫폼 모두 `std.ffi`로 네이티브 라이브러리와 콜백을 사용할 수 있습니다.
  ELF 오브젝트 링크, 리눅스 시스템 호출과 `--watch`는 리눅스 전용입니다.

## 0.14.2

- `jihoop cc`로 [jihoop-boot](c.md#부트스트랩-변환기-빌드하기)의 C 소스를
  수정 없이 빌드할 수 있습니다. 두 저장소를 나란히 두고
  `jbuild test cc-boot/translator`를 실행하면 시스템 C 컴파일러와
  `jihoop cc`로 각각 만든 변환기가 Jihoop 컴파일러 소스에서 생성한
  C 코드를 바이트 단위로 비교합니다.
- C 소스 빌드에서 [가변 인자 함수와 스트림](c.md#가변-인자-함수와-스트림)을
  지원합니다. `<stdarg.h>`로 승격된 스칼라 인자를 읽고 `vfprintf`나
  `vsnprintf`로 전달할 수 있습니다. 리눅스에서는 파일을 열어 원하는
  위치에서 읽고 `realpath`로 절대 경로를 구할 수 있습니다.
- 단독 C 프로그램은 1024바이트 이하의 메모리를 할당할 때 기존 공간을
  재사용합니다. 정수 변환 중 오버플로가 발생하면 `errno`를 `ERANGE`로 설정합니다.
- x86-64 리눅스에서 [두 시드를 독립적으로 검증](bootstrap.md#독립적으로-시드-비교하기)하려면
  신뢰하는 시스템 C 컴파일러로 `../jihoop-boot/verify .`를 실행하세요.
  검증 과정에서 두 시드 모두 실행하지 않습니다.

## 0.14.1

- `jihoop update NAME --local DIR`이 같은 실행에서 앞서 결정한 의존성 커밋을
  재사용합니다. 예를 들어 앱과 같은 `gui` 브랜치를 쓰는 구성 요소를 오프라인에서도
  추가할 수 있습니다. 기존 요청과 일치하는 다른 경로의
  [잠금 항목](packages.md#여러-저장소의-변경을-함께-시험하기)은 유지합니다.
- 패키지 관리자가 `PATH`에서 찾은 경로로 Git을 실행합니다. 출력을 다른 곳으로
  보내도 Git 래퍼 스크립트가 `$0`을 통해 자신의 위치를 확인할 수 있습니다.
- [`std.utf8.encode`](api.md)로 유니코드 스칼라 하나를 4바이트 버퍼에 씁니다.
  리눅스의 [`std.socket_stream`](targets.md#유닉스-소켓과-공유-메모리)은
  여러 번에 나눠 받은 메시지와 파일 디스크립터의 순서를 유지합니다. 로컬 소켓
  연결 수락, 논블로킹 파이프, 파일 위치를 바꾸지 않고 지정한 오프셋에서 읽는
  기능도 추가했습니다.
- jbuild로 소스에서 설치할 때 컴파일러 라이브러리, 오프라인 문서와
  라이선스를 함께 설치합니다.

## 0.14.0

Jihoop에서 [C 헤더를 가져오고](c.md#c-헤더-가져오기) 한 명령으로 C와
Jihoop 소스를 함께 컴파일할 수 있습니다.
[플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=c_import#playground)에서
`import "stdlib.h" as c`를 써 보거나 저장소의
[JSON 예제](../../examples/c/json/main.jhp)를 실행해 보세요.
[jsmn 1.1.0](../../examples/c/json/jsmn.h)을 수정 없이 가져와 파서의
구조체, 열거 상수와 함수를 사용해 `42`를 출력합니다.

```sh
jbuild build
out/jihoop run examples/c/json/main.jhp -- '{"answer":42}'
```

### 리눅스와 WASI용 컴파일

- `jihoop cc`로 C 프로그램을 빌드하거나 `build`, `check`, `run`, `emit-core`에
  `.c` 파일을 넘기세요. `--project`를 추가하면
  [매니페스트](../../examples/c/project.jhp)의 Jihoop 진입점을 사용합니다.
- 여러 모듈에서 헤더를 공유하고 C에서 함수 원형과 맞는 Jihoop 공개 함수를
  호출할 수 있습니다. `translate-c`로 타입 주석이 달린 재공개 목록을 저장하고
  편집할 수 있습니다. 원본 헤더도 프로젝트와 함께 보관하세요.
- `cc -E`로 전처리 결과를 확인하세요. 가변 인자 매크로, 문자열화와 토큰
  결합을 지원합니다. 기본 라이브러리는 문자열 연산, 정수 변환, 메모리 할당과
  서식 출력을 제공합니다. Jihoop에서 `printf`, `snprintf`와 `sprintf`를
  직접 호출하면 [컴파일할 때 서식과 인자를 검사](../../tests/c/print.jhp)합니다.

### 리눅스에서 링크하기

[Jihoop 함수](../../examples/c/quote.jhp)를 정적 라이브러리로 만들어
[C](../../examples/c/shop.c)에서 호출해 보세요. `Tea: 42.00`이 출력됩니다.

```sh
out/jihoop build -c -O3 examples/c/quote.jhp -o out/quote.o
out/jihoop ar rcs out/libquote.a out/quote.o
out/jihoop run examples/c/shop.c -Lout -lquote
```

내장 링커는 x86-64와 AArch64용 호환 ELF 오브젝트와 일반 아카이브를 받습니다.
`cc -c`로 C 오브젝트를 만들 수 있습니다. 두 언어의 오브젝트 모두 시스템 C
드라이버로도 링크할 수 있습니다. 네이티브 ABI 경계에서 구조체는 포인터로
넘기세요. C 지원은 실험 단계이며 [C 문법과 라이브러리의 일부](c.md#언어와-라이브러리의-범위)를
지원합니다.

## 0.13.0

`[1, 2, 2, 4]`에 정렬 순서를 지키면서 `2`를 하나 더 넣을 수 있는 가장 앞쪽
위치는 어디일까요? 새로 추가한
[`lower_bound`](../../lib/std/verified/bounds.jhp)는 첫 번째 `2` 바로 앞인
인덱스 `1`을 반환합니다. 반환한 위치보다 앞에 있는 원소는 모두 키보다 작고,
그 위치부터 끝까지의 원소는 모두 키 이상임을 계약으로 증명합니다.
[플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=lower_bound#playground)에서
`a[mid] < key`를 `a[mid] <= key`로 바꿔 어느 반복문 불변식이 깨지는지 확인해 보세요.

### 증명 재사용하기

- [슬라이스 구간](symbolic.md#슬라이스-구간-양화사)과 고정 범위에 `forall`과
  `exists`를 쓸 수 있습니다. `pub ghost`로 술어를 공유하고 단순한 카운터
  반복문에서 `infer`로 카운터의 범위와 종료 척도를 추론할 수 있습니다.
- 검증한 스칼라 함수의 [부호 있는 정수 계약](kernel.md#부호-있는-정수-계약을-정리로-사용하기)을
  정리에서 사용할 수 있습니다. `certificate(f)`는 사전조건을 만족하는 모든
  `Int64` 입력에 적용됩니다. 사전조건이 있으면 그 증명을 마지막 인자로 넘기세요.
- `--goals`, `--goal-at` 또는 [플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=proof_search#playground)의
  **목표** 버튼으로 [목표와 보조정리 후보](tactics.md#목표-확인과-보조정리-검색)를
  확인하세요. `apply?`와 `exact?`는 이미 검사한 증명서도 찾습니다.
  [등식 증명](tactics.md#등식-증명)에는 `calc`, `congr`, `simp`를 쓸 수 있습니다.

`out/jihoop check --goals examples/signed_certificate.jhp`를 실행해
`successor` 정리의 증명에서 `next`의 계약을 어떻게 쓰는지 확인해 보세요.

### 증명 독립적으로 검사하기

저장소 루트에서 탐색 함수와 이 함수를 호출하는 두 함수를 함께 검사하세요.

```sh
jbuild build jproof
out/jihoop check --vc-core out/bounds.jvir examples/verified_lower_bound.jhp
out/jihoop check --vc-proof out/bounds.jvc examples/verified_lower_bound.jhp
out/jproof out/bounds.jvc out/bounds.jvir
```

`jproof`는 최적화 전 [Core에서 검증 조건을 재구성](separation.md#core에서-검증-조건-재구성하기)합니다.
증명 검사를 통과하고 프로그램이 `.jvir`와 일치하면 `matched expected Core`가
표시됩니다. 다른 사람이 보낸 증명을 검사할 때는 신뢰할 수 있는 소스에서
같은 타깃으로 `.jvir`를 직접 생성하세요. 소스에서 Core로 변환하는 과정과
생성된 기계어는 검사 범위 밖입니다.

### 0.12.0에서 올리기

[설치 프로그램](https://jihoop-lang.github.io/jihoop/#install)으로 컴파일러,
`jproof`, 라이브러리와 설명서를 함께 업데이트하세요. 이전 검증기는 `.jvc`
파일과 일부 `--proof` 파일의 새 [내림 기록](separation.md#증명서와-신뢰-범위)을
읽을 수 없습니다. 산술과 힙 증거를 내보낼 때는 계속 `--proof`를 쓸 수 있습니다.
`--vc-proof`는 `-O3`나 증분 세션 없이 별도로 실행하세요.

## 0.12.0

이제 정렬된 모든 `i64` 슬라이스에서 이진 탐색이 끝나고, 키가 있으면 일치하는
위치를, 없으면 `-1`을 반환함을 검증할 수 있습니다. 빈 슬라이스와 중복 키도
포함합니다. [브라우저에서 반복문을 바꿔 보세요](https://jihoop-lang.github.io/jihoop/?example=binary_search#playground).
`lo = mid + 1`을 `lo = mid`로 바꾸면 원소가 하나 남았을 때 탐색 구간이
그대로일 수 있습니다. 검사기는 반복문의 종료 척도가 줄지 않는다고 알려 줍니다.

### 무엇을 검사할 수 있나요

- `verified fn`으로 [유한 명세](kernel.md)를 구현하거나 `requires`와
  `ensures`로 계약을 직접 적습니다. [정수 검사기](symbolic.md)는 분기를
  따라가며 부호 있는 정수의 범위와 반복문 불변식, 종료성을 확인합니다.
  `check --explain`은 증명 결과나 실패한 경로를 보여 줍니다. 구체적인
  반례를 확인할 수 있으면 그 입력값도 표시합니다.
- [슬라이스](language.md#슬라이스)는 저장 공간을 빌리고 길이를 함께 보관합니다.
  반열린 구간은 `xs[lo..hi]`, 읽기 전용은 `[]T`, 쓰기 가능은 `[var]T`로
  씁니다. [이진 탐색](memory.md#슬라이스의-이진-탐색)은 임의의 한 위치를
  기준으로 모든 일치 항목이 탐색 범위에 남음을 증명합니다.
  [벤치마크](benchmarks.md)에서 검증 주석 유무에 따른 최적화 결과를 비교합니다.
- [메모리 계약](heap.md)으로 버퍼 내용, 셀 접근 권한, 할당과 해제를 검사합니다.
  [구조적 검증](structural.md)으로 리스트 뒤집기, 탐색 트리 갱신과 삽입 정렬을
  다룹니다. 함수형 AVL 트리와 2–3 트리의 삽입 법칙은 임의 높이에서 커널이
  검사합니다. 실제 가변 트리의 삽입 전체와 대조한 범위는 입력 노드 8개까지입니다.
- `--proof`로 산술과 힙 증명 자료를 내보내고 `jproof`로 독립적으로 재검사합니다.
  [`--pcc` 백엔드](pcc.md)는 분기, 보조 함수 호출, 배열과 슬라이스를 포함하는
  제한된 프로그램을 검사하고 리눅스 ELF 또는 WASI 파일에 증명 자료를 담습니다.
- [표준 라이브러리](api.md#슬라이스와-컬렉션)에 `std.slice`, `std.vec`,
  `std.string`, `std.sort`, `std.hashmap`이 추가됐습니다.
  [`jihoop fmt`](compiler.md#소스-서식-정리)로 정리한 소스를 출력하고
  `--check`로 서식을 검사합니다. 리눅스에서는 `--write`로 파일을 갱신할 수 있습니다.

### 0.11.0에서 올리기

컴파일러와 라이브러리, 설명서를 함께 업데이트하세요.
[웹사이트 배포본](https://jihoop-lang.github.io/jihoop/#install)에는 `jproof`가
들어 있습니다. GitHub 릴리스에는 독립 실행 컴파일러와 체크섬이 올라갑니다.
새 내장 함수 `slice_from`과 충돌하는 이름을 바꾸세요. 슬라이스를 쓰는 동안
원본 저장 공간을 유지하고 포인터로 만들 때는 유효한 할당 범위를 전달하세요.
일반 호출자는 입력 정렬 같은 전제 조건을 직접 보장해야 합니다. 산술 증명서는
기록된 산술 조건을 검증하며 프로그램을 기호로 해석하는 과정은 검사기에 의존합니다.

저장소 루트에서 다음 명령으로 라이브러리와 호출자를 함께 검사할 수 있습니다.

```sh
jbuild build jproof
out/jihoop check --explain --proof out/search.jpc examples/verified_search.jhp
out/jproof out/search.jpc
out/jihoop run -O3 examples/verified_search.jhp
```

## 0.11.0

- [숫자 타입](language.md#스칼라와-연산자)에 `i8`, `i16`, `i32`, `u64`,
  `f32`와 `f64`가 추가됐습니다. 제곱근은 `float_sqrt`로 계산하고
  10진수 출력에는 `std.number`를 씁니다.
- [고정 길이 배열과 유니온](language.md#고정-길이-배열과-유니온)으로
  인라인 버퍼와 겹치는 필드를 표현합니다. 배열은 인덱스 범위를 검사합니다.
- [타입을 지정한 함수 포인터와 명시적 SIMD](language.md#함수-포인터와-simd)를
  세 타깃 모두에서 쓸 수 있습니다. `jihoop run examples/samples.jhp`로 실행해 보세요.
- [리눅스 C 호출](targets.md#리눅스에서-c-호출하기)에서 `cfn`으로 여러 스칼라
  타입의 인자와 부동소수점 반환값을 함께 다룹니다. 타입을 지정한 변수에 함수를
  연결할 때는 `std.ffi.bind`, Jihoop 콜백을 건넬 때는 `c_callback`을 씁니다.
  레코드는 포인터로 넘깁니다. 기존 `c_call`도 사용할 수 있습니다.
- [라이브러리 함수](api.md#숫자-바이트와-네이티브-코드)로 파일 크기를 제한해
  읽고 UTF-8을 해석하며 환경 변수를 조회할 수 있습니다. 파일 디스크립터 전달과
  공유 파일 매핑도 지원합니다.

컴파일러와 라이브러리, 설명서를 함께 업데이트하세요. 새 스칼라와 벡터 타입,
`float_sqrt`, `c_callback`과 겹치는 선언은 이름을 바꾸세요. 정수 리터럴의 기본
타입은 `i64`, 소수의 기본 타입은 `f64`입니다. 벡터 산술을 쓰는 Wasm 프로그램에는
SIMD를 지원하는 런타임이 필요합니다.

## 0.10.0

[리눅스에서 C 호출하기](targets.md#리눅스에서-c-호출하기)에서 `std.ffi`와
`c_call`로 공유 라이브러리를 사용하는 방법을 설명합니다. `u16`, `u32`와
`offset_of`로 C 필드 배치를 확인하세요. 로더를 쓰지 않는 프로그램은 계속
정적으로 빌드됩니다. 새 내장 이름이나 `c_loader`와 겹치는 선언은 이름을
바꾸세요. 레코드 리터럴은 각 필드를 이름으로 한 번씩 초기화합니다.

`.jhp` 프로그램과 커널 증명은 `jihoop`으로 검사합니다. `.jhps` 파일과 REPL에는
[Jihoop Script](https://github.com/jihoop-lang/jihoop-script)의 `jihoop-script` 명령을 사용하세요.
[libmath](https://jihoop-lang.github.io/libmath/docs/ko/math/)를 사용하는 프로젝트에는 다음과 같이 의존성을 추가하세요.
기존 `@libmath/` 가져오기 경로를 그대로 쓸 수 있습니다.

```sh
jihoop add libmath git https://github.com/jihoop-lang/libmath.git branch main
jihoop fetch
```

## 0.9.0

- [매개변수화된 모듈](modules.md#매개변수화된-모듈)로 여러 구조에서 정의와
  증명을 공유할 수 있습니다. [군 예제](https://github.com/jihoop-lang/libmath/blob/main/examples/modules/groups.jhp)는
  임의의 군에 대해 법칙을 한 번 증명하고 정수와 비트에 각각 적용합니다.
  매개변수화된 모듈에는 `def`, `theorem`, `opaque`를 선언할 수 있습니다.
  일반 모듈에는 런타임 함수와 중첩 모듈도 넣을 수 있습니다.
- [모듈을 가져올 때](modules.md) 점으로 경로를 쓰거나 여러 경로를 묶고,
  모듈 별칭을 다시 공개할 수 있습니다. `import std`로 `std.io.println`을
  호출하거나 블록 안에서 `open std.io { println }`으로 `println`만 가져오세요.
- [검사 세션](compiler.md#검사-세션)은 검사한 모듈을 메모리에 보관합니다.
  리눅스에서 `jihoop check --watch main.jhp`를 실행하면 저장할 때마다 다시
  검사하고 오류가 발생해도 다음 수정을 기다립니다. `--incremental`을 쓸 때는
  표준 입력으로 줄바꿈을 보내 다시 검사합니다. WASI에서는 첫 오류가 발생하면
  세션이 끝납니다.
- [리눅스 스레드와 터미널](targets.md#네이티브-스레드와-터미널)에서 보호 페이지가
  있는 스택을 쓰는 작업 스레드, 획득·해제 원자 연산, 터미널 원시 모드를
  지원합니다. `std.thread`, `std.atomic`, `std.terminal`을 각각 가져오세요.
  `import std`는 모든 타깃에서 쓰는 모듈만 공개합니다.

### 0.8에서 옮기기

기존 파일 경로를 그대로 쓸 수 있습니다. 예를 들어 `import "@std/io.jhp" as io`와
`import std.io`는 같은 모듈을 가져옵니다. 사용자가 `import mylib`로 패키지를
가져오게 하려면 `mylib` 루트에 `mod.jhp`를 만들고 `pub import`로 인터페이스를
공개하세요. `std`, `libmath`, `libjihoop`의 새 진입점을 쓰려면 컴파일러와
[설치된 라이브러리](packages.md#설치된-라이브러리)를 함께 업데이트하세요.

## 0.8.0

- [모듈](modules.md)마다 이름 공간이 생겼습니다. 선언과 가져온 이름은
  기본적으로 비공개입니다. `pub`으로 공개하고 `pub import`로 다시
  공개합니다. 모듈에 별칭을 붙이거나, 필요한 이름만 고르거나, `*`로
  공개 이름 전체를 가져올 수 있습니다. 어떤 경로로 가져와도 같은 타입과
  증명은 원래 선언을 가리킵니다.
- [설치된 라이브러리](packages.md#설치된-라이브러리)마다 경로가 나뉩니다.
  `JIHOOP_LIB`는 `std/`, `libmath/`, `libjihoop/`의 상위 디렉터리를
  가리킵니다. 프로젝트에서 의존성을 선언해 다른 버전의 `libmath`를 쓸 수
  있습니다. [라이브러리 레퍼런스](api.md)는 공개한 선언을 보여 줍니다.
- [초한기수](https://jihoop-lang.github.io/libmath/docs/ko/cardinal/)에서 가산성, 하르톡스 구성, 알레프와 베트,
  반복 극한을 다룹니다. 두 언어의 설명서에 검색 가능한 도식과 실행 예제를
  실었습니다.

### 0.7에서 옮기기

| 기존 코드 | 0.8 코드 |
| --- | --- |
| `include "@std/io.jhp"` | `import "@std/io.jhp" { println }` |
| `include "@std/libjihoop.jhp"` | 이식 가능한 코드에서는 `import "@std/prelude.jhp" *` |
| `include "@std/math/algebra/group.jhp"` | `import "@libmath/algebra/group.jhp" { Group, mul, unit }` |
| `include "@std/libjihoop/linux.jhp"` | `import "@libjihoop/linux.jhp" as linux` |
| `include "@std/platform.jhp"` | `import "@libjihoop/platform.jhp" as os` |

별칭을 붙였다면 `os.os_write`처럼 호출합니다. 간접 의존성을 통해 쓰던 이름은
직접 가져오세요. 라이브러리 외부에서 쓸 선언에 `pub`을 붙이고, `pub`이나
`import`라는 식별자는 이름을 바꾸세요. `include`는
[아키텍처별 어셈블리 예제](../../examples/native/start.jhp)처럼 한 모듈의
비공개 구현을 나눌 때 씁니다. 프로그램 진입점은 루트 모듈에서 정합니다.

## 0.7.0

- 리눅스에서는 [libjihoop](../../lib/README.md)이 기본 `_start`를 제공합니다.
  `main`을 호출하고 그 결과를 `exit`에 전달합니다. 시작 과정을 직접 제어하려면
  [`_start`를 정의](targets.md#리눅스-프로세스-진입점)하고 `exit(status)`로
  종료하세요. `_start`가 반환하면 트랩이 발생합니다. WebAssembly에서는 계속
  `main`과 WASI를 씁니다.
- x86-64와 AArch64에서 [인라인 어셈블리](language.md#인라인-어셈블리)로
  입력 레지스터와 명령어를 지정하고 결과 레지스터를 선택할 수 있습니다.
  [네이티브 예제](../../examples/native/start.jhp)는 두 아키텍처에서 초기 스택을
  읽고 `asm` 블록을 실행합니다. 기존 `syscall(number, ...)` 구문도 libjihoop을
  사용합니다. 백틱으로 감싼 원시 문자열은 여러 줄에 걸쳐 쓸 수 있습니다.
- **기존 코드 이전** 시 `asm`이라는 식별자와 일반 함수로 쓰던 `_start`의 이름을
  바꾸세요. 최상위에 있던 수학 모듈 72개의 경로도 [주제별 경로](https://jihoop-lang.github.io/libmath/docs/ko/math/)로
  바꿔야 합니다. 예를 들어 `@std/group.jhp`는 `@std/math/algebra/group.jhp`로
  옮겼습니다.
- 큐비컬 검사기가 정교화한 증명을 다시 검사합니다. 수학 라이브러리에서
  [스킴과 사상](https://jihoop-lang.github.io/libmath/docs/ko/geometry/), [유도 아핀](https://jihoop-lang.github.io/libmath/docs/ko/derived/)을 다룹니다.
  [한국어와 영어 설명서](https://jihoop-lang.github.io/jihoop/docs/ko/)에서
  예제를 직접 실행할 수 있습니다.
- [벤치마크](benchmarks.md)에서 17개 작업을 GCC와 비교하고 컴파일 시간,
  프로세스 시작 시간과 최적화 수준별 리눅스 호출 비용을 측정했습니다.
  [원본 표본](../../bench/results/0.7.0/)에는 측정한 바이너리의 체크섬도 있습니다.

## 0.6.0

- `-O3`는 상수 접기 후 분기를 추적해 도달할 수 없는 명령어를 제거합니다. 실행되지
  않는 경로에서만 사용하는 호출, 문자열과 WASI 가져오기도 실행 파일에서
  사라집니다. 도달 가능한 나눗셈과 나머지 연산은 여전히 0으로 나누거나 부호 있는
  오버플로가 나면 트랩을 일으킵니다.
- [AArch64](optimization.md#aarch64-코드-생성)는 스칼라에 레지스터를 할당하고
  함수가 실제로 쓰는 보존 레지스터만 저장하며 비교와 분기를 결합합니다.
  [WebAssembly](optimization.md#webassembly-코드-생성)는 i64 지역 변수를
  재사용하고 프레임이 없는 함수에서 스택 갱신을 생략합니다. 측정값은
  [크기 비교](optimization.md#코드-크기)를 참고하세요.
- [생성자 추론](language.md#값-또는-오류-반환하기)은 콜백과 결과 타입 표기를
  사용해 빠진 타입 인자를 채웁니다. 예를 들어 `None |> map(even)`에서 `even`의
  입력 타입을 추론할 수 있습니다. 직접 호출과 파이프라인 모두 여전히 페이로드
  타입을 먼저 추론합니다.
- 진단의 캐럿 위치를 계산할 때 한글처럼 폭이 넓은 문자와 흔한 결합 문자를
  고려합니다. 헤더의 열 번호는 그대로 1부터 시작하는 바이트 단위입니다.

## 0.5.0

- 함수, 레코드와 합 타입에서
  [여러 타입 매개변수](language.md#타입과-함수를-인자로-전달하기)를 쓸 수
  있습니다. 기존의 단일 매개변수 코드도 그대로 동작합니다. `emit-core`는 추론한
  타입 인자를 모두 표시합니다.
- [Option.map](../../lib/std/option.jhp)이 원소 타입을 바꾸는 콜백을 받습니다. 새
  [Result 라이브러리](language.md#값-또는-오류-반환하기)에는 성공한 연산을 이어
  가거나 오류를 변환하는 기능이 있습니다.
- [컴파일 타임 실행](language.md#컴파일-타임-실행)에서 레코드 필드를 읽고 수정할
  수 있습니다. 포인터 역참조, 시스템 호출과 포인터가 든 결과는 여전히 지원하지
  않습니다.

## 0.4.1

- 파이프라인과 이에 대응하는 직접 호출이 입력에 같은 문맥을 사용합니다. 이전에는
  결과를 `Option(u8)`처럼 적으면 직접 호출에서 `i64`로 추론할 첫 인자 `Some(42)`가
  별도 경고 없이 `u8`로 특수화될 수 있었습니다. 이 조합을 사용한 프로그램은 다시
  빌드하세요. 바이트를 요청하려면 `Option(u8).Some(42)`로 명시합니다.
- [라이브러리 검사](compiler.md#드라이버)에서 일반 함수로 구성된 파일에
  `jihoop check --lib`를 쓸 수 있습니다. 실행 파일을 빌드하려면 여전히 `main`이
  필요합니다.
- 진단에 소스 발췌와 캐럿이 표시됩니다. 결과 타입이 다르면 해당 식을, 컴파일
  타임에 나눗셈이 실패하면 연산자를 가리킵니다.
- 일반 호출과 마찬가지로 생성자 인자와 페이로드 패턴도 줄바꿈으로 구분하거나 끝에
  쉼표를 붙일 수 있습니다.
