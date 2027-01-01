# 네이티브 대상

`jihoop targets`로 대상 이름을 확인하세요. `build`, `stream`, `tool`에서
`--target`을 생략하면 현재 호스트가 선택됩니다. `run`은 항상 호스트용으로
컴파일합니다. 교차 컴파일은 파일을 생성하는 단계까지 수행합니다. 명령어,
실행 파일 헤더, 링크 정보와 프로세스 코드는 컴파일러가 직접 작성합니다.

| 대상 | 실행 파일 | 기계 식별자 | 실행 환경 |
|---|---|---:|---|
| `x86_64-linux` | 정적 ELF64 | 62 | Linux 시스템 호출 |
| `aarch64-linux` | 정적 ELF64 | 183 | Linux 시스템 호출 |
| `x86_64-windows` | PE32+ 콘솔 | 0x8664 | Windows x64 시스템 DLL |
| `aarch64-macos` | Mach-O arm64 PIE | 0x100000c | dyld와 libSystem |

기존 별칭 `x86_64`와 `aarch64`는 어느 호스트에서나 Linux를 가리킵니다.
`windows`는 Windows x64, `macos`는 Apple Silicon입니다. `main`의 선택적
세 번째 인자와 `driver`의 두 번째 인자에는 실행 파일의 기계 식별자가 들어갑니다.

```sh
out/jihoop build --target x86_64-windows -o out/compass.exe lambda/examples/modules/main.jhl
out/jihoop build --target aarch64-macos -o out/compass-mac lambda/examples/modules/main.jhl
out/jihoop tool --target x86_64-windows -o out/jihoop.exe -- lambda/compiler/*.jhl
out/jihoop tool --target aarch64-macos -o out/jihoop-mac -- lambda/compiler/*.jhl
```

같은 소스로 모든 대상의 컴파일러를 만들 수 있습니다. 재현성을 위해 파일 목록은
바이트 순서로 정렬하세요. 셸에서는 `LC_ALL=C`, PowerShell에서는 파일 이름을
정렬한 배열을 쓰면 됩니다. 모든 대상에서 기존 파일을 덮어쓰지 않습니다.

## 호스트별 동작

- Linux에서는 익명 파일과 `execveat`으로 실행합니다. 커널이 실행 가능한 memfd를
  허용해야 합니다. 허용하지 않으면 실행 가능한 볼륨에서 `build -o NEW`로 저장해
  실행하세요.
- Windows에서는 UTF-8 경로와 인자를 UTF-16으로 변환합니다. `run`은 새 임시
  실행 파일과 `CreateProcessW`를 사용하며 표준 스트림을 상속합니다.
  빈 인자와 공백을 보존하려면 인자 배열을 사용하세요. 파이프에서는 바이트가
  그대로 전달됩니다. 소스의 import 경로에는 슬래시를 사용하세요.
- Apple Silicon 실행 파일은 macOS 11 이상을 대상으로 합니다. 컴파일러가 arm64
  명령어와 dyld 바인딩, 파일 페이지를 검사하는 임시 서명을 만듭니다.
  개발자 신원 확인과 공증은 별개이며 macOS 보안 정책이 적용됩니다.
  `run`은 전용 임시 실행 파일과 `posix_spawn`을 사용합니다.
- 두 데스크톱 환경에서는 운영체제 정책에 따라 실행이나 쓰기가 제한될 수 있습니다.
  `build -o NEW`로 결과를 따로 검사할 수 있습니다. 다른 대상의 실행 파일은 해당
  환경에서 실행하세요.

호스트와 통신하는 방법은 [네이티브 도구](tool.ko.md)를 참고하세요. 기계어 증명은
지정된 워드 연산에 적용됩니다. PE와 Mach-O 로더, 운영체제 서비스, 서명 구현은
증명 범위 밖입니다.
