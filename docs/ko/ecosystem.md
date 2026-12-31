# 다른 프로젝트로 Jihoop 테스트하기

선택 그룹 `ecosystem`은 Jihoop 프로젝트의 프로그램을 빌드하고 짧은 명령과
테스트를 실행합니다. 각 테스트는 저장소 하나를 대상으로 하며 테스트를 시작한
컴파일러를 사용합니다. Jihoop 자체를 빌드할 때는 이 저장소들이 필요 없습니다.

## 작업 공간 준비하기

x86-64 Linux에서 신뢰할 수 있는 소스를 사용하세요. 테스트가 각 프로젝트의
코드와 빌드 스크립트를 실행하고 출력 디렉터리를 갱신합니다. 데스크톱
프로그램은 glibc를 불러옵니다. 셸 테스트에는 `cat`, 독립 변환기 테스트에는
호스트의 C 컴파일러가 필요합니다. 디스플레이나 가상 머신, 디스크 이미지는
필요 없습니다.

`jihoop/`이 있는 디렉터리에서 작업 공간 도구와 테스트할 프로젝트를
복제하세요. 도구의 `clone` 명령은 빠진 저장소를 모두 복제하고 이미 있는
Git 저장소는 그대로 둡니다.

```sh
./jihoop/bootstrap/stage1
export PATH="$PWD/jihoop/out:$PATH"
git clone https://github.com/jihoop-lang/.github.git
jihoop -C .github run --offline -- clone
jihoop -C .github run --offline -- status
```

의존성이 있는 프로젝트의 패키지를 한 번 준비하세요. 캐시가 비어 있다면
패키지 저장소에 접근할 수 있어야 합니다. 이웃 저장소를 수정했더라도 각
프로젝트는 잠금 파일에 지정된 버전을 사용합니다.

```sh
for dir in image jsh gui jwc jterm jem jwc/core jway/examples/overview jway/examples/vulkan
do
    jihoop -C "$dir" fetch --locked || exit 1
done
```

## 테스트 실행하기

같은 디렉터리에서 실행하세요. 저장소들이 다른 곳에 있으면
`JIHOOP_WORKSPACE`에 해당 디렉터리의 절대 경로를 지정하세요. 선택한
프로젝트나 테스트 ID가 없으면 실패합니다. 테스트 하나만 실행하려면
해당 프로젝트와 잠금 파일에 지정된 패키지만 준비하면 됩니다.

```sh
jihoop -C jihoop test --list ecosystem
jihoop -C jihoop test --offline -O3 ecosystem/jihoox
jihoop -C jihoop test --offline -O3 ecosystem
```

최적화 없이 다시 실행하려면 `-O0`을 사용하세요. 일반적으로 각 테스트는
선택한 최적화 수준으로 `jihoop build --offline`과 `jihoop test --offline`을
실행합니다. 아래 표에서 추가 검사 항목과 각 프로젝트의 테스트 ID를
확인할 수 있습니다.

| 테스트 | 빌드 및 실행 검사 | 프로젝트 테스트 |
| --- | --- | --- |
| `ecosystem/workspace` | `--project`로 `.github` 도구를 빌드하고 저장소 목록 출력 | `checkout/list` |
| `ecosystem/homepage` | `jihoop-lang.github.io`의 영어 및 한국어 페이지 생성 | `site/projects` |
| `ecosystem/boot` | `jihoop cc`로 `jihoop-boot`를 빌드하고 평가 순서 예제 변환 | `unit/order`, `errors/unknown` |
| `ecosystem/libmath` | 라이브러리 검사 및 `examples/switches.jhp` 실행 | `programs/switches`, `library/switch_once` |
| `ecosystem/folio` | 책 빌더 버전 출력 | `starter/links`, `book/language` |
| `ecosystem/fonts` | `--project`로 생성기를 빌드하고 임시 TTF를 Gori Regular와 바이트 단위로 비교 | `family/spacing` |
| `ecosystem/compress` | 예제 스트림의 압축 해제 | `inflate/blocks`, `inflate/invalid` |
| `ecosystem/image` | RGBA PNG 크기 확인 | `decoder/invalid`, `codecs/png` |
| `ecosystem/tui` | 갤러리 버전 출력 | `unit/unicode`, `boundaries/offsets` |
| `ecosystem/jsh` | 빈 인자와 공백이 포함된 인자를 전달하는 파이프라인 실행 | `plan/effects`, `pipelines/pipefail` |
| `ecosystem/canvas` | 렌더러 버전 출력 | `damage/history` |
| `ecosystem/gui` | hello 실행 파일 확인 및 갤러리 버전 출력 | `unit/focus`, `layout/ids` |
| `ecosystem/jway` | 합성기와 `examples/vulkan`, `examples/overview`를 빌드하고 각각 버전 출력 | `protocol/isolation`, `protocol/pixels` 및 overview 예제의 `splits/preview`, `timeline/trace` |
| `ecosystem/jwc` | 데스크톱 합성기를 독립적으로 빌드한 `core`와 바이트 단위로 비교 | `layout/restore`, `layout/divider` |
| `ecosystem/jterm` | 터미널 버전 출력 | `grid/unicode`, `grid/reflow` |
| `ecosystem/jem` | 편집기 버전 출력 | `editor/unicode`, `buffers/state` |
| `ecosystem/jihoox` | x86-64 UEFI 이미지 검증 및 부팅 아카이브의 JXFS 식별자 확인 | `boot/handoff` |

Linux 시드의 독립적인 비교 방법은 [부트스트랩](bootstrap.md) 문서를
참고하세요.
