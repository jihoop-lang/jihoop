# 다른 프로젝트로 Jihoop 테스트하기

선택 그룹 `ecosystem`은 Jihoop 프로젝트의 프로그램을 빌드하고 짧은 명령과
테스트를 실행합니다. 각 테스트는 저장소 하나를 대상으로 하며 테스트를 시작한
컴파일러를 사용합니다. Jihoop 자체를 빌드할 때는 이 저장소들이 필요 없습니다.

## 정확한 버전으로 재현하기

Jihoop 0.31.0의 세 선택 그룹은 x86-64 Linux에서 실행합니다.
`jihoop/`에서 다음 명령으로 [17개 저장소의 커밋](../../testing/siblings.jhp)을
확인하고 **새 디렉터리**에 가져오세요. 첫 명령은 목록만 출력합니다.
두 번째 명령은 Git과 네트워크를 사용해 소스와 잠긴 패키지를 받습니다.
기존 디렉터리에는 쓰지 않습니다. 신뢰하는 프로젝트의 코드와 빌드 스크립트만
실행하세요. 테스트는 각 프로젝트의 출력 디렉터리를 갱신합니다.

```sh
out/jihoop ci siblings --offline
out/jihoop ci siblings -- "$PWD/out/projects"
export JIHOOP_WORKSPACE="$PWD/out/projects"
out/jihoop test --offline -O3 --timeout-ms 300000 ecosystem ecosystem_checked
out/jihoop test --offline -O3 --timeout-ms 300000 ecosystem_graphics
```

`-O0`으로 바꿔 최적화 없이도 확인하세요. 첫 실행 이후 다시 가져올
필요는 없습니다. 현재 작업 중인 저장소로 검사하려면 아래 방법을 쓰세요.
이전 버전에 있는 기본 동작만 확인할 때는 `ecosystem`을 선택하세요.
검증한 예제와 그래픽 그룹에는 위 목록에 고정한 새 테스트가 필요합니다.

## 작업 공간 준비하기

x86-64 Linux에서 신뢰할 수 있는 소스를 사용하세요. 테스트가 각 프로젝트의
코드와 빌드 스크립트를 실행하고 출력 디렉터리를 갱신합니다. 데스크톱
프로그램은 glibc를 불러옵니다. 셸 테스트에는 `cat`, 독립 변환기 테스트에는
호스트의 C 컴파일러가 필요합니다. Jterm은 `/dev/ptmx`로 가상 터미널을 열고
실행에 실패한 명령의 종료 코드를 확인합니다. 디스플레이나 가상 머신,
디스크 이미지는 필요 없습니다.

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
| `ecosystem/jterm` | 터미널 버전과 글자 배치, 실행 실패 코드 검사 | `grid/unicode`, `grid/reflow`, `pty/failures` |
| `ecosystem/jem` | 편집기 버전 출력 | `editor/unicode`, `buffers/state` |
| `ecosystem/jihoox` | x86-64 UEFI 이미지 검증 및 부팅 아카이브의 JXFS 식별자 확인 | `boot/handoff` |

Linux 시드의 독립적인 비교 방법은 [부트스트랩](bootstrap.md) 문서를
참고하세요.

## 검증한 프로그램과 개발 도구

`ecosystem_checked`에는 Git, C 컴파일러, Linux 가상 터미널이 필요합니다.
Jihoox는 호스트에서만 검사합니다. QEMU나 물리 디스크는 쓰지 않습니다.
Folio는 문서 생성기와 링크를 검사합니다. 별도의 Node.js 워커 테스트는
`JIHOOP_SOURCE`를 컴파일러 소스 디렉터리로 설정한 뒤 Folio에서
`jihoop build playground --offline`을 실행하세요. 이어서
`jihoop test --offline checked/worker`로 실행합니다.

