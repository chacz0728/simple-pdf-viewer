import os
import sys
import json
import shutil
import collections
import fitz  # PyMuPDF

# PyMuPDF 안티앨리어싱 최대치 설정 (악보 오선/작은 글씨 선명도 향상)
fitz.TOOLS.set_aa_level(8)

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QListWidget,
    QSplitter,
    QDialog,
    QLineEdit,
    QScrollArea,
    QFileDialog,
    QToolBar,
    QPushButton,
    QMenu,
    QSlider,
    QColorDialog,
    QWidgetAction,
)
from PyQt6.QtGui import (
    QImage,
    QPixmap,
    QKeySequence,
    QWheelEvent,
    QMouseEvent,
    QAction,
    QActionGroup,
    QShortcut,
    QPainter,
    QPen,
    QColor,
    QIcon,
)
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtCore import (
    Qt,
    QPoint,
    QPointF,
    QSize,
    QByteArray,
    QThread,
    pyqtSignal,
    QTimer,
    QMutex,
    QMutexLocker,
)

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SETTINGS_FILE = os.path.join(BASE_DIR, "viewer_config.json")
DEFAULT_MUSIC_DIR = ""

SVG_ICONS = {
    "sidebar": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/>
    </svg>""",
    "add_file": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
        <polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/>
    </svg>""",
    "trash": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="3 6 5 6 21 6"/>
        <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
        <path d="M10 11v6"/><path d="M14 11v6"/>
        <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
    </svg>""",
    "refresh": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 12a9 9 0 1 1-2.64-6.36L21 8"/>
        <polyline points="21 3 21 8 16 8"/>
    </svg>""",
    "two_page": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
        <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
    </svg>""",
    "one_page": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="5" y="3" width="14" height="18" rx="2"/>
        <line x1="9" y1="8" x2="15" y2="8"/><line x1="9" y1="12" x2="15" y2="12"/><line x1="9" y1="16" x2="13" y2="16"/>
    </svg>""",
    "moon": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
    </svg>""",
    "sun": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="5"/>
        <line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/>
        <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
        <line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/>
        <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>
    </svg>""",
    "highlighter": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="m9 11-6 6v3h9l3-3"/>
        <path d="m22 12-4.6 4.6a2 2 0 0 1-2.8 0l-5.2-5.2a2 2 0 0 1 0-2.8L14 4"/>
    </svg>""",
    "chevron_down": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="6 9 12 15 18 9"/>
    </svg>""",
    "eraser": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/>
        <path d="M22 21H7"/><path d="m5 11 9 9"/>
    </svg>""",
    "undo": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/>
    </svg>""",
    "redo": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3l3 2.7"/>
    </svg>""",
    "fullscreen": """<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/>
        <line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/>
    </svg>""",
}


def make_svg_icon(name: str, color: str = "#333333", size: int = 20) -> QIcon:
    svg_data = SVG_ICONS[name].format(color=color).encode("utf-8")
    renderer = QSvgRenderer(QByteArray(svg_data))
    pixmap = QPixmap(size * 2, size * 2)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(2.0)
    return QIcon(pixmap)


TRANSLATIONS = {
    "en": {
        "file": "&File",
        "add_files": "Add Score Files... (&A)",
        "open_folder": "Change Music Folder... (&O)",
        "exit": "Exit (&X)",
        "view": "&View",
        "toggle_sidebar": "Toggle Sidebar",
        "two_page": "Two-Page Spread",
        "dark_mode": "Dark / Light Mode",
        "fullscreen": "Full Screen (F4)",
        "navigate": "&Navigate",
        "quick_search": "Quick Score Search...",
        "settings": "&Settings",
        "language": "Language",
        "btn_sidebar": "Toggle Sidebar (Ctrl+B)",
        "btn_add": "Add Score Files (Ctrl+N)",
        "btn_remove": "Remove",
        "btn_refresh": "Refresh",
        "two_page_btn": "2-Page View",
        "one_page_btn": "1-Page View",
        "btn_fullscreen": "Full Screen (F4)",
        "ready": "Ready",
        "no_score": "No Score",
        "empty_hint": "Select a music folder (Ctrl+O)\nor add PDF score files (Ctrl+N) to begin.",
        "loading": "Loading...",
        "saving": "Saving...",
        "saved": "Saved",
        "search_placeholder": "Search scores (ESC to close)...",
        "quick_title": "Quick Score Jump",
        "ctx_remove": "Remove '{}' from list",
        "ctx_add": "Add Score Files...",
        "ctx_refresh": "Refresh Folder",
        "dlg_add_title": "Select Score Files to Add",
        "dlg_folder_title": "Select Music Folder",
        "tool_highlighter": "Highlighter (Click again or ▾ for options)",
        "tool_eraser": "Eraser (Drag over strokes to delete)",
        "tool_undo": "Undo (Ctrl+Z)",
        "tool_redo": "Redo (Ctrl+Y)",
        "pen_color": "Color",
        "pen_width": "Width",
        "pen_opacity": "Opacity",
        "custom_color": "Custom...",
    },
    "ko": {
        "file": "파일(&F)",
        "add_files": "악보 파일 추가... (&A)",
        "open_folder": "악보 폴더 변경... (&O)",
        "exit": "종료 (&X)",
        "view": "보기(&V)",
        "toggle_sidebar": "사이드바 접기/펼치기",
        "two_page": "2쪽 보기 (펼침면)",
        "dark_mode": "다크 / 라이트 모드",
        "fullscreen": "전체화면 (F4)",
        "navigate": "이동(&G)",
        "quick_search": "악보 빠른 검색...",
        "settings": "설정(&S)",
        "language": "언어 (Language)",
        "btn_sidebar": "사이드바 접기/펼치기 (Ctrl+B)",
        "btn_add": "악보 파일 추가 (Ctrl+N)",
        "btn_remove": "제거",
        "btn_refresh": "새로고침",
        "two_page_btn": "2쪽 보기 (펼침면)",
        "one_page_btn": "1쪽 보기",
        "btn_fullscreen": "전체화면 (F4)",
        "ready": "준비됨",
        "no_score": "악보 없음",
        "empty_hint": "악보 폴더를 선택(Ctrl+O)하거나\nPDF 악보 파일을 추가(Ctrl+N)해 주세요.",
        "loading": "로딩 중...",
        "saving": "PDF 저장 중...",
        "saved": "저장됨",
        "search_placeholder": "곡명 검색 (ESC로 닫기)...",
        "quick_title": "악보 빠른 선택",
        "ctx_remove": "'{}' 목록에서 제거",
        "ctx_add": "새 악보 파일 추가...",
        "ctx_refresh": "폴더 새로고침",
        "dlg_add_title": "추가할 악보 파일 선택",
        "dlg_folder_title": "악보 폴더 선택",
        "tool_highlighter": "형광펜 (우클릭 또는 ▾ 버튼으로 색상/굵기 설정)",
        "tool_eraser": "지우개 (획을 긁어서 삭제)",
        "tool_undo": "실행 취소 (Ctrl+Z)",
        "tool_redo": "다시 실행 (Ctrl+Y)",
        "pen_color": "색상",
        "pen_width": "굵기",
        "pen_opacity": "투명도",
        "custom_color": "직접...",
    },
    "ja": {
        "file": "ファイル(&F)",
        "add_files": "楽譜ファイルを追加... (&A)",
        "open_folder": "楽譜フォルダを変更... (&O)",
        "exit": "終了 (&X)",
        "view": "表示(&V)",
        "toggle_sidebar": "サイドバーの切り替え",
        "two_page": "見開き2ページ表示",
        "dark_mode": "ダーク / ライトモード",
        "fullscreen": "全画面表示 (F4)",
        "navigate": "移動(&G)",
        "quick_search": "楽譜クイック検索...",
        "settings": "設定(&S)",
        "language": "言語 (Language)",
        "btn_sidebar": "サイドバー",
        "btn_add": "追加",
        "btn_remove": "削除",
        "btn_refresh": "更新",
        "two_page_btn": "見開き表示",
        "one_page_btn": "単一表示",
        "btn_fullscreen": "全画面",
        "ready": "準備完了",
        "no_score": "楽譜なし",
        "empty_hint": "楽譜フォルダを選択(Ctrl+O)するか、\nPDF楽譜ファイルを追加(Ctrl+N)してください。",
        "loading": "読み込み中...",
        "saving": "保存中...",
        "saved": "保存済み",
        "search_placeholder": "曲名検索 (ESCで閉じる)...",
        "quick_title": "楽譜クイック選択",
        "ctx_remove": "'{}' をリストから削除",
        "ctx_add": "楽譜ファイルを追加...",
        "ctx_refresh": "フォルダを更新",
        "dlg_add_title": "追加する楽譜ファイルを選択",
        "dlg_folder_title": "楽譜フォルダを選択",
        "tool_highlighter": "マーカー",
        "tool_eraser": "消しゴム",
        "tool_undo": "元に戻す (Ctrl+Z)",
        "tool_redo": "やり直す (Ctrl+Y)",
        "pen_color": "色",
        "pen_width": "太さ",
        "pen_opacity": "透明度",
        "custom_color": "選択...",
    },
    "zh": {
        "file": "文件(&F)",
        "add_files": "添加乐谱文件... (&A)",
        "open_folder": "更改乐谱文件夹... (&O)",
        "exit": "退出 (&X)",
        "view": "视图(&V)",
        "toggle_sidebar": "切换侧边栏",
        "two_page": "双页跨页视图",
        "dark_mode": "深色 / 浅色模式",
        "fullscreen": "全屏 (F4)",
        "navigate": "导航(&G)",
        "quick_search": "快速乐谱搜索...",
        "settings": "设置(&S)",
        "language": "语言 (Language)",
        "btn_sidebar": "侧边栏",
        "btn_add": "添加",
        "btn_remove": "移除",
        "btn_refresh": "刷新",
        "two_page_btn": "双页模式",
        "one_page_btn": "单页模式",
        "btn_fullscreen": "全屏",
        "ready": "就绪",
        "no_score": "无乐谱",
        "empty_hint": "请选择乐谱文件夹 (Ctrl+O)\n或添加 PDF 乐谱文件 (Ctrl+N)。",
        "loading": "加载中...",
        "saving": "正在保存...",
        "saved": "已保存",
        "search_placeholder": "搜索曲目 (ESC退出)...",
        "quick_title": "快速跳转乐谱",
        "ctx_remove": "从列表中移除 '{}'",
        "ctx_add": "添加新乐谱文件...",
        "ctx_refresh": "刷新文件夹",
        "dlg_add_title": "选择要添加的乐谱文件",
        "dlg_folder_title": "选择乐谱文件夹",
        "tool_highlighter": "荧光笔",
        "tool_eraser": "橡皮擦",
        "tool_undo": "撤销 (Ctrl+Z)",
        "tool_redo": "重做 (Ctrl+Y)",
        "pen_color": "颜色",
        "pen_width": "粗细",
        "pen_opacity": "透明度",
        "custom_color": "自定义...",
    },
    "fr": {
        "file": "&Fichier",
        "add_files": "Ajouter des partitions... (&A)",
        "open_folder": "Changer le dossier... (&O)",
        "exit": "Quitter (&X)",
        "view": "&Affichage",
        "toggle_sidebar": "Afficher/Masquer la barre",
        "two_page": "Double page (Face à face)",
        "dark_mode": "Mode sombre / clair",
        "fullscreen": "Plein écran (F4)",
        "navigate": "&Navigation",
        "quick_search": "Recherche rapide...",
        "settings": "&Paramètres",
        "language": "Langue (Language)",
        "btn_sidebar": "Barre latérale",
        "btn_add": "Ajouter",
        "btn_remove": "Supprimer",
        "btn_refresh": "Actualiser",
        "two_page_btn": "Mode 2 Pages",
        "one_page_btn": "Mode 1 Page",
        "btn_fullscreen": "Plein écran",
        "ready": "Prêt",
        "no_score": "Aucune partition",
        "empty_hint": "Sélectionnez un dossier (Ctrl+O)\nou ajoutez des fichiers PDF (Ctrl+N).",
        "loading": "Chargement...",
        "saving": "Enregistrement...",
        "saved": "Enregistré",
        "search_placeholder": "Rechercher (Échap pour fermer)...",
        "quick_title": "Sélection rapide",
        "ctx_remove": "Supprimer '{}' de la liste",
        "ctx_add": "Ajouter des partitions...",
        "ctx_refresh": "Actualiser le dossier",
        "dlg_add_title": "Sélectionner des partitions",
        "dlg_folder_title": "Sélectionner le dossier",
        "tool_highlighter": "Surligneur",
        "tool_eraser": "Gomme",
        "tool_undo": "Annuler (Ctrl+Z)",
        "tool_redo": "Rétablir (Ctrl+Y)",
        "pen_color": "Couleur",
        "pen_width": "Épaisseur",
        "pen_opacity": "Opacité",
        "custom_color": "Perso...",
    },
    "pt": {
        "file": "&Arquivo",
        "add_files": "Adicionar partituras... (&A)",
        "open_folder": "Alterar pasta de músicas... (&O)",
        "exit": "Sair (&X)",
        "view": "&Exibir",
        "toggle_sidebar": "Alternar barra lateral",
        "two_page": "Modo 2 Páginas",
        "dark_mode": "Modo escuro / claro",
        "fullscreen": "Tela cheia (F4)",
        "navigate": "&Navegar",
        "quick_search": "Busca rápida...",
        "settings": "&Configurações",
        "language": "Idioma (Language)",
        "btn_sidebar": "Barra Lateral",
        "btn_add": "Adicionar",
        "btn_remove": "Remover",
        "btn_refresh": "Atualizar",
        "two_page_btn": "Visão 2 Págs",
        "one_page_btn": "Visão 1 Pág",
        "btn_fullscreen": "Tela cheia",
        "ready": "Pronto",
        "no_score": "Sem partitura",
        "empty_hint": "Selecione uma pasta (Ctrl+O)\nou adicione arquivos PDF (Ctrl+N).",
        "loading": "Carregando...",
        "saving": "Salvando...",
        "saved": "Salvo",
        "search_placeholder": "Buscar partitura (ESC para fechar)...",
        "quick_title": "Salto Rápido",
        "ctx_remove": "Remover '{}' da lista",
        "ctx_add": "Adicionar arquivos...",
        "ctx_refresh": "Atualizar pasta",
        "dlg_add_title": "Selecionar partituras",
        "dlg_folder_title": "Selecionar pasta",
        "tool_highlighter": "Marca-texto",
        "tool_eraser": "Borracha",
        "tool_undo": "Desfazer (Ctrl+Z)",
        "tool_redo": "Refazer (Ctrl+Y)",
        "pen_color": "Cor",
        "pen_width": "Espessura",
        "pen_opacity": "Opacidade",
        "custom_color": "Outro...",
    },
    "de": {
        "file": "&Datei",
        "add_files": "Notendateien hinzufügen... (&A)",
        "open_folder": "Notenordner ändern... (&O)",
        "exit": "Beenden (&X)",
        "view": "&Ansicht",
        "toggle_sidebar": "Seitenleiste umschalten",
        "two_page": "Doppelseitige Ansicht",
        "dark_mode": "Dunkel- / Hellmodus",
        "fullscreen": "Vollbild (F4)",
        "navigate": "&Navigation",
        "quick_search": "Schnellsuche...",
        "settings": "&Einstellungen",
        "language": "Sprache (Language)",
        "btn_sidebar": "Seitenleiste",
        "btn_add": "Hinzufügen",
        "btn_remove": "Entfernen",
        "btn_refresh": "Aktualisieren",
        "two_page_btn": "2-Seiten-Modus",
        "one_page_btn": "1-Seite-Modus",
        "btn_fullscreen": "Vollbild",
        "ready": "Bereit",
        "no_score": "Keine Noten",
        "empty_hint": "Wählen Sie einen Notenordner (Ctrl+O)\noder fügen Sie PDF-Dateien hinzu (Ctrl+N).",
        "loading": "Laden...",
        "saving": "Speichern...",
        "saved": "Gespeichert",
        "search_placeholder": "Noten suchen (ESC zum Schließen)...",
        "quick_title": "Schnellauswahl",
        "ctx_remove": "'{}' aus der Liste entfernen",
        "ctx_add": "Notendateien hinzufügen...",
        "ctx_refresh": "Ordner aktualisieren",
        "dlg_add_title": "Notendateien auswählen",
        "dlg_folder_title": "Notenordner auswählen",
        "tool_highlighter": "Textmarker",
        "tool_eraser": "Radiergummi",
        "tool_undo": "Rückgängig (Ctrl+Z)",
        "tool_redo": "Wiederholen (Ctrl+Y)",
        "pen_color": "Farbe",
        "pen_width": "Breite",
        "pen_opacity": "Deckkraft",
        "custom_color": "Wählen...",
    },
    "es": {
        "file": "&Archivo",
        "add_files": "Añadir partituras... (&A)",
        "open_folder": "Cambiar carpeta de partituras... (&O)",
        "exit": "Salir (&X)",
        "view": "&Ver",
        "toggle_sidebar": "Alternar barra lateral",
        "two_page": "Doble página",
        "dark_mode": "Modo oscuro / claro",
        "fullscreen": "Pantalla completa (F4)",
        "navigate": "&Navegar",
        "quick_search": "Búsqueda rápida...",
        "settings": "&Ajustes",
        "language": "Idioma (Language)",
        "btn_sidebar": "Barra Lateral",
        "btn_add": "Añadir",
        "btn_remove": "Quitar",
        "btn_refresh": "Actualizar",
        "two_page_btn": "Vista 2 Págs",
        "one_page_btn": "Vista 1 Pág",
        "btn_fullscreen": "Pantalla completa",
        "ready": "Listo",
        "no_score": "Sin partitura",
        "empty_hint": "Selecciona una carpeta (Ctrl+O)\no añade archivos PDF (Ctrl+N).",
        "loading": "Cargando...",
        "saving": "Guardando...",
        "saved": "Guardado",
        "search_placeholder": "Buscar (ESC para cerrar)...",
        "quick_title": "Salto Rápido",
        "ctx_remove": "Quitar '{}' de la lista",
        "ctx_add": "Añadir archivos...",
        "ctx_refresh": "Actualizar carpeta",
        "dlg_add_title": "Seleccionar partituras",
        "dlg_folder_title": "Seleccionar carpeta",
        "tool_highlighter": "Resaltador",
        "tool_eraser": "Borrador",
        "tool_undo": "Deshacer (Ctrl+Z)",
        "tool_redo": "Rehacer (Ctrl+Y)",
        "pen_color": "Color",
        "pen_width": "Grosor",
        "pen_opacity": "Opacidad",
        "custom_color": "Otro...",
    },
}

LANGUAGE_NAMES = {
    "en": "English",
    "ko": "한국어",
    "ja": "日本語",
    "zh": "简体中文",
    "fr": "Français",
    "pt": "Português",
    "de": "Deutsch",
    "es": "Español",
}

PRESET_COLORS = [
    ("#FFE600", "Yellow"),
    ("#7CFF6B", "Green"),
    ("#FF7EB6", "Pink"),
    ("#5CE1E6", "Cyan"),
    ("#FFA94D", "Orange"),
]


class AnnotatablePageLabel(QLabel):
    """Label handling real-time highlighter drawing and eraser interactions on PDF pages."""

    stroke_finished = pyqtSignal(int, list)
    erase_requested = pyqtSignal(int, float, float)

    def __init__(self, parent_viewer):
        super().__init__()
        self.viewer = parent_viewer
        self.page_idx = -1
        self.drawing = False
        self.current_points = []
        self.setMouseTracking(True)

    def _pixmap_rect(self):
        pm = self.pixmap()
        if not pm or pm.isNull():
            return None
        dpr = pm.devicePixelRatio() or 1.0
        w = pm.width() / dpr
        h = pm.height() / dpr

        align = self.alignment()
        if align & Qt.AlignmentFlag.AlignRight:
            x = self.width() - w
        elif align & Qt.AlignmentFlag.AlignHCenter:
            x = (self.width() - w) / 2.0
        else:
            x = 0.0

        y = (self.height() - h) / 2.0
        return (x, y, w, h)

    def _to_ratio(self, pos: QPointF):
        rect = self._pixmap_rect()
        if not rect:
            return None
        rx, ry, rw, rh = rect
        if rw <= 0 or rh <= 0:
            return None
        xr = (pos.x() - rx) / rw
        yr = (pos.y() - ry) / rh
        if 0.0 <= xr <= 1.0 and 0.0 <= yr <= 1.0:
            return (xr, yr)
        return None

    def mousePressEvent(self, event: QMouseEvent):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            event.ignore()
            return
        if self.page_idx < 0 or self.viewer.tool_mode == "none":
            event.ignore()
            return
        if event.button() == Qt.MouseButton.LeftButton:
            pt = self._to_ratio(event.position())
            if pt:
                if self.viewer.tool_mode == "highlighter":
                    self.drawing = True
                    self.current_points = [pt]
                    self.update()
                    event.accept()
                    return
                elif self.viewer.tool_mode == "eraser":
                    self.drawing = True
                    self.erase_requested.emit(self.page_idx, pt[0], pt[1])
                    event.accept()
                    return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            event.ignore()
            return
        if self.drawing and self.page_idx >= 0:
            pt = self._to_ratio(event.position())
            if pt:
                if self.viewer.tool_mode == "highlighter":
                    self.current_points.append(pt)
                    self.update()
                    event.accept()
                    return
                elif self.viewer.tool_mode == "eraser":
                    self.erase_requested.emit(self.page_idx, pt[0], pt[1])
                    event.accept()
                    return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self.drawing and event.button() == Qt.MouseButton.LeftButton:
            self.drawing = False
            if self.viewer.tool_mode == "highlighter" and len(self.current_points) >= 1:
                pts = list(self.current_points)
                self.current_points.clear()
                self.update()
                self.stroke_finished.emit(self.page_idx, pts)
                event.accept()
                return
            self.current_points.clear()
            self.update()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.drawing or self.viewer.tool_mode != "highlighter":
            return
        if not self.current_points:
            return
        rect = self._pixmap_rect()
        if not rect:
            return
        rx, ry, rw, rh = rect

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(self.viewer.pen_color)
        c.setAlphaF(self.viewer.pen_opacity)
        scale_w = (rw / max(10.0, self.viewer.page_base_width)) * self.viewer.pen_width
        pen = QPen(
            c,
            max(1.0, scale_w),
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
        painter.setPen(pen)

        pts = [QPointF(rx + p[0] * rw, ry + p[1] * rh) for p in self.current_points]
        if len(pts) == 1:
            painter.drawPoint(pts[0])
        else:
            for i in range(len(pts) - 1):
                painter.drawLine(pts[i], pts[i + 1])
        painter.end()


class RenderWorker(QThread):
    rendered = pyqtSignal(str, int, int, QImage, str)
    doc_opened = pyqtSignal(str, int, int, float, float)
    doc_saved = pyqtSignal(str, int, bool, str)

    def __init__(self):
        super().__init__()
        self.mutex = QMutex()
        self.doc = None
        self.doc_path = ""
        self.session_id = 0
        self.queue = []
        self.is_running = True
        self.invert_colors = False

    def set_doc_async(self, doc_path, session_id):
        with QMutexLocker(self.mutex):
            self.session_id = session_id
            self.doc_path = doc_path
            self.queue.clear()
            self.queue.insert(0, ("open_doc", None, self.session_id))
        if not self.isRunning():
            self.start()

    def request_pages_batch(self, requests, session_id):
        with QMutexLocker(self.mutex):
            if session_id != self.session_id:
                return
            new_queue = []
            existing_p = set()
            for req in requests:
                p_idx = req[0]
                new_queue.append(("render", req, session_id))
                existing_p.add(p_idx)

            for op, payload, sid in self.queue:
                if sid != session_id:
                    continue
                if op == "render" and payload[0] in existing_p:
                    continue
                new_queue.append((op, payload, sid))
            self.queue = new_queue

        if not self.isRunning():
            self.start()

    def request_save(self, session_id):
        with QMutexLocker(self.mutex):
            if session_id != self.session_id:
                return
            self.queue = [item for item in self.queue if item[0] != "save"]
            self.queue.append(("save", None, session_id))
        if not self.isRunning():
            self.start()

    def add_ink_stroke(
        self, session_id, page_idx, pts_ratio, color_hex, width, opacity
    ):
        with QMutexLocker(self.mutex):
            if session_id != self.session_id or not self.doc:
                return None
            if page_idx < 0 or page_idx >= len(self.doc):
                return None
            page = self.doc[page_idx]
            rect = page.rect
            ink_pts = [(p[0] * rect.width, p[1] * rect.height) for p in pts_ratio]
            if len(ink_pts) == 1:
                x, y = ink_pts[0]
                ink_pts.append((x + 0.5, y + 0.5))

            annot = page.add_ink_annot([ink_pts])
            c = QColor(color_hex)
            annot.set_colors(stroke=(c.redF(), c.greenF(), c.blueF()))
            annot.set_border(width=float(width))
            annot.set_opacity(float(opacity))
            annot.update()
            return {
                "xref": annot.xref,
                "page_idx": page_idx,
                "pts_ratio": pts_ratio,
                "color_hex": color_hex,
                "width": width,
                "opacity": opacity,
            }

    def remove_annot_by_xref(self, session_id, page_idx, xref):
        with QMutexLocker(self.mutex):
            if session_id != self.session_id or not self.doc:
                return False
            if page_idx < 0 or page_idx >= len(self.doc):
                return False
            page = self.doc[page_idx]
            annot = page.first_annot
            while annot:
                if annot.xref == xref:
                    page.delete_annot(annot)
                    return True
                annot = annot.next
            return False

    def find_hit_ink_annot(
        self, session_id, page_idx, x_ratio, y_ratio, hit_radius_pt=14.0
    ):
        with QMutexLocker(self.mutex):
            if session_id != self.session_id or not self.doc:
                return None
            if page_idx < 0 or page_idx >= len(self.doc):
                return None
            page = self.doc[page_idx]
            rect = page.rect
            tx = x_ratio * rect.width
            ty = y_ratio * rect.height

            annot = page.first_annot
            candidates = []
            while annot:
                if annot.type[0] == fitz.PDF_ANNOT_INK:
                    candidates.append(annot)
                annot = annot.next

            for annot in reversed(candidates):
                border = annot.border or {}
                width = float(border.get("width", 1.0) or 1.0)
                tol = max(hit_radius_pt, width * 0.65)
                if not annot.rect.irect.is_empty:
                    expanded = fitz.Rect(
                        annot.rect.x0 - tol,
                        annot.rect.y0 - tol,
                        annot.rect.x1 + tol,
                        annot.rect.y1 + tol,
                    )
                    if not expanded.contains(fitz.Point(tx, ty)):
                        continue
                vertices = annot.vertices or []
                for path in vertices:
                    for i in range(len(path) - 1):
                        if (
                            self._point_to_seg_dist(
                                tx,
                                ty,
                                path[i][0],
                                path[i][1],
                                path[i + 1][0],
                                path[i + 1][1],
                            )
                            <= tol
                        ):
                            stroke_rgb = (annot.colors or {}).get(
                                "stroke", (1.0, 0.9, 0.0)
                            ) or (1.0, 0.9, 0.0)
                            color_hex = QColor.fromRgbF(*stroke_rgb[:3]).name()
                            opacity = float(
                                annot.opacity if annot.opacity is not None else 0.45
                            )
                            pts_ratio = [
                                (pt[0] / rect.width, pt[1] / rect.height) for pt in path
                            ]
                            return {
                                "xref": annot.xref,
                                "page_idx": page_idx,
                                "pts_ratio": pts_ratio,
                                "color_hex": color_hex,
                                "width": width,
                                "opacity": opacity,
                            }
            return None

    @staticmethod
    def _point_to_seg_dist(px, py, x1, y1, x2, y2):
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            return ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5
        t = ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)
        t = max(0.0, min(1.0, t))
        nx = x1 + t * dx
        ny = y1 + t * dy
        return ((px - nx) ** 2 + (py - ny) ** 2) ** 0.5

    def _safe_save_current_doc(self, session_id):
        with QMutexLocker(self.mutex):
            if session_id != self.session_id or not self.doc or not self.doc_path:
                return False, "No document"
            tmp_path = self.doc_path + ".tmp_save"
            target_path = self.doc_path
            try:
                self.doc.save(tmp_path, garbage=1, deflate=True)
                self.doc.close()
                shutil.move(tmp_path, target_path)
                self.doc = fitz.open(target_path)
                return True, ""
            except Exception as e:
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass
                try:
                    self.doc = fitz.open(target_path)
                except Exception:
                    pass
                return False, str(e)

    def run(self):
        while self.is_running:
            item = None
            with QMutexLocker(self.mutex):
                if self.queue:
                    item = self.queue.pop(0)

            if not item:
                self.msleep(10)
                continue

            op, payload, session_id = item

            with QMutexLocker(self.mutex):
                if session_id != self.session_id:
                    continue

            if op == "open_doc":
                try:
                    if self.doc:
                        self.doc.close()
                    self.doc = fitz.open(self.doc_path)
                    total = len(self.doc)
                    first_rect = (
                        self.doc[0].rect if total > 0 else fitz.Rect(0, 0, 1, 1)
                    )
                    self.doc_opened.emit(
                        self.doc_path,
                        session_id,
                        total,
                        first_rect.width,
                        first_rect.height,
                    )
                except Exception:
                    self.doc_opened.emit(self.doc_path, session_id, 0, 1.0, 1.0)
                continue

            if op == "save":
                ok, err = self._safe_save_current_doc(session_id)
                self.doc_saved.emit(self.doc_path, session_id, ok, err)
                continue

            if op == "render":
                page_idx, logical_w, logical_h, zoom, dpr, tag = payload
                with QMutexLocker(self.mutex):
                    if not self.doc or page_idx < 0 or page_idx >= len(self.doc):
                        continue
                    try:
                        page = self.doc[page_idx]
                        # 2배 고해상도 슈퍼샘플링 (모니터 물리 픽셀 기준 2x)
                        phys_w = max(10, int(round(logical_w * dpr)))
                        phys_h = max(10, int(round(logical_h * dpr)))
                        supersample = 2.0
                        mat = fitz.Matrix(zoom * supersample, zoom * supersample)
                        pix = page.get_pixmap(
                            matrix=mat,
                            colorspace=fitz.csRGB,
                            alpha=False,
                            annots=True,
                        )
                        if session_id != self.session_id:
                            continue
                        if self.invert_colors:
                            pix.invert_iro()

                        raw_img = QImage(
                            pix.samples,
                            pix.width,
                            pix.height,
                            pix.stride,
                            QImage.Format.Format_RGB888,
                        ).copy()

                        # 최고 품질 필터(SmoothTransformation)로 정확한 물리 픽셀에 1:1 매칭
                        sharp_img = raw_img.scaled(
                            phys_w,
                            phys_h,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation,
                        )
                        sharp_img.setDevicePixelRatio(dpr)
                        self.rendered.emit(
                            self.doc_path, session_id, page_idx, sharp_img, tag
                        )
                    except Exception:
                        pass


class QuickSearchDialog(QDialog):
    def __init__(self, parent, file_list, tr, is_dark_mode=False):
        super().__init__(parent)
        self.setWindowTitle(tr("quick_title"))
        self.setFixedSize(420, 530)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)

        if is_dark_mode:
            self.setStyleSheet("""
                QDialog { background-color: #252526; border: 2px solid #007acc; border-radius: 6px; }
            """)
            search_style = """
                QLineEdit { background: #1e1e1e; color: #fff; border: 1px solid #3c3c3c; padding: 8px; font-size: 14px; border-radius: 4px; }
            """
            list_style = """
                QListWidget { background: transparent; border: none; color: #cccccc; font-size: 13px; }
                QListWidget::item { padding: 6px 8px; border-radius: 3px; }
                QListWidget::item:selected { background-color: #094771; color: #ffffff; }
            """
        else:
            self.setStyleSheet("""
                QDialog { background-color: #ffffff; border: 2px solid #007acc; border-radius: 6px; }
            """)
            search_style = """
                QLineEdit { background: #f3f3f3; color: #1e1e1e; border: 1px solid #cccccc; padding: 8px; font-size: 14px; border-radius: 4px; }
                QLineEdit:focus { border: 1px solid #007acc; background: #ffffff; }
            """
            list_style = """
                QListWidget { background: transparent; border: none; color: #222222; font-size: 13px; }
                QListWidget::item { padding: 6px 8px; border-radius: 3px; }
                QListWidget::item:hover { background-color: #e9ecef; }
                QListWidget::item:selected { background-color: #007acc; color: #ffffff; }
            """

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText(tr("search_placeholder"))
        self.search_bar.setStyleSheet(search_style)
        self.search_bar.textChanged.connect(self.filter_items)
        layout.addWidget(self.search_bar)

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet(list_style)
        for f in file_list:
            self.list_widget.addItem(f)

        self.list_widget.itemClicked.connect(self.select_item)
        layout.addWidget(self.list_widget)
        self.selected_file = None

    def filter_items(self, text):
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            item.setHidden(text.lower() not in item.text().lower())

    def select_item(self, item):
        self.selected_file = item.text()
        self.accept()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            item = self.list_widget.currentItem()
            if item:
                self.selected_file = item.text()
                self.accept()
        elif event.key() == Qt.Key.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)


class MusicScoreViewer(QMainWindow):
    def __init__(self, startup_pdf=None):
        super().__init__()
        self.startup_pdf = startup_pdf
        self.setWindowTitle("Simple PDF Viewer")

        screen = QApplication.primaryScreen()
        if screen:
            avail = screen.availableGeometry()
            w = int(avail.width() * 0.9)
            h = int(avail.height() * 0.9)
            x = avail.x() + (avail.width() - w) // 2
            y = avail.y() + (avail.height() - h) // 2
            self.setGeometry(x, y, w, h)
        else:
            self.resize(1400, 850)

        self.config = self.load_config()
        self.current_lang = self.config.get("lang", "en")
        self.music_dir = self.config.get("music_dir", DEFAULT_MUSIC_DIR)
        self.page_history = self.config.get("history", {})
        self.custom_file_list = self.config.get("file_list", [])
        self.is_dark_mode = self.config.get("dark_mode", False)

        # Highlighter state
        self.tool_mode = "none"
        self.pen_color = self.config.get("pen_color", "#FFE600")
        self.pen_width = float(self.config.get("pen_width", 14.0))
        self.pen_opacity = float(self.config.get("pen_opacity", 0.4))
        self.undo_stack = []
        self.redo_stack = []
        self.has_unsaved_changes = False

        self.current_file = ""
        self.current_page = 0
        self.total_pages = 0
        self.page_base_width = 595.0
        self.page_base_height = 842.0
        self.session_id = 0
        self.user_zoom = 1.0
        self.is_two_page = True
        self.is_ctrl_dragging = False

        self.lru_cache = collections.OrderedDict()
        self.max_cache_size = 40

        # 실시간 줌 프리뷰 & 2쪽 동시 교체 버퍼
        self.base_left_pixmap = None
        self.base_right_pixmap = None
        self.pending_render_results = {}

        self.worker = RenderWorker()
        self.worker.invert_colors = self.is_dark_mode
        self.worker.doc_opened.connect(self.on_doc_opened)
        self.worker.rendered.connect(self.on_page_rendered)
        self.worker.doc_saved.connect(self.on_doc_saved)

        self.resize_timer = QTimer()
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self.on_resize_debounced)

        self.render_debounce_timer = QTimer()
        self.render_debounce_timer.setSingleShot(True)
        self.render_debounce_timer.timeout.connect(self.execute_render_request)

        self.autosave_timer = QTimer()
        self.autosave_timer.setSingleShot(True)
        self.autosave_timer.timeout.connect(self.trigger_save)

        self.init_menu_and_toolbar()
        self.init_main_ui()
        self.init_native_shortcuts()
        self.apply_theme()
        self.update_ui_texts()
        self.update_undo_redo_buttons()

        self.showNormal()
        QTimer.singleShot(80, self.initial_startup)

    def init_native_shortcuts(self):
        for key in (
            Qt.Key.Key_Right,
            Qt.Key.Key_Down,
            Qt.Key.Key_PageDown,
            Qt.Key.Key_Space,
        ):
            sc = QShortcut(QKeySequence(key), self)
            sc.setContext(Qt.ShortcutContext.ApplicationShortcut)
            sc.activated.connect(self.next_pages)

        for key in (Qt.Key.Key_Left, Qt.Key.Key_Up, Qt.Key.Key_PageUp):
            sc = QShortcut(QKeySequence(key), self)
            sc.setContext(Qt.ShortcutContext.ApplicationShortcut)
            sc.activated.connect(self.prev_pages)

        sc_f4 = QShortcut(QKeySequence(Qt.Key.Key_F4), self)
        sc_f4.setContext(Qt.ShortcutContext.ApplicationShortcut)
        sc_f4.activated.connect(self.toggle_fullscreen)

        sc_esc = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        sc_esc.setContext(Qt.ShortcutContext.ApplicationShortcut)
        sc_esc.activated.connect(self.handle_escape)

        sc_zoom_reset = QShortcut(QKeySequence("Ctrl+0"), self)
        sc_zoom_reset.setContext(Qt.ShortcutContext.ApplicationShortcut)
        sc_zoom_reset.activated.connect(self.reset_zoom)

        sc_undo = QShortcut(QKeySequence("Ctrl+Z"), self)
        sc_undo.setContext(Qt.ShortcutContext.ApplicationShortcut)
        sc_undo.activated.connect(self.undo_annotation)

        sc_redo = QShortcut(QKeySequence("Ctrl+Y"), self)
        sc_redo.setContext(Qt.ShortcutContext.ApplicationShortcut)
        sc_redo.activated.connect(self.redo_annotation)

    def handle_escape(self):
        if self.tool_mode != "none":
            self.set_tool_mode("none")
        elif self.isFullScreen():
            self.exit_fullscreen()

    def tr(self, key, *args):
        lang_dict = TRANSLATIONS.get(self.current_lang, TRANSLATIONS["en"])
        template = lang_dict.get(key, TRANSLATIONS["en"].get(key, key))
        if args:
            return template.format(*args)
        return template

    def load_config(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "lang": "en",
            "music_dir": DEFAULT_MUSIC_DIR,
            "history": {},
            "file_list": [],
            "dark_mode": False,
            "pen_color": "#FFE600",
            "pen_width": 14.0,
            "pen_opacity": 0.4,
        }

    def save_config(self):
        if self.current_file:
            self.page_history[self.current_file] = self.current_page
        self.config["lang"] = self.current_lang
        self.config["music_dir"] = self.music_dir
        self.config["history"] = self.page_history
        self.config["dark_mode"] = self.is_dark_mode
        self.config["pen_color"] = self.pen_color
        self.config["pen_width"] = self.pen_width
        self.config["pen_opacity"] = self.pen_opacity
        self.config["file_list"] = [
            self.file_list.item(i).text() for i in range(self.file_list.count())
        ]
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)

    def init_menu_and_toolbar(self):
        menubar = self.menuBar()

        self.file_menu = menubar.addMenu("")
        self.add_files_act = QAction(self)
        self.add_files_act.setShortcut("Ctrl+N")
        self.add_files_act.triggered.connect(self.add_score_files)
        self.file_menu.addAction(self.add_files_act)

        self.open_folder_act = QAction(self)
        self.open_folder_act.setShortcut("Ctrl+O")
        self.open_folder_act.triggered.connect(self.choose_music_dir)
        self.file_menu.addAction(self.open_folder_act)

        self.file_menu.addSeparator()
        self.exit_act = QAction(self)
        self.exit_act.setShortcut("Alt+F4")
        self.exit_act.triggered.connect(self.close)
        self.file_menu.addAction(self.exit_act)

        self.view_menu = menubar.addMenu("")
        self.toggle_side_act = QAction(self)
        self.toggle_side_act.setShortcut("Ctrl+B")
        self.toggle_side_act.triggered.connect(self.toggle_sidebar)
        self.view_menu.addAction(self.toggle_side_act)

        self.two_page_act = QAction(self, checkable=True)
        self.two_page_act.setChecked(True)
        self.two_page_act.triggered.connect(self.toggle_page_mode)
        self.view_menu.addAction(self.two_page_act)

        self.invert_act = QAction(self, checkable=True)
        self.invert_act.setChecked(self.is_dark_mode)
        self.invert_act.triggered.connect(self.toggle_invert)
        self.view_menu.addAction(self.invert_act)

        self.fs_act = QAction(self)
        self.fs_act.triggered.connect(self.toggle_fullscreen)
        self.view_menu.addAction(self.fs_act)

        self.nav_menu = menubar.addMenu("")
        self.search_act = QAction(self)
        self.search_act.setShortcut("Ctrl+Tab")
        self.search_act.triggered.connect(self.open_quick_search)
        self.nav_menu.addAction(self.search_act)

        self.settings_menu = menubar.addMenu("")
        self.lang_menu = self.settings_menu.addMenu("")
        self.lang_group = QActionGroup(self)
        self.lang_actions = {}

        for code, name in LANGUAGE_NAMES.items():
            act = QAction(name, self, checkable=True)
            act.setData(code)
            if code == self.current_lang:
                act.setChecked(True)
            act.triggered.connect(lambda checked, c=code: self.change_language(c))
            self.lang_group.addAction(act)
            self.lang_menu.addAction(act)
            self.lang_actions[code] = act

        self.toolbar = QToolBar("Main Toolbar")
        self.toolbar.setMovable(False)

        icon_sz = QSize(18, 18)

        self.btn_side = QPushButton()
        self.btn_side.setIconSize(icon_sz)
        self.btn_side.setFixedSize(32, 30)
        self.btn_side.clicked.connect(self.toggle_sidebar)
        self.toolbar.addWidget(self.btn_side)

        self.btn_add_top = QPushButton()
        self.btn_add_top.setIconSize(icon_sz)
        self.btn_add_top.setFixedSize(32, 30)
        self.btn_add_top.clicked.connect(self.add_score_files)
        self.toolbar.addWidget(self.btn_add_top)

        self.btn_mode = QPushButton()
        self.btn_mode.setIconSize(icon_sz)
        self.btn_mode.setFixedSize(32, 30)
        self.btn_mode.setCheckable(True)
        self.btn_mode.setChecked(True)
        self.btn_mode.clicked.connect(self.toggle_page_mode)
        self.toolbar.addWidget(self.btn_mode)

        self.btn_invert = QPushButton()
        self.btn_invert.setIconSize(icon_sz)
        self.btn_invert.setFixedSize(32, 30)
        self.btn_invert.setCheckable(True)
        self.btn_invert.setChecked(self.is_dark_mode)
        self.btn_invert.clicked.connect(self.toggle_invert)
        self.toolbar.addWidget(self.btn_invert)

        self.toolbar.addSeparator()

        self.btn_highlighter = QPushButton()
        self.btn_highlighter.setIconSize(icon_sz)
        self.btn_highlighter.setFixedSize(32, 30)
        self.btn_highlighter.setCheckable(True)
        self.btn_highlighter.clicked.connect(self.on_highlighter_clicked)
        self.btn_highlighter.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )
        self.btn_highlighter.customContextMenuRequested.connect(
            self.show_highlighter_menu
        )
        self.toolbar.addWidget(self.btn_highlighter)

        self.btn_hl_opts = QPushButton()
        self.btn_hl_opts.setIconSize(QSize(12, 12))
        self.btn_hl_opts.setFixedSize(20, 30)
        self.btn_hl_opts.clicked.connect(self.show_highlighter_menu)
        self.toolbar.addWidget(self.btn_hl_opts)

        self.btn_eraser = QPushButton()
        self.btn_eraser.setIconSize(icon_sz)
        self.btn_eraser.setFixedSize(32, 30)
        self.btn_eraser.setCheckable(True)
        self.btn_eraser.clicked.connect(self.on_eraser_clicked)
        self.toolbar.addWidget(self.btn_eraser)

        self.btn_undo = QPushButton()
        self.btn_undo.setIconSize(icon_sz)
        self.btn_undo.setFixedSize(32, 30)
        self.btn_undo.clicked.connect(self.undo_annotation)
        self.toolbar.addWidget(self.btn_undo)

        self.btn_redo = QPushButton()
        self.btn_redo.setIconSize(icon_sz)
        self.btn_redo.setFixedSize(32, 30)
        self.btn_redo.clicked.connect(self.redo_annotation)
        self.toolbar.addWidget(self.btn_redo)

        self.status_label = QLabel()
        self.toolbar.addWidget(self.status_label)

        self.save_status_label = QLabel("")
        self.toolbar.addWidget(self.save_status_label)

        spacer = QWidget()
        spacer.setSizePolicy(
            QPushButton().sizePolicy().horizontalPolicy().Expanding,
            QPushButton().sizePolicy().verticalPolicy().Preferred,
        )
        spacer.setStyleSheet("background: transparent;")
        self.toolbar.addWidget(spacer)

        self.btn_fullscreen = QPushButton()
        self.btn_fullscreen.setIconSize(icon_sz)
        self.btn_fullscreen.setFixedSize(32, 30)
        self.btn_fullscreen.clicked.connect(self.toggle_fullscreen)
        self.toolbar.addWidget(self.btn_fullscreen)

        self.addToolBar(self.toolbar)

    def refresh_toolbar_icons(self):
        fg = "#e0e0e0" if self.is_dark_mode else "#333333"
        fg_checked = "#ffffff"
        fg_disabled = "#555555" if self.is_dark_mode else "#b0b0b0"

        self.btn_side.setIcon(make_svg_icon("sidebar", fg))
        self.btn_add_top.setIcon(make_svg_icon("add_file", fg))
        self.btn_mode.setIcon(
            make_svg_icon(
                "two_page" if self.is_two_page else "one_page",
                fg_checked if self.is_two_page else fg,
            )
        )
        self.btn_invert.setIcon(
            make_svg_icon(
                "sun" if self.is_dark_mode else "moon",
                fg_checked if self.is_dark_mode else fg,
            )
        )
        self.btn_highlighter.setIcon(
            make_svg_icon(
                "highlighter", fg_checked if self.tool_mode == "highlighter" else fg
            )
        )
        self.btn_hl_opts.setIcon(make_svg_icon("chevron_down", fg, size=12))
        self.btn_eraser.setIcon(
            make_svg_icon("eraser", fg_checked if self.tool_mode == "eraser" else fg)
        )
        self.btn_undo.setIcon(
            make_svg_icon("undo", fg if self.btn_undo.isEnabled() else fg_disabled)
        )
        self.btn_redo.setIcon(
            make_svg_icon("redo", fg if self.btn_redo.isEnabled() else fg_disabled)
        )
        self.btn_fullscreen.setIcon(make_svg_icon("fullscreen", fg))

        if hasattr(self, "btn_add_bottom"):
            self.btn_add_bottom.setIcon(make_svg_icon("add_file", fg, size=16))
            self.btn_del_bottom.setIcon(make_svg_icon("trash", fg, size=16))
            self.btn_reload_bottom.setIcon(make_svg_icon("refresh", fg, size=16))

        self.update_highlighter_indicator()

    def update_highlighter_indicator(self):
        c = self.pen_color
        self.btn_highlighter.setStyleSheet(f"border-bottom: 3px solid {c};")

    def show_highlighter_menu(self):
        menu = QMenu(self)
        if self.is_dark_mode:
            menu.setStyleSheet("""
                QMenu { background-color: #252526; color: #ddd; border: 1px solid #3c3c3c; padding: 6px; }
                QLabel { color: #ccc; font-size: 12px; }
                QPushButton { background-color: #333; color: #eee; border: 1px solid #555; border-radius: 3px; padding: 3px 6px; font-size: 11px; }
                QPushButton:hover { background-color: #444; }
            """)
        else:
            menu.setStyleSheet("""
                QMenu { background-color: #ffffff; color: #222; border: 1px solid #ccc; padding: 6px; }
                QLabel { color: #333; font-size: 12px; }
                QPushButton { background-color: #f3f3f3; color: #222; border: 1px solid #ccc; border-radius: 3px; padding: 3px 6px; font-size: 11px; }
                QPushButton:hover { background-color: #e4e6e9; }
            """)

        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        lbl_color = QLabel(self.tr("pen_color"))
        layout.addWidget(lbl_color)
        color_row = QHBoxLayout()
        color_row.setSpacing(5)
        for hex_c, name in PRESET_COLORS:
            b = QPushButton("")
            b.setFixedSize(24, 24)
            border = (
                "2px solid #007acc"
                if hex_c.lower() == self.pen_color.lower()
                else "1px solid #888"
            )
            b.setStyleSheet(
                f"background-color: {hex_c}; border: {border}; border-radius: 12px;"
            )
            b.clicked.connect(
                lambda checked, col=hex_c, m=menu: self.select_pen_color(col, m)
            )
            color_row.addWidget(b)

        btn_custom = QPushButton(self.tr("custom_color"))
        btn_custom.clicked.connect(lambda: self.pick_custom_color(menu))
        color_row.addWidget(btn_custom)
        layout.addLayout(color_row)

        lbl_w = QLabel(f"{self.tr('pen_width')}: {int(self.pen_width)} pt")
        layout.addWidget(lbl_w)
        slider_w = QSlider(Qt.Orientation.Horizontal)
        slider_w.setRange(4, 40)
        slider_w.setValue(int(self.pen_width))
        slider_w.valueChanged.connect(lambda v: self.set_pen_width(v, lbl_w))
        layout.addWidget(slider_w)

        lbl_o = QLabel(f"{self.tr('pen_opacity')}: {int(self.pen_opacity * 100)}%")
        layout.addWidget(lbl_o)
        slider_o = QSlider(Qt.Orientation.Horizontal)
        slider_o.setRange(15, 90)
        slider_o.setValue(int(self.pen_opacity * 100))
        slider_o.valueChanged.connect(lambda v: self.set_pen_opacity(v, lbl_o))
        layout.addWidget(slider_o)

        w_act = QWidgetAction(menu)
        w_act.setDefaultWidget(panel)
        menu.addAction(w_act)

        pos = self.btn_highlighter.mapToGlobal(QPoint(0, self.btn_highlighter.height()))
        menu.exec(pos)

    def select_pen_color(self, hex_c, menu=None):
        self.pen_color = hex_c
        self.update_highlighter_indicator()
        self.save_config()
        if menu:
            menu.close()
        self.set_tool_mode("highlighter")

    def pick_custom_color(self, menu=None):
        c = QColorDialog.getColor(QColor(self.pen_color), self)
        if c.isValid():
            self.select_pen_color(c.name(), menu)

    def set_pen_width(self, v, label):
        self.pen_width = float(v)
        label.setText(f"{self.tr('pen_width')}: {int(self.pen_width)} pt")
        self.save_config()

    def set_pen_opacity(self, v, label):
        self.pen_opacity = v / 100.0
        label.setText(f"{self.tr('pen_opacity')}: {v}%")
        self.save_config()

    def on_highlighter_clicked(self):
        if self.tool_mode == "highlighter":
            self.set_tool_mode("none")
        else:
            self.set_tool_mode("highlighter")

    def on_eraser_clicked(self):
        if self.tool_mode == "eraser":
            self.set_tool_mode("none")
        else:
            self.set_tool_mode("eraser")

    def set_tool_mode(self, mode):
        self.tool_mode = mode
        self.btn_highlighter.setChecked(mode == "highlighter")
        self.btn_eraser.setChecked(mode == "eraser")
        self.refresh_toolbar_icons()

        if mode == "highlighter":
            cursor = Qt.CursorShape.CrossCursor
        elif mode == "eraser":
            cursor = Qt.CursorShape.PointingHandCursor
        else:
            cursor = Qt.CursorShape.ArrowCursor
        self.left_page.setCursor(cursor)
        self.right_page.setCursor(cursor)

    def init_main_ui(self):
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        self.sidebar_widget = QWidget()
        sidebar_layout = QVBoxLayout(self.sidebar_widget)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        self.file_list = QListWidget()
        self.file_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.file_list.currentTextChanged.connect(self.switch_file)

        self.file_list.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        self.file_list.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.file_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.file_list.model().rowsMoved.connect(lambda: self.save_config())

        self.file_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_list.customContextMenuRequested.connect(self.show_list_context_menu)
        sidebar_layout.addWidget(self.file_list)

        self.bottom_bar = QWidget()
        bottom_layout = QHBoxLayout(self.bottom_bar)
        bottom_layout.setContentsMargins(6, 4, 6, 4)
        bottom_layout.setSpacing(6)

        bottom_icon_sz = QSize(16, 16)

        self.btn_add_bottom = QPushButton()
        self.btn_add_bottom.setIconSize(bottom_icon_sz)
        self.btn_add_bottom.setFixedHeight(28)
        self.btn_add_bottom.clicked.connect(self.add_score_files)
        bottom_layout.addWidget(self.btn_add_bottom)

        self.btn_del_bottom = QPushButton()
        self.btn_del_bottom.setIconSize(bottom_icon_sz)
        self.btn_del_bottom.setFixedHeight(28)
        self.btn_del_bottom.clicked.connect(self.remove_selected_score)
        bottom_layout.addWidget(self.btn_del_bottom)

        self.btn_reload_bottom = QPushButton()
        self.btn_reload_bottom.setIconSize(bottom_icon_sz)
        self.btn_reload_bottom.setFixedHeight(28)
        self.btn_reload_bottom.clicked.connect(self.refresh_file_list)
        bottom_layout.addWidget(self.btn_reload_bottom)

        sidebar_layout.addWidget(self.bottom_bar)

        self.sidebar_widget.setMinimumWidth(150)
        self.sidebar_widget.setMaximumWidth(450)
        self.splitter.addWidget(self.sidebar_widget)

        self.scroll_area = QScrollArea()
        self.scroll_area.setViewport(QOpenGLWidget())
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.page_container = QWidget()
        self.page_layout = QHBoxLayout(self.page_container)
        self.page_layout.setContentsMargins(0, 0, 0, 0)
        self.page_layout.setSpacing(0)
        self.page_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.empty_hint_label = QLabel()
        self.empty_hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.page_layout.addWidget(self.empty_hint_label)

        self.left_page = AnnotatablePageLabel(self)
        self.right_page = AnnotatablePageLabel(self)
        self.left_page.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        self.right_page.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.left_page.hide()
        self.right_page.hide()

        self.left_page.stroke_finished.connect(self.on_stroke_finished)
        self.right_page.stroke_finished.connect(self.on_stroke_finished)
        self.left_page.erase_requested.connect(self.on_erase_requested)
        self.right_page.erase_requested.connect(self.on_erase_requested)

        self.page_layout.addWidget(self.left_page)
        self.page_layout.addWidget(self.right_page)
        self.scroll_area.setWidget(self.page_container)
        self.splitter.addWidget(self.scroll_area)

        self.splitter.setCollapsible(0, False)
        self.splitter.setCollapsible(1, False)
        self.splitter.setSizes([220, 1380])
        self.setCentralWidget(self.splitter)

    def show_empty_state(self, is_empty: bool):
        self.empty_hint_label.setVisible(is_empty)
        self.left_page.setVisible(not is_empty)
        self.right_page.setVisible(not is_empty and self.is_two_page)

    def on_stroke_finished(self, page_idx, pts_ratio):
        if not self.current_file or self.total_pages == 0:
            return
        info = self.worker.add_ink_stroke(
            self.session_id,
            page_idx,
            pts_ratio,
            self.pen_color,
            self.pen_width,
            self.pen_opacity,
        )
        if info:
            self.undo_stack.append({"op": "add", "data": info})
            self.redo_stack.clear()
            self.update_undo_redo_buttons()
            self.invalidate_page_cache(page_idx)
            self.queue_render()
            self.schedule_autosave()

    def on_erase_requested(self, page_idx, x_ratio, y_ratio):
        if not self.current_file or self.total_pages == 0:
            return
        hit = self.worker.find_hit_ink_annot(
            self.session_id, page_idx, x_ratio, y_ratio
        )
        if hit:
            ok = self.worker.remove_annot_by_xref(
                self.session_id, page_idx, hit["xref"]
            )
            if ok:
                self.undo_stack.append({"op": "remove", "data": hit})
                self.redo_stack.clear()
                self.update_undo_redo_buttons()
                self.invalidate_page_cache(page_idx)
                self.queue_render()
                self.schedule_autosave()

    def undo_annotation(self):
        if not self.undo_stack:
            return
        action = self.undo_stack.pop()
        data = action["data"]
        if action["op"] == "add":
            self.worker.remove_annot_by_xref(
                self.session_id, data["page_idx"], data["xref"]
            )
            self.redo_stack.append({"op": "add", "data": data})
        elif action["op"] == "remove":
            new_info = self.worker.add_ink_stroke(
                self.session_id,
                data["page_idx"],
                data["pts_ratio"],
                data["color_hex"],
                data["width"],
                data["opacity"],
            )
            if new_info:
                self.redo_stack.append({"op": "remove", "data": new_info})

        self.update_undo_redo_buttons()
        self.invalidate_page_cache(data["page_idx"])
        self.queue_render()
        self.schedule_autosave()

    def redo_annotation(self):
        if not self.redo_stack:
            return
        action = self.redo_stack.pop()
        data = action["data"]
        if action["op"] == "add":
            new_info = self.worker.add_ink_stroke(
                self.session_id,
                data["page_idx"],
                data["pts_ratio"],
                data["color_hex"],
                data["width"],
                data["opacity"],
            )
            if new_info:
                self.undo_stack.append({"op": "add", "data": new_info})
        elif action["op"] == "remove":
            self.worker.remove_annot_by_xref(
                self.session_id, data["page_idx"], data["xref"]
            )
            self.undo_stack.append({"op": "remove", "data": data})

        self.update_undo_redo_buttons()
        self.invalidate_page_cache(data["page_idx"])
        self.queue_render()
        self.schedule_autosave()

    def update_undo_redo_buttons(self):
        self.btn_undo.setEnabled(len(self.undo_stack) > 0)
        self.btn_redo.setEnabled(len(self.redo_stack) > 0)
        self.refresh_toolbar_icons()

    def invalidate_page_cache(self, page_idx):
        key = (self.current_file, page_idx)
        if key in self.lru_cache:
            del self.lru_cache[key]

    def schedule_autosave(self):
        self.has_unsaved_changes = True
        self.save_status_label.setText(self.tr("saving"))
        self.autosave_timer.start(800)

    def trigger_save(self):
        if self.has_unsaved_changes and self.current_file:
            self.worker.request_save(self.session_id)

    def on_doc_saved(self, doc_path, session_id, ok, err):
        if session_id != self.session_id:
            return
        if ok:
            self.has_unsaved_changes = False
            self.save_status_label.setText(self.tr("saved"))
            QTimer.singleShot(2000, lambda: self.save_status_label.setText(""))
        else:
            self.save_status_label.setText("Save Error")

    def apply_theme(self):
        if self.is_dark_mode:
            self.setStyleSheet("QMainWindow { background-color: #1e1e1e; }")
            self.menuBar().setStyleSheet("""
                QMenuBar { background-color: #1e1e1e; color: #ccc; font-size: 13px; border-bottom: 1px solid #2d2d2d; }
                QMenuBar::item:selected { background-color: #2d2d2d; }
                QMenu { background-color: #252526; color: #ccc; border: 1px solid #3c3c3c; font-size: 13px; }
                QMenu::item:selected { background-color: #094771; color: #fff; }
            """)
            self.toolbar.setStyleSheet("""
                QToolBar { background-color: #1a1a1a; border-bottom: 1px solid #2d2d2d; padding: 4px 6px; spacing: 4px; }
                QPushButton { background-color: transparent; border: 1px solid transparent; border-radius: 5px; }
                QPushButton:hover { background-color: #2d2d2d; border-color: #3d3d3d; }
                QPushButton:checked { background-color: #0e639c; border-color: #1177bb; }
                QPushButton:disabled { background-color: transparent; border-color: transparent; }
                QLabel { color: #bbb; font-size: 12px; }
            """)
            self.status_label.setStyleSheet(
                "color: #79c0ff; font-weight: bold; margin-left: 10px;"
            )
            self.save_status_label.setStyleSheet(
                "color: #8b949e; font-size: 11px; margin-left: 8px;"
            )
            self.empty_hint_label.setStyleSheet(
                "color: #777777; font-size: 15px; padding: 40px;"
            )
            self.splitter.setStyleSheet(
                "QSplitter::handle { background-color: #2d2d2d; }"
            )
            self.file_list.setStyleSheet("""
                QListWidget { background-color: #181818; color: #d8d8d8; font-size: 13px; border: none; padding: 2px; }
                QListWidget::item { padding: 4px 6px; margin: 0px; border-radius: 3px; height: 20px; }
                QListWidget::item:hover { background-color: #282828; }
                QListWidget::item:selected { background-color: #0e639c; color: #ffffff; font-weight: bold; }
            """)
            self.scroll_area.setStyleSheet(
                "QScrollArea { background-color: #111; border: none; }"
            )
            self.page_container.setStyleSheet("background-color: #111;")
            btn_bottom_style = """
                QPushButton { background-color: transparent; border: 1px solid transparent; border-radius: 5px; }
                QPushButton:hover { background-color: #2d2d2d; border-color: #3d3d3d; }
            """
            bottom_bg = "background-color: #202020; border-top: 1px solid #2d2d2d; padding: 3px;"
        else:
            self.setStyleSheet("QMainWindow { background-color: #f3f3f3; }")
            self.menuBar().setStyleSheet("""
                QMenuBar { background-color: #f3f3f3; color: #1e1e1e; font-size: 13px; border-bottom: 1px solid #e0e0e0; }
                QMenuBar::item:selected { background-color: #e0e0e0; }
                QMenu { background-color: #ffffff; color: #1e1e1e; border: 1px solid #cccccc; font-size: 13px; }
                QMenu::item:selected { background-color: #007acc; color: #ffffff; }
            """)
            self.toolbar.setStyleSheet("""
                QToolBar { background-color: #f8f9fa; border-bottom: 1px solid #dcdcdc; padding: 4px 6px; spacing: 4px; }
                QPushButton { background-color: transparent; border: 1px solid transparent; border-radius: 5px; }
                QPushButton:hover { background-color: #e9ecef; border-color: #d0d7de; }
                QPushButton:checked { background-color: #007acc; border-color: #005a9e; }
                QPushButton:disabled { background-color: transparent; border-color: transparent; }
                QLabel { color: #333333; font-size: 12px; }
            """)
            self.status_label.setStyleSheet(
                "color: #005a9e; font-weight: bold; margin-left: 10px;"
            )
            self.save_status_label.setStyleSheet(
                "color: #666666; font-size: 11px; margin-left: 8px;"
            )
            self.empty_hint_label.setStyleSheet(
                "color: #6c757d; font-size: 15px; padding: 40px;"
            )
            self.splitter.setStyleSheet(
                "QSplitter::handle { background-color: #dcdcdc; }"
            )
            self.file_list.setStyleSheet("""
                QListWidget { background-color: #f5f5f5; color: #222222; font-size: 13px; border: none; padding: 2px; }
                QListWidget::item { padding: 4px 6px; margin: 0px; border-radius: 3px; height: 20px; }
                QListWidget::item:hover { background-color: #e4e6e9; }
                QListWidget::item:selected { background-color: #007acc; color: #ffffff; font-weight: bold; }
            """)
            self.scroll_area.setStyleSheet(
                "QScrollArea { background-color: #e9ecef; border: none; }"
            )
            self.page_container.setStyleSheet("background-color: #e9ecef;")
            btn_bottom_style = """
                QPushButton { background-color: transparent; border: 1px solid transparent; border-radius: 5px; }
                QPushButton:hover { background-color: #e9ecef; border-color: #d0d7de; }
            """
            bottom_bg = "background-color: #f0f0f0; border-top: 1px solid #dcdcdc; padding: 3px;"

        self.bottom_bar.setStyleSheet(bottom_bg)
        self.btn_add_bottom.setStyleSheet(btn_bottom_style)
        self.btn_del_bottom.setStyleSheet(btn_bottom_style)
        self.btn_reload_bottom.setStyleSheet(btn_bottom_style)
        self.refresh_toolbar_icons()

    def change_language(self, lang_code):
        if lang_code in TRANSLATIONS and self.current_lang != lang_code:
            self.current_lang = lang_code
            self.update_ui_texts()
            self.save_config()

    def update_ui_texts(self):
        self.file_menu.setTitle(self.tr("file"))
        self.add_files_act.setText(self.tr("add_files"))
        self.open_folder_act.setText(self.tr("open_folder"))
        self.exit_act.setText(self.tr("exit"))

        self.view_menu.setTitle(self.tr("view"))
        self.toggle_side_act.setText(self.tr("toggle_sidebar"))
        self.two_page_act.setText(self.tr("two_page"))
        self.invert_act.setText(self.tr("dark_mode"))
        self.fs_act.setText(self.tr("fullscreen"))

        self.nav_menu.setTitle(self.tr("navigate"))
        self.search_act.setText(self.tr("quick_search"))

        self.settings_menu.setTitle(self.tr("settings"))
        self.lang_menu.setTitle(self.tr("language"))

        self.btn_side.setToolTip(self.tr("btn_sidebar"))
        self.btn_add_top.setToolTip(self.tr("btn_add"))
        self.btn_mode.setToolTip(
            self.tr("two_page_btn") if self.is_two_page else self.tr("one_page_btn")
        )
        self.btn_invert.setToolTip(self.tr("dark_mode"))
        self.btn_highlighter.setToolTip(self.tr("tool_highlighter"))
        self.btn_hl_opts.setToolTip(self.tr("tool_highlighter"))
        self.btn_eraser.setToolTip(self.tr("tool_eraser"))
        self.btn_undo.setToolTip(self.tr("tool_undo"))
        self.btn_redo.setToolTip(self.tr("tool_redo"))
        self.btn_fullscreen.setToolTip(self.tr("btn_fullscreen"))

        self.btn_add_bottom.setText("")
        self.btn_del_bottom.setText("")
        self.btn_reload_bottom.setText("")
        self.btn_add_bottom.setToolTip(self.tr("btn_add"))
        self.btn_del_bottom.setToolTip(self.tr("btn_remove"))
        self.btn_reload_bottom.setToolTip(self.tr("btn_refresh"))
        self.empty_hint_label.setText(self.tr("empty_hint"))

        if self.total_pages == 0:
            self.status_label.setText(self.tr("no_score"))
        else:
            self.update_status_display()

    def show_list_context_menu(self, pos: QPoint):
        menu = QMenu(self)
        if self.is_dark_mode:
            menu.setStyleSheet("""
                QMenu { background-color: #252526; color: #ccc; border: 1px solid #3c3c3c; font-size: 13px; }
                QMenu::item:selected { background-color: #094771; color: #fff; }
            """)
        else:
            menu.setStyleSheet("""
                QMenu { background-color: #ffffff; color: #1e1e1e; border: 1px solid #cccccc; font-size: 13px; }
                QMenu::item:selected { background-color: #007acc; color: #ffffff; }
            """)

        item = self.file_list.itemAt(pos)
        if item:
            act_remove = menu.addAction(self.tr("ctx_remove", item.text()))
            act_remove.triggered.connect(lambda: self.remove_score_by_item(item))
            menu.addSeparator()

        act_add = menu.addAction(self.tr("ctx_add"))
        act_add.triggered.connect(self.add_score_files)

        act_refresh = menu.addAction(self.tr("ctx_refresh"))
        act_refresh.triggered.connect(self.refresh_file_list)

        menu.exec(self.file_list.mapToGlobal(pos))

    def add_score_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, self.tr("dlg_add_title"), self.music_dir, "PDF Files (*.pdf)"
        )
        if files:
            added_any = False
            for fpath in files:
                fname = os.path.basename(fpath)
                matches = self.file_list.findItems(fname, Qt.MatchFlag.MatchExactly)
                if not matches:
                    self.file_list.addItem(fname)
                    added_any = True
            if added_any:
                self.save_config()
                if not self.current_file and self.file_list.count() > 0:
                    self.file_list.setCurrentRow(0)

    def remove_selected_score(self):
        item = self.file_list.currentItem()
        if item:
            self.remove_score_by_item(item)

    def remove_score_by_item(self, item):
        row = self.file_list.row(item)
        self.file_list.takeItem(row)
        self.save_config()
        if self.file_list.count() == 0:
            self.current_file = ""
            self.total_pages = 0
            self.show_empty_state(True)
            self.status_label.setText(self.tr("no_score"))

    def initial_startup(self):
        # 1) 윈도우에서 PDF를 더블클릭해서 실행한 경우
        if self.startup_pdf and os.path.isfile(self.startup_pdf):
            folder = os.path.dirname(os.path.abspath(self.startup_pdf))
            fname = os.path.basename(self.startup_pdf)
            self.music_dir = folder

            if "file_list" in self.config and self.config["file_list"] is not None:
                self.file_list.clear()
                self.file_list.addItems(self.custom_file_list)

            matches = self.file_list.findItems(fname, Qt.MatchFlag.MatchExactly)
            if matches:
                self.file_list.setCurrentItem(matches[0])
            else:
                self.file_list.addItem(fname)
                self.file_list.setCurrentRow(self.file_list.count() - 1)
            return

        # 2) 평소처럼 뷰어를 직접 실행한 경우
        if "file_list" in self.config and self.config["file_list"] is not None:
            self.file_list.clear()
            self.file_list.addItems(self.custom_file_list)
        elif self.music_dir:
            self.refresh_file_list()

        if self.file_list.count() > 0:
            self.file_list.setCurrentRow(0)
        else:
            self.show_empty_state(True)

    def choose_music_dir(self):
        new_dir = QFileDialog.getExistingDirectory(
            self, self.tr("dlg_folder_title"), self.music_dir
        )
        if new_dir:
            self.music_dir = new_dir
            self.refresh_file_list()
            if self.file_list.count() > 0:
                self.file_list.setCurrentRow(0)
            else:
                self.current_file = ""
                self.total_pages = 0
                self.show_empty_state(True)
                self.status_label.setText(self.tr("no_score"))

    def refresh_file_list(self):
        self.file_list.clear()
        if not self.music_dir or not os.path.exists(self.music_dir):
            self.show_empty_state(True)
            self.save_config()
            return
        files = [f for f in os.listdir(self.music_dir) if f.lower().endswith(".pdf")]
        self.file_list.addItems(sorted(files))
        self.save_config()

    def toggle_sidebar(self):
        self.sidebar_widget.setVisible(not self.sidebar_widget.isVisible())

    def toggle_page_mode(self):
        self.is_two_page = not self.is_two_page
        self.btn_mode.setChecked(self.is_two_page)
        self.btn_mode.setToolTip(
            self.tr("two_page_btn") if self.is_two_page else self.tr("one_page_btn")
        )
        self.two_page_act.setChecked(self.is_two_page)
        if self.total_pages > 0:
            self.right_page.setVisible(self.is_two_page)
        self.refresh_toolbar_icons()
        self.clear_cache()
        self.queue_render()

    def toggle_invert(self):
        self.is_dark_mode = not self.is_dark_mode
        self.worker.invert_colors = self.is_dark_mode
        self.btn_invert.setChecked(self.is_dark_mode)
        self.invert_act.setChecked(self.is_dark_mode)

        self.apply_theme()
        self.save_config()
        self.clear_cache()
        self.queue_render()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.exit_fullscreen()
        else:
            self.menuBar().hide()
            self.toolbar.hide()
            self.showFullScreen()

    def exit_fullscreen(self):
        if self.isFullScreen():
            self.menuBar().show()
            self.toolbar.show()
            self.showNormal()

    def reset_zoom(self):
        self.user_zoom = 1.0
        self.apply_live_zoom_preview()

    def clear_cache(self):
        self.lru_cache.clear()
        self.pending_render_results.clear()

    def switch_file(self, filename):
        if not filename:
            return
        if self.has_unsaved_changes and self.current_file:
            self.autosave_timer.stop()
            self.worker._safe_save_current_doc(self.session_id)
            self.has_unsaved_changes = False

        self.save_config()
        self.current_file = filename
        pdf_path = os.path.join(self.music_dir, filename)
        if not self.music_dir or not os.path.exists(pdf_path):
            self.show_empty_state(True)
            return

        self.session_id += 1
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.update_undo_redo_buttons()
        self.save_status_label.setText("")

        self.clear_cache()
        self.base_left_pixmap = None
        self.base_right_pixmap = None
        self.total_pages = 0
        self.current_page = self.page_history.get(filename, 0)
        self.user_zoom = 1.0

        self.show_empty_state(False)
        self.left_page.page_idx = -1
        self.right_page.page_idx = -1
        self.left_page.clear()
        self.right_page.clear()
        self.status_label.setText(self.tr("loading"))

        self.worker.set_doc_async(pdf_path, self.session_id)

    def on_doc_opened(self, doc_path, session_id, total_pages, w, h):
        if session_id != self.session_id or doc_path != os.path.join(
            self.music_dir, self.current_file
        ):
            return

        self.total_pages = total_pages
        self.page_base_width = max(10.0, w)
        self.page_base_height = max(10.0, h)

        if self.total_pages == 0:
            self.show_empty_state(True)
            self.status_label.setText(self.tr("no_score"))
            return

        if self.current_page >= self.total_pages:
            self.current_page = 0

        self.show_empty_state(False)
        self.update_status_display()
        self.queue_render()

    def get_render_params(self):
        vw = self.scroll_area.viewport().width()
        if self.is_two_page:
            vw = vw // 2
        vh = self.scroll_area.viewport().height()
        if vw <= 10 or vh <= 10:
            return 1.0, 1.0

        base_scale = min(vw / self.page_base_width, vh / self.page_base_height)
        dpr = self.devicePixelRatio()
        return base_scale * self.user_zoom * dpr, dpr

    def _apply_pixmap_to_label(self, label, pixmap):
        dpr = pixmap.devicePixelRatio() or 1.0
        label.setFixedSize(
            int(round(pixmap.width() / dpr)),
            int(round(pixmap.height() / dpr)),
        )
        label.setPixmap(pixmap)

    def apply_live_zoom_preview(self):
        """드래그/휠 중에는 PDF 재렌더링 없이 기존 픽스맵을 양쪽 동시에 즉시 스케일링"""
        if self.total_pages == 0:
            return
        zoom, dpr = self.get_render_params()
        target_w = max(10, int(round(self.page_base_width * zoom / dpr)))
        target_h = max(10, int(round(self.page_base_height * zoom / dpr)))

        if self.base_left_pixmap and not self.base_left_pixmap.isNull():
            scaled_l = self.base_left_pixmap.scaled(
                int(round(target_w * dpr)),
                int(round(target_h * dpr)),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation,
            )
            scaled_l.setDevicePixelRatio(dpr)
            self._apply_pixmap_to_label(self.left_page, scaled_l)

        if (
            self.is_two_page
            and self.base_right_pixmap
            and not self.base_right_pixmap.isNull()
        ):
            scaled_r = self.base_right_pixmap.scaled(
                int(round(target_w * dpr)),
                int(round(target_h * dpr)),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation,
            )
            scaled_r.setDevicePixelRatio(dpr)
            self._apply_pixmap_to_label(self.right_page, scaled_r)

        # 드래그/휠이 멈춘 뒤 150ms 후에 딱 한 번만 고화질로 재렌더링
        self.render_debounce_timer.start(150)

    def update_status_display(self):
        lp = self.current_page
        rp = self.current_page + 1
        if self.is_two_page and rp < self.total_pages:
            p_text = f"p. {lp + 1}-{rp + 1} / {self.total_pages}"
        else:
            p_text = f"p. {lp + 1} / {self.total_pages}"
        self.status_label.setText(f"{self.current_file}  ({p_text})")

    def queue_render(self):
        if self.total_pages == 0:
            return
        self.update_status_display()

        lp = self.current_page
        rp = self.current_page + 1
        self.left_page.page_idx = lp
        self.right_page.page_idx = (
            rp if (self.is_two_page and rp < self.total_pages) else -1
        )
        self.pending_render_results.clear()

        left_cached = self.lru_cache.get((self.current_file, lp))
        right_cached = (
            self.lru_cache.get((self.current_file, rp))
            if (self.is_two_page and rp < self.total_pages)
            else None
        )

        # 캐시에 둘 다 있으면 즉시 동시에 교체
        if self.is_two_page and rp < self.total_pages:
            if left_cached and right_cached:
                self.base_left_pixmap = left_cached
                self.base_right_pixmap = right_cached
                self._apply_pixmap_to_label(self.left_page, left_cached)
                self._apply_pixmap_to_label(self.right_page, right_cached)
                self.lru_cache.move_to_end((self.current_file, lp))
                self.lru_cache.move_to_end((self.current_file, rp))
        else:
            if left_cached:
                self.base_left_pixmap = left_cached
                self.base_right_pixmap = None
                self._apply_pixmap_to_label(self.left_page, left_cached)
                self.lru_cache.move_to_end((self.current_file, lp))
            self.right_page.clear()

        self.render_debounce_timer.start(15)

    def execute_render_request(self):
        if self.total_pages == 0:
            return

        zoom, dpr = self.get_render_params()
        logical_w = max(10, int(round(self.page_base_width * zoom / dpr)))
        logical_h = max(10, int(round(self.page_base_height * zoom / dpr)))

        lp = self.current_page
        rp = self.current_page + 1

        # 실제 재렌더링 시점에 캐시 갱신 (줌 프리뷰 중에는 캐시 보존)
        self.clear_cache()

        requests = [(lp, logical_w, logical_h, zoom, dpr, "left")]
        if self.is_two_page and rp < self.total_pages:
            requests.append((rp, logical_w, logical_h, zoom, dpr, "right"))

        step = 2 if self.is_two_page else 1
        preload_pages = [
            lp + step,
            lp + step + 1,
            lp + step * 2,
            lp + step * 2 + 1,
            lp - step,
            lp - 1,
            lp + step * 3,
        ]

        for p in preload_pages:
            if 0 <= p < self.total_pages and p not in (lp, rp):
                requests.append((p, logical_w, logical_h, zoom, dpr, "preload"))

        if requests:
            self.worker.request_pages_batch(requests, self.session_id)

    def on_page_rendered(self, doc_path, session_id, page_idx, img, tag):
        if session_id != self.session_id or doc_path != os.path.join(
            self.music_dir, self.current_file
        ):
            return

        pixmap = QPixmap.fromImage(img)
        cache_key = (self.current_file, page_idx)
        self.lru_cache[cache_key] = pixmap
        self.lru_cache.move_to_end(cache_key)

        if len(self.lru_cache) > self.max_cache_size:
            self.lru_cache.popitem(last=False)

        lp = self.current_page
        rp = self.current_page + 1

        # 2쪽 보기이고 오른쪽 페이지가 존재하는 경우: 둘 다 도착할 때까지 대기 후 동시 교체
        if self.is_two_page and rp < self.total_pages:
            if page_idx in (lp, rp):
                self.pending_render_results[page_idx] = pixmap
            if lp in self.pending_render_results and rp in self.pending_render_results:
                self.base_left_pixmap = self.pending_render_results.pop(lp)
                self.base_right_pixmap = self.pending_render_results.pop(rp)
                self._apply_pixmap_to_label(self.left_page, self.base_left_pixmap)
                self._apply_pixmap_to_label(self.right_page, self.base_right_pixmap)
        else:
            if page_idx == lp:
                self.base_left_pixmap = pixmap
                self._apply_pixmap_to_label(self.left_page, pixmap)
                if not self.is_two_page or rp >= self.total_pages:
                    self.base_right_pixmap = None

    def next_pages(self):
        step = 2 if self.is_two_page else 1
        if self.current_page + step < self.total_pages:
            self.current_page += step
            self.queue_render()

    def prev_pages(self):
        step = 2 if self.is_two_page else 1
        if self.current_page - step >= 0:
            self.current_page -= step
            self.queue_render()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resize_timer.start(80)

    def on_resize_debounced(self):
        if self.total_pages == 0:
            return
        self.clear_cache()
        self.queue_render()

    def wheelEvent(self, event: QWheelEvent):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            self.user_zoom = (
                min(3.0, self.user_zoom + 0.1)
                if delta > 0
                else max(0.5, self.user_zoom - 0.1)
            )
            self.apply_live_zoom_preview()
            event.accept()
            return

        if event.angleDelta().y() < 0:
            self.next_pages()
        else:
            self.prev_pages()
        event.accept()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton and (
            event.modifiers() & Qt.KeyboardModifier.ControlModifier
        ):
            self.is_ctrl_dragging = True
            self.drag_start_pos = event.pos()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.is_ctrl_dragging:
            delta_y = self.drag_start_pos.y() - event.pos().y()
            self.user_zoom = max(
                0.5, min(3.0, self.user_zoom * (1.0 + delta_y * 0.005))
            )
            self.drag_start_pos = event.pos()
            self.apply_live_zoom_preview()
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_ctrl_dragging = False
        super().mouseReleaseEvent(event)

    def open_quick_search(self):
        items = [self.file_list.item(i).text() for i in range(self.file_list.count())]
        dlg = QuickSearchDialog(self, items, self.tr, self.is_dark_mode)
        if dlg.exec() and dlg.selected_file:
            matches = self.file_list.findItems(
                dlg.selected_file, Qt.MatchFlag.MatchExactly
            )
            if matches:
                self.file_list.setCurrentItem(matches[0])

    def closeEvent(self, event):
        if self.has_unsaved_changes and self.current_file:
            self.autosave_timer.stop()
            self.worker._safe_save_current_doc(self.session_id)
            self.has_unsaved_changes = False
        self.save_config()
        self.worker.is_running = False
        self.worker.quit()
        self.worker.wait(200)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    startup_pdf = None
    if len(sys.argv) > 1 and sys.argv[1].lower().endswith(".pdf"):
        startup_pdf = sys.argv[1]
    viewer = MusicScoreViewer(startup_pdf=startup_pdf)
    viewer.show()
    sys.exit(app.exec())
