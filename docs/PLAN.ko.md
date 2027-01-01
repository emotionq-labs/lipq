# lipq 프로젝트 기획안

**가칭 · 설계 초안** · [English](PLAN.md)

**lipq는 뮤직비디오의 보컬 구간에 영상 클립을 맞추고, 필요한 샷의 입 모양을 보정한 뒤 편집기로 돌려보내는 로컬 우선 오픈소스 도구다.** 첫 사용자는 촬영 영상이나 AI 생성 클립을 조합해 뮤직비디오를 만드는 1인 제작자다. CLI와 데스크톱 GUI에서 같은 작업 파일을 열 수 있다.

## 이름 후보

| 이름 | 적합한 방향 |
| --- | --- |
| **`lipq`** (립큐) | 입 모양이 핵심이라는 점이 바로 읽힌다. `lyricq`, `reelq`와 이름 체계가 이어지고 CLI 명령으로 쓰기 짧다. |
| `mouthq` (마우스큐) | 입 주변 영역 보정을 강조한다. 한국어로는 컴퓨터 마우스와 발음이 겹친다. |
| `vocalcutq` (보컬컷큐) | 보컬과 영상 컷을 다루는 도구라는 점이 분명하다. CLI 이름은 길어진다. |

공개 표시명은 **lipq — Music Video Lip Sync**, GitHub 저장소와 실행 파일은 `lipq`를 제안한다. `LipQ`는 공개 검색에서 립케어 브랜드로도 확인됐다. 소프트웨어 패키지명 사용 가능 여부와 상표 조사는 공개 전에 확인한다. [Skin Shop LipQ](https://skinshop.co.uk/collections/skin-shop-lipq)

## 두 가지 보정 방식

| 방식 | 언제 쓰나 | 동작 |
| --- | --- | --- |
| **타이밍 정렬** | 촬영본이나 생성 클립의 입 동작이 곡보다 일정하게 빠르거나 느릴 때 | 클립에 같은 곡·버전의 가이드 오디오가 있으면 지정한 배치 위치 주변에서 파형을 비교해 오프셋을 제안한다. 무음, 다른 테이크, 반복 후렴 등 일치 구간이 불확실하면 수동 기준점과 프레임 이동으로 검토한다. 모델 없이 실행한다. |
| **AI 입 모양 보정** | 클립이 무음이거나 입 동작이 실제 가사와 다를 때 | 선택한 보컬 구간을 입력으로 받아 대상 인물의 입 주변을 다시 합성한다. 보컬 스템을 우선 사용하고, 추적이 끊기거나 입이 가려진 구간은 원본 프레임을 사용하고 검토 대상으로 표시한다. |

타이밍 정렬은 v0.1에서 고정 오프셋을 다룬다. 구간별 속도 보정은 시작·끝 기준점을 쓰는 후속 기능이다. 최종 믹스는 기준 시간축에 고정한다. 배치 위치를 수정하면 타임라인에서 컷을 옮기고, 소스 오프셋을 수정하면 곡의 배치 위치와 컷 길이를 고정한 채 소스 In/Out을 함께 이동한다. 쓸 수 있는 소스 범위를 벗어나면 사용자가 시작점이나 길이를 조정할 수 있도록 알려준다. 파형 일치 점수는 오디오 정렬 제안에만 사용한다. 실제 입 모양은 최종 믹스와 함께 재생해 별도로 평가한다.

## 한 클립의 작업 흐름

1. 최종 믹스 WAV, 보컬 스템 WAV(선택), 영상 MP4 또는 MOV를 불러온다. 스템이 믹스와 같은 기준점에서 시작하는지 확인하고 다르면 오프셋을 지정한다.
2. 곡 파형에서 후렴·벌스의 원하는 위치를 선택한다. v0.3에서는 `lyricq` JSON의 가사 행을 구간 찾기용 마커로 가져온다.
3. 클립의 소스 In/Out과 곡에서의 배치 위치를 정한다. 자동 정렬 제안을 검토하거나 프레임 단위로 조정한다. 입 모양을 바꿔야 하는 컷은 지원하는 모델로 선택 구간만 처리한다.
4. 최종 믹스를 들으면서 원본과 결과를 같은 시점에 비교한다. 자음 시작, 길게 끄는 모음, 보컬이 쉬는 구간을 확인하고 필요할 때 해당 샷만 다시 처리한다.
5. 무음 보정 클립, 기준 믹스 WAV, 배치표 CSV를 내보낸다. 편집기에서 이미 최종 믹스를 쓰고 있다면 무음 클립만 교체한다. 검토용 MP4에는 그 구간의 최종 믹스를 넣을 수 있다.

`reelq` 또는 LTX Studio에서 내보낸 영상도 같은 방법으로 불러온다. `lyricq`는 가사 위치, `reelq`는 영상 입력, `lipq`는 샷별 보정을 맡는다. 초기 연결은 로컬 파일로 하고, 기준 믹스와 다른 버전에 맞춰 만든 가사 타임라인은 사람이 확인한다. [lyricq](https://github.com/emotionq-labs/lyricq) · [reelq](https://github.com/emotionq-labs/reelq)

## CLI와 GUI

CLI는 작업 파일로 샷을 반복 처리한다. `doctor`는 FFmpeg·인코더·모델 상태를 확인하고, `analyze`는 오프셋·경고·신뢰도를 반환한다. `preview`는 비교용 결과를 만들고 `approve`는 확인한 샷 상태를 저장한다. `export`는 승인한 샷을 내보낸다. 아래는 구현 전 명령 예시다. `--at`은 곡 시간축이고 `--source-in`은 클립 시간축이다. 오프셋은 검토한 값을 선택하며 음수는 영상 소스에서 더 앞선 프레임을 사용한다는 뜻이다.

```bash
lipq init --mix song.wav --vocals lead.wav -o mv.lipq.json
lipq add mv.lipq.json chorus.mp4 --id chorus --at 00:01:12.400 --source-in 1.0 --duration 6.0
lipq analyze mv.lipq.json --clip chorus --json
lipq adjust mv.lipq.json --clip chorus --offset-frames -2
lipq preview mv.lipq.json --clip chorus --mode align -o review.mp4
lipq approve mv.lipq.json --clip chorus
lipq export mv.lipq.json --target capcut -o ./handoff
```

GUI는 **클립 목록, 영상 미리보기, 곡 파형과 구간 선택**을 한 화면에 둔다. 필요한 조작은 원본/결과 전환, 프레임 앞뒤 이동, 수치 오프셋 입력, 선택 구간 재생, 정렬 제안 적용, 내보내기다. 입 모양 보정 백엔드를 켜면 인물 선택, 진행률·취소, 추적 실패 구간 표시를 제공한다. GUI 언어는 한국어·영어를 제안한다.

작업 파일 `.lipq.json`에는 스키마 버전, 미디어 상대 경로, 소스 범위, 곡 배치 시각, 수동 보정, 적용 모드와 모델 버전을 기록한다. 승인 뒤 관련 미디어나 설정을 바꾸면 해당 샷을 다시 검토 대상으로 표시한다. JSON 결과는 stdout, 진행 로그는 stderr로 보내고, 실행 환경 오류·입력 오류·검토 필요 상태는 종료 코드와 상태 값으로 구분한다. 입력과 기존 출력은 기본적으로 덮어쓰지 않고, 렌더링은 작업별 임시 위치에서 완료한 뒤 최종 위치로 이동한다.

## 편집기 연동

| 편집기 | 제안하는 방식 | 확인할 항목 |
| --- | --- | --- |
| **CapCut Desktop** | v0.1에서 컷 길이로 렌더한 H.264 MP4 무음 클립, 기준 WAV와 작업자용 배치표를 제공한다. 검토용 MP4에는 해당 구간의 AAC 오디오를 넣을 수 있다. 기존 타임라인에서 컷을 교체할 때는 무음 파일을 사용한다. | macOS에서 먼저 컷 교체를 실측한다. 교체 전후 시작 프레임, 길이, 최종 믹스 위치, 오디오 중복 여부와 세로 영상 회전을 확인한다. Windows는 검증된 버전을 호환표에 추가한다. 프로젝트 자동 배치는 공식 인터페이스를 확인한 뒤 검토한다. [CapCut 지원 형식](https://www.capcut.com/resource/best-video-format-for-editing) |
| **DaVinci Resolve** | 타임라인 교환의 첫 대상. `.otio`는 렌더 파일, 곡 시간축의 배치 위치, 렌더 파일 기준 In/Out과 한 개의 믹스 트랙을 참조한다. | 가져오기와 미디어 재연결, 컷 위치를 실제 편집기에서 검증한다. [Blackmagic Design OTIO 안내](https://documents.blackmagicdesign.com/SupportNotes/DaVinci_Resolve_18.5_New_Features_Guide.pdf#page=10) |
| **Final Cut Pro** | `.fcpxml`로 교환하는 어댑터를 후속으로 구현한다. | 문서 버전과 파일 경로, 프레임 단위를 실기에서 검증한다. [Apple XML 교환 가이드](https://support.apple.com/guide/final-cut-pro/verdbd66ae/mac) |
| **Adobe Premiere** | Final Cut Pro 7 계열 XML(`xmeml`) 교환을 후보로 둔다. | 지원하는 Premiere 버전에서 실제 가져오기를 검증한다. [Adobe XML 가져오기](https://helpx.adobe.com/ca/premiere/desktop/organize-media/import-files/migrate-from-final-cut-pro-x.html) · [OpenTimelineIO FCP 7 어댑터](https://github.com/OpenTimelineIO/otio-fcp-adapter) |

배치표는 렌더 파일명, **곡 시간축의 시작·끝**, **원본 소스의 In/Out**, **렌더 파일의 In/Out**, 출력 FPS와 보정 상태를 기록한다. 끝점은 구간에서 제외한다. 컷 길이로 렌더된 파일은 소스 In이 어디였든 렌더의 0프레임부터 사용한다. 첫 타임라인 어댑터의 범위는 기본 컷과 한 개의 기준 오디오 트랙이다. CapCut은 자체 AI 립싱크도 제공한다. lipq의 차별점은 같은 곡의 여러 샷을 로컬에서 관리하고 CLI로 반복 처리하며 편집기를 오갈 수 있는 작업 방식이다. [CapCut AI Lip Sync](https://www.capcut.com/tools/lip-sync)

## 구현 및 라이선스

- `lipq-core`는 Rust로 작성해 작업 파일, 시간 계산, 분석, 렌더링과 내보내기를 맡긴다. `lipq-cli`는 명령행 인터페이스, `lipq-gui`는 Tauri 2 데스크톱 UI를 담당한다. 두 진입점은 같은 Core를 사용한다. [Tauri 개발 환경](https://v2.tauri.app/start/prerequisites/)
- `ffprobe`로 코덱, 실제 프레임 타임스탬프, 회전, 오디오 길이를 확인하고 FFmpeg로 구간 렌더링과 오디오 합성을 처리한다. 소스 PTS, 오디오 샘플 기준 시간, 출력 프레임은 별도로 관리한다. VFR 입력은 타임스탬프 기반으로 해석하고, 편집기용 CFR 출력에는 선택한 FPS와 변환 정보를 기록한다. `24000/1001` 같은 프레임레이트는 유리수로 유지하며 시작·끝 위치의 프레임 반올림 규칙을 고정한다. 첫 배포는 사용자 시스템의 FFmpeg를 사용하는 방향으로 잡고, 번들 배포 여부는 빌드 옵션과 라이선스를 확인한 뒤 결정한다. [FFmpeg 라이선스](https://ffmpeg.org/legal.html)
- AI는 별도 Python 워커로 연결하고 모델별 입력 제약, 진행률, 결과 프레임과 실패 정보를 Core에 반환한다. 먼저 MuseTalk 1.5와 LatentSync를 재생성 후보로 비교한다. MuseTalk 문서는 코드·공식 가중치와 별개로 HDTF 및 서드파티 모델 조건을 확인하도록 안내한다. LatentSync도 코드와 체크포인트 조건을 각각 확인한다. Wav2Lip 공개 모델은 공식 문서에 상업적 사용 제한이 있어 배포 후보에서 제외한다. 앱 기본 설치에서 가중치는 별도이며, 라이선스가 확인된 엔진만 설치 선택지로 제공한다. [MuseTalk 라이선스 FAQ](https://github.com/TMElyralab/MuseTalk#commercial-use-faq) · [LatentSync](https://github.com/bytedance/LatentSync) · [Wav2Lip 사용 조건](https://github.com/poweredbyGEN/Wav2Lip/blob/main/README.md#disclaimer)
- 자체 코드 라이선스는 EmotionQ Labs의 `lyricq`, `masterq`와 같은 `MIT OR Apache-2.0`을 제안한다. `MODELS.md`에 모델 버전, 가중치 출처와 사용·재배포 조건, 보조 모델, 실측 하드웨어를 남긴다. 사용자가 제공하고 사용 권한이 있는 영상·음원을 로컬에서 처리한다. 예제에는 재배포 권한이 확인된 원본 영상과 자체 보컬만 쓴다.

## 로컬 파일과 프로세스 보안

- 작업 파일을 열면 미디어 참조를 프로젝트 폴더 기준으로 해석한다. 폴더 밖의 미디어는 사용자가 직접 지정하거나 다시 연결한 파일만 사용한다. 심볼릭 링크를 해석한 실제 경로도 같은 규칙을 적용한다. 원격 URL과 외부 참조를 포함하는 재생목록은 입력 범위에서 제외하며, FFmpeg·ffprobe의 입력 프로토콜도 필요한 로컬 프로토콜로 제한한다. [FFmpeg 프로토콜 옵션](https://ffmpeg.org/ffmpeg-protocols.html#Protocol-Options)
- Core가 FFmpeg·ffprobe·Python 워커 실행 파일과 인자를 정하고 셸을 거치지 않고 호출한다. 프로젝트나 미디어 메타데이터가 실행 파일 또는 임의 옵션을 지정할 수 없도록 한다. Tauri는 번들된 화면에 필요한 명령만 노출한다. [Rust 프로세스 인자](https://doc.rust-lang.org/std/process/struct.Command.html#method.arg) · [Tauri Capabilities](https://v2.tauri.app/security/capabilities/)
- 작업별 임시 폴더에 렌더 파일을 만들고, 취소·실패 시 해당 작업이 생성한 임시 파일만 정리한다. 내보내기 경로는 사용자가 선택한 출력 폴더 안으로 제한한다. 모델은 확인된 버전과 출처만 안내하고 설치는 별도로 선택하도록 한다. 영상·음원은 로컬에서 처리하며 기본 로그에는 전체 미디어 경로를 남기지 않는다.

## 개발 순서와 완료 기준

| 단계 | 범위 | 완료 기준 |
| --- | --- | --- |
| **기술 검증** | 제품용 CLI·GUI를 만들기 전에 5–10초짜리 단일 인물 AI 클립 하나를 한국어 보컬 스템으로 보정한다. 결과를 최종 믹스와 비교하고 CapCut에서 컷 하나를 교체한다. | 원본·보정본을 같은 곡 위치에서 재생해 자음, 롱톤, 무보컬 구간을 검토한다. 컷 시작 프레임·길이·믹스 위치가 교체 전후 일치하는지 기록한다. Apple Silicon과 NVIDIA는 모델별 실행 여부, 소요 시간, 메모리, 코드·가중치·보조 모델 조건을 따로 확인한다. |
| **v0.1 정렬 프리뷰** | macOS Apple Silicon 우선. CLI·GUI 공용 작업 파일, 수동/자동 오프셋, 비교 재생, CapCut용 폴더. Windows는 입출력과 GUI 실기 검증 후 추가한다. | 양·음 오프셋을 넣은 가이드에서 잔여 오차가 출력 기준 1프레임 이내인지 확인한다. 무음·반복 후렴에서 불확실한 제안은 검토 대상으로 표시한다. 24·23.976·30fps와 VFR 세로 샘플에서 회전·길이를 검증한다. 폴더 외부 미디어 참조, 원격 URL, 출력명 충돌, 취소 후 정리를 테스트한다. |
| **v0.2 입 모양 보정 베타** | 검증을 통과한 로컬 모델 한 개로 단일 인물·단일 샷과 선택 구간 재렌더를 지원한다. 앱과 AI 백엔드의 지원 플랫폼을 각각 표시한다. | 한국어·영어 대표 샷 10개의 원본·보정본을 같은 시점에서 비교한다. 예비 합격 기준은 두 검토자 모두 타이밍과 얼굴 자연스러움을 편집에 쓸 수 있다고 평가한 샷이 8개 이상인 경우다. 빠른 랩·측면·가림·다인물은 별도 실패 사례로 기록한다. 가중치와 보조 모델의 사용·배포 조건 검토를 마친 뒤 해당 엔진을 공개한다. |
| **v0.3 타임라인과 일괄 작업** | 여러 샷 일괄 처리, `lyricq` JSON 마커, DaVinci Resolve OTIO, 후속 XML 어댑터. | 재가져온 컷의 위치와 길이가 기준 타임라인에서 1프레임 이내이고, 이동한 폴더에서도 미디어를 다시 연결할 수 있다. 실제로 검증한 편집기 버전과 플랫폼을 호환표에 기록한다. |

v0.1은 타이밍 정렬 프리뷰로 제공한다. **입 모양이 바뀌는 첫 공개 데모는 v0.2의 품질·라이선스 기준을 통과한 뒤 공개**하고, 데모에 사용한 플랫폼과 모델 버전을 명시한다.

## 오픈소스 공개 준비

- 저장소 후보는 `emotionq-labs/lipq`다. 영문 설명은 `Local-first music video lip sync with a CLI, desktop app, and editor handoff.`를 제안한다. GitHub topics 후보는 `lip-sync`, `music-video`, `video-editing`, `ffmpeg`, `tauri`다.
- EmotionQ Labs 정책에 맞춰 영어·한국어 README, CONTRIBUTING, CHANGELOG, ROADMAP, HISTORY를 준비한다. CLI 도움말과 런타임 메시지는 영어로 제공한다. `develop`을 기본 브랜치로 두고, `feature/*`에서 PR을 열어 `branch-policy`와 지원 플랫폼의 CI를 검증한다. GitHub 공개, 저장소 설정 적용, push, PR, 태그와 릴리스는 사용자 승인 범위에서 진행한다.
- 첫 공개물은 GitHub Releases의 CLI·GUI, 한국어·영어 빠른 시작, 짧은 전후 비교 영상, 입력 샘플, 편집기 호환표로 구성한다. 릴리스 노트는 두 언어로 작성하고, 릴리스 태그와 앱 버전을 맞춘다.
