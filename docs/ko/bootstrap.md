# 부트스트랩과 테스트

x86-64나 AArch64 리눅스라면 내려받은 저장소의 최상위 디렉터리에서
두 줄만 실행해 보세요.

```sh
./bootstrap/stage1
out/jihoop learn --ko
```

첫 명령은 저장소에 포함된 컴파일러로 `out/jihoop`을 오프라인에서 만듭니다.
POSIX 셸과 일반적인 리눅스 유틸리티, gzip과 SHA-256을 사용합니다.
두 번째 명령은 터미널에서 한국어 실습 여섯 단계를 시작합니다.

## 네이티브 작업 실행하기

컴파일러가 이 저장소의 [빌드 대상](../../build.jhp),
[테스트 그룹](../../tests/main.jhp), [CI 작업](../../ci.jhp)을 직접 실행합니다.

```sh
out/jihoop build --list
out/jihoop build jproof --offline
out/jihoop test --show images/linux
out/jihoop test images/linux --offline
out/jihoop -C testing/terminal fetch
out/jihoop ci --offline
```

마지막 명령은 컴파일러와 증명 검사기의 소스를 확인하고 두 최적화 단계에서
네이티브 테스트를 실행한 뒤 로컬 패키지 예제의 CI까지 실행합니다. 리눅스에서
교차 빌드하는 작업은 `file`과 `objdump`가 있는 환경에서
`out/jihoop ci desktop --offline -O3`를 사용합니다. 이어서
`out/jihoop ci artifacts --offline`으로 macOS 배포 파일과 Windows 빌드 입력을
준비합니다. Windows에서는 컴파일러를 배치하고 MSVC로 테스트용 라이브러리를
만든 뒤 `jihoop ci windows --offline`을 실행합니다. 이 작업은 실행 파일 두 개를
다시 빌드해 바이트 단위로 비교하고 증명을 확인한 뒤 네이티브 테스트를 실행합니다.

`ci artifacts`는 GNU tar가 있는 환경에서 저장소를 새로 복제한 뒤 실행하세요.
두 압축 파일 모두 수정 시각과 소유자를 고정합니다. `out/native`에서는 필요한
실행 파일만 가져오며 하위 경로의 `.git`, `.jihoop`, `out` 디렉터리는 제외합니다.
소스와 문서 폴더에 따로 둔 다른 파일은 Git이 추적하지 않아도 포함될 수 있습니다.

[터미널 세션 테스트](../../testing/terminal/project.jhp)는 `jihoop-lang/tui`의
`main` 브랜치를 따릅니다. 작업 폴더마다 `testing/terminal/.jihoop`에 따로
저장합니다. `tui has no cached Git reference`가 나오면 Git과 네트워크를
사용할 수 있는 환경에서 저장소 루트로 이동하세요. `out/jihoop -C testing/terminal fetch`를
실행한 뒤 `out/jihoop ci --offline`을 다시 실행하세요.
컴파일러와 증명 검사기 자체는 외부 패키지 없이 빌드됩니다.

## 오프라인 빌드

```sh
./bootstrap/stage1
out/jihoop --version
out/jihoop check compiler/main.jhp
out/jihoop run examples/hello.jhp -- world
```

[첫 빌드](../../bootstrap/stage1)는 비공개 임시 디렉터리에서 진행합니다.
스크립트는 [체크섬](../../bootstrap/SHA256SUMS)을 확인하고 함께 제공된
호스트 컴파일러의 압축을 푼 뒤 이를 사용해 [main.jhp](../../compiler/main.jhp)를
컴파일합니다. 결과는 `out/jihoop`에 놓습니다. 입력은 모두 이 저장소의 파일입니다.
[컴파일러 매니페스트](../../project.jhp)에는
의존성이 없습니다. 다른 프로젝트 안에 내려받아도 상위 프로젝트의 패키지를
불러오지 않습니다. 모든 단계는 `--offline`으로 빌드합니다.

## 컴파일러 재현하기

