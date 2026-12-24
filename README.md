# Pro Score Viewer

**English** | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [Español](README.es.md)

A fast, lightweight desktop PDF sheet music viewer built with **PyQt6** and **PyMuPDF**.

![Pro Score Viewer](screenshot.png)

## Features

- **1-Page / 2-Page Spread View**: Read sheet music side by side like a real book.
- **Light / Dark Mode**: Switch both the UI theme and score colors with a single click.
- **Highlighter & Eraser (Embedded in PDF)**: Customize color, width, and opacity. Annotations are **automatically saved directly to the original PDF file** as Ink Annotations (Undo/Redo supported).
- **Quick Search & Drag Reordering**: Instantly jump to any score with `Ctrl + Tab` and reorder the sidebar list via drag and drop.
- **Automatic Reading History**: Remembers the last viewed page for each score.
- **8 UI Languages**: English, 한국어, 日本語, 简体中文, Français, Português, Deutsch, Español.

> **Note**: Highlighter markings and erasures are saved **directly to the original PDF file**. Please back up important originals before annotating.

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `→` / `↓` / `PageDown` / `Space` | Next page |
| `←` / `↑` / `PageUp` | Previous page |
| `Ctrl + Wheel` or `Ctrl + Drag` | Zoom in / out |
| `Ctrl + 0` | Reset zoom |
| `Ctrl + Tab` | Quick score search |
| `Ctrl + B` | Toggle sidebar |
| `Ctrl + N` | Add score files |
| `Ctrl + O` | Change music folder |
| `Ctrl + Z` / `Ctrl + Y` | Undo / Redo |
| `F4` / `ESC` | Toggle fullscreen / Exit tool or fullscreen |

## Installation & Run

Python 3.10+ is recommended.

```bash
pip install -r requirements.txt
python main.py
```

## License

This project is licensed under the [MIT License](LICENSE).


# Pro Score Viewer

[English](README.md) | **한국어** | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [Español](README.es.md)

악보 연주자와 학습자를 위한 가볍고 빠른 데스크톱 PDF 악보 뷰어입니다. **PyQt6**와 **PyMuPDF** 기반으로 제작되었습니다.

![Pro Score Viewer](screenshot.png)

## 주요 기능

- **1쪽 / 2쪽 펼침면 보기**: 실제 악보책처럼 양면 보기를 지원합니다.
- **라이트 / 다크 모드**: 버튼 한 번으로 전체 UI 테마와 악보 색상을 함께 전환합니다.
- **형광펜 & 지우개 (PDF 직접 내장)**: 색상, 굵기, 투명도를 조절해 악보 위에 바로 표시할 수 있으며, 변경 사항은 **원본 PDF 파일에 직접 주석(Ink Annotation)으로 자동 저장**됩니다. (실행 취소 / 다시 실행 지원)
- **빠른 검색 & 드래그 정렬**: `Ctrl + Tab`으로 곡명을 즉시 검색하고, 사이드바에서 드래그 앤 드롭으로 순서를 바꿀 수 있습니다.
- **열람 기록 자동 저장**: 파일별 마지막으로 보던 페이지를 기억합니다.
- **8개 국어 UI 지원**: 한국어, English, 日本語, 简体中文, Français, Português, Deutsch, Español

> **주의**: 형광펜 필기 및 지우개 수정 내역은 **원본 PDF 파일에 직접 저장**됩니다. 중요한 원본 파일은 미리 백업해 두세요.

## 단축키

| 단축키 | 동작 |
| :--- | :--- |
| `→` / `↓` / `PageDown` / `Space` | 다음 페이지 |
| `←` / `↑` / `PageUp` | 이전 페이지 |
| `Ctrl + 휠` 또는 `Ctrl + 드래그` | 확대 / 축소 |
| `Ctrl + 0` | 배율 초기화 |
| `Ctrl + Tab` | 악보 빠른 검색 |
| `Ctrl + B` | 사이드바 접기 / 펼치기 |
| `Ctrl + N` | 악보 파일 추가 |
| `Ctrl + O` | 악보 폴더 변경 |
| `Ctrl + Z` / `Ctrl + Y` | 실행 취소 / 다시 실행 |
| `F4` / `ESC` | 전체화면 전환 / 도구·전체화면 해제 |

## 설치 및 실행

Python 3.10 이상 환경을 권장합니다.

```bash
pip install -r requirements.txt
python main.py
```

## 라이선스

이 프로젝트는 [MIT License](LICENSE)를 따릅니다.


# Pro Score Viewer

[English](README.md) | [한국어](README.ko.md) | **简体中文** | [日本語](README.ja.md) | [Español](README.es.md)

一款专为乐谱演奏者和学习者打造的轻量、快速桌面端 PDF 乐谱阅读器，基于 **PyQt6** 和 **PyMuPDF** 开发。

![Pro Score Viewer](screenshot.png)

## 主要功能

- **单页 / 双页跨页视图**：像真实乐谱书一样支持双页并排显示。
- **浅色 / 深色模式**：一键同时切换界面主题与乐谱反色。
- **荧光笔与橡皮擦（内嵌保存至 PDF）**：可自定义颜色、粗细与透明度，标记内容会作为 Ink 批注**自动直接保存到原 PDF 文件中**（支持撤销 / 重做）。
- **快速搜索与拖拽排序**：使用 `Ctrl + Tab` 快速搜索曲目，可在侧边栏通过拖拽调整列表顺序。
- **自动记忆阅读进度**：记住每份乐谱上次浏览的页码。
- **支持 8 种界面语言**：English、한국어、日本語、简体中文、Français、Português、Deutsch、Español。

