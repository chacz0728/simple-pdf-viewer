# Simple PDF Viewer

A fast, lightweight desktop PDF sheet music viewer built with **PyQt6** and **PyMuPDF**.

![Simple PDF Viewer](screenshot.png)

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