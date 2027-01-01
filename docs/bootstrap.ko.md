# Jihoop 빌드

[English](bootstrap.md) · [시작하기](../README.ko.md) · [컴파일러 증명](../proof/README.ko.md)

저장소와 소스 배포본에는 네 환경용 초기 컴파일러가 들어 있습니다.
빌드 스크립트는 실행 환경에 맞는 파일의 [SHA-256](https://github.com/jihoop-lang/jihoop/blob/v0.32.0/bootstrap/SHA256SUMS)을
검사하고 [compiler](../compiler/)의 `.jhl` 파일을 이름의 바이트 순서대로
컴파일합니다. 방금 만든 컴파일러로 다시 빌드해 현재 런타임을 포함합니다.
새 실행 파일의 버전 출력이 성공한 후 기존 결과를 교체합니다.
로컬 파일 도구가 필요합니다. 패키지 다운로드나 외부 C 컴파일러, 어셈블러,
링커는 필요 없습니다.

| 실행 환경 | 저장소 루트에서 실행 | 결과 |
| --- | --- | --- |
| Linux x86-64 또는 ARM64 | `./bootstrap/stage1` | `out/jihoop` |
| Apple Silicon 네이티브 macOS 셸 | `./bootstrap/stage1` | `out/jihoop` |
| Windows x64 PowerShell | `.\bootstrap\stage1.ps1` | `out\jihoop.exe` |

Linux와 macOS에서는 방금 만든 컴파일러로 같은 소스를 다시 빌드할 수 있습니다.

```sh
./bootstrap/stage1
work=$(mktemp -d out/rebuild.XXXXXXXX)
out/jihoop build selfhost -o "$work/next"
cmp out/jihoop "$work/next"
out/jihoop run examples/kernel/lamp.jhl
```

`-o`에는 새 경로를 지정하세요. 컴파일러는 기존 파일을 덮어쓰지 않습니다.
빌드 스크립트가 검사에 성공한 뒤 파일을 교체합니다. `@std/` 가져오기를
사용할 때는 `out/`과 같은 상위 폴더에 [lib/](../lib/)를 두세요.

## 초기 컴파일러 재현

[소스 커밋](https://github.com/jihoop-lang/jihoop/blob/v0.32.0/bootstrap/SOURCE)은 **초기 컴파일러**를 만든 버전입니다.
현재 소스에는 이후 변경이 들어갈 수 있습니다. 배포하는 실행 파일은 태그의
소스로 다시 빌드합니다.

Git 기록이 있는 Linux x86-64 또는 ARM64 환경에서 `./bootstrap/verify`를
실행하세요. 기록된 커밋을 임시 폴더에 풀고 이전 Linux 초기 컴파일러로
빌드한 뒤 네 가지 실행 파일을 만들어 바이트 단위로 비교합니다.
검사 대상 파일 자체는 실행하지 않습니다. 한 단계 더 거슬러 올라가려면
해당 커밋을 별도로 체크아웃한 뒤 `./bootstrap/native/verify`를 실행하세요.
이전 Linux 초기 컴파일러 쌍과 전환 기록은 그 커밋에 보존되어 있습니다.

바이트 일치는 빌드의 재현성을 보여 줍니다. 초기 컴파일러와 호스트,
런타임, [증명 범위](../proof/README.ko.md) 밖의 코드에는 여전히 신뢰가
필요합니다. 최초의 체크섬은 신뢰할 수 있는 저장소나 배포본에서 받으세요.
