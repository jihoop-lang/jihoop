# jihoop 문서

터미널에서 `jihoop learn --ko`를 실행하면 한 줄씩 고쳐 보는 실습이
시작됩니다. 브라우저에서 바로 [첫 프로그램과 증명](start.md)을 열어
신호등의 규칙을 확인해 봐도 좋아요.

`jihoop doc --ko`는 목차를 보여 주고 `jihoop doc --ko start`는 첫 수업을 엽니다.
`jihoop search --ko 검색어`로 [문서를 검색](compiler.md#터미널에서-문서-읽기)할 수 있습니다.

```sh
jihoop doc --ko start
jihoop search --ko 커널
jihoop doc --ko "증명 전술"
```

영문 문서는 `--ko`를 빼고 읽으세요. 이전에 `JIHOOP_DOCS`로 한국어 문서
위치를 지정했다면 `unset JIHOOP_DOCS`로 기본 설정을 복원할 수 있습니다.
예제는 설치한
`@std`, `@libjihoop` 라이브러리를 사용합니다. `./bootstrap/stage1`이나 `out/jihoop`으로
시작하는 명령은 저장소를 내려받은 디렉터리에서 실행하세요.

## 첫걸음

- [첫 프로그램과 증명](start.md)에서 신호등이 어느 색에서 출발하든 규칙을 지키는지 검사합니다.
- [메모리 관리와 증명 범위](safety.md)에서 메모리를 직접 관리하고 모듈이나 파일 전체의 증명을 요구하는 방법을 살펴봅니다.
- [언어 가이드](language.md)에서 숫자 타입, 고정 배열, 유니온,
  함수 포인터, SIMD, 패턴과 컴파일 타임 실행을 익힙니다.
- [모듈과 공개 범위](modules.md)에서 묶음 가져오기, 이름 공간, 지역 `open`, 시그니처, 매개변수화된 모듈과 비공개 필드를 다룹니다.
- [프로젝트 선언](project.md)에서 `std.package`로 `project.jhp`를 작성합니다.
- [프로젝트와 패키지](packages.md)에서 로컬 및 Git 의존성, `@std`, 잠금 파일과 오프라인 빌드를 다룹니다.
- [스크립트](script.md)에서 파일을 실행하고 입력을 읽고 인자를 전달합니다.
- [빌드와 CI](tasks.md)에서 Jihoop으로 반복할 작업을 정의합니다.
- [Jihoop 프로그램 테스트하기](testing.md)에서 테스트를 작성하고 목록에서 골라 실행합니다.
- [프로그램 설치와 배포 준비](tools.md)에서 소스로 명령을 빌드하고 실행에 필요한 파일을 설치합니다.

## 자주 쓰는 명령

아래 명령은 이 소스로 빌드한 컴파일러 기준입니다. `jihoop repl`에서 `:save`로 저장한 선언은
같은 디렉터리에서 새 세션을 열어 `:load`로 불러오세요.
테스트 예제의 `math`는 프로젝트에 있는 그룹 이름으로 바꾸세요.

| 작업 | 명령 |
| --- | --- |
| [서식 변경 미리 보기](compiler.md#소스-서식-정리) | `jihoop fmt --diff main.jhp` |
| [선언을 파일에 저장하고 다시 읽기](compiler.md#대화형-입력) | `:save squares.jhp`, `:load squares.jhp` |
| [편집기에서 언어 서버 실행하기](compiler.md#언어-서버) | `jihoop lsp --stdio` |
| [검사 결과를 JSON Lines로 읽기](compiler.md#ci에서-검사-결과-읽기) | `jihoop check --diagnostics-json main.jhp` |
| [math 그룹 결과를 새 파일에 저장하기](testing.md#테스트-결과-저장하기) | `jihoop test --offline --report-json results.json math` |
| [테스트를 둘로 나눠 첫 번째 목록 보기](testing.md#여러-ci-작업에-테스트-나누기) | `jihoop test --list --shard 1/2` |
| [작업별 보고서 합치기](testing.md#작업별-보고서-합치기) | `jihoop test --merge-reports part-1.json part-2.json` |
| [저장한 결과에서 실패한 테스트만 다시 실행하기](testing.md#실패한-테스트-다시-실행하기) | `jihoop test --offline --failed-from results.json` |
| [직접 및 간접 의존성 살펴보기](packages.md#오프라인에서-의존성-그래프-확인하기) | `jihoop deps --tree` |
| [로컬 의존성 캐시 확인하기](packages.md#오프라인에서-캐시-확인하기) | `jihoop deps --cache` |
| [잠금 파일을 바꾸지 않고 의존성 받기](packages.md#ci에서-잠금-파일-확인하기) | `jihoop fetch --locked` |
| [리눅스에서 디버그 정보를 넣어 빌드하기](compiler.md#리눅스-실행-파일-디버깅) | `jihoop build -g main.jhp -o demo` |
| [WASI 모듈에 디버그 정보를 넣어 빌드하기](compiler.md#wasi-모듈-디버깅) | `jihoop build -g --target wasm32-wasi main.jhp -o demo.wasm` |

## jihoop 커널

- [콜백에서 증명 재사용까지](verified-workflows.md)에서 슬라이스 순회와 이진 탐색이 같은 결과를 낸다는 증명을 작성하고 독립적으로 검사합니다.
- [jihoop 커널 문법](kernel.md)에서 선언, 의존쌍, 경로와 프로그램 안의 증명을 다룹니다.
- [정수 프로그램의 기호 검증](symbolic.md)에서 고정 폭 비트벡터, 부호 있는 정수 산술, 계약, 반복문 불변식과 종료성 증명을 다룹니다.
- [배열과 메모리 검증](memory.md)에서 정렬, 이진 탐색, 포인터 소유권과 분리 논리를 다룹니다.
- [메모리 귀납 증명](heap.md)에서 임의 길이 버퍼, 동적 할당과 해제, 리스트와 트리의 재귀 술어를 다룹니다.
- [구조적 증명](structural.md)에서 재귀 술어 정의, 리스트 반전, 탐색 트리 갱신, 삽입 정렬과 커널 재검사를 다룹니다.
- [분리 논리와 독립 검증기](separation.md)에서 증명 언어, 증명서 형식과 검증된 표준 자료구조를 다룹니다.
- [증명을 내장한 실행 파일](pcc.md)에서 Core 재검사와 자료구조의 유한 모델 검사를 다룹니다.
- [큐비컬 프로그램과 증명](cubical.md)에서 의존 타입,
  [우주 매개변수](cubical.md#우주-매개변수), 경로, 동치, 계산 가능한 유니밸런스와
  네이티브 코드의 관계를 살펴봅니다.
- [증명 전술](tactics.md)에서는 `by` 블록, 하위 목표, 유한한 경우 분석, 귀납법과
  경로를 따른 다시 쓰기를 설명합니다.
- [고차 귀납 타입](hit.md)에서는 점과 경로 생성자, 경계 조건과 귀납법을 익힙니다.
- [함자 법칙](functors.md)에서는 항등과 합성 법칙을 검사하고 선택적 값, 리스트와 중첩된 데이터에 하나의 증명을 재사용합니다.
- [상호 귀납과 인덱스가 있는 타입족](families.md)에서는 동시 귀납법과 길이를 추적하는 벡터를 다룹니다.
- [W 타입과 가지가 있는 트리](w-types.md)에서는 가지마다 귀납 가설을 얻고 접기의 유일성을 증명합니다.
- [중첩 재귀](nested.md)에서는 사용자가 정의한 컨테이너에 자식을 담는 트리를 접습니다.
- [귀납적 귀납 타입](inductive.md)에서는 문맥과 문맥에 의존하는 항을 함께 정의합니다.

[libmath 수학 라이브러리 문서](https://jihoop-lang.github.io/libmath/docs/ko/)는 해당 프로젝트에서 관리합니다.

## 컴파일러와 도구

- [라이브러리 레퍼런스](api.md)에서 모듈의 의존성, 선언과 소스 위치를 찾습니다.
- [정규식](regex.md)에서 유니코드 검색, 캡처 템플릿, 스트리밍과 토큰 나누기를 다룹니다.
- [전방·후방 탐색](regex-lookaround.md)에서 일치 결과 앞뒤의 문맥을 검사합니다.
- [정적 패턴](regex-static.md)에서 빌드할 때 리터럴과 구조체 필드를 검사합니다.
- [타입이 있는 캡처](regex-extract.md)에서 이름 그룹을 구조체로 변환합니다.
- [정규화 검색](regex-nfc.md)에서 유니코드 표기가 달라도 원본 바이트 위치를 유지하는 방법을 설명합니다.
- [정규식 비교](regex-analysis.md)에서 최단 반례를 찾고 증명서를 재검사하는 방법을 설명합니다.
- [컴파일러와 명령줄](compiler.md)에서는 드라이버, 중간 명령어와 tinyasm 백엔드를 설명합니다.
- [C 컴파일](c.md)에서는 헤더 가져오기, 두 언어 사이의 양방향 호출과 정적 라이브러리를 다룹니다.
- [타깃과 교차 컴파일](targets.md)에서는 리눅스, Jihoox, macOS, Windows, x86-64 UEFI, WASI와 호스트 간 테스트를 다룹니다.
- [최적화](optimization.md)에서는 공통 최적화, 타깃별 코드 생성과 코드 크기를 살펴봅니다.
- [벤치마크](benchmarks.md)에서 컴파일러 검사 시간과 검증 비용, GCC와의 실행 시간 비교를 확인할 수 있습니다.
- [부트스트랩과 테스트](bootstrap.md)에서는 저장소에 포함된 리눅스 시드로
  네이티브 컴파일러를 다시 빌드하고 검증합니다.
- [릴리스 노트](releases.md)에서는 0.4.0 이후의 변경 사항을 정리합니다.

## 읽어 볼 프로그램

| 소스 | 살펴볼 내용 |
| --- | --- |
| [hello.jhp](../../examples/hello.jhp) | 명령줄 인자와 바이트 문자열 |
| [c_import.jhp](../../examples/c_import.jhp) | C의 `strtol`로 16진수를 읽고 뒤에 남은 문자열 보관하기 |
| [shop.c](../../examples/c/shop.c) | C 구조체와 콜백을 Jihoop 함수로 넘기기 |
| [modules](../../examples/modules/main.jhp) | 단위가 다른 두 모듈의 `bytes` 함수 함께 쓰기 |
| [reader](../../examples/modules/reader.jhp) | 커서 타입이 서로 다른 두 모듈에 같은 알고리즘 적용하기 |
| [callbacks](../../examples/callbacks.jhp) | `Result`의 성공과 실패를 처리할 함수 각각 지정하기 |
| [switch](../../examples/modules/switch.jhp) | 색과 불 값에 같은 모듈 적용하기 |
| [kernel.jhp](../../examples/kernel.jhp) | 계산 결과와 그 결과에 대한 증명을 의존쌍으로 묶기 |
| [packages](../../examples/packages/project.jhp) | 로컬 라이브러리와 `@std`를 사용하는 앱 |
| [tree.jhp](../../examples/tree.jhp) | 스택에 직접 저장하는 재귀 합 타입 |
| [choice.jhp](../../examples/choice.jhp) | 컴파일 타임과 런타임에 같은 함수 실행 |
| [fibonacci.jhp](../../examples/fibonacci.jhp) | 상수 초기화 식에서의 재귀 |
| [option.jhp](../../examples/option.jhp) | 타입이 있는 파이프라인과 컴파일 타임 콜백 |
| [result.jhp](../../examples/result.jhp) | 결과 타입이 다른 함수들을 오류와 함께 연결하기 |
| [univalence.jhp](../../examples/univalence.jhp) | 런타임 표현이 다른 두 타입 사이의 운반 |
| [tactics.jhp](../../examples/tactics.jhp) | 신호등의 색이 세 번 뒤에 되돌아온다는 증명 |
| [compiler/main.jhp](../../compiler/main.jhp) | 완전한 자체 호스팅 프로그램 |