> **注意**：荧光笔标记和擦除操作会**直接修改并保存到原 PDF 文件**。请在批注前备份重要的原始文件。

## 快捷键

| 快捷键 | 功能 |
| :--- | :--- |
| `→` / `↓` / `PageDown` / `Space` | 下一页 |
| `←` / `↑` / `PageUp` | 上一页 |
| `Ctrl + 滚轮` 或 `Ctrl + 拖拽` | 放大 / 缩小 |
| `Ctrl + 0` | 重置缩放 |
| `Ctrl + Tab` | 快速搜索乐谱 |
| `Ctrl + B` | 切换侧边栏 |
| `Ctrl + N` | 添加乐谱文件 |
| `Ctrl + O` | 更改乐谱文件夹 |
| `Ctrl + Z` / `Ctrl + Y` | 撤销 / 重做 |
| `F4` / `ESC` | 切换全屏 / 退出工具或全屏 |

## 安装与运行

建议使用 Python 3.10 及以上版本。

```bash
pip install -r requirements.txt
python main.py
```

## 许可证

本项目采用 [MIT License](LICENSE) 开源许可协议。


# Pro Score Viewer

[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | **日本語** | [Español](README.es.md)

演奏者や学習者のための、軽量で高速なデスクトップ向け PDF 楽譜ビューアーです。**PyQt6** と **PyMuPDF** で構築されています。

![Pro Score Viewer](screenshot.png)

## 主な機能

- **単一ページ / 見開き2ページ表示**：実際の楽譜集のように見開きで閲覧できます。
- **ライト / ダークモード**：ワンクリックで UI テーマと楽譜の色をまとめて切り替えられます。
- **マーカー & 消しゴム（PDF 直接埋め込み）**：色・太さ・透明度を自由に調整でき、書き込み内容はインク注釈として**元の PDF ファイルに直接自動保存**されます（元に戻す / やり直す対応）。
- **クイック検索 & ドラッグ並べ替え**：`Ctrl + Tab` で曲名を素早く検索し、サイドバー内でドラッグ＆ドロップによる並べ替えが可能です。
- **閲覧履歴の自動保存**：楽譜ごとに最後に開いたページを記憶します。
- **8言語の UI 対応**：English、한국어、日本語、简体中文、Français、Português、Deutsch、Español。

> **注意**：マーカーの書き込みや消去内容は**元の PDF ファイルに直接保存**されます。大切な原本ファイルは事前にバックアップしてください。

## ショートカットキー

| ショートカット | 動作 |
| :--- | :--- |
| `→` / `↓` / `PageDown` / `Space` | 次のページ |
| `←` / `↑` / `PageUp` | 前のページ |
| `Ctrl + ホイール` または `Ctrl + ドラッグ` | 拡大 / 縮小 |
| `Ctrl + 0` | 倍率リセット |
| `Ctrl + Tab` | 楽譜クイック検索 |
| `Ctrl + B` | サイドバーの切り替え |
| `Ctrl + N` | 楽譜ファイルを追加 |
| `Ctrl + O` | 楽譜フォルダを変更 |
| `Ctrl + Z` / `Ctrl + Y` | 元に戻す / やり直す |
| `F4` / `ESC` | 全画面表示 / ツール・全画面解除 |

## インストールと実行

Python 3.10 以上を推奨します。

```bash
pip install -r requirements.txt
python main.py
```

## ライセンス

このプロジェクトは [MIT License](LICENSE) の下で公開されています。


# Pro Score Viewer

[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | **Español**

Un visor de partituras PDF ligero y rápido para escritorio, desarrollado con **PyQt6** y **PyMuPDF**.

![Pro Score Viewer](screenshot.png)

## Características

- **Vista de 1 o 2 páginas**: Lee tus partituras en doble página como en un libro real.
- **Modo claro / oscuro**: Cambia el tema de la interfaz y los colores de la partitura con un solo clic.
- **Resaltador y borrador (integrados en el PDF)**: Personaliza color, grosor y opacidad. Las anotaciones se **guardan automáticamente directamente en el archivo PDF original** como anotaciones de tinta (compatible con deshacer y rehacer).
- **Búsqueda rápida y reordenamiento**: Salta al instante a cualquier partitura con `Ctrl + Tab` y reorganiza la barra lateral arrastrando y soltando.
- **Historial de lectura automático**: Recuerda la última página consultada en cada archivo.
- **8 idiomas de interfaz**: English, 한국어, 日本語, 简体中文, Français, Português, Deutsch, Español.

> **Nota**: Los trazos del resaltador y los borrados se guardan **directamente en el archivo PDF original**. Haz una copia de seguridad de los archivos importantes antes de anotar.

## Atajos de teclado

| Atajo | Acción |
| :--- | :--- |
| `→` / `↓` / `PageDown` / `Space` | Página siguiente |
| `←` / `↑` / `PageUp` | Página anterior |
| `Ctrl + Rueda` o `Ctrl + Arrastrar` | Acercar / alejar |
| `Ctrl + 0` | Restablecer zoom |
| `Ctrl + Tab` | Búsqueda rápida de partituras |
| `Ctrl + B` | Mostrar / ocultar barra lateral |
| `Ctrl + N` | Añadir archivos de partituras |
| `Ctrl + O` | Cambiar carpeta de partituras |
| `Ctrl + Z` / `Ctrl + Y` | Deshacer / rehacer |
| `F4` / `ESC` | Pantalla completa / salir de herramienta o pantalla completa |

## Instalación y ejecución

Se recomienda Python 3.10 o superior.

```bash
pip install -r requirements.txt
python main.py
```

## Licencia

Este proyecto está bajo la licencia [MIT License](LICENSE).