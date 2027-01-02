# Jihoop 생태계 복구 지도

이 문서는 기존 기록을 보존하면서 0.29 계열에서 호환성을 확인하고
Jihoop 생태계를 복구한 과정을 기록합니다. 현재 정식
[v0.33.0 릴리스](https://github.com/jihoop-lang/jihoop/releases/tag/v0.33.0)가
게시되었고, 아래 표의 14개 앱·도구 저장소가 활성화되어 복구된 `main`을
사용합니다. 이전 `main`과 태그의 이력은 보존합니다. 아래 검사는 당시의
고정된 소스와 도구에 대한 기록이며 모든 현재 버전의 동작을 보장하지 않습니다.

## 컴파일러와 수학

- 컴파일러: 공식 [v0.33.0](https://github.com/jihoop-lang/jihoop/tree/v0.33.0) 및
  역사적 [0.29 복구 소스 72ecd0a](https://github.com/jihoop-lang/jihoop/tree/72ecd0a617558ba74e8d7d291b5eb10e836d8f8f).
  `v0.29.0` 이후의 유지보수 커밋 4개가 포함된
  [80f1d06](https://github.com/jihoop-lang/jihoop/commit/80f1d06c6e946b5f9a994e2e12bbf9b096c556ab)이
  컴파일러·표준 라이브러리 소스의 기준입니다. 새 통합 예제, 정상 및 거부 회귀 테스트와
  [전용 CI](https://github.com/jihoop-lang/jihoop/actions/runs/53187290213)를 추가했습니다.
  이 CI는 코드 기준 커밋 `fcb3200d391f3b6e50a3131709576523fc26a0b4`에서 성공했습니다.
  [0.33.0 릴리스 후보 bbb30e4](https://github.com/jihoop-lang/jihoop/tree/bbb30e4bd93c099b958e2214d8534cecc19d0c50)의
  [전체 CI·릴리스 리허설](https://github.com/jihoop-lang/jihoop/actions/runs/53193329413)과
  [생태계·설치 검사](https://github.com/jihoop-lang/jihoop/actions/runs/53193329409)도 통과했습니다.
- [libmath main](https://github.com/jihoop-lang/libmath)과
  [역사적 복구 소스 3eb50069](https://github.com/jihoop-lang/libmath/tree/3eb50069bfab64e005d72f18c2794686b729f7f7):
  원래 `.jhp` 정리와 Lambda `.jhl` 연구를 보존합니다. 전등 법칙 및 오프라인
  패키지 소비자 예제만 0.29의 문법으로 이식했습니다. 대상별 전체 검사 결과는
  [복구 CI 실행 기록](https://github.com/jihoop-lang/libmath/actions/runs/53188071818)에서 확인합니다.
  [3eb50069의 실제 CI 로그](https://github.com/jihoop-lang/libmath/actions/runs/53188071818/job/164706853663)는
  639개 통과, 실패 0개를 기록했으며 공용 `.jhp` 파일 개별 검사도 통과했습니다.
- Lambda는 독립 [jihoop-lambda 저장소](https://github.com/jihoop-lang/jihoop-lambda)로
  분리했으며, 기존 [v0.32.0 릴리스](https://github.com/jihoop-lang/jihoop/releases/tag/v0.32.0)와
  Git 이력도 보존합니다. 복구 코드와 Lambda 코드를 섞지 않습니다.

## 복구된 앱·도구 저장소의 검사 기준

아래 표는 복구 과정에서 호환성을 검사했던 고정 커밋입니다. 14개 저장소의
`main`은 복구된 계열로 통합했으며, 이 표의 커밋은 과거 체크아웃 및 결과
재현을 위해 보존합니다. Linux x86-64에서 원래 0.29.0으로
`jihoop ci --offline`을 실행한 결과를 따로 기록합니다. 종종 같은 테스트를
-O0와 -O3에서 반복하므로 합산한 실행 횟수는 서로 다른 정리 개수가 아닙니다.
그래픽·물리 장치·다른 플랫폼 동작 전체를 검사한 것은 아닙니다.

| 저장소 | 당시 검사 커밋 | 검사 결과 |
| --- | --- | --- |
| [compress](https://github.com/jihoop-lang/compress/tree/4e6bfe3baa8ad15837142559cfd422146b20c6a9) | `4e6bfe3baa8ad15837142559cfd422146b20c6a9` | CI 명령 성공 |
| [image](https://github.com/jihoop-lang/image/tree/b8e5aa26717fffceeef5f1b3ba090789172bcd21) | `b8e5aa26717fffceeef5f1b3ba090789172bcd21` | CI 명령 성공, 잠금된 의존성 준비 |
| [tui](https://github.com/jihoop-lang/tui/tree/b72b1b53da8ca39ea1c489e44f6a670107ce6f53) | `b72b1b53da8ca39ea1c489e44f6a670107ce6f53` | CI 명령 성공 |
| [canvas](https://github.com/jihoop-lang/canvas/tree/0a53ad8cbbcdbd84b0961e63aead6d986b6e7634) | `0a53ad8cbbcdbd84b0961e63aead6d986b6e7634` | CI 명령 성공 |
| [fonts](https://github.com/jihoop-lang/fonts/tree/0e8d0cf6074d46fa3616f7b2d1f65e52c67d997e) | `0e8d0cf6074d46fa3616f7b2d1f65e52c67d997e` | CI 명령 성공 |
| [gui](https://github.com/jihoop-lang/gui/tree/01f4869f9acad3962e6614b0fb5c4e2c6503bf63) | `01f4869f9acad3962e6614b0fb5c4e2c6503bf63` | CI 명령 성공 |
| [jterm](https://github.com/jihoop-lang/jterm/tree/5e0669d54b1707a5c4483fb2d66f44f6cd671d74) | `5e0669d54b1707a5c4483fb2d66f44f6cd671d74` | CI 명령 성공 |
| [jsh](https://github.com/jihoop-lang/jsh/tree/e49f5b67a76bb346fff3cf87e2a8b06123579a0d) | `e49f5b67a76bb346fff3cf87e2a8b06123579a0d` | CI 명령 성공 |
| [jem](https://github.com/jihoop-lang/jem/tree/8827b68e18681dbf9291247ea46c82534a25cef0) | `8827b68e18681dbf9291247ea46c82534a25cef0` | CI 명령 성공 |
| [jway](https://github.com/jihoop-lang/jway/tree/62ee0a8cb101bc9678e1090f4ec460572caf3ae1) | `62ee0a8cb101bc9678e1090f4ec460572caf3ae1` | 91+91 통과 (0.29 복구 CI) |
| [jwc](https://github.com/jihoop-lang/jwc/tree/46d14a2e67f5a9142d2b50b740adba926966b7a5) | `46d14a2e67f5a9142d2b50b740adba926966b7a5` | 58+58 통과 (0.29 복구 CI) |
| [folio](https://github.com/jihoop-lang/folio/tree/06b2b2470bbf158bc404407bdb7259babbb81c96) | `06b2b2470bbf158bc404407bdb7259babbb81c96` | CI 명령 성공 (197회) |
| [jihoop-boot](https://github.com/jihoop-lang/jihoop-boot/tree/90d1ac4783b7846571222249b5f7aea375f5d2be) | `90d1ac4783b7846571222249b5f7aea375f5d2be` | 41/41 통과; 0.29 소스의 C 번역 구문 검사 포함 |
| [jihoox](https://github.com/jihoop-lang/jihoox/tree/51ae20d9313c5349352f3994cf9a9107111fbd5e) | `51ae20d9313c5349352f3994cf9a9107111fbd5e` | 80f1d06으로 UEFI 이미지 빌드 성공; 0.29 복구 CI에서 QEMU headless 통과 |

위 표에서 11개 저장소의 전체 CI 명령이 성공했습니다 (총 1,375회 테스트 실행, 실패 0). 로컬 환경의 소켓 제한으로 확인하지 못했던 Jway/JWC 15개 테스트는 별도의 GitHub CI에서 모두 통과했습니다.

같은 Jway의 [과거 CI](https://github.com/jihoop-lang/jway/actions/runs/52762796098/job/163307546496)와
JWC의 [과거 CI](https://github.com/jihoop-lang/jwc/actions/runs/52762800273/job/163307559288) 로그에서는
이 소켓 테스트들이 양쪽 최적화 수준에서 통과했습니다. 당시 컴파일러는 0.26.0이었습니다. 이후 고정된 복구 소스의 0.29 컴파일러로
[Jway 91+91개](https://github.com/jihoop-lang/jihoop/actions/runs/53190485442/job/164714474359)와
[JWC 58+58개](https://github.com/jihoop-lang/jihoop/actions/runs/53190485442/job/164714474687)를
다시 실행해 모두 통과했습니다.

Jihoox는 정확한 v0.29.0에서 좁은 x86-64 인라인 어셈블리 명령 `movzx`를
지원하지 않아 실패합니다. 80f1d06의 소스에서 이를 지원하므로 이 기준을
채택했습니다. `jihoop build --offline -O3`으로 생성한 EFI 애플리케이션은
322,048바이트, 파일 시스템 이미지는 3,738,760바이트입니다. 이미지 생성은 부팅 검증이 아닙니다. 이후
[별도 QEMU CI](https://github.com/jihoop-lang/jihoop/actions/runs/53190485442/job/164714474775)에서
한 CPU의 headless 부팅, 태스크 선점 및 게스트 안에서 커널 이미지 재빌드를 확인하는
원래 `guest/headless` 테스트가 성공했습니다. 실제 하드웨어에서의 부팅은 확인하지 않았습니다.

jihoop-boot도 무조건 더 오래된 버전으로 돌아가지 않습니다. 예전
`d4dbce44edcfe01e7b9489bc5849b8b904784409`는 0.29 표준 라이브러리의
`signature TerminalDriver`를 번역하지 못합니다. 위 표의 더 최근 커밋은
이 검사를 통과했습니다. 별도로 실행한 독립 바이너리 재현 검사는
아래 추가 검증을 참고하세요.

jpm, jbuild, jihoop-script는 기존 통합 CLI와 중복되는 역사적 프로젝트이므로
아카이브 상태로 유지합니다. 다른 백업 저장소도 변경하지 않습니다.

## 복구 순서

1. 현재 Jihoop 컴파일러와 libmath는 각각 `main`을 사용합니다.
   과거 결과를 재현할 때는 위의 고정된 커밋을 사용합니다.
2. OS 작업을 재개할 때 [Jihoox main](https://github.com/jihoop-lang/jihoox)과
   Jihoop `main` 컴파일러를 짝지어 QEMU 및 필요한 실제 하드웨어에서 검사합니다.
3. GUI와 앱은 각 저장소에서 `jihoop fetch`로 `jihoop-lang` 의존성의
   `main`을 갱신하고 호환성을 확인합니다. 외부 Git 의존성만 잠급니다.
4. 새 릴리스나 기본 브랜치를 바꾸기 전 공개 버전·의존성·문서 경로를
   일관되게 정리하고 검증합니다. 이 저장소의 `main`에서 복구 통합 검사와
   생태계·설치 검사는 GitHub Actions의 수동 실행으로 다시 확인할 수 있습니다.

## 추가 검증: 독립 부트스트랩과 설치

정확한 v0.29.0 소스 `1c7da88b01e88317ff0238e063b45fcc54102411`과 위 표의
jihoop-boot `90d1ac4`를 사용하여 격리된 Linux 환경에서 `../jihoop-boot/verify .`를
실행했습니다. C11 변환기와 호스트 C 컴파일러로 두 Linux 타깃의 시드를 새로 만들고
과거 시드를 실행하지 않은 상태에서 모든 바이트가 일치함을 확인했습니다.

- x86-64: `efad621cec9b7f281979121c77c631a4eaf8b7278ea06814ac6d5e4aad5085bd`
- AArch64: `dc8fa1f10a05071a91e767b9b8ef031097170cb6c580b5d8351bfadf5c261c61`

이것은 **v0.29.0 시드**의 독립적 재현 확인입니다. 이후 정식 v0.33.0 릴리스
후보의 두 Linux 시드도 같은 C11 변환기로 독립 재현해 모든 바이트가
일치했습니다. 압축을 푼 바이너리의 SHA-256은 다음과 같습니다.

- x86-64: `70223fc4ba5d114673049dce7ad3cd9d2b602b21c2266920f005890b9e99b962`
- AArch64: `a71c3f83e902c2c6dafde14e1a9de1d758d3108ae36623fcd4f6951dd90ff45d`

두 검사는 컴파일러 의미론이나 새 바이너리 전체의 형식증명이 아닙니다.

Linux x86-64 복구 커밋 `e5dc246`에서 최적화된 jihoop과 jproof, 같은 버전의
라이브러리와 문서를 별도 디렉터리에 설치하고 압축·추출·이동한 뒤, 원본 소스가
없는 환경과 빈 PATH에서도 실행, 독립 증명 검사, 프로젝트 생성 및 CI를 확인했습니다.
당시 공개 릴리스나 기존 사용자 설치를 변경하지 않는 개발 패키지였습니다.
정식 v0.33.0 후보에서도 같은 [생태계·설치 검사](https://github.com/jihoop-lang/jihoop/actions/runs/53193329409)가
통과했으며, 공식 배포 파일은 위 릴리스 페이지에서 확인할 수 있습니다.
