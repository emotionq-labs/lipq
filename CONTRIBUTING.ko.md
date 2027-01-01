# lipq 기여 안내

**한국어** · [English](CONTRIBUTING.md)

## 브랜치와 PR

- `develop`에서 `feature/<name>` 또는 `bugfix/<name>`을 만들고 `develop`을 대상으로 PR을 엽니다.
- `main`으로 병합하는 PR에는 `release/<X.Y.Z>` 또는 `hotfix/<X.Y.Z>`를 사용합니다. 릴리스 또는 핫픽스 뒤에는 `chore/backmerge-v<X.Y.Z>`에서 `develop`으로 변경사항을 되돌립니다.
- 대상 브랜치의 최신 변경을 반영하고 필수 검사를 통과합니다. PR은 merge commit으로 병합합니다. `main`과 `develop`에는 PR이 필요합니다.
- 커밋 메시지는 한국어로 씁니다. PR 설명과 릴리스 노트는 영어·한국어로 작성하고, 문서의 두 언어 버전을 같은 PR에서 갱신합니다.

## Push 전 확인

`python3 scripts/check_docs.py`와 `git diff --check`를 실행합니다. 공개 테스트 샘플은 재배포 권한이 확인된 미디어를 사용합니다. 커밋 전에는 설정된 pre-commit hook과 staged 보안 검사를 실행합니다.

Rust 워크스페이스가 추가되면 설정된 포맷, 린트, 테스트 명령도 실행합니다.

## 릴리스

첫 앱 빌드와 릴리스 워크플로는 [로드맵](docs/ROADMAP.ko.md)에서 관리합니다. 릴리스 준비 시 두 언어의 변경 이력을 갱신하고, 릴리스 브랜치를 `main`에 병합한 뒤 앱 버전과 일치하는 annotated tag `vX.Y.Z`를 사용합니다. 릴리스 변경사항은 PR을 통해 `develop`으로 되돌립니다.

## 라이선스

기여물은 [MIT](LICENSE-MIT) 또는 [Apache-2.0](LICENSE-APACHE) 중 하나를 수신자가 선택해 이용할 수 있습니다.