| 테스트 | 실제 실행과 검사 | 프로젝트 테스트 |
| --- | --- | --- |
| `ecosystem_checked/boot` | 컴파일러 소스 변환과 불완전한 비교 대상 거부 | `unit/callbacks`, `unit/layout`, `unit/cleanup`, `unit/text`, `unit/fragments`, `errors/fragment_type`, `integration/source`, `integration/format`, `integration/incomplete_set` |
| `ecosystem_checked/compress` | `checked_checksum` 실행 후 CRC-32와 Adler-32 대조 | `checked/checksum`, `checked/window`, `checked/targets`, `checksum/adler_ranges` |
| `ecosystem_checked/image` | `checked_qoi` 실행 후 출력 16바이트 대조 | `checked/qoi`, `checked/truncated`, `checked/payload`, `checked/targets` |
| `ecosystem_checked/canvas` | `changes` 빌드 후 사용법 오류와 채널 연산 검사 | `package/pixels`, `checked/changes`, `checked/invalid`, `checked/targets` |
| `ecosystem_checked/jem` | 저장하지 않은 모듈, UTF-8 경계와 커서 이동 검사 | `editor/scan`, `syntax/checked`, `buffers/checked`, `checked/example`, `checked/actions`, `checked/bridge` |
| `ecosystem_checked/jihoox` | 서비스 정책 컴파일, 디버그 위치와 이미지 캐시 검사 | `jx/checked`, `jx/policy`, `workspace/checked`, `completion/checked`, `editor/checked`, `media/cache`, `media/cache_recovery`, `jx/address`, `jx/debug`, `jx/checked_debug`, `diagnostic/checked_effect`, `diagnostic/notes`, `workspace/expression`, `media/checker_cache`, `media/checker_image`, `fs/words`, `fs/count`, `fs/greeting` |
| `ecosystem_checked/tui` | `checked_label`로 한글과 제어 문자 처리 | `checked/labels`, `checked/boundaries`, `checked/targets` |
| `ecosystem_checked/jterm` | `checked_input` 실행 후 RGB 제자리 확장 검사 | `checked/paste`, `checked/commit`, `checked/limits`, `checked/targets`, `pixels/channels`, `pixels/bounds`, `pixels/partial` |
| `ecosystem_checked/jsh` | 셸을 통한 인수 전달, 오버플로와 자동 완성 검사 | `checked/args`, `checked/records`, `checked/settings`, `expressions/checked`, `expressions/products`, `terminal/jihoop`, `terminal/entry_paths` |
| `ecosystem_checked/gui` | `checked_bgra` 실행 후 반투명 빨간색 픽셀 대조 | `files/checked`, `fonts/layers`, `checked/channels`, `checked/partial`, `checked/targets` |
| `ecosystem_checked/jwc` | 신뢰하는 설정 실행과 창 크기 조절 범위 검사 | `config/checked`, `layout/widths` |
| `ecosystem_checked/folio` | 검증한 예제 렌더링과 모듈 링크 검사 | `starter/checked`, `markdown/checked_repeat`, `verify/examples`, `checked/modules` |
| `ecosystem_checked/libmath` | 64비트 스위치 패널의 상쇄 증명과 잘못된 마스크 거부 | `lamps/panel`, `lamps/changed`, `package/offline` |
| `ecosystem_checked/homepage` | 인수가 있을 때와 없을 때 `counter.jihoop` 실행 | `examples/counter` |

## 비공개 화면과 그래픽

`ecosystem_graphics`에는 Vulkan 로더, Vulkan 드라이버, libxkbcommon과
XKB 데이터가 필요합니다. Mesa의 Lavapipe 같은 소프트웨어 드라이버로도
실행할 수 있습니다. Jway 저장소를 준비하세요. 테스트는 화면에 표시하지
않고 렌더링하거나 직접 만든 Wayland 세션만 사용합니다. 실행 중인
데스크톱이나 물리 모니터에는 입력을 보내지 않습니다.

| 테스트 | 실제 실행과 검사 | 프로젝트 테스트 |
| --- | --- | --- |
| `ecosystem_graphics/canvas` | 픽셀을 다시 읽고 변경 영역 대조 | `render/regions`, `render/upload`, `render/alpha`, `render/pixels`, `snapshots/pixels`, `snapshots/tiles`, `snapshots/changes` |
| `ecosystem_graphics/gui` | 투명 텍스트와 이모지, 이미지 렌더링 | `smoke/pixels`, `smoke/transparent_text`, `headless/shm`, `headless/identity`, `snapshots/checked`, `emoji/art` |
| `ecosystem_graphics/jway` | 장면과 부분 갱신 결과 대조 | `vulkan/scene`, `vulkan/desktop`, `vulkan/output`, `vulkan/damage`, `vulkan/clock`, `vulkan/replay` |
| `ecosystem_graphics/jwc` | `ci display`로 잠긴 버전의 부모 컴포지터 실행과 셸 교체 | `clients/snapshot`, `desktop/divider`, `shell/panel`, `shell/reload` |
| `ecosystem_graphics/jterm` | 셀 렌더링과 부분 다시 그리기 검사 | `render/cells`, `render/damage`, `render/embedded` |
| `ecosystem_graphics/jem` | 효과 자동 완성 적용 후 저장한 바이트와 실행 취소 검사 | `display/buffer_title`, `display/highlight`, `lsp_ui/checked` |