평소에는 일반 빌드와 변경한 부분의 테스트만 실행하세요.
태그를 붙이기 전에 릴리스 브랜치에서
[Test jihoop](https://github.com/jihoop-lang/jihoop/actions/workflows/test.yml)의
`verify_release`를 선택해 실행하면 공개하지 않고도 리눅스 시드를 재현하고
배포 파일 다섯 개를 검증할 수 있습니다.

`bootstrap/VERSION`과 일치하는 `vX.Y.Z` 태그를 푸시하면
[릴리스 CI](https://github.com/jihoop-lang/jihoop/actions/workflows/release.yml)가
기본 테스트를 실행하고 리눅스에서 macOS와 Windows용 컴파일러와 증명 검사기를
최적화해 교차 빌드합니다. 리눅스에서 Apple Silicon 실행 파일과 서명에 들어 있는
페이지별 해시를 검사합니다. Windows에서는 두 도구를 다시 빌드해 리눅스에서
교차 빌드한 결과와 바이트 단위로 비교합니다.
이후 리눅스 시드 두 개를 재현하고 태그가 가리키는 커밋을 패키징하면서
2단계와 3단계 결과를 비교합니다. 배포 파일을 별도로 검증한 뒤 컴파일러
다섯 개와 `SHA256SUMS`를 GitHub Release에 공개합니다.
아래 명령은 실패 원인을 로컬에서 조사할 때 사용할 수 있습니다.

```sh
./bootstrap/compare
cmp out/jihoop out/stage3
sha256sum out/stage1 out/jihoop out/stage3
```

세 빌드 모두 같은 `.jhp` 소스를 호스트용으로 컴파일합니다.

| 단계 | 빌드에 사용한 컴파일러 | 비교 통과 후 출력 |
| --- | --- | --- |
| 0 | 로컬에서 검증하고 압축을 푼 시드 | 임시 파일 |
| 1 | 0단계 | `out/stage1` |
| 2 | 1단계 | `out/jihoop` |
| 3 | 2단계 | `out/stage3` |

드라이버는 결과를 내놓기 전에 2단계와 3단계의 모든 바이트를 비교합니다. 시작
명령어, 리터럴 데이터, 기계어와 ELF 헤더가 모두 포함됩니다. 각 단계는 새 컴파일러
프로세스를 사용하며 외부 어셈블러나 링커를 호출하지 않습니다. 비교에 성공하면 이
입력들에 대한 재현성을 확인할 수 있습니다. 모든 프로그램의 정확성이나 출발한 실행
파일의 출처까지 보장하지는 않습니다.

## 리눅스 시드 검증하기

Git, tar와 로컬 Git 이력이 있는 x86-64 또는 AArch64 리눅스에서
`./bootstrap/verify`를 실행하세요. [검증 스크립트](../../bootstrap/verify)는
[3c5d1be](https://github.com/jihoop-lang/jihoop/commit/3c5d1be5b66904205461963561d672771f597ab7)에서
프로젝트 선언, 컴파일러와 라이브러리, 증명 소스와 부트스트랩 파일을 꺼낸 뒤 그 안에서
[비교 스크립트](../../bootstrap/compare)를 실행합니다. 이 커밋에는
0.35.0 컴파일러 소스와 0.34.0 리눅스 시드 두 개가 있습니다.
비교 스크립트는 호스트에 맞는 이전 릴리스의 시드로 1단계 컴파일러를
빌드하고 2단계와 3단계를 비교합니다. 검증 스크립트는 2단계 컴파일러에
`-O3`와 명시적인 타깃을 지정해
리눅스 컴파일러 두 개를 빌드합니다.

다시 빌드한 바이트는 압축을 푼 0.35.0 시드와 정확히 일치해야 합니다. 검증
스크립트는 `out/jihoop`을 그대로 둡니다. 고정된 커밋이 로컬에 있으면 오프라인으로
동작합니다.

## 독립적으로 시드 비교하기

x86-64 리눅스에서 검토한 `jihoop-boot` 저장소를 `jihoop` 옆에 둡니다.
시드와 같은 버전의 Jihoop 저장소에서 시스템 C 컴파일러, 셸, gzip과
일반적인 리눅스 유틸리티로 아래 명령을 실행하세요.

```sh
../jihoop-boot/verify .
CC=clang ../jihoop-boot/verify .
```

두 번째 명령은 Clang이 설치되어 있을 때 같은 검사를 반복합니다.
변환기가 `compiler/`, `lib/`, `proof/`의 임시 사본을 읽어 C 코드를
만들면 시스템 C 컴파일러가 이 코드를 빌드합니다. 이 실행 파일로 같은
Jihoop 소스를 x86-64와 AArch64용으로 각각 `-O3` 빌드한 뒤 압축을 푼
시드와 모든 바이트를 비교합니다. 시드는 실행하지 않습니다. 두 번째 인자로
컴파일러 전용 릴리스 디렉터리를 주면 그 안의 리눅스 압축 파일 두 개와
`jihoop.wasm`을 비교합니다.

이 검사는 서로 다른 컴파일러를 이용한 이중 컴파일(DDC)로 바이너리에만
전파된 변조를 발견하는 데 도움이 됩니다. 검토한 소스, 사용한 문법의
정확한 변환, 신뢰할 수 있는 호스트 도구가 전제입니다. 소스 변경이나
빌드 옵션 차이, 변환 오류로도 불일치가 생길 수 있습니다. 입력 소스에서
만든 코드를 실행하므로 출처가 불확실할 때는 격리된 환경을 사용하세요.

`out/jihoop build verify_ddc`와 `out/jihoop test ddc/seeds`는 저장소에
포함된 시드를 검사합니다. 컴파일러를 수정하면 새 실행 파일과 기존 시드가
달라질 수 있습니다.

## 개발 중인 컴파일러 비교하기

[`verify --all`을 지원하는 jihoop-boot 버전](https://github.com/jihoop-lang/jihoop-boot/tree/274ae5f4f50479d2019db4919208b10aa451ed16)을
검토한 뒤 이 저장소 옆에 두고 실행하세요.

```sh
./bootstrap/stage1
out/jihoop test --offline --timeout-ms 300000 ddc/current
```

이 선택 테스트는 현재 소스로 리눅스 x86-64, 리눅스 AArch64, 윈도우 x86-64,
macOS AArch64, 웹어셈블리용 컴파일러를 각각 `-O3`로 빌드해 테스트 전용
디렉터리에 둡니다. C 부트스트랩으로도 다섯 실행 파일을 독립적으로 빌드해
모든 바이트를 비교합니다. 기존 시드는 그대로 유지합니다.

테스트 실행기는 로컬 Jihoop 컴파일러를 사용합니다. 이 컴파일러에 의존하지 않고
검증하려면 압축을 푼 실행 파일 다섯 개를 한 디렉터리에 두고
`../jihoop-boot/verify --all . /path/to/candidates`를 직접 실행하세요.
일반 빌드와 릴리스 CI는 이웃 저장소 없이 동작합니다.

## 릴리스 재현하기

0.35.0 컴파일러는 각 타깃의 기본 명령어 집합과 `-O3`를 사용합니다.
릴리스 CI는 Git, GNU tar, gzip, coreutils가 있는 리눅스에서
[Jihoop 패키징 프로그램](../../scripts/package.jhp)을 실행합니다.
`v0.35.0` 릴리스 체크아웃에서 배포 파일을 재현하려면 시드를 검증한 뒤 다음 명령을 실행하세요.

```sh
./bootstrap/stage1
out/jihoop ci release --offline
cd "out/release-$(cat bootstrap/VERSION)"
sha256sum -c SHA256SUMS
```

스크립트는 임시 디렉터리에서 `HEAD`에 커밋된 입력으로 빌드합니다. 각 리눅스
컴파일러는 압축을 푼 시드와 바이트 단위로 일치해야 합니다. 릴리스에는
아래 여섯 파일이 들어 있습니다.

| 파일 | 내용 |
| --- | --- |
| `jihoop-x86_64-linux.gz` | gzip으로 압축한 x86-64 실행 파일 |
| `jihoop-aarch64-linux.gz` | gzip으로 압축한 AArch64 실행 파일 |
| `jihoop-aarch64-macos.gz` | gzip으로 압축한 Apple Silicon 실행 파일 |
| `jihoop-x86_64-windows.exe` | Windows x64 실행 파일 |
| `jihoop.wasm` | WASI Preview 1 명령 모듈 |
| `SHA256SUMS` | 다섯 파일의 SHA-256 다이제스트 |

이 릴리스 파일에는 컴파일러만 들어 있습니다. [웹사이트 빌드](../../site/publish.jhp)는
같은 체크아웃에서 컴파일러, [라이브러리 두 개](packages.md#설치된-라이브러리), 문서와
라이선스를 별도로 묶습니다. 바로 사용할 수 있게 설치하려면
[설치 프로그램이나 전체 아카이브](https://jihoop-lang.github.io/jihoop/#install)를
사용하세요.

시드를 검증한 뒤 `out/jihoop ci release --offline`을 실행하면 배포 파일을 만들고
[릴리스 검사](../../testing/release.jhp)를 실행합니다. 파일 목록과 체크섬을 확인하고
각 컴파일러를 새로 빌드한 결과와 비교하며 소스가 들어갔는지도 확인합니다.
기존 배포 디렉터리만 검사하려면 gzip과 coreutils가 설치된 리눅스에서
해당 버전의 소스로 다음 명령을 실행하세요.

```sh
out/jihoop build release --offline -- out/release-0.35.0
```

## 테스트

[기본 테스트](../../tests/main.jhp)와 [선택 테스트](../../tests/optional.jhp)는
주제별 Jihoop 모듈을 가져옵니다. `--groups`는 묶음과 개수를, `--list`는
각 항목과 파일 위치를 보여줍니다. `--show`로 실행 전에 테스트 함수의
소스를 확인하세요. 세 명령 모두 사용자 코드를 실행하지 않습니다.

```sh
out/jihoop test --groups
out/jihoop test --list
out/jihoop test --show programs/hello-ko
out/jihoop test programs/hello-ko
out/jihoop test programs
out/jihoop test
```

인자 없이 실행하면 기본 묶음을 모두 검사합니다. `out/jihoop test --all`은
아래에서 설명하는 교차 컴파일, ABI, 시드와 사이트 검사까지 포함합니다.

[tests/cases/programs.jhp](../../tests/cases/programs.jhp)는 빈 `PATH`로 컴파일러와 생성된 프로그램을
실행합니다. 종료 상태, 표준 출력, 소스 진단, ELF 세그먼트 배치, 직접 실행과
`run`을 검사합니다. 빌드에 실패해도 기존 출력 파일을 보존하는지 확인합니다.

[모듈 테스트](../../tests/cases/modules.jhp)는 비공개 이름, 별칭, 재공개, 진입점,
블록 범위, 매개변수화된 모듈, 같은 파일의 식별과 라이브러리별 설치를 확인합니다.
[세션 테스트](../../testing/terminal/live.jhp)는 캐시 무효화, 파일 변경 감지와
검사 실패 후 복구를 검증합니다.

[문서 테스트](../../tests/cases/docs.jhp)는 터미널 출력을 각 Markdown 파일과 비교하고
문서가 빠져도 다운로드를 시도하지 않는지 확인합니다.
[패키지 테스트](../../tests/cases/packages.jhp)는 프로젝트 탐색, 소스 별칭, 매니페스트
편집과 오프라인 의존성 해석을 다룹니다. `PATH`에 Git이 있으면 임시 로컬 저장소로
최초 다운로드, 태그 이동, 고정한 커밋과 갱신 실패를 시험합니다. 이 테스트들은
네트워크를 쓰지 않습니다.

[큐비컬 테스트](../../tests/cases/cube_transport.jhp)는 세 점의 모든 순열 및 두 옆면과 밑면의
216가지 조합에 대해 양방향 운반을 검사합니다. 증명이 있는 바이너리와 없는
바이너리를 비교하고 유효하지 않은 항도 시험합니다. 교차 타깃 테스트는 모든
컴파일러 호스트에서 [유니밸런스 예제](../../examples/univalence.jhp)를 빌드합니다.

[커널 테스트](../../tests/cases/kernel.jhp)는 작업량 한도의 경계, 암묵적인 우주 수준,
변환 진단과 한쪽 면이 있는 우주 상자를 검사합니다.
[변환 검사 프로그램](../../tests/kernel_terms.jhp)은 106,128쌍의 항을 더브라윈
인덱스와 대조합니다. 보통 크기의 캐시와 캐시마다 슬롯을 하나만 둔 경우를 각각
시험합니다. 임시 컴파일러가 정교화 이후 증명을 일부러 변경해 재검사를 시험합니다.
각 호스트가 [커널 프로그램](../../tests/kernel.jhp)을 빌드했을 때 작업량과 캐시
카운트가 일치해야 합니다.

[고차 귀납 테스트](../../tests/cases/cell_fields.jhp)는 5차원까지 초입방체를 생성해 경계와
귀납법을 확인합니다. [타입족 테스트](../../tests/cases/mutual_errors.jhp)는 상호 재귀와
인덱스 처리를 검사합니다. 수학 증명의 종합 검증은
[libmath 테스트](https://jihoop-lang.github.io/libmath/docs/ko/tests/)에서 다룹니다.

[tests/vectors/arithmetic.jhp](../../tests/vectors/arithmetic.jhp)는 산술, 시프트, 비트 연산과
비교의 독립적으로 계산한 기댓값을 사용합니다. 네이티브 평가와 명시적인 컴파일 타임 평가를
모두 확인합니다. 자체 호스팅 테스트는 다시 생성한 컴파일러, 예제 실행 파일과 진단
출력을 비교합니다. [최적화기 테스트](../../tests/cases/compiler.jhp)는 호출에 걸친
레지스터 압력, 동시에 살아 있는 스칼라 153개, 조밀하게 배치된 레코드 필드, 죽은
분기, 벡터 단위로 나누어떨어지지 않는 길이, 큰 귀납 변수 범위와 재귀를 다룹니다.
[축약 테스트](../../tests/vectors/scans.jhp)는 별칭, 원소 변경, 주기적 입력과 루프
반복 간에 전달되는 상태를 검사합니다. [`out/jihoop test cross`](targets.md)로 두
리눅스 타깃과 WASI에서 실행과 컴파일러 비교를 반복하세요. 최적화한 컴파일러로 생성한 명시적
x86-64-v4 빌드의 바이트 비교도 포함됩니다.
`out/jihoop ci desktop --offline -O3`로 리눅스에서
[macOS와 Windows 빌드](targets.md#macos와-windows)를 검사할 수 있습니다.
[서명 테스트](../../testing/macho.jhp)는 Mach-O 로드 명령을 읽고 서명 범위에
속한 각 페이지의 SHA-256 해시를 다시 계산합니다. 마지막 페이지가 일부만
채워진 경우도 확인합니다.

프로그램 하나만 검사하거나 실행하려면 `out/jihoop check FILE.jhp` 또는
`out/jihoop run FILE.jhp`를 사용하세요. 어느 부분이 실행 코드에 남았는지
살펴보려면 `out/jihoop emit-core FILE.jhp`를 사용합니다.

## 웹사이트 테스트

[웹사이트](../../site/README.md)는 [Folio](https://github.com/jihoop-lang/folio)를
사용해 터미널에서 읽는 것과 같은 Markdown으로 온라인 문서를 빌드합니다. 첫 빌드 때
고정한 웹사이트 생성기와 패키지 수업에 사용할 과거 버전의 의존성을 가져옵니다.
[사이트 작업](../../site/publish.jhp)은 Git과 Node.js를 사용합니다.
[자료 생성기](../../site/assets.jhp)가 플레이그라운드 파일을 만들고 내려받을
증명을 다시 검사합니다. 아카이브 없이 미리 보려면 `out/jihoop ci playground`를
실행하세요. 처음 빌드한 뒤에는 `--offline`으로 캐시에 고정된 소스를 쓸 수 있습니다.

전체 사이트에는 GNU tar, gzip, Info-ZIP도 필요합니다. Pages 워크플로는
`out/jihoop ci site`를 실행해 문서 링크와 설치 동작까지 확인합니다.
같은 테스트 그룹을 직접 실행할 수도 있습니다.

```sh
out/jihoop test site
```

두 언어의 문서, 링크와 검색 결과를 확인하고 로컬 다운로드를 이용해 임시 홈
디렉터리에서 [설치 프로그램](../../site/install.sh)을 시험하며 WebAssembly 워커로
예제를 실행합니다.
