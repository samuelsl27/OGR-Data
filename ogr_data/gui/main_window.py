"""Main window of OGR Data: criterion-driven sidebar + two plots."""

from __future__ import annotations

import copy
import io
import math
import os

import numpy as np
from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QColor, QIcon, QKeySequence, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDockWidget,
    QDoubleSpinBox,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMenuBar,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStyle,
    QTabWidget,
    QToolBar,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..core import application
from ..core import material_factory as factory
from ..core import material_results as mr
from ..core import criteria_envelopes as ce
from ..core import history as hist
from ..core import hoek_brown
from ..core import project as projects
from ..core import report
from ..core import result_groups as rg
from ..core import samplers
from ..core import simulation as sm
from ..core import states as st
from ..core import units
from ..core.graph_options import PlotOptions
from ..core.models import CRITERIA, Criterion, defaults, inactive_fields
from . import i18n
from . import accelerators
from .app_icon import app_icon
from .i18n import tr
from .collapsible import CollapsibleSection
from .forms import SidebarScroll, WrapRow, responsive_form
from .number_spin import PanelSpinBox  # spec 033: the sidebar's fields, without arrows
from .plots import EnvelopeCanvas, PathCanvas
from .parameter_tooltip import parameter_tooltip
from .results_panel import PanelGroup, ResultsPanel
from ..core.numbers import format_number, symbols
from ..core import parameter_blocks as pb
from ..core import path_graphs as pg
from .settings import app_settings
from .themes import THEMES, apply_theme


def _t(text: str) -> str:
    """Marks an English text that is translated later, where it is shown (spec 024)."""

    return text


#: spec 028: GHB values typed by hand with "mb, s, a" (shown computed in GSI mode)
TYPED_KEYS = ("mb", "s", "a", "erm", "mb_residual", "s_residual", "a_residual")
#: specs 028, 030: GHB fields whose range is explained under them
NOTE_KEYS = ("sigci", "gsi", "mi", "d", "mb", "s", "a", "gsi_residual", "mi_residual", "d_residual",
             "mb_residual", "s_residual", "a_residual")


def _pick_tooltip(key: str) -> str:
    """The table a Pick… button opens and its source (spec 025f RF-8); sources as in ogr_data/data."""

    tips = {
        "sigci_grades": tr("Field estimates of the uniaxial compressive strength (Hoek, Practical Rock Engineering, Table 2; grades after Brown 1981)."),
        "mi_values": tr("Values of the constant mi by rock group (Hoek, Practical Rock Engineering, Table 3)."),
        "gsi_chart": tr("GSI chart (Marinos and Hoek 2000) and quantified GSI (Hoek, Carter and Diederichs 2013)."),
        "disturbance": tr("Guidelines for the disturbance factor D (Hoek, Carranza-Torres and Corkum 2002, Table 1)."),
        "modulus_ratio": tr("Ei = MR x sigci, with MR after Deere (1968) and Palmstrom and Singh (2001) (Hoek, Practical Rock Engineering)."),
        "barton_phi": tr("Basic friction angle and the residual one with the Schmidt rebound correction (FHWA 1989, after Barton)."),
        "barton_jrc": tr("JRC from the profiles of Barton and Choubey (1977), with the scale correction of Barton and Bandis (1982)."),
        "barton_jcs": tr("JCS from field estimates of strength (Hoek, Table 2; FHWA 1989, Table II), with the scale correction of Barton and Bandis (1982)."),
        "compacted_soil": tr("Typical c and phi of compacted soils by USCS group (UFC 3-220-01N, Table 8-3.1; SP: NAVFAC DM-7.2, Table 1)."),
    }
    return symbols(tips.get(key, ""))


#: Recent Projects kept in the settings (spec 025c).
RECENT_PROJECTS = 8

#: spec 033 RF-4: the folded sections of the sidebar, a program setting ("materials,residual")
COLLAPSED_SETTING = "sidebar_collapsed"
#: RF-4, RF-17: the first time everything is unfolded except the Residual block
DEFAULT_COLLAPSED = ("residual",)
ANIMATION_SETTING = "animation_expanded"  # spec 042 RF-15: the animation panel of the Stress Path Graphs

#: spec 031 RF-8: the unit weight is shown in kN/m3; the project stores MN/m3 (spec 009)
KN_PER_MN = 1000.0

#: Windows opened by a language switch (spec 024): referenced here so that
#: Python keeps them alive once the window that created them has closed.
_OPEN_WINDOWS: list = []


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("OGR Data")
        # spec 036: also when the window is built without __main__ (a script, the tests)
        self.setWindowIcon(app_icon())
        self.resize(1150, 640)

        self._settings = app_settings()  # spec 025b: never built by hand
        self._theme = str(self._settings.value("theme", "light"))
        if self._theme not in THEMES:
            self._theme = "light"
        # spec 017: display stress unit (registry and clipboard stay in kPa)
        self._stress_unit = str(self._settings.value("stress_unit", units.DEFAULT_STRESS_UNIT))
        if self._stress_unit not in units.STRESS_FACTORS:
            self._stress_unit = units.DEFAULT_STRESS_UNIT
        # Spec 008: sampler / overlay state (created before the menus so the
        # toggled signals fired by setChecked find it in place).
        self._sampler_mode: str | None = None
        self._dragging = False
        self._curves: dict[str, tuple | None] = {"principal": None, "shear": None}
        self._d1_func = None
        self._overlay_inst: samplers.InstantaneousMC | None = None
        # Spec 011: multi-material project. The sidebar form edits the
        # selected material; _loading blocks write-back while a material
        # is being loaded into the form.
        self._project = projects.Project.new()
        self._file_path: str | None = None  # spec 025c: Save writes here
        self._current = 0
        self._loading = True
        self._tree_updating = False
        # spec 015: graph views added to the report (session only) and the
        # section visibility chosen in the Report Generator
        self.report_views = report.ReportViews()
        self.report_visibility = report.default_visibility()
        # spec 013: simulated tests, cached by (model, stiffness, test) inputs
        self._sim_cache: dict[str, object] = {}
        # spec 023: undo / redo. Created once the window is built; _history_hold
        # > 0 while the window itself changes the form (loading a material,
        # restoring a state, switching the display unit): no step then.
        self._history: hist.History | None = None
        self._history_hold = 0
        self.ask_unsaved = None  # tests: callable -> "save" | "discard" | "cancel"
        from PySide6.QtWidgets import QApplication

        apply_theme(QApplication.instance(), self._theme)
        self._create_menus()

        self._criterion_combo = QComboBox()
        for key, crit in CRITERIA.items():
            self._criterion_combo.addItem(tr(crit.label), key)  # i18n: registry
        self._criterion_combo.currentIndexChanged.connect(self._rebuild_form)
        self._criterion_combo.currentIndexChanged.connect(self._update_application)
        self._criterion_combo.currentIndexChanged.connect(self.refresh)

        self._sig3max = PanelSpinBox()
        self._sig3max.setRange(0.00001, 1000000000.0)
        self._sig3max.setDecimals(4)
        self._sig3max.setValue(7.5 * self._scale())
        self._sig3max.setSingleStep(0.5 * self._scale())
        self._sig3max.setSuffix(f" {self._stress_unit}")
        self._sig3max.valueChanged.connect(self.refresh)
        self._sig3max.editingFinished.connect(self._close_history_group)

        # spec 009: sigma3max by application; spec 031: Custom, General, Tunnel, Slope (the core's order)
        self._application_combo = QComboBox()
        app_labels = {"custom": tr("Custom"), "general": tr("General"), "tunnel": tr("Tunnel"), "slope": tr("Slope")}
        for app_key in application.MODES:
            self._application_combo.addItem(app_labels[app_key], app_key)
        self._application_combo.currentIndexChanged.connect(self._update_application)
        # spec 031 RF-8, RF-15: shown in kN/m3 (26 = ORMAS' 0.026 MN/m3); the project keeps MN/m3
        self._unit_weight = PanelSpinBox()
        self._unit_weight.setRange(0.0, 1000.0)  # spec 031 RF-16: 0 is typed and explained, not swallowed
        self._unit_weight.setValue(projects.DEFAULT_UNIT_WEIGHT * KN_PER_MN)
        self._unit_weight.setSingleStep(1.0)
        self._unit_weight.setSuffix(" kN/m3")
        self._unit_weight.valueChanged.connect(self.refresh)
        self._unit_weight.editingFinished.connect(self._close_history_group)
        self._app_depth = PanelSpinBox()
        self._app_depth.setRange(0.0, 10000.0)
        self._app_depth.setValue(50.0)
        self._app_depth.setSuffix(" m")
        self._app_depth.valueChanged.connect(self.refresh)
        self._app_depth.editingFinished.connect(self._close_history_group)
        self._app_fields = QWidget()
        app_form = responsive_form(QFormLayout(self._app_fields))
        app_form.setContentsMargins(0, 0, 0, 0)
        self._depth_label = QLabel(tr("Tunnel depth"))
        app_form.addRow(tr("Unit weight"), self._unit_weight)
        # spec 031 RF-16: why a unit weight or depth is refused, under its field (as spec 030)
        self._unit_weight_note, self._depth_note = QLabel(), QLabel()
        for note in (self._unit_weight_note, self._depth_note):
            note.setWordWrap(True)
            note.setStyleSheet("font-style: italic;")
            note.setVisible(False)
        app_form.addRow(self._unit_weight_note)
        self._depth_label.setBuddy(self._app_depth)  # spec 025f RF-3
        app_form.addRow(self._depth_label, self._app_depth)
        app_form.addRow(self._depth_note)
        self._app_fields.setVisible(False)

        # spec 033: the body of the folding "Parameters" section, a pile of titled blocks (RF-14, RF-16)
        self._form_box = QWidget()
        self._blocks_layout = QVBoxLayout(self._form_box)
        self._block_widgets: list[QWidget] = []
        self._residual_section: CollapsibleSection | None = None
        self._widgets: dict[str, object] = {}
        # spec 028: form rows by key (to switch them by "Define by") and the
        # mb, s, a, Erm typed by hand, kept while GSI mode shows computed ones
        self._editors: dict[str, QWidget] = {}
        self._field_labels: dict[str, QLabel] = {}
        self._base_tips: dict[str, str] = {}
        self._typed: dict[str, float] = {}

        # spec 013: Stiffness (tab of the reference program; rows per material model)
        from .stiffness_panel import StiffnessPanel

        self._stiffness_box = StiffnessPanel(self._kpa_scale(), self._stress_unit, self.use_erm_as_young)
        self._stiffness_box.changed.connect(self.refresh)
        for spin in self._stiffness_box.spins.values():
            spin.editingFinished.connect(self._close_history_group)
        self._poisson = self._stiffness_box.spins["poisson"]
        self._young = self._stiffness_box.spins["young"]
        self._use_erm = self._stiffness_box.use_erm

        # spec 025b: the sidebar holds only the material, in titled sections
        # (materials, material, stress range, parameters, stiffness); the
        # results moved to a panel on the right, project and program
        # settings to File > Project Settings and the toolbar.
        # spec 033: each section folds (RF-1, RF-2); self._sections in reading order.
        sidebar = QVBoxLayout()
        self._sections: dict[str, CollapsibleSection] = {}
        self._collapsed = self._read_collapsed()  # RF-4: a program setting, not the project's
        sidebar.addWidget(self._add_section("materials", tr("Materials"), self._build_material_panel()))
        material_box = QWidget()
        material_layout = QVBoxLayout(material_box)
        material_form = responsive_form(QFormLayout())
        material_form.setContentsMargins(0, 0, 0, 0)
        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText(tr("Material name"))
        self._name_edit.setText(self._project.materials[0].name)
        self._name_edit.textChanged.connect(self._name_edited)
        self._name_edit.editingFinished.connect(self._name_edit_finished)
        self._name_edit.editingFinished.connect(self._close_history_group)
        material_form.addRow(tr("Name"), self._name_edit)
        material_form.addRow(tr("Failure criterion"), self._criterion_combo)
        material_layout.addLayout(material_form)
        # spec 041 RF-9, RF-11, U15: a calibrated material says why its strength is read only, and the way out
        self._read_only_notice = QWidget()
        notice_row = WrapRow(self._read_only_notice)
        self._read_only_text = QLabel()
        self._read_only_text.setWordWrap(True)
        self._read_only_duplicate = QPushButton(tr("Duplicate as Editable"))
        self._read_only_duplicate.clicked.connect(self._duplicate_material)
        notice_row.addWidget(self._read_only_text)
        notice_row.addWidget(self._read_only_duplicate)
        self._read_only_notice.setVisible(False)
        material_layout.addWidget(self._read_only_notice)
        self._classifier_button = QPushButton(tr("Soil classifier (USCS)…"))
        self._classifier_button.clicked.connect(self._open_classifier)
        self._fit_button = QPushButton(tr("Fit lab data…"))
        self._fit_button.clicked.connect(self._open_fit_dialog)
        # spec 033 RF-13: side by side, or one below the other when both do not fit whole
        material_buttons = QWidget()
        material_row = WrapRow(material_buttons)
        material_row.addWidget(self._classifier_button)
        material_row.addWidget(self._fit_button)
        material_layout.addWidget(material_buttons)
        sidebar.addWidget(self._add_section("material", "Material", material_box))  # i18n: ignore (same in Spanish)
        range_box = QWidget()
        range_form = responsive_form(QFormLayout(range_box))
        range_form.addRow(symbols(tr("Application (sigma3max range)")), self._application_combo)
        self._sig3max_label = QLabel(symbols(tr("sig3max (envelope range)")))
        self._sig3max_label.setBuddy(self._sig3max)  # spec 025f RF-3
        range_form.addRow(self._sig3max_label, self._sig3max)
        # spec 031 RF-9: where a computed sigma3max comes from, under it
        self._sig3max_source = QLabel()
        self._sig3max_source.setWordWrap(True)
        self._sig3max_source.setStyleSheet("font-style: italic;")
        self._sig3max_source.setVisible(False)
        range_form.addRow(self._sig3max_source)
        range_form.addRow(self._app_fields)
        sidebar.addWidget(self._add_section("stress_range", tr("Stress range"), range_box))
        sidebar.addWidget(self._add_section("parameters", tr("Parameters"), self._form_box))
        stiffness = self._add_section("stiffness", self._stiffness_box.title(), self._stiffness_box)
        self._stiffness_box.title_changed.connect(stiffness.setTitle)  # "Stiffness (CamClay Isotropic)"
        sidebar.addWidget(stiffness)
        sidebar.addStretch(1)
        # spec 017: display stress unit, now in the toolbar and Project Settings
        self._unit_combo = QComboBox()
        for unit_name in units.STRESS_FACTORS:
            self._unit_combo.addItem(unit_name)
        self._unit_combo.setCurrentText(self._stress_unit)

        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar)
        # spec 029: no fixed width; the splitter decides, down to what the content needs
        scroll = SidebarScroll()
        scroll.setObjectName("sidebar")
        scroll.setWidget(sidebar_widget)
        self._sidebar_scroll = scroll
        self._build_sections_menu()

        # spec 038: title and axis labels in English (_t), translated by the canvas, which
        # can write them again in the other language for a report view
        self._principal = EnvelopeCanvas(
            _t("Principal Stresses"), _t("sigma3 ({0})"), _t("sigma1 ({0})"), self._theme, space="principal",
            unit=self._stress_unit,
        )
        self._shear = EnvelopeCanvas(
            _t("Shear - Normal Stresses"), _t("normal stress ({0})"), _t("shear stress ({0})"), self._theme,
            space="shear", unit=self._stress_unit,
        )
        for canvas in (self._principal, self._shear):
            canvas.sampler_handler = self._on_plot_event
            canvas.menu_handler = self._on_canvas_menu
            canvas.set_display_scale(self._scale())

        plots = QSplitter(Qt.Orientation.Horizontal)
        plots.addWidget(self._principal)
        plots.addWidget(self._shear)

        # spec 012: Stress Path Graphs tab. Spec 042: the graphs of the layout (by default the
        # reference program's four), each with the variables of its axes, in a grid; a
        # note under each graph names the series it does not draw (RF-4).
        self._path_layout = pg.default_layout()
        self._path_canvases: dict = {}  # id -> PathCanvas, in the layout's order
        self._path_cells: dict = {}  # id -> (cell widget, note label)
        path_page = QWidget()
        path_layout = QVBoxLayout(path_page)
        path_layout.setContentsMargins(4, 4, 4, 4)  # spec 042 RF-6: room for six graphs at 1366x768
        path_layout.setSpacing(4)
        # spec 025d RF-1: with nothing to draw, say so and offer the way in
        self._path_hint = QWidget()
        hint_layout = QHBoxLayout(self._path_hint)
        hint_layout.setContentsMargins(4, 4, 4, 4)
        hint_text = QLabel(
            tr("This material has no stress paths or computed test simulations. Define one to fill these graphs:")
        )
        hint_text.setWordWrap(True)
        hint_layout.addWidget(hint_text, stretch=1)
        self._path_hint_buttons = []
        for label, slot in (
            (tr("Define Stress Paths…"), lambda: self._define_stress_paths()),
            (tr("Define Test Simulations…"), lambda: self._define_test_simulations()),
        ):
            button = QPushButton(label)
            button.clicked.connect(slot)
            hint_layout.addWidget(button)
            self._path_hint_buttons.append(button)
        path_layout.addWidget(self._path_hint)
        self._path_grid_host = QWidget()
        self._path_grid = QGridLayout(self._path_grid_host)
        self._path_grid.setContentsMargins(0, 0, 0, 0)
        self._path_grid.setSpacing(4)
        path_layout.addWidget(self._path_grid_host, stretch=1)
        self._sync_path_canvases()
        # spec 013c: Animation (Animation tab of the reference program)
        from .animation_panel import AnimationPanel

        self._animation = AnimationPanel(self)
        # spec 042 RF-15: a section that folds to give the graphs room; remembered
        self._animation.setTitle("")
        self._animation.setFlat(True)
        self._animation_section = CollapsibleSection("animation", tr("Animation"))
        self._animation_section.set_body(self._animation)
        self._animation_section.apply_theme(self._theme)
        self._animation_section.toggled.connect(self._on_animation_toggled)
        expanded = str(self._settings.value(ANIMATION_SETTING, "true")).lower() != "false"
        self._animation_section.set_expanded(expanded)
        self._animation_act.setChecked(expanded)
        path_layout.addWidget(self._animation_section)
        self._graph_tabs = QTabWidget()
        self._graph_tabs.addTab(plots, tr("Strength Graphs"))
        self._graph_tabs.addTab(path_page, tr("Stress Path Graphs"))

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(scroll)
        splitter.addWidget(self._graph_tabs)
        splitter.setStretchFactor(1, 1)
        splitter.setCollapsible(0, False)  # spec 029 RF-5
        splitter.setSizes([380, 770])  # until the first show measures the content
        self._sidebar_sized = False
        self.setCentralWidget(splitter)
        self.statusBar()
        self._build_results_dock()
        self._build_toolbar()
        self._assign_accelerators()

        self._rebuild_form()
        self._overlay_mc_act.setChecked(True)
        self._unit_combo.currentTextChanged.connect(self._set_stress_unit)
        self._loading = False
        self._populate_tree()
        self._apply_tab_order()
        self.refresh()
        self._history = hist.History(self._state())
        self._update_history_ui()
        # spec 025b RF-4: results panel and toolbar as the user left them
        state = self._settings.value("window_state")
        if state:
            self.restoreState(state)

    # ----------------------------------------------------------------- menus

    def _create_menus(self) -> None:
        """Eight menus (spec 025c), each action under its established name.

        Failure States, Tests, Stress Paths, Calibrate and Compute were five
        one-entry menus; here they are one Tests menu in
        the order they are used (define, compute, calibrate). The actions
        the toolbar shares are attributes (spec 025b): one QAction, one
        enabled state.
        """

        bar = QMenuBar(self)
        self.setMenuBar(bar)
        keys = QKeySequence.StandardKey

        file_menu = bar.addMenu(tr("File"))
        self._new_act = file_menu.addAction(tr("New Project"), self._new_project)
        self._new_act.setShortcut(QKeySequence(keys.New))
        self._open_act = file_menu.addAction(tr("Open…"), self._load_project)
        self._open_act.setShortcut(QKeySequence(keys.Open))
        self._recent_menu = file_menu.addMenu(tr("Recent Projects"))
        self._recent_menu.aboutToShow.connect(self._rebuild_recent_menu)
        file_menu.addSeparator()
        self._save_act = file_menu.addAction(tr("Save"), self._save_project)
        self._save_act.setShortcut(QKeySequence(keys.Save))
        self._save_as_act = file_menu.addAction(tr("Save As…"), self._save_project_as)
        self._save_as_act.setShortcut(QKeySequence("Ctrl+Shift+S"))
        file_menu.addSeparator()
        file_menu.addAction(tr("Import .roc…"), self._import_roc)
        self._project_settings_act = file_menu.addAction(tr("Project Settings…"), self._open_project_settings)
        file_menu.addSeparator()
        file_menu.addAction(tr("Exit"), self.close)

        edit_menu = bar.addMenu(tr("Edit"))
        self._edit_menu = edit_menu
        # spec 023
        self._undo_act = QAction(tr("Undo"), self)
        self._undo_act.setShortcut(QKeySequence(keys.Undo))
        self._undo_act.triggered.connect(self.undo)
        self._redo_act = QAction(tr("Redo"), self)
        self._redo_act.setShortcuts([QKeySequence("Ctrl+Y"), QKeySequence("Ctrl+Shift+Z")])
        self._redo_act.triggered.connect(self.redo)
        edit_menu.addAction(self._undo_act)
        edit_menu.addAction(self._redo_act)
        edit_menu.addSeparator()
        self._copy_material_act = edit_menu.addAction(tr("Copy material"), self._copy_material)
        self._copy_data_act = edit_menu.addAction(tr("Copy data"), self._copy_data)
        self._copy_plot_act = edit_menu.addAction(tr("Copy plot"), self._copy_plot_image)
        edit_menu.addSeparator()
        # spec 025c RF-7: Supr only while the tree has the focus (the tree
        # adds the action), so the fields keep it for their text
        self._delete_act = edit_menu.addAction(tr("Delete"), lambda: self._delete_selected())
        self._delete_act.setShortcut(QKeySequence(keys.Delete))
        self._delete_act.setShortcutContext(Qt.ShortcutContext.WidgetShortcut)

        view_menu = bar.addMenu(tr("View"))
        theme_menu = view_menu.addMenu(tr("Theme"))
        theme_names = {"light": tr("Light"), "dark": tr("Dark")}
        for name in THEMES:
            theme_menu.addAction(theme_names.get(name, name.capitalize()), lambda _=False, n=name: self._set_theme(n))
        # spec 024: interface language (the window reopens in it, keeping everything)
        language_menu = view_menu.addMenu(tr("Language"))
        language_group = QActionGroup(self)
        for code, native in i18n.LANGUAGES.items():
            act = language_menu.addAction(native, lambda _=False, c=code: self.set_language(c))
            act.setCheckable(True)
            act.setChecked(code == i18n.current_language())
            language_group.addAction(act)
        # spec 017 / 025c: display stress unit
        self._unit_menu = view_menu.addMenu(tr("Stress unit"))
        unit_group = QActionGroup(self)
        self._unit_actions: dict[str, QAction] = {}
        for unit_name in units.STRESS_FACTORS:
            act = self._unit_menu.addAction(unit_name, lambda _=False, u=unit_name: self._set_stress_unit(u))
            act.setCheckable(True)
            act.setChecked(unit_name == self._stress_unit)
            unit_group.addAction(act)
            self._unit_actions[unit_name] = act
        # spec 033 RF-5: View > Panel sections, filled once the sections exist (rule 3)
        self._sections_menu = view_menu.addMenu(tr("Panel sections"))
        self._section_actions: dict[str, QAction] = {}
        view_menu.addSeparator()
        view_menu.addAction(tr("Graph Editor…"), self._open_graph_editor)
        # spec 042 RF-8: add, remove and restore the Stress Path Graphs (rule 3: also in the editor)
        graphs_menu = view_menu.addMenu(tr("Stress Path Graphs"))
        self._add_graph_act = graphs_menu.addAction(tr("Add Graph…"), lambda: self.add_path_graph())
        self._remove_graph_menu = graphs_menu.addMenu(tr("Remove Graph"))
        self._remove_graph_menu.aboutToShow.connect(self._rebuild_remove_graph_menu)
        self._restore_graphs_act = graphs_menu.addAction(tr("Restore Default Graphs"), self.restore_path_graphs)
        graphs_menu.aboutToShow.connect(self._update_graph_actions)
        # spec 042 RF-15: the animation panel of the Stress Path Graphs folds (rule 3: also here)
        self._animation_act = view_menu.addAction(tr("Animation Panel"))
        self._animation_act.setCheckable(True)
        self._animation_act.setChecked(True)
        self._animation_act.toggled.connect(lambda on: self._animation_section.set_expanded(on))
        # spec 025b: View > Results panel / Toolbar (added once they exist)
        self._view_menu = view_menu

        materials_menu = bar.addMenu(tr("Materials"))
        materials_menu.addAction(tr("Add Material"), lambda: self._add_material("material"))
        materials_menu.addAction(tr("Add Rock Template"), lambda: self._add_material("rock"))
        materials_menu.addAction(tr("Add Soil Template"), lambda: self._add_material("soil"))
        materials_menu.addSeparator()
        # spec 041 RF-11: «Duplicate as Editable» while the material is calibrated (_apply_read_only)
        self._duplicate_act = materials_menu.addAction(tr("Duplicate Material"), self._duplicate_material)
        self._materials_menu = materials_menu
        materials_menu.addAction(tr("Rename Material"), self._rename_material)
        materials_menu.addAction("Color…", self._choose_material_color)  # i18n: ignore (same in Spanish)
        materials_menu.addAction(tr("Automatic color"), lambda: self._set_material_color(""))
        self._symbol_menu = materials_menu.addMenu(tr("Symbol"))
        self._symbol_menu.aboutToShow.connect(self._rebuild_symbol_menu)
        self._rebuild_symbol_menu()
        self._delete_material_act = materials_menu.addAction(tr("Delete Material"), lambda: self._delete_material())
        materials_menu.addSeparator()
        materials_menu.addAction(tr("Material Database…"), self._open_database)  # spec 010 (reference program: open the reference database)
        materials_menu.addAction(tr("Soil classifier (USCS)…"), self._open_classifier)
        materials_menu.addAction(tr("Fit lab data…"), self._open_fit_dialog)
        materials_menu.addSeparator()
        # spec 028 RF-6b: also beside "Define by" (rule 3: every action in a menu)
        self._deduce_act = materials_menu.addAction(tr("Deduce Equivalent GSI"), self.deduce_equivalent_gsi)
        self._deduce_act.setEnabled(False)
        # spec 032 RF-11: also the button of the Mohr-Coulomb fit in the results panel (one action, one state)
        self._equivalent_mc_act = QAction(tr("Create Equivalent Mohr-Coulomb Material"), self)
        self._equivalent_mc_act.triggered.connect(lambda: self.create_equivalent_mc())
        self._equivalent_mc_act.setEnabled(False)
        materials_menu.addAction(self._equivalent_mc_act)
        # RF-12: a disabled entry says why in its tooltip, as the graphs' menus do (spec 025d RF-5);
        # only the actions given a tooltip show one
        materials_menu.setToolTipsVisible(True)

        # specs 012, 013, 014: five former one-entry menus, in the order of use
        tests_menu = bar.addMenu(tr("Tests"))
        tests_menu.addAction(tr("Define Failure States…"), lambda: self._define_failure_states())
        tests_menu.addAction(tr("Define Stress Paths…"), lambda: self._define_stress_paths())
        tests_menu.addAction(tr("Define Test Simulations…"), lambda: self._define_test_simulations())
        tests_menu.addSeparator()
        self._compute_act = tests_menu.addAction(tr("Compute"), self.compute)
        self._compute_act.setShortcut(QKeySequence("F5"))
        tests_menu.addSeparator()
        tests_menu.addAction(tr("Calibrate…"), self._open_calibration)

        analysis_menu = bar.addMenu(tr("Analysis"))
        self._stress_sampler_act = QAction(tr("Stress Sampler"), self, checkable=True)
        self._mc_sampler_act = QAction(tr("Instantaneous MC Sampler"), self, checkable=True)
        sampler_group = QActionGroup(self)
        sampler_group.setExclusive(True)
        sampler_group.addAction(self._stress_sampler_act)
        sampler_group.addAction(self._mc_sampler_act)
        analysis_menu.addAction(self._stress_sampler_act)
        analysis_menu.addAction(self._mc_sampler_act)
        analysis_menu.addSeparator()
        self._overlay_mc_act = QAction(tr("Overlay MC Envelope"), self, checkable=True)
        self._overlay_mogi_act = QAction(tr("Overlay Mogi Line"), self, checkable=True)
        analysis_menu.addAction(self._overlay_mc_act)
        analysis_menu.addAction(self._overlay_mogi_act)
        self._stress_sampler_act.toggled.connect(self._sampler_mode_changed)
        self._mc_sampler_act.toggled.connect(self._sampler_mode_changed)
        self._overlay_mc_act.toggled.connect(self.refresh)
        self._overlay_mogi_act.toggled.connect(self.refresh)

        # spec 015 (names of the reference program)
        report_menu = bar.addMenu(tr("Report"))
        report_menu.addAction(tr("Report Generator…"), self._open_report_generator)
        report_menu.addAction(tr("Add View To Report"), self.add_view_to_report)
        report_menu.addAction(tr("Manage Report View…"), self._manage_report_views)

        help_menu = bar.addMenu(tr("Help"))
        self._shortcuts_act = help_menu.addAction(tr("Keyboard Shortcuts"), self._show_shortcuts)
        self._shortcuts_act.setShortcut(QKeySequence("F1"))
        help_menu.addSeparator()
        help_menu.addAction(tr("About OGR Data"), self._about)

    def _rebuild_symbol_menu(self) -> None:
        """Materials > Symbol, checked at the selected material's (as the tree's menu)."""

        self._symbol_menu.clear()
        current = self._current_material().symbol
        for symbol, label in projects.SYMBOLS.items():
            act = self._symbol_menu.addAction(tr(label), lambda _=False, s=symbol: self._set_material_symbol(s))  # i18n: registry
            act.setCheckable(True)
            act.setChecked(symbol == current)
        accelerators.assign(self._symbol_menu)

    def _assign_accelerators(self) -> None:
        """Alt letters for every menu (spec 025c RF-4) and status tips (spec 025f RF-2), once all entries exist."""

        from . import status_tips

        status_tips.apply(self.menuBar())
        accelerators.assign(self.menuBar())

    # ------------------------------------------------- spec 025c: files, recent projects, delete

    def _ask_save_path(self) -> str:
        from PySide6.QtWidgets import QFileDialog

        path, _ = QFileDialog.getSaveFileName(self, tr("Save project"), self._file_path or "", tr("OGR Data project (*.ogrdata)"))
        return path

    def _save_project(self) -> bool:
        """Save (Ctrl+S): to the project's file, or Save As when it has none (RF-5)."""

        if self._file_path:
            return self.save_project_to(self._file_path)
        return self._save_project_as()

    def _save_project_as(self) -> bool:
        path = self._ask_save_path()
        if not path:
            return False
        return self.save_project_to(path)

    def recent_projects(self) -> list[str]:
        raw = self._settings.value("recent_projects", [])
        if isinstance(raw, str):  # QSettings gives a bare string for a one-item list
            raw = [raw]
        return [str(p) for p in (raw or [])]

    def _remember_recent(self, path: str) -> None:
        path = os.path.abspath(path)
        recent = [p for p in self.recent_projects() if os.path.abspath(p) != path]
        self._settings.setValue("recent_projects", [path, *recent][:RECENT_PROJECTS])

    def _forget_recent(self, path: str) -> None:
        path = os.path.abspath(path)
        self._settings.setValue("recent_projects", [p for p in self.recent_projects() if os.path.abspath(p) != path])

    def _rebuild_recent_menu(self) -> None:
        self._recent_menu.clear()
        recent = self.recent_projects()
        if not recent:
            empty = self._recent_menu.addAction(tr("(none)"))
            empty.setEnabled(False)
            return
        for index, path in enumerate(recent, start=1):
            act = self._recent_menu.addAction(f"&{index} {path}", lambda _=False, p=path: self._open_recent(p))
            act.setStatusTip(path)

    def _open_recent(self, path: str) -> None:
        if self._confirm_discard():
            self.open_project_file(path)

    def open_project_file(self, path: str) -> bool:
        """Open a project file; a vanished one leaves Recent Projects, said in the status bar (RF-6)."""

        if not os.path.exists(path):
            self._forget_recent(path)
            self.statusBar().showMessage(
                tr("{0} no longer exists: removed from Recent Projects.").format(os.path.basename(path)), 8000
            )
            return False
        try:
            loaded = projects.load_project(path)
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, tr("Open failed"), str(exc))
            return False
        self.open_project(loaded)
        self._file_path = os.path.abspath(path)
        self._remember_recent(path)
        self._update_window_title()
        return True

    def open_from_command_line(self, path: str) -> bool:
        """Open the project the program was started with (spec 044 RF-7, RF-8).

        A double click on a ``.ogrdata`` starts the program with its path. A
        path that does not exist leaves the new project and says so; it is
        not ``open_project_file``'s note, since it never was a recent project.
        """

        if not os.path.isfile(path):
            self.statusBar().showMessage(
                tr("{0} not found: a new project is open instead.").format(os.path.basename(path)), 15000
            )
            return False
        return self.open_project_file(path)

    def _delete_selected(self) -> None:
        """Edit > Delete / Supr in the tree: the selected material, state, path or simulation."""

        item = self._tree.currentItem()
        if item is None:
            return
        if item.parent() is None:
            self._delete_material()
        else:
            kind, index = item.data(0, Qt.ItemDataRole.UserRole)
            self._delete_child(kind, index)

    def _show_shortcuts(self) -> None:
        """F1: the keyboard shortcuts, read from the menus (non-modal, RF-9)."""

        from .shortcuts_dialog import ShortcutsDialog

        self._shortcuts_dialog = ShortcutsDialog(self.menuBar(), self)
        self._shortcuts_dialog.show()

    # ------------------------------------------------- spec 025b: results panel and toolbar

    def _build_results_dock(self) -> None:
        """The results of the selected material, docked on the right (RF-1)."""

        self._results = ResultsPanel(self._copy_material, self._equivalent_mc_act)
        self._results_dock = QDockWidget(tr("Results"), self)
        self._results_dock.setObjectName("results_dock")  # saveState / restoreState
        self._results_dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self._results_dock.setWidget(self._results)  # its width: results_panel.MIN_WIDTH, or what its content needs
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._results_dock)
        toggle = self._results_dock.toggleViewAction()
        toggle.setText(tr("Results panel"))
        self._view_menu.addSeparator()
        self._view_menu.addAction(toggle)

    def _build_toolbar(self) -> None:
        """The actions of every session, with the same QAction as the menus (RF-7)."""

        bar = QToolBar(tr("Toolbar"), self)
        bar.setObjectName("main_toolbar")  # saveState / restoreState
        bar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        style = self.style()
        icons = {
            self._new_act: QStyle.StandardPixmap.SP_FileIcon,
            self._open_act: QStyle.StandardPixmap.SP_DialogOpenButton,
            self._save_act: QStyle.StandardPixmap.SP_DialogSaveButton,
            self._undo_act: QStyle.StandardPixmap.SP_ArrowBack,
            self._redo_act: QStyle.StandardPixmap.SP_ArrowForward,
            self._copy_material_act: QStyle.StandardPixmap.SP_FileLinkIcon,
            self._copy_data_act: QStyle.StandardPixmap.SP_FileDialogDetailedView,
            self._copy_plot_act: QStyle.StandardPixmap.SP_DesktopIcon,
            self._compute_act: QStyle.StandardPixmap.SP_MediaPlay,
        }
        groups = (
            (self._new_act, self._open_act, self._save_act),
            (self._undo_act, self._redo_act),
            (self._copy_material_act, self._copy_data_act, self._copy_plot_act),
            (self._compute_act,),
        )
        for index, group in enumerate(groups):
            if index:
                bar.addSeparator()
            for action in group:
                bar.addAction(action)
        self._toolbar_icons = icons
        self._apply_toolbar_icons()
        # Undo/Redo name the step they take back ("Undo Change GSI"): as text
        # buttons they would resize the bar at every edit, so icon only
        for action in (self._undo_act, self._redo_act):
            bar.widgetForAction(action).setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        bar.addSeparator()
        unit_label = QLabel(tr("Stress unit") + " ")
        unit_label.setBuddy(self._unit_combo)
        bar.addWidget(unit_label)
        bar.addWidget(self._unit_combo)
        self._toolbar = bar
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)
        toggle = bar.toggleViewAction()
        toggle.setText(tr("Toolbar"))
        self._view_menu.addAction(toggle)

    def _apply_toolbar_icons(self) -> None:
        """Toolbar icons readable on both themes (spec 025b finding, 025f RF-5).

        The style's arrows and play mark are black pictures: on the dark theme
        an enabled Undo was dark grey on dark grey and a disabled Redo almost
        invisible. Those single-colour icons are drawn in the theme's text
        colour; every icon gets its disabled look in the theme's disabled colour.
        """

        from PySide6.QtGui import QPainter

        dark = self._theme == "dark"
        text = QColor("#e0e0e0" if dark else "#202020")
        disabled = QColor("#8a8a8a" if dark else "#a0a0a0")
        single_colour = {QStyle.StandardPixmap.SP_ArrowBack, QStyle.StandardPixmap.SP_ArrowForward, QStyle.StandardPixmap.SP_MediaPlay}

        def tinted(pixmap: QPixmap, colour: QColor) -> QPixmap:
            out = QPixmap(pixmap.size())
            out.setDevicePixelRatio(pixmap.devicePixelRatio())
            out.fill(Qt.GlobalColor.transparent)
            painter = QPainter(out)
            painter.drawPixmap(0, 0, pixmap)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
            painter.fillRect(out.rect(), colour)
            painter.end()
            return out

        style = self.style()
        for action, pixmap_id in getattr(self, "_toolbar_icons", {}).items():
            base = style.standardIcon(pixmap_id)
            icon = QIcon()
            for size in (16, 24, 32):
                pixmap = base.pixmap(size, size)
                icon.addPixmap(tinted(pixmap, text) if pixmap_id in single_colour else pixmap, QIcon.Mode.Normal)
                icon.addPixmap(tinted(pixmap, disabled), QIcon.Mode.Disabled)
            action.setIcon(icon)

    def _results_heading(self) -> str:
        material = self._current_material()
        return f"{material.name} ({tr(CRITERIA[material.criterion].label)})"  # i18n: registry

    def _show_groups(self, key: str, params: dict, sig3max: float) -> None:
        """The results in the groups the core defines, or why there are none (spec 032 RF-1, RF-8).

        One source for the panel and the report (``core.result_groups``):
        the same titles, order, rows and texts (RF-10). A criterion without
        derived results keeps its message (spec 025b RF-9).
        """

        try:
            groups = rg.groups_for(key, params, sig3max, self._application_combo.currentData())
        except (ValueError, ZeroDivisionError, FloatingPointError):
            self._results.set_message(self._results_heading(), tr("No envelope for these parameters."))
            return
        if not groups:
            self._results.set_message(
                self._results_heading(),
                tr("This criterion has no derived parameters: its strength parameters are the inputs."),
            )
            return
        unit = self._stress_unit
        shown = []
        for group in groups:
            texts = rg.text_rows(group, unit, tr, short=True)
            rows = [(label, i18n.localize(value), self._result_tooltip(key, row)) for row, (label, value) in zip(group.rows, texts)]
            shown.append(PanelGroup(group.key, rg.title_text(group, tr), rg.origin_text(group, tr), rows))
        self._results.set_groups(self._results_heading(), shown)

    # ------------------------------------------------- spec 032: equivalent Mohr-Coulomb material

    def _update_equivalent_action(self, key: str, params: dict, sig3max: float) -> None:
        """The action works only while the material has a Mohr-Coulomb fit; otherwise it says why (RF-12).

        The reason is the core's (``material_results.no_fit_reason``), in
        the tooltip (menu and button) and in the status bar text.
        """

        from . import status_tips

        reason = mr.no_fit_reason(key, params, sig3max)
        if reason is None:
            text = tr(status_tips.TIPS["Create Equivalent Mohr-Coulomb Material"])  # i18n: registry (texts marked with _t)
        else:
            text = tr(reason)  # i18n: registry (core.material_results.NO_FIT_REASONS)
        text = symbols(text)
        self._equivalent_mc_act.setEnabled(reason is None)
        self._equivalent_mc_act.setToolTip(text)
        self._equivalent_mc_act.setStatusTip(text)

    def create_equivalent_mc(self) -> int | None:
        """Add the Mohr-Coulomb material with the c and phi of the selected material's fit, and select it (RF-13).

        The material is the core's (``material_factory.equivalent_mc``), placed
        after its original. One undo step; the original is not changed
        (RF-15). Without a fit nothing is created and the status bar says why.
        """

        self._store_current()
        source = self._current_material()
        reason = mr.no_fit_reason(source.criterion, source.parameters, source.sig3max_mpa)
        if reason is not None:
            self.statusBar().showMessage(symbols(tr(reason)), 10000)  # i18n: registry (core.material_results.NO_FIT_REASONS)
            return None
        # what the panel shows of the fit, for the message (RF-16, RF-18): the same texts
        fit_group = next(group for group in rg.groups(source) if group.key == rg.MC_FIT)
        shown = {row.key: i18n.localize(rg.value_text(row, self._stress_unit, tr)) for row in fit_group.rows}
        stress = next(row.symbol for row in fit_group.rows if row.key == "range")
        material = factory.equivalent_mc(source, tr("{0} (equivalent MC)").format(source.name))
        self._close_history_group()
        index = self._project.insert_after(self._current, material)
        self._load_material(index)
        self._populate_tree()
        self._close_history_group()
        message = symbols(tr(
            "Created '{0}': c = {1}, phi = {2}. The fit holds only for {3} from {4}; tensile strength is 0 (Ctrl+Z undoes it)."
        ))
        self.statusBar().showMessage(
            message.format(material.name, symbols(shown["c"]), symbols(shown["phi"]), symbols(stress), symbols(shown["range"])),
            10000,
        )
        return index

    def _result_tooltip(self, criterion: str, row: rg.Row) -> str:
        """Help of a row of the results: definition, unit and the source with its equation (spec 032, U11).

        The same help file as the parameters (spec 025f): a computed value
        has its own entry ("result.c"), an input shown again or a typed
        constant the entry of its field.
        """

        unit = self._stress_unit if row.kind in (rg.STRESS, rg.RANGE) else ("deg" if row.kind == rg.ANGLE else "")
        computed = row.help_key.startswith("result.")
        return parameter_tooltip(criterion, row.help_key, tr(row.name), unit, where=computed)  # i18n: registry (core.result_groups names)

    # ------------------------------------------------- spec 025b: project settings

    def _open_project_settings(self) -> None:
        from .project_settings_dialog import ProjectSettingsDialog

        dialog = ProjectSettingsDialog(self._project.title, self._stress_unit, self)
        if dialog.exec():
            self.apply_project_settings(dialog.title(), dialog.stress_unit())

    def apply_project_settings(self, title: str, stress_unit: str) -> None:
        if stress_unit != self._stress_unit:
            self._unit_combo.setCurrentText(stress_unit)  # -> _set_stress_unit
        self.set_project_title(title)

    def set_project_title(self, title: str) -> None:
        """The project title, as one undo step (spec 023)."""

        self._project.title = title
        self._update_window_title()
        self._checkpoint()
        self._close_history_group()

    # ------------------------------------------------- spec 011: materials

    def _sidebar_sections(self) -> list[CollapsibleSection]:
        """Every folding section of the sidebar, in reading order, with the Residual block (spec 033)."""

        sections = list(self._sections.values())
        if getattr(self, "_residual_section", None) is not None:
            sections.insert(sections.index(self._sections["parameters"]) + 1, self._residual_section)
        return sections

    def _add_section(self, key: str, title: str, body: QWidget) -> CollapsibleSection:
        """A folding section of the sidebar around ``body`` (spec 033 RF-1)."""

        section = CollapsibleSection(key, title)
        section.set_body(body)
        section.apply_theme(self._theme)
        section.set_expanded(key not in self._collapsed)
        section.toggled.connect(lambda expanded, k=key: self._section_toggled(k, expanded))
        self._sections[key] = section
        return section

    def _build_sections_menu(self) -> None:
        """View > Panel sections: one checkable entry per section and the Residual block, Expand / Collapse All (RF-5).

        An entry and its header are one state: checking one moves the other.
        """

        entries = [(key, section.title()) for key, section in self._sections.items()]
        entries[-1] = ("stiffness", tr("Stiffness"))  # its header names the model; the entry, the section
        entries.insert(len(entries) - 1, (pb.RESIDUAL, tr("Residual")))  # RF-17: the block that folds
        for key, title in entries:
            act = self._sections_menu.addAction(title)
            act.setCheckable(True)
            act.setChecked(key not in self._collapsed)
            act.setStatusTip(tr("Show or fold the {0} section of the sidebar.").format(title))
            act.toggled.connect(lambda checked, k=key: self._set_section_expanded(k, checked))
            self._section_actions[key] = act
        self._sections_menu.addSeparator()
        self._sections_menu.addAction(tr("Expand All"), lambda: self._set_all_sections(True))
        self._sections_menu.addAction(tr("Collapse All"), lambda: self._set_all_sections(False))

    def _set_section_expanded(self, key: str, expanded: bool) -> None:
        """Fold or unfold section ``key``; a block the criterion lacks keeps the choice for later."""

        section = {s.key: s for s in self._sidebar_sections()}.get(key)
        if section is not None:
            section.set_expanded(expanded)  # -> _section_toggled
        else:
            self._section_toggled(key, expanded)

    def _set_all_sections(self, expanded: bool) -> None:
        for key in self._section_actions:
            self._set_section_expanded(key, expanded)

    def _register_error_notes(self) -> None:
        """The notes of specs 030 and 031 count in the header of their folded section (spec 033 RF-6)."""

        if "stiffness" not in getattr(self, "_sections", {}):
            return
        self._sections["stress_range"].clear_notes()
        self._sections["stress_range"].register_notes([self._unit_weight_note, self._depth_note])
        self._sections["parameters"].clear_notes()
        self._sections["parameters"].register_notes(list(self._field_notes.values()))
        if self._residual_section is not None:
            residual = pb.blocks_by_key(self._criterion_combo.currentData())[pb.RESIDUAL].fields
            self._residual_section.register_notes([n for k, n in self._field_notes.items() if k in residual])

    def _apply_pick_icons(self) -> None:
        """The table icon of the pick buttons, in the theme's colours (spec 033 RF-12)."""

        from pathlib import Path

        folder = Path(__file__).parent / "icons"
        theme = "dark" if self._theme == "dark" else "light"
        icon = QIcon()
        icon.addFile(str(folder / f"pick_table_{theme}.svg"), QSize(16, 16), QIcon.Mode.Normal)
        icon.addFile(str(folder / f"pick_table_{theme}_disabled.svg"), QSize(16, 16), QIcon.Mode.Disabled)
        for button in getattr(self, "_pick_buttons", {}).values():
            button.setIcon(icon)

    def _update_residual_action(self) -> None:
        """The Residual entry works only for a criterion with a Residual block (rule 7)."""

        act = self._section_actions.get(pb.RESIDUAL)
        if act is not None:
            has = pb.RESIDUAL in pb.blocks_by_key(self._criterion_combo.currentData())
            act.setEnabled(has)
            act.setToolTip("" if has else tr("This criterion has no residual parameters."))

    def _read_collapsed(self) -> set[str]:
        """The folded sections saved in the settings; the first time, only the Residual block (RF-4, RF-17)."""

        value = self._settings.value(COLLAPSED_SETTING)
        if value is None:
            return set(DEFAULT_COLLAPSED)
        if isinstance(value, (list, tuple)):  # QSettings may give a list back for "a,b"
            return {str(v) for v in value if v}
        return {key for key in str(value).split(",") if key}

    def collapsed_sections(self) -> set[str]:
        """Keys of the folded sections, as saved (spec 033 RF-4)."""

        return set(self._collapsed)

    def _section_toggled(self, key: str, expanded: bool) -> None:
        """A section folded or unfolded: remember it at once (RF-4). Not an edit: no undo step (RF-7)."""

        if expanded:
            self._collapsed.discard(key)
        else:
            self._collapsed.add(key)
        self._settings.setValue(COLLAPSED_SETTING, ",".join(sorted(self._collapsed)))
        act = getattr(self, "_section_actions", {}).get(key)
        if act is not None and act.isChecked() != expanded:
            act.blockSignals(True)
            act.setChecked(expanded)
            act.blockSignals(False)

    def _build_material_panel(self) -> QWidget:
        """Materials tree (Visibility panel of the reference program) with its buttons."""

        box = QWidget()
        layout = QVBoxLayout(box)
        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setRootIsDecorated(True)
        self._tree.setMinimumHeight(110)
        self._tree.setMaximumHeight(170)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._tree.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.EditKeyPressed
        )
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._tree_menu)
        self._tree.currentItemChanged.connect(self._tree_current_changed)
        self._tree.itemChanged.connect(self._tree_item_changed)
        self._tree.itemDoubleClicked.connect(self._tree_double_clicked)
        self._tree.addAction(self._delete_act)  # spec 025c RF-7: Supr here only
        layout.addWidget(self._tree)

        buttons = QHBoxLayout()
        self._add_button = QToolButton()
        self._add_button.setText(tr("Add Material"))
        self._add_button.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        add_menu = QMenu(self._add_button)
        add_menu.addAction(tr("Add Rock Template"), lambda: self._add_material("rock"))
        add_menu.addAction(tr("Add Soil Template"), lambda: self._add_material("soil"))
        self._add_button.setMenu(add_menu)
        self._add_button.clicked.connect(lambda: self._add_material("material"))
        self._duplicate_button = QPushButton(tr("Duplicate"))
        self._duplicate_button.clicked.connect(self._duplicate_material)
        self._delete_button = QPushButton(tr("Delete"))
        self._delete_button.clicked.connect(lambda: self._delete_material())
        self._add_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        buttons.addWidget(self._add_button)
        buttons.addWidget(self._duplicate_button)
        buttons.addWidget(self._delete_button)
        layout.addLayout(buttons)
        return box

    def _material_color(self, material: projects.Material) -> str:
        return material.color or self._principal.line_color("envelope")

    def _swatch(self, color: str) -> QIcon:
        pixmap = QPixmap(12, 12)
        pixmap.fill(QColor(color))
        return QIcon(pixmap)

    def _populate_tree(self) -> None:
        """Rebuild the tree from the project and select the current material."""

        self._tree_updating = True
        try:
            self._tree.clear()
            for material in self._project.materials:
                item = QTreeWidgetItem([material.name])
                item.setFlags(
                    item.flags()
                    | Qt.ItemFlag.ItemIsEditable
                    | Qt.ItemFlag.ItemIsUserCheckable
                    | Qt.ItemFlag.ItemIsSelectable
                    | Qt.ItemFlag.ItemIsEnabled
                )
                item.setCheckState(0, Qt.CheckState.Checked if material.visible else Qt.CheckState.Unchecked)
                item.setIcon(0, self._swatch(self._material_color(material)))
                item.setToolTip(0, f"{material.name} ({tr(CRITERIA[material.criterion].label)})")  # i18n: registry
                self._tree.addTopLevelItem(item)
                # spec 012: failure states and stress paths of the material
                children = [("state", i, s, st.FAILURE_TEST_TYPES[s.test_type]) for i, s in enumerate(material.failure_states)]
                children += [("test", i, t, sm.TEST_TYPES[t.test_type]) for i, t in enumerate(material.test_simulations)]
                children += [("path", i, p, st.PATH_TEST_TYPES[p.test_type]) for i, p in enumerate(material.stress_paths)]
                for kind, index, obj, test_label in children:
                    child = QTreeWidgetItem([obj.name])
                    child.setFlags(
                        Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled
                    )
                    child.setData(0, Qt.ItemDataRole.UserRole, (kind, index))
                    child.setCheckState(0, Qt.CheckState.Checked if obj.visible else Qt.CheckState.Unchecked)
                    child.setIcon(0, self._swatch(obj.color))
                    noun = {"state": tr("Failure state"), "test": tr("Test simulation"), "path": tr("Stress path")}[kind]
                    child.setToolTip(0, f"{noun}: {obj.name} ({tr(test_label)})")  # i18n: registry
                    item.addChild(child)
            self._tree.expandAll()
            self._tree.setCurrentItem(self._tree.topLevelItem(self._current))
        finally:
            self._tree_updating = False
        self._update_action_states()
        self._update_summaries()  # spec 033: the name and count of the folded "Materials"

    def _update_action_states(self) -> None:
        """What cannot run is disabled and says why (spec 025d RF-5)."""

        can_delete = len(self._project.materials) > 1
        reason = "" if can_delete else tr("A project keeps at least one material.")
        for widget in (self._delete_button, getattr(self, "_delete_material_act", None)):
            if widget is not None:
                widget.setEnabled(can_delete)
                widget.setToolTip(reason)

    def _current_material(self) -> projects.Material:
        return self._project.materials[self._current]

    def _store_current(self) -> None:
        """Write the form state back into the selected material."""

        if self._loading or not self._widgets:
            return
        material = self._current_material()
        if not material.read_only:  # spec 041 RF-9: a calibrated material keeps the strength of its fit
            material.criterion = self._criterion_combo.currentData()
            material.parameters = self._params()
        material.sig3max_mpa = self._sig3max_mpa()
        material.application = projects.Application(
            self._application_combo.currentData(), self._unit_weight_mn(), self._app_depth.value()
        )
        material.stiffness = self._stiffness()
        item = self._tree.topLevelItem(self._current)
        if item is not None:
            self._tree_updating = True
            item.setToolTip(0, f"{material.name} ({tr(CRITERIA[material.criterion].label)})")  # i18n: registry
            self._tree_updating = False

    def _load_material(self, index: int) -> None:
        """Show material `index` in the form and plots."""

        self._checkpoint()  # the action that changed the material (add, delete, import...)
        self._history_hold += 1
        try:
            self._show_material(index)
        finally:
            self._history_hold -= 1
        self._absorb()

    def _show_material(self, index: int) -> None:
        self._current = index
        material = self._current_material()
        self._loading = True
        try:
            app = material.application
            for widget, value in ((self._unit_weight, app.unit_weight * KN_PER_MN), (self._app_depth, app.depth)):
                widget.blockSignals(True)
                widget.setValue(value)
                widget.blockSignals(False)
            self._stiffness_box.set_values(material.stiffness)
            self._application_combo.blockSignals(True)
            self._application_combo.setCurrentIndex(max(0, self._application_combo.findData(app.mode)))
            self._application_combo.blockSignals(False)
            self._apply_project(material.criterion, dict(material.parameters), material.sig3max_mpa)
            self._update_application()
            self._name_edit.setText(material.name)
            self._update_mode_fields(self._params())  # spec 041: read only or not, for this material
        finally:
            self._loading = False
        self.refresh()

    def _tree_material_index(self, item) -> int:
        """Material index of a tree item (children belong to their material)."""

        parent = item.parent()
        return self._tree.indexOfTopLevelItem(parent if parent is not None else item)

    def _tree_current_changed(self, current, _previous) -> None:
        if self._tree_updating or current is None:
            return
        index = self._tree_material_index(current)
        if index >= 0 and index != self._current:
            self._store_current()
            self._load_material(index)

    def _tree_item_changed(self, item, _column) -> None:
        if self._tree_updating:
            return
        if item.parent() is not None:
            # spec 012: visibility of a failure state / stress path
            kind, sub = item.data(0, Qt.ItemDataRole.UserRole)
            material = self._project.materials[self._tree_material_index(item)]
            self._children(material, kind)[sub].visible = item.checkState(0) == Qt.CheckState.Checked
            self.refresh()
            return
        index = self._tree.indexOfTopLevelItem(item)
        if index < 0:
            return
        material = self._project.materials[index]
        text = item.text(0)
        if text != material.name:
            try:
                name = self._project.rename(index, text)
            except ValueError:
                name = material.name
            self._tree_updating = True
            item.setText(0, name)
            item.setToolTip(0, f"{name} ({tr(CRITERIA[material.criterion].label)})")  # i18n: registry
            self._tree_updating = False
            if index == self._current:
                self._name_edit.setText(name)
        material.visible = item.checkState(0) == Qt.CheckState.Checked
        self.refresh()

    def _name_edited(self, text: str) -> None:
        """The Properties name field renames the selected material live."""

        if self._loading or not text.strip():
            return
        name = self._project.rename(self._current, text)
        item = self._tree.topLevelItem(self._current)
        if item is not None:
            self._tree_updating = True
            item.setText(0, name)
            self._tree_updating = False
        self.refresh()

    def _name_edit_finished(self) -> None:
        # an emptied or clashing name shows the stored (unique) one again
        name = self._current_material().name
        if self._name_edit.text() != name:
            self._name_edit.setText(name)

    def _add_material(self, template: str) -> None:
        self._store_current()
        index = self._project.add(template)
        self._load_material(index)
        self._populate_tree()

    def _duplicate_material(self) -> None:
        """A copy next to the selected material, always editable (spec 041 RF-11: «Duplicate as Editable»)."""

        self._store_current()
        index = self._project.duplicate(self._current)
        self._load_material(index)
        self._populate_tree()

    def _rename_material(self) -> None:
        item = self._tree.topLevelItem(self._current)
        if item is not None:
            self._tree.editItem(item, 0)

    def _delete_material(self) -> None:
        """Delete the selected material, without asking: Undo brings it back (spec 025d RF-4)."""

        if len(self._project.materials) <= 1:
            return
        name = self._current_material().name
        index = self._project.remove(self._current)
        self._load_material(index)
        self._populate_tree()
        self._say_deleted(name)

    def _say_deleted(self, name: str) -> None:
        self.statusBar().showMessage(tr("Deleted '{0}'. Undo (Ctrl+Z) brings it back.").format(name), 8000)

    def _set_material_color(self, color: str) -> None:
        self._current_material().color = color
        self._populate_tree()
        self.refresh()

    def _choose_material_color(self) -> None:
        initial = QColor(self._material_color(self._current_material()))
        color = QColorDialog.getColor(initial, self, tr("Material color"))
        if color.isValid():
            self._set_material_color(color.name())

    def _set_material_symbol(self, symbol: str) -> None:
        if symbol in projects.SYMBOLS:
            self._current_material().symbol = symbol
            self._checkpoint()

    def _tree_menu(self, pos) -> None:
        item = self._tree.itemAt(pos)
        if item is not None:
            self._tree.setCurrentItem(item)
        if item is not None and item.parent() is not None:
            self._child_menu(item, pos)
            return
        menu = QMenu(self)
        menu.addAction(tr("Add Material"), lambda: self._add_material("material"))
        menu.addAction(tr("Add Rock Template"), lambda: self._add_material("rock"))
        menu.addAction(tr("Add Soil Template"), lambda: self._add_material("soil"))
        if item is not None:
            menu.addSeparator()
            duplicate = tr("Duplicate as Editable") if self._current_material().read_only else tr("Duplicate Material")
            menu.addAction(duplicate, self._duplicate_material)
            menu.addAction(tr("Rename"), self._rename_material)
            menu.addAction("Color…", self._choose_material_color)  # i18n: ignore (same in Spanish)
            menu.addAction(tr("Automatic color"), lambda: self._set_material_color(""))
            symbol_menu = menu.addMenu(tr("Symbol"))
            current = self._current_material().symbol
            for symbol, label in projects.SYMBOLS.items():
                act = symbol_menu.addAction(tr(label), lambda s=symbol: self._set_material_symbol(s))  # i18n: registry
                act.setCheckable(True)
                act.setChecked(symbol == current)
            menu.addAction(tr("Copy material"), self._copy_material)
            menu.addSeparator()
            menu.addAction(tr("Define Failure States…"), lambda: self._define_failure_states())
            menu.addAction(tr("Define Test Simulations…"), lambda: self._define_test_simulations())
            menu.addAction(tr("Define Stress Paths…"), lambda: self._define_stress_paths())
            menu.addSeparator()
            delete = menu.addAction(tr("Delete Material"), lambda: self._delete_material())
            delete.setEnabled(len(self._project.materials) > 1)
        menu.exec(self._tree.viewport().mapToGlobal(pos))

    # ------------------------------------- spec 012: failure states and stress paths

    def _child_menu(self, item, pos) -> None:
        kind, sub = item.data(0, Qt.ItemDataRole.UserRole)
        menu = QMenu(self)
        if kind == "state":
            menu.addAction(tr("Edit Failure State…"), lambda: self._define_failure_states(sub))
        elif kind == "test":
            menu.addAction(tr("Edit Test Simulation…"), lambda: self._define_test_simulations(sub))
        else:
            menu.addAction(tr("Edit Stress Path…"), lambda: self._define_stress_paths(sub))
        menu.addAction(tr("Delete"), lambda: self._delete_child(kind, sub))
        menu.exec(self._tree.viewport().mapToGlobal(pos))

    def _tree_double_clicked(self, item, _column) -> None:
        if item.parent() is None:
            return  # material rows: double click renames in place
        kind, sub = item.data(0, Qt.ItemDataRole.UserRole)
        if kind == "state":
            self._define_failure_states(sub)
        elif kind == "test":
            self._define_test_simulations(sub)
        else:
            self._define_stress_paths(sub)

    def _delete_child(self, kind: str, index: int) -> None:
        objects = self._children(self._current_material(), kind)
        name = None
        if 0 <= index < len(objects):
            name = objects[index].name
            del objects[index]
        self._populate_tree()
        self.refresh()
        if name is not None:
            self._say_deleted(name)

    def _define_failure_states(self, initial: int = 0) -> None:
        from .states_dialog import FailureStatesDialog

        material = self._current_material()
        dialog = FailureStatesDialog(self, material.name, material.failure_states, self._stress_unit, initial)
        if dialog.exec():
            self.set_failure_states(dialog.items)

    def _define_stress_paths(self, initial: int = 0) -> None:
        from .states_dialog import StressPathsDialog

        material = self._current_material()
        dialog = StressPathsDialog(self, material.name, material.stress_paths, self._stress_unit, initial)
        if dialog.exec():
            self.set_stress_paths(dialog.items)

    @staticmethod
    def _children(material: projects.Material, kind: str) -> list:
        return {"state": material.failure_states, "test": material.test_simulations, "path": material.stress_paths}[kind]

    def _define_test_simulations(self, initial: int = 0) -> None:
        from .simulation_dialog import TestSimulationsDialog

        material = self._current_material()
        dialog = TestSimulationsDialog(self, material.name, material.test_simulations, self._stress_unit, initial)
        if dialog.exec():
            self.set_test_simulations(dialog.items)

    def set_test_simulations(self, tests: list) -> None:
        """Replace the selected material's test simulations (dialog OK)."""

        self._current_material().test_simulations = list(tests)
        self._populate_tree()
        self.refresh()

    def set_failure_states(self, failure_states: list) -> None:
        """Replace the selected material's failure states (dialog OK)."""

        self._current_material().failure_states = list(failure_states)
        self._populate_tree()
        self.refresh()

    def set_stress_paths(self, stress_paths: list) -> None:
        """Replace the selected material's stress paths (dialog OK)."""

        self._current_material().stress_paths = list(stress_paths)
        self._populate_tree()
        self.refresh()

    # ------------------------------------------------- spec 010: material database

    database_path = None  # tests set a temporary file

    def _database_file(self):
        from pathlib import Path

        from PySide6.QtCore import QStandardPaths

        if self.database_path is not None:
            return Path(self.database_path)
        base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation)
        return Path(base) / "OpenGeoRock" / "OGR-Data" / "materials_db.json"

    def _open_database(self) -> None:
        from ..core.database import MaterialDatabase
        from .database_dialog import DatabaseDialog

        try:
            database = MaterialDatabase(self._database_file())
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, tr("Material Database"), str(exc))
            return
        DatabaseDialog(database, self, on_use=self.use_database_record, on_use_state=self.use_database_specimens).exec()

    def use_database_specimens(self, record: dict) -> None:
        """Failure state of the selected material from the record's specimens (sigma3, sigma1)."""

        material = self._current_material()
        state = factory.state_from_record(record, material.failure_states)
        self.set_failure_states(material.failure_states + [state])
        self.statusBar().showMessage(
            tr("Failure state '{0}' added to {1} ({2} points from record {3}).").format(
                state.name, material.name, len(state.points), record.get("record_id")
            )
        )

    def use_database_record(self, record: dict) -> int:
        """New Generalized Hoek-Brown material from a database record (sigci, mi)."""

        material = factory.from_record(record, self._current_material().sig3max_mpa)
        self._store_current()
        index = self._project.append(material)
        self._load_material(index)
        self._populate_tree()
        self.statusBar().showMessage(
            tr("Material created from database record {0}: GSI and D keep their defaults; set them for the rock mass.").format(
                record.get("record_id")
            )
        )
        return index

    # ------------------------------------------------- spec 014: calibration

    def _open_calibration(self) -> None:
        from .calibration_dialog import CalibrationDialog

        self._store_current()
        dialog = CalibrationDialog(self, self._project, self._current, self._stress_unit)
        if dialog.exec() and dialog.result is not None:
            self.add_calibrated_material(dialog.name.text(), dialog.result, dialog.record())
        elif dialog.wants_failure_states:  # spec 025a (B4)
            self._define_failure_states()

    def add_calibrated_material(self, name: str, result, record: dict | None = None) -> int:
        """New, calibrated (read-only) material from a calibration; the source material is not changed.

        ``record``: what it keeps of the fit (spec 041; the dialog's, with
        the prediction interval if asked); by default, without an interval.
        """

        from ..core import calibration as cal

        record = record if record is not None else cal.calibration_record(result)
        material = factory.from_calibration(name, result, self._current_material().sig3max_mpa, record)
        self._store_current()
        index = self._project.append(material)
        self._load_material(index)
        self._populate_tree()
        return index

    def _draw_test_data(self) -> None:
        """Failure-state points, Mohr circles and stress paths of visible materials.

        As the reference program (capture 71) and the earlier reference program:
        triaxial and general states as filled points in sigma1-sigma3 and Mohr
        circles in tau-sigma; direct shear states as points in tau-sigma.
        Excluded points are not drawn (the reference program removes them from the plots).
        """

        principal, shear = [], []
        multi = len(self._project.materials) > 1
        for material in self._project.materials:
            if not material.visible:
                continue
            prefix = f"{material.name}: " if multi else ""
            for state in material.failure_states:
                if not state.visible:
                    continue
                label = f"{prefix}{state.name}"
                layer = {"color": state.color, "marker": state.symbol, "legend": label}
                direct = state.shear_points()
                if direct is not None:
                    if len(direct[0]):
                        shear.append({**layer, "x": direct[0] / 1000.0, "y": direct[1] / 1000.0,
                                      "export": (f"{label} SigmaN", f"{label} Tau")})
                    continue
                sig3, sig1 = state.principal_points()
                if not len(sig3):
                    continue
                x, y = sig3 / 1000.0, sig1 / 1000.0  # kPa -> MPa
                principal.append({**layer, "x": x, "y": y, "export": (f"{label} Sigma3", f"{label} Sigma1")})
                for s3, s1 in zip(x, y):
                    normal, tau = st.mohr_circle(float(s3), float(s1))
                    shear.append({"x": normal, "y": tau, "color": state.color, "linestyle": "-", "linewidth": 0.9})
            for path in material.stress_paths:
                if not path.visible:
                    continue
                curve = path.principal_path()
                if curve is None:
                    continue
                label = f"{prefix}{path.name}"
                # stress points (Mohr circle tops) on the tau-sigma plane
                s_t = path.shear_path()
                shear.append(
                    {
                        "x": s_t[0] / 1000.0,
                        "y": s_t[1] / 1000.0,
                        "color": path.color,
                        "marker": ".",
                        "linestyle": "-",
                        "linewidth": 1.4,
                        "markersize": 5.0,
                        "legend": label,
                        "export": (f"{label} s", f"{label} t"),
                    }
                )
                principal.append(
                    {
                        "x": curve[0] / 1000.0,
                        "y": curve[1] / 1000.0,
                        "color": path.color,
                        "marker": ".",
                        "linestyle": "-",
                        "linewidth": 1.4,
                        "markersize": 5.0,
                        "legend": label,
                        "export": (f"{label} sigma3", f"{label} sigma1"),
                    }
                )
            # spec 013: effective stress path of the simulated tests (sigma'3, sigma'1)
            for test in material.test_simulations:
                result = self.simulation_result(material, test) if test.visible else None
                if not isinstance(result, sm.SimulationResult):
                    continue
                label = f"{prefix}{test.name}"
                principal.append(
                    {
                        "x": result.sigma3 / 1000.0,
                        "y": result.sigma1 / 1000.0,
                        "color": test.color,
                        "linestyle": "--",
                        "linewidth": 1.3,
                        "legend": label,
                        "export": (f"{label} sigma'3", f"{label} sigma'1"),
                    }
                )
        self._principal.set_layers(principal)
        self._shear.set_layers(shear)
        self._draw_path_graphs()

    def _draw_path_graphs(self, only: str | None = None) -> None:
        """The Stress Path Graphs for the visible paths and tests of visible materials (spec 042).

        Each series becomes one state (core.path_graphs), shared by all the
        graphs; each graph takes the variables of its axes from it. Stresses
        are drawn in MPa, as the other canvases.
        """

        sources = []  # (label, state, color, style)
        skipped = []  # spec 042 RF-4: (label, reason) of the visible series that are not drawn
        multi = len(self._project.materials) > 1
        for material in self._project.materials:
            if not material.visible:
                continue
            for path in material.stress_paths:
                if not path.visible:
                    continue
                label = f"{material.name}: {path.name}" if multi else path.name
                state = pg.from_stress_path(path)
                if state is not None:
                    sources.append((label, state, path.color, None))
                elif pg.path_reason(path):
                    skipped.append((label, tr(pg.path_reason(path))))  # i18n: ignore (core.path_graphs labels)
            # spec 013: simulated tests as plain lines
            for test in material.test_simulations:
                if not test.visible:
                    continue
                label = f"{material.name}: {test.name}" if multi else test.name
                result = self.simulation_result(material, test)
                if isinstance(result, sm.SimulationResult):
                    sources.append((label, pg.from_simulation(result), test.color, {"marker": "None", "linewidth": 1.6}))
                else:
                    skipped.append((label, tr(pg.NOT_SIMULATED).format(result)))  # i18n: ignore (core.path_graphs labels)
        note = "\n".join(tr("Not drawn: {0} ({1})").format(label, reason) for label, reason in skipped)
        for _cell, label in self._path_cells.values():
            label.setText(note)
            label.setVisible(bool(note))
        for gid, canvas in self._path_canvases.items():
            if only is not None and gid != only:
                continue  # U17: a new variable on one graph redraws that graph only
            spec = canvas.spec
            series = []
            for label, state, color, style in sources:
                x = self._path_values(state, spec.x)
                y = self._path_values(state, spec.y)
                series.append((label, x, y, color, style) if style else (label, x, y, color))
            canvas.set_series(series)
        if hasattr(self, "_path_hint"):
            self._path_hint.setVisible(not sources)
        if not hasattr(self, "_animation"):
            return
        if only is None:
            self._animation.refresh_items()
        else:  # the same tests: the marker of the redrawn graph only (U17)
            target = self._animation._current()
            if target is not None:
                self.show_animation_step(target[1], self._animation.slider.value(), only)

    @staticmethod
    def _path_values(state, key: str):
        """A variable of a series as the canvases draw it: stresses in MPa (internal), strains as given."""

        values = state.values(key)
        return values / 1000.0 if pg.variable(key).kind == pg.STRESS else values

    # ------------------------------------------------------- spec 042: layout of the path graphs

    def _graph_options(self) -> dict:
        """The options of every graph, as the project stores them (specs 016 and 042)."""

        return {
            "principal": self._principal.options.to_dict(),
            "shear": self._shear.options.to_dict(),
            "path_graphs": pg.write_layout(self._path_layout),
        }

    def _on_animation_toggled(self, expanded: bool) -> None:
        """The animation panel folded or unfolded (RF-15): the menu follows, the setting keeps it."""

        self._settings.setValue(ANIMATION_SETTING, "true" if expanded else "false")
        if self._animation_act.isChecked() != expanded:
            self._animation_act.setChecked(expanded)

    def _remove_graph_reason(self) -> str:
        reason = pg.remove_reason(self._path_layout)
        return tr(reason) if reason else ""  # i18n: ignore (core.path_graphs labels)

    def _update_graph_actions(self) -> None:
        """Add and Remove disabled, with their reason, at six graphs and at one (RF-6, RF-7)."""

        for target, reason in ((self._add_graph_act, pg.add_reason(self._path_layout)),
                               (self._remove_graph_menu.menuAction(), pg.remove_reason(self._path_layout))):
            target.setEnabled(reason is None)
            target.setToolTip(tr(reason) if reason else "")  # i18n: ignore (core.path_graphs labels)
        self._restore_graphs_act.setEnabled(not pg.is_default(self._path_layout))

    def _rebuild_remove_graph_menu(self) -> None:
        """View > Stress Path Graphs > Remove Graph: one entry per graph, by its title."""

        menu = self._remove_graph_menu
        menu.clear()
        for gid, canvas in self._path_canvases.items():
            action = menu.addAction(canvas.title, lambda g=gid: self.remove_path_graph(g))
            action.setStatusTip(tr("Remove this graph from the Stress Path Graphs tab."))

    def add_path_graph(self, edit: bool = True) -> str | None:
        """Add a graph (RF-6): one undo step; then the editor opens on it to choose its axes. Its id, or None."""

        if pg.add_reason(self._path_layout):
            return None
        spec = pg.new_graph(self._path_layout)
        self.set_path_layout([*self._path_layout, spec])
        self._checkpoint()
        self._graph_tabs.setCurrentIndex(1)
        if edit:
            self._open_graph_editor(self._path_canvases[spec.id])
        return spec.id

    def remove_path_graph(self, gid: str) -> bool:
        """Remove the graph ``gid``; never the last one (RF-7). One undo step."""

        if pg.remove_reason(self._path_layout) or gid not in self._path_canvases:
            return False
        self.set_path_layout([spec for spec in self._path_layout if spec.id != gid])
        self._checkpoint()
        return True

    def restore_path_graphs(self) -> None:
        """The four default graphs again (RF-8). One undo step."""

        self.set_path_layout(pg.default_layout())
        self._checkpoint()

    def refresh_path_graphs(self, only: str | None = None) -> None:
        """Draw the Stress Path Graphs again, or only the graph ``only`` (a variable of its axis changed in the editor)."""

        self._draw_path_graphs(only)

    def path_layout(self) -> list:
        """The Stress Path Graphs shown (GraphSpec, in order)."""

        return self._path_layout

    def set_path_layout(self, layout: list) -> None:
        """Show ``layout`` (a list of GraphSpec): the graphs are made, kept or removed by id and redrawn."""

        self._path_layout = list(layout)
        self._sync_path_canvases()
        self._draw_path_graphs()

    def _sync_path_canvases(self) -> None:
        """Canvases and cells for the graphs of the layout, placed in its grid (core.path_graphs.grid_shape)."""

        wanted = {spec.id: spec for spec in self._path_layout}
        for gid in [g for g in self._path_canvases if g not in wanted]:
            cell, _note = self._path_cells.pop(gid)
            self._path_canvases.pop(gid)
            self._path_grid.removeWidget(cell)
            cell.setParent(None)
            cell.deleteLater()
        canvases = {}
        for spec in self._path_layout:
            canvas = self._path_canvases.get(spec.id)
            if canvas is None:
                canvas = PathCanvas.for_graph(spec, self._theme)
                canvas.menu_handler = self._on_path_canvas_menu
                canvas.remove_reason = self._remove_graph_reason
                cell = QWidget()
                cell_layout = QVBoxLayout(cell)
                cell_layout.setContentsMargins(0, 0, 0, 0)
                cell_layout.setSpacing(0)
                cell_layout.addWidget(canvas, stretch=1)
                note = QLabel()
                note.setWordWrap(True)
                note.setVisible(False)
                cell_layout.addWidget(note)
                self._path_cells[spec.id] = (cell, note)
            elif canvas.spec is not spec:
                canvas.set_graph(spec)
            canvas.set_display(self._scale(), self._stress_unit)
            canvases[spec.id] = canvas
        self._path_canvases = canvases
        for cell, _note in self._path_cells.values():
            self._path_grid.removeWidget(cell)
        rows, columns = pg.grid_shape(len(self._path_layout))
        for index, spec in enumerate(self._path_layout):
            self._path_grid.addWidget(self._path_cells[spec.id][0], index // columns, index % columns)
        for row in range(3):
            self._path_grid.setRowStretch(row, 1 if row < rows else 0)
        for column in range(3):
            self._path_grid.setColumnStretch(column, 1 if column < columns else 0)

    def _on_path_canvas_menu(self, canvas, kind: str) -> None:
        from PySide6.QtWidgets import QApplication, QFileDialog

        from ..core import export as series_export

        if kind == "editor":
            self._open_graph_editor(canvas)
        elif kind == "remove":
            self.remove_path_graph(next(g for g, c in self._path_canvases.items() if c is canvas))
        elif kind == "copy":
            QApplication.clipboard().setPixmap(canvas.grab())
        elif kind == "save":
            path, _ = QFileDialog.getSaveFileName(
                self, tr("Save graph as image"), "", tr("PNG image (*.png);;JPEG image (*.jpg);;BMP image (*.bmp)")
            )
            if path:
                canvas.save_image(path)
        elif kind == "export":
            path, _ = QFileDialog.getSaveFileName(self, tr("Export graph to CSV"), "", "CSV (*.csv)")  # i18n: ignore (filter)
            if not path:
                return
            if not path.endswith(".csv"):
                path += ".csv"
            self.export_path_graph(canvas, path)

    def export_path_graph(self, canvas, path: str) -> None:
        """CSV of a Stress Path Graph: two columns per path, stresses in the display unit."""

        from ..core import export as series_export

        x_name, y_name = canvas.export_labels()  # English: CSV headers do not follow the language
        kx = canvas.display_scale if canvas._stress_axes[0] else 1.0
        ky = canvas.display_scale if canvas._stress_axes[1] else 1.0
        columns = [(f"{label} {x_name}", f"{label} {y_name}", x * kx, y * ky) for label, x, y in canvas.series_data()]
        if columns:
            series_export.write_series_csv(path, columns, unit="")

    def _draw_bands(self) -> None:
        """Prediction intervals of the visible calibrated materials (spec 041 RF-5).

        Only on the graph of the space of their data: sigma1-sigma3 for a
        triaxial calibration, tau-sigma_n for direct shear (the interval of a
        new test of that kind; it is not defined in the other space). The
        curves come from the core (``calibration.prediction_band``) over the
        sigma3 or sigma_n of the material's envelope, in MPa as the canvas.
        """

        from ..core import calibration as cal

        principal, shear = [], []
        for material in self._project.materials:
            band = cal.material_band(material) if material.visible else None
            if band is None:
                continue
            level = i18n.localize(format_number(band["level"]))
            label = f"{material.name}: " + tr("prediction interval {0} %").format(level)
            (principal if band["space"] == "principal" else shear).append(
                (label, band["x"], band["lower"], band["upper"], self._material_color(material)))
        self._principal.set_bands(principal)
        self._shear.set_bands(shear)

    def _draw_other_materials(self) -> None:
        """The other visible materials, in their colors, on both plots."""

        principal, shear = [], []
        for index, material in enumerate(self._project.materials):
            if index == self._current or not material.visible:
                continue
            p_curve, s_curve = ce.envelopes(material.criterion, material.parameters, material.sig3max_mpa)
            color = self._material_color(material)
            if p_curve is not None:
                principal.append((material.name, p_curve[0], p_curve[1], color))
            if s_curve is not None:
                shear.append((material.name, s_curve[0], s_curve[1], color))
        self._principal.set_others(principal)
        self._shear.set_others(shear)

    def _set_theme(self, name: str) -> None:
        from PySide6.QtWidgets import QApplication

        self._theme = name
        self._settings.setValue("theme", name)
        apply_theme(QApplication.instance(), name)
        for canvas in (self._principal, self._shear):
            canvas.apply_theme(name)
        for canvas in self._path_canvases.values():
            canvas.apply_theme(name)
        self._populate_tree()  # automatic-color swatches follow the theme
        self._apply_toolbar_icons()
        for section in self._sidebar_sections():
            section.apply_theme(name)  # spec 033: the triangles of the theme
        self._animation_section.apply_theme(name)  # spec 042
        self._apply_pick_icons()
        self.refresh()

    # ---------------------------------------------------------- spec 017: display units

    def _scale(self) -> float:
        """Display factor for MPa-internal values: display = MPa * scale."""

        return units.stress_factor(self._stress_unit)

    def _kpa_scale(self) -> float:
        """Display factor for registry (kPa) values: display = kPa * scale."""

        return units.stress_factor(self._stress_unit) / 1000.0

    def _sig3max_mpa(self) -> float:
        """Envelope range in internal MPa."""

        return units.from_display(self._sig3max.value(), self._stress_unit)

    def _update_window_title(self) -> None:
        """Document first, as Windows does (spec 025c RF-8): «slope.ogrdata[*] (title) - OGR Data»."""

        name = os.path.basename(self._file_path) if getattr(self, "_file_path", None) else tr("Untitled")
        title = self._project.title.strip()
        # [*]: Qt shows "*" there while the project has unsaved changes (spec 023)
        label = f"{name}[*] ({title})" if title else f"{name}[*]"
        self.setWindowTitle(f"{label} - OGR Data")

    def _set_plot_labels(self) -> None:
        u = self._stress_unit
        self._principal.set_axes_labels(_t("sigma3 ({0})"), _t("sigma1 ({0})"), u)
        self._shear.set_axes_labels(_t("normal stress ({0})"), _t("shear stress ({0})"), u)
        for canvas in (self._principal, self._shear):
            canvas.set_display_scale(self._scale())
        for canvas in getattr(self, "_path_canvases", {}).values():
            canvas.set_display(self._scale(), u)

    def _set_stress_unit(self, unit: str) -> None:
        """Switch the display unit, rescaling widgets in place (spec 017).

        Internal values are untouched: the registry stays in kPa and
        sigma3max in MPa; only the displayed numbers and labels change.
        """

        if unit == self._stress_unit or unit not in units.STRESS_FACTORS:
            return
        self._history_hold += 1
        try:
            self._rescale_to(unit)
        finally:
            self._history_hold -= 1
        self._absorb()

    def _rescale_to(self, unit: str) -> None:
        old_scale = self._scale()
        self._stress_unit = unit
        if unit in getattr(self, "_unit_actions", {}):
            self._unit_actions[unit].setChecked(True)
        if hasattr(self, "_unit_combo") and self._unit_combo.currentText() != unit:
            self._unit_combo.blockSignals(True)
            self._unit_combo.setCurrentText(unit)
            self._unit_combo.blockSignals(False)
        self._settings.setValue("stress_unit", unit)
        ratio = self._scale() / old_scale
        for field in self._criterion().fields:
            widget = self._widgets.get(field.key)
            if field.kind == "float" and field.unit == "kPa" and isinstance(widget, QDoubleSpinBox):
                widget.blockSignals(True)
                widget.setValue(widget.value() * ratio)
                widget.setSuffix(f" {unit}")
                widget.blockSignals(False)
        self._sig3max.blockSignals(True)
        self._sig3max.setValue(self._sig3max.value() * ratio)
        self._sig3max.setSuffix(f" {unit}")
        self._sig3max.blockSignals(False)
        self._stiffness_box.rescale(self._kpa_scale(), unit)
        self._set_plot_labels()
        self.refresh()

    # ---------------------------------------------------------- spec 016: graph options and export

    def _open_graph_editor(self, canvas=None) -> None:
        """The Graph Editor of the active tab, or of ``canvas``'s tab with it selected (spec 042); one undo step."""

        from .graph_editor import GraphEditorDialog

        GraphEditorDialog(self, canvas).exec()
        self._checkpoint()

    def _on_canvas_menu(self, canvas, kind: str) -> None:
        from PySide6.QtWidgets import QApplication, QFileDialog

        if kind == "copy":
            QApplication.clipboard().setPixmap(canvas.grab())
        elif kind == "save":
            path, _ = QFileDialog.getSaveFileName(
                self, tr("Save graph as image"), "", tr("PNG image (*.png);;JPEG image (*.jpg);;BMP image (*.bmp)")
            )
            if path:
                canvas.save_image(path)
        elif kind == "export":
            self._export_canvas_csv(canvas)
        elif kind == "zoom":
            canvas.zoom_extents()
        elif kind == "editor":
            self._open_graph_editor()

    def _export_canvas_csv(self, canvas) -> None:
        """Export the plot series to CSV, ready to open in Excel (spec 016)."""

        from PySide6.QtWidgets import QFileDialog, QMessageBox

        from ..core import export as series_export

        path, _ = QFileDialog.getSaveFileName(self, tr("Export graph to CSV"), "", "CSV (*.csv)")  # i18n: ignore (filter)
        if not path:
            return
        if not path.endswith(".csv"):
            path += ".csv"
        series = canvas.series_data()
        if canvas.space == "principal":
            labels = {
                "envelope": ("sigma3", "sigma1"),
                "mc": ("MC sigma3", "MC sigma1"),
                "mogi": ("Mogi sigma3", "Mogi sigma1"),
            }
        else:
            labels = {
                "envelope": ("sigma_n", "tau"),
                "mc": ("MC sigma_n", "MC tau"),
            }
        scale = self._scale()
        columns = []
        for key, (x_label, y_label) in labels.items():
            data = series.get(key)
            if data is not None:
                columns.append((x_label, y_label, data[0] * scale, data[1] * scale))
        # spec 011: the other visible materials, labelled by name
        x_name, y_name = labels["envelope"]
        for name, x, y in canvas.other_series():
            columns.append((f"{name} {x_name}", f"{name} {y_name}", x * scale, y * scale))
        # spec 012: failure-state points and stress paths
        for x_col, y_col, x, y in canvas.layer_series():
            columns.append((x_col, y_col, x * scale, y * scale))
        if not columns:
            self.statusBar().showMessage(tr("There is no series to export on this plot."), 6000)
            return
        series_export.write_series_csv(path, columns, unit=self._stress_unit)

    # ---------------------------------------------------------- spec 013: test simulations

    def _stiffness(self) -> dict:
        return self._stiffness_box.values()

    def animation_targets(self):
        """(label, result, color) of the visible simulated tests (spec 013c)."""

        for material in self._project.materials:
            if not material.visible:
                continue
            for test in material.test_simulations:
                if not test.visible:
                    continue
                result = self.simulation_result(material, test)
                if isinstance(result, sm.SimulationResult):
                    yield f"{material.name} - {test.name}", result, test.color

    def show_animation_step(self, result, step: int, only: str | None = None) -> None:
        """Mark a step of an animated test on each Stress Path Graph with its variables (spec 042 RF-12).

        The current yield surface is drawn on the graphs of q against p
        (spec 013c), the plane it is defined in.
        """

        canvases = self._path_canvases
        if result is None:
            for canvas in canvases.values():
                canvas.show_animation()
            return
        cached = getattr(self, "_animation_state", None)
        if cached is None or cached[0] is not result:
            cached = self._animation_state = (result, pg.from_simulation(result))
        state = cached[1]
        p_s, q_s = sm.yield_surface_pq(result, step)
        surface = (p_s / 1000.0, q_s / 1000.0) if len(p_s) else None
        for gid, canvas in canvases.items():
            if only is not None and gid != only:
                continue
            spec = canvas.spec
            point = (self._path_values(state, spec.x)[step], self._path_values(state, spec.y)[step])
            canvas.show_animation(point, surface if (spec.x, spec.y) == ("p", "q") else None)

    def use_erm_as_young(self) -> None:
        """Young's modulus = Erm of the Generalized Hoek-Brown material (as the reference program fills it)."""

        computed = self._ghb_computed()
        if not computed:
            QMessageBox.information(self, tr("Stiffness"), tr("Erm is computed for Generalized Hoek-Brown materials only."))
            return
        if "erm_mpa" not in computed:  # spec 028: "mb, s, a" without Erm (T11 disables the button)
            return
        self._young.setValue(units.to_display(computed["erm_mpa"], self._stress_unit))

    @staticmethod
    def _simulation_key(material: projects.Material, test) -> str:
        import json

        return json.dumps(
            [material.criterion, material.parameters, material.stiffness, test.to_dict()], sort_keys=True, default=str
        )

    def simulation_result(self, material: projects.Material, test):
        """SimulationResult of a test (cached), or the error message (str)."""

        key = self._simulation_key(material, test)
        if key not in self._sim_cache:
            try:
                self._sim_cache[key] = sm.simulate_material(material, test)
            except sm.SimulationError as exc:
                self._sim_cache[key] = str(exc)
            if len(self._sim_cache) > 256:
                self._sim_cache.pop(next(iter(self._sim_cache)))
        return self._sim_cache[key]

    def compute(self, report_problems: bool = True) -> list[str]:
        """Compute (menu of the reference program): re-run every test simulation; returns the problems."""

        from PySide6.QtWidgets import QApplication, QProgressDialog

        self._store_current()
        self._sim_cache.clear()
        problems, done = [], 0
        tests = [(material, test) for material in self._project.materials for test in material.test_simulations]
        # spec 025f RF-6: one simulation takes up to ~0.5 s (NorSand, measured
        # 2026-11-24), so several pass the second: progress and Cancel. The
        # dialog only shows if the run lasts more than a second.
        self._compute_progress = None
        if len(tests) > 1:
            # the Cancel button keeps Qt's own text (translated by Qt's catalogue, spec 024)
            self._compute_progress = QProgressDialog(self)
            self._compute_progress.setLabelText(tr("Computing test simulations…"))
            self._compute_progress.setRange(0, len(tests))
            self._compute_progress.setWindowModality(Qt.WindowModality.WindowModal)
            self._compute_progress.setMinimumDuration(1000)
        cancelled = False
        for index, (material, test) in enumerate(tests):
            if self._compute_progress is not None:
                self._compute_progress.setValue(index)
                QApplication.processEvents()
                if self._compute_progress.wasCanceled():
                    cancelled = True
                    break
            result = self.simulation_result(material, test)
            if isinstance(result, str):
                problems.append(f"{material.name} / {test.name}: {result}")
            else:
                done += 1
        if self._compute_progress is not None:
            self._compute_progress.setValue(len(tests))
            self._compute_progress.close()
        self.refresh()
        if cancelled:
            message = tr("Compute cancelled: {0} of {1} test simulations computed").format(done, len(tests))
        elif done == 1:
            message = tr("Compute: 1 test simulation computed")
        else:
            message = tr("Compute: {0} test simulations computed").format(done)
        if problems:
            message += tr(", {0} not simulated").format(len(problems))
            if report_problems:
                QMessageBox.information(self, tr("Compute"), "\n".join(problems))
        self.statusBar().showMessage(message, 8000)
        return problems

    # ---------------------------------------------------------- spec 015: report

    def report_project(self) -> projects.Project:
        """The project as it stands, for the report."""

        return self._project_for_save()

    def _canvas_png(self, canvas) -> bytes:
        """PNG of a canvas, drawn with the light theme (the report is for print)."""

        buffer = io.BytesIO()
        themed = self._theme != "light"
        if themed:
            canvas.apply_theme("light")
        try:
            canvas.figure.savefig(buffer, format="png", dpi=110, facecolor="white")
        finally:
            if themed:
                canvas.apply_theme(self._theme)
        return buffer.getvalue()

    def _view_images(self, canvases) -> dict[str, list[tuple[str, bytes]]]:
        """Each graph drawn in every language, captioned with its title in it (spec 038 RF-3).

        The caption is the graph's title: a title of the user's own (spec
        016) stays as written (RF-4), the legend too (RF-5). The canvases go
        back to the window's language even if a drawing fails.
        """

        images: dict[str, list[tuple[str, bytes]]] = {}
        try:
            for code in i18n.LANGUAGES:
                with i18n.drawing_language(code):
                    for canvas in canvases:
                        canvas.retranslate()
                    images[code] = [(canvas.axes.get_title(), self._canvas_png(canvas)) for canvas in canvases]
        finally:
            for canvas in canvases:
                canvas.retranslate()
        return images

    def add_view_to_report(self) -> report.ReportView:
        """Add View To Report: the active graph tab of the selected material.

        Spec 038: the view keeps a copy of the material and its graphs drawn
        in both languages, so that a report in either is written wholly in it.
        """

        self._store_current()
        material = self._current_material()
        if self._graph_tabs.currentIndex() == 0:
            kind = _t("Strength Graphs")
            canvases = [self._principal, self._shear]
        else:
            kind = _t("Stress Path Graphs")
            canvases = list(self._path_canvases.values())
        sample = self.statusBar().currentMessage() if self._sampler_mode else ""
        images = self._view_images(canvases)
        view = report.material_view(
            material, self._stress_unit, kind, images=images[i18n.current_language()], images_by_lang=images,
            sample=sample,
        )
        self.report_views.add(view)
        n = len(self.report_views)
        message = tr("View added to the report (1 view)") if n == 1 else tr("View added to the report ({0} views)").format(n)
        self.statusBar().showMessage(message, 5000)
        return view

    def _manage_report_views(self) -> None:
        from .report_dialog import ManageReportViewsDialog

        ManageReportViewsDialog(self.report_views, self).exec()

    def _open_report_generator(self) -> None:
        from .report_dialog import ReportGeneratorDialog

        ReportGeneratorDialog(self).exec()

    def _about(self) -> None:
        from .. import __version__

        QMessageBox.about(
            self,
            tr("About OGR Data"),
            tr(
                "<b>OGR Data</b> {0}<br/>"
                "Rock and soil material properties for the OpenGeoRock suite.<br/>"
                "Design language: OGR-Slip2D (QGIS-inspired)."
            ).format(__version__),
        )


    def _open_classifier(self) -> None:
        from .soil_classifier import SoilClassifierDialog

        SoilClassifierDialog(self, on_create=self.add_soil_material).exec()

    def add_soil_material(self, symbol: str, parameters: dict) -> int:
        """New Mohr-Coulomb material from a USCS group (spec 018, UFC 3-220-01N)."""

        material = factory.from_uscs(symbol, parameters, self._current_material().sig3max_mpa)
        self._store_current()
        index = self._project.append(material)
        self._load_material(index)
        self._populate_tree()
        return index

    def _open_fit_dialog(self) -> None:
        from .fit_dialog import FitDialog

        FitDialog(self, self._stress_unit).exec()

    def apply_fit_parameters(self, result) -> None:
        """Fill the parameter form from a FitResult (spec 006).

        The mapping is core.material_results.fit_to_parameters (shared with
        the API); values are registry kPa/deg, shown in the display unit.
        A calibrated material refuses it (spec 041 RF-9).
        """

        if self._refuse_read_only():
            return

        target, values = mr.fit_to_parameters(result)
        idx = self._criterion_combo.findData(target)
        if idx >= 0:
            self._criterion_combo.setCurrentIndex(idx)
        self._rebuild_form()
        field_units = {f.key: f.unit for f in CRITERIA[target].fields}
        for key, value in values.items():
            if key in self._widgets:
                scale = self._kpa_scale() if field_units.get(key) == "kPa" else 1.0
                self._widgets[key].setValue(value * scale)

    # ------------------------------------------------------------- clipboard

    def _material_name(self) -> str:
        name = self._current_material().name.strip()
        return name or self._criterion().label

    def _ghb_computed(self) -> dict[str, float]:
        return mr.ghb_computed(self._criterion_combo.currentData(), self._params(), self._sig3max_mpa())

    def _copy_material(self) -> None:
        from PySide6.QtWidgets import QApplication

        from ..core import clipboard

        key = self._criterion_combo.currentData()
        text = clipboard.material_text(
            self._material_name(), key, self._params(), self._ghb_computed()
        )
        QApplication.clipboard().setText(text)

    def _copy_data(self) -> None:
        from PySide6.QtWidgets import QApplication

        from ..core import clipboard

        key = self._criterion_combo.currentData()
        QApplication.clipboard().setText(
            clipboard.tabular_data(key, self._params(), self._ghb_computed())
        )

    def _copy_plot_image(self) -> None:
        from PySide6.QtWidgets import QApplication

        QApplication.clipboard().setPixmap(self._principal.grab())

    # ------------------------------------------------------------ projects

    def _project_for_save(self) -> projects.Project:
        """The project with the form state and window settings stored."""

        self._store_current()
        self._project.selected = self._current
        self._project.stress_unit = self._stress_unit
        self._project.graph_options = self._graph_options()
        return self._project

    def save_project_to(self, path: str) -> bool:
        """Write the project; marks the saved point of the undo history (spec 023)."""

        if not path.endswith(".ogrdata"):
            path += ".ogrdata"
        self._checkpoint()
        try:
            projects.save_project(path, self._project_for_save())
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, tr("Save failed"), str(exc))
            return False
        self._file_path = os.path.abspath(path)
        self._remember_recent(path)
        if self._history is not None:
            self._history.mark_saved()
            self._update_history_ui()
        self._update_window_title()
        self.statusBar().showMessage(tr("Saved {0}").format(path), 5000)
        return True

    def _load_project(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, tr("Open project"), "", tr("OGR Data project (*.ogrdata)"))
        if path:
            self.open_project_file(path)

    def open_project(self, loaded: projects.Project) -> None:
        """Replace the window's project (spec 011; v1 files arrive migrated).

        A new undo history starts here, saved at this state (spec 023).
        """

        self._history_hold += 1
        try:
            self._load_settings_into_window({"stress_unit": loaded.stress_unit})
            self.report_views.clear()  # views belong to the project they were taken from
            self._show_project(loaded)
        finally:
            self._history_hold -= 1
        if self._history is not None:
            self._history.reset(self._state())
            self._update_history_ui()

    def _show_project(self, project: projects.Project) -> None:
        self._project = project
        self._update_window_title()
        for name, canvas in (("principal", self._principal), ("shear", self._shear)):
            raw = project.graph_options.get(name)
            canvas.apply_options(PlotOptions.from_dict(raw) if raw else PlotOptions())
        # spec 042 RF-9, RF-10: the project's Stress Path Graphs, the four default ones if it has none
        self._path_layout = pg.read_layout(project.graph_options.get("path_graphs"))
        self._sync_path_canvases()
        self._load_material(project.selected)
        self._populate_tree()

    def _new_project(self, confirm: bool = True) -> None:
        if confirm and not self._confirm_discard():
            return
        fresh = projects.Project.new()
        fresh.stress_unit = self._stress_unit  # the display unit is a user setting
        self.open_project(fresh)
        self._file_path = None
        self._update_window_title()

    def _load_settings_into_window(self, data: dict) -> None:
        """Apply the display unit saved in the project (spec 017)."""

        stress_unit = data.get("stress_unit", units.DEFAULT_STRESS_UNIT)
        if stress_unit in units.STRESS_FACTORS:
            self._unit_combo.blockSignals(True)
            self._unit_combo.setCurrentText(stress_unit)
            self._unit_combo.blockSignals(False)
            self._set_stress_unit(stress_unit)

    def _import_roc(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        from ..core import roc_import

        path, _ = QFileDialog.getOpenFileName(self, tr("Import .roc file"), "", ".roc (*.roc)")  # i18n: ignore (filter)
        if not path:
            return
        try:
            roc = roc_import.parse_roc(path)
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, tr("Import failed"), str(exc))
            return
        self.import_material(roc.title, roc.criterion, roc.parameters, roc.sig3max_mpa)

    def import_material(self, name: str, criterion: str, parameters: dict, sig3max_mpa: float | None) -> None:
        """Add an imported material (.roc) to the project and select it (spec 011)."""

        self._store_current()
        material = projects.Material(
            name=name or "Imported",
            criterion=criterion,
            parameters=dict(parameters),
            sig3max_mpa=sig3max_mpa if sig3max_mpa is not None else projects.DEFAULT_SIG3MAX_MPA,
        )
        index = self._project.append(material)
        self._load_material(index)
        self._populate_tree()

    def _apply_project(self, criterion: str, parameters: dict, sig3max_mpa: float | None) -> None:
        idx = self._criterion_combo.findData(criterion)
        if idx >= 0:
            self._criterion_combo.setCurrentIndex(idx)
        self._rebuild_form()
        self._typed.update({k: float(v) for k, v in parameters.items() if k in TYPED_KEYS})  # spec 028
        self._mode = parameters.get("define_by", hoek_brown.DEFINE_BY[0])
        field_units = {f.key: f.unit for f in CRITERIA[criterion].fields}
        for key, value in parameters.items():
            widget = self._widgets.get(key)
            if isinstance(widget, QDoubleSpinBox):
                scale = self._kpa_scale() if field_units.get(key) == "kPa" else 1.0
                widget.setValue(float(value) * scale)
            elif isinstance(widget, QCheckBox):
                widget.setChecked(bool(value))
            elif isinstance(widget, QComboBox):
                index = widget.findData(str(value))  # enum options: English value in itemData
                if index >= 0:
                    widget.setCurrentIndex(index)
            elif hasattr(widget, "value") and isinstance(value, (list, tuple)):
                widget.setValue(value)  # table field
        if sig3max_mpa is not None:
            self._sig3max.setValue(float(sig3max_mpa) * self._scale())

    # ------------------------------------------------------------ spec 023: undo / redo

    def _state(self) -> dict:
        """The project as the undo history sees it (title and graph options of the window included)."""

        self._project.selected = self._current
        self._project.graph_options = self._graph_options()
        return hist.snapshot(self._project)

    def _checkpoint(self) -> None:
        """Record the project as one step if an edit changed it."""

        if self._history is None or self._history_hold or self._loading:
            return
        self._history.record(self._state())
        self._update_history_ui()

    def _absorb(self) -> None:
        """Take the current project as the history's state without a step."""

        if self._history is not None and not self._history_hold:
            self._history.rebase(self._state())
            self._update_history_ui()

    def _close_history_group(self) -> None:
        if self._history is not None:
            self._history.close_group()

    def _update_history_ui(self) -> None:
        h = self._history
        if h is None:
            return
        self._undo_act.setEnabled(h.can_undo)
        self._redo_act.setEnabled(h.can_redo)
        self._undo_act.setText(tr("Undo {0}").format(h.undo_text_in(tr)) if h.can_undo else tr("Undo"))
        self._redo_act.setText(tr("Redo {0}").format(h.redo_text_in(tr)) if h.can_redo else tr("Redo"))
        from shiboken6 import isValid

        # the new texts get their Alt letter again (spec 025c); a window closed while
        # the application shuts down may have lost its menus already
        if isValid(self._edit_menu):
            accelerators.assign(self._edit_menu)
        self._update_window_title()
        self.setWindowModified(h.modified)

    def undo(self) -> None:
        if self._history is None:
            return
        self._checkpoint()  # an edit not recorded yet (title being typed) comes first
        state = self._history.undo()
        if state is not None:
            self._restore(state)

    def redo(self) -> None:
        if self._history is None:
            return
        self._checkpoint()
        state = self._history.redo()
        if state is not None:
            self._restore(state)

    def _restore(self, state: dict) -> None:
        """Show a state of the history; the display unit is a preference and stays."""

        project = projects.Project.from_dict(state)
        project.stress_unit = self._stress_unit
        self._history_hold += 1
        try:
            self._show_project(project)
        finally:
            self._history_hold -= 1
        self._absorb()

    def _confirm_discard(self) -> bool:
        """True to go on (nothing unsaved, saved, or discarded); False to stay."""

        self._checkpoint()
        if self._history is None or not self._history.modified:
            return True
        if self.ask_unsaved is not None:
            choice = self.ask_unsaved()
        else:
            buttons = QMessageBox.StandardButton
            answer = QMessageBox.question(
                self, tr("Unsaved changes"), tr("The project has unsaved changes. Save them?"),
                buttons.Save | buttons.Discard | buttons.Cancel, buttons.Save,
            )
            choice = {buttons.Save: "save", buttons.Discard: "discard"}.get(answer, "cancel")
        if choice == "save":
            return self._save_project()
        return choice == "discard"

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt)
        if getattr(self, "_replaced", False) or self._confirm_discard():
            event.accept()
            if not getattr(self, "_replaced", False):  # the new window saves its own
                self.save_window_state()
            if self in _OPEN_WINDOWS:
                _OPEN_WINDOWS.remove(self)
        else:
            event.ignore()

    def save_window_state(self) -> None:
        """Remember the results panel and the toolbar (spec 025b RF-4)."""

        self._settings.setValue("window_state", self.saveState())

    # ------------------------------------------------------------ spec 024: language

    def set_language(self, code: str) -> "MainWindow":
        """Switch the interface language: a new window in it takes over this one's
        project, selection, undo history, report views and view options; this one closes.
        The choice is saved for the next start."""

        if code == i18n.current_language():
            return self
        from PySide6.QtWidgets import QApplication

        self._checkpoint()
        self._settings.setValue("language", code)
        i18n.set_language(code)
        i18n.install_qt_translator(QApplication.instance(), code)
        window = MainWindow()
        window.adopt(self)
        window.setGeometry(self.geometry())
        if self.isVisible():
            window.show()
        _OPEN_WINDOWS.append(window)
        self._replaced = True
        self.close()
        return window

    def showEvent(self, event) -> None:  # noqa: N802 (Qt)
        super().showEvent(event)
        if not self._sidebar_sized:
            self._sidebar_sized = True
            # after this event the window has its final size, and so the splitter
            QTimer.singleShot(0, self, self._open_sidebar_width)  # dropped if the window goes first

    def _open_sidebar_width(self) -> None:
        """Open the sidebar as wide as its rows need on one line (spec 029 RF-5).

        Measured once shown and laid out: before that neither the style sheet
        nor the window have given their sizes. At most 40 % of the splitter, so the graphs keep the rest;
        below that the rows wrap (RF-4) instead of being cut.
        """

        splitter = self.centralWidget()
        total = sum(splitter.sizes())
        wanted = max(380, self._sidebar_scroll.sizeHint().width())
        width = max(self._sidebar_scroll.minimumSizeHint().width(), min(wanted, int(total * 0.4)))
        splitter.setSizes([width, total - width])

    def adopt(self, old: "MainWindow") -> None:
        """Take over the state of another window (language switch)."""

        old._store_current()
        old._project.selected = old._current
        project = old._project
        self.report_views = old.report_views
        self.report_visibility = old.report_visibility
        self._overlay_mc_act.setChecked(old._overlay_mc_act.isChecked())
        self._overlay_mogi_act.setChecked(old._overlay_mogi_act.isChecked())
        self.database_path = old.database_path
        self._history_hold += 1
        try:
            self._show_project(project)
            for name, canvas in (("principal", self._principal), ("shear", self._shear)):
                canvas.apply_options(copy.deepcopy(getattr(old, f"_{name}").options))
            self.set_path_layout([spec.copy() for spec in old.path_layout()])  # spec 042
        finally:
            self._history_hold -= 1
        self._history = old._history
        self._absorb()
        self._graph_tabs.setCurrentIndex(old._graph_tabs.currentIndex())
        self.restoreState(old.saveState())  # spec 025b: panel and toolbar as they were
        self._file_path = old._file_path  # spec 025c: Save keeps writing to the same file
        self._update_window_title()

    # ------------------------------------------------------------------ form

    def _criterion(self) -> Criterion:
        return CRITERIA[self._criterion_combo.currentData()]

    def _build_blocks(self, criterion: str) -> dict[str, QFormLayout]:
        """The blocks of the criterion's parameters, each with its subtitle and form (spec 033 RF-14, RF-16).

        The core says which (``core.parameter_blocks``). The Residual block
        folds (RF-17); a criterion with a single block shows it without a
        subtitle (RF-16 as changed on 2026-11-29). Returns the form of each
        block by its key.
        """

        from PySide6.QtWidgets import QApplication

        focus = QApplication.focusWidget()
        for old in self._block_widgets:
            if focus is not None and (old is focus or old.isAncestorOf(focus)):
                self._sections["parameters"].toggle.setFocus()  # not lost with the old form
            self._blocks_layout.removeWidget(old)
            old.hide()
            old.deleteLater()
        self._block_widgets, self._residual_section = [], None
        forms: dict[str, QFormLayout] = {}
        blocks = pb.blocks(criterion)
        for block in blocks:
            host = QWidget()
            form = responsive_form(QFormLayout(host))
            form.setContentsMargins(0, 0, 0, 0)
            if block.key == pb.RESIDUAL:
                container = CollapsibleSection(pb.RESIDUAL, tr(block.title), level=1)  # i18n: registry
                container.set_body(host)
                container.apply_theme(self._theme)
                container.set_expanded(pb.RESIDUAL not in self._collapsed)
                container.toggled.connect(lambda expanded: self._section_toggled(pb.RESIDUAL, expanded))
                self._residual_section = container
            else:
                container = QWidget()
                column = QVBoxLayout(container)
                column.setContentsMargins(0, 0, 0, 2)
                column.setSpacing(2)
                if len(blocks) > 1:
                    title = QLabel(tr(block.title))  # i18n: registry
                    title.setObjectName("blockTitle")
                    font = title.font()
                    font.setBold(True)
                    title.setFont(font)
                    column.addWidget(title)
                column.addWidget(host)
            self._blocks_layout.addWidget(container)
            self._block_widgets.append(container)
            forms[block.key] = form
        return forms

    def _rebuild_form(self) -> None:
        if self._project.materials and self._current_material().read_only:
            # spec 041 RF-9: the criterion of a calibrated material does not change
            kept = self._current_material().criterion
            if self._criterion_combo.currentData() != kept:
                self._criterion_combo.blockSignals(True)
                self._criterion_combo.setCurrentIndex(self._criterion_combo.findData(kept))
                self._criterion_combo.blockSignals(False)
        criterion_key = self._criterion_combo.currentData()
        self._stiffness_box.set_criterion(criterion_key)
        forms = self._build_blocks(criterion_key)
        # spec 033 RF-15: mb, s and a of Generalized Hoek-Brown in one row (each with its label)
        constants_row: WrapRow | None = None
        self._widgets = {}
        self._editors, self._field_labels, self._base_tips = {}, {}, {}
        self._field_notes: dict[str, QLabel] = {}  # spec 028 RF-8: why a typed value is refused
        self._typed = {k: v for k, v in defaults(self._criterion_combo.currentData()).items() if k in TYPED_KEYS}
        self._mode = hoek_brown.DEFINE_BY[0]
        self._pick_buttons: dict[str, QToolButton] = {}
        for field in self._criterion().fields:
            form = forms[pb.block_of(criterion_key, field.key)]
            if field.kind == "bool":
                widget = QCheckBox()
                widget.setChecked(bool(field.default))
                widget.toggled.connect(self.refresh)
            elif field.kind == "enum":
                widget = QComboBox()
                for option in field.options:
                    widget.addItem(tr(option), option)  # i18n: registry
                if field.key == "define_by":  # spec 028: the mode decides which values count
                    widget.currentIndexChanged.connect(self._define_by_changed)
                else:
                    widget.currentIndexChanged.connect(self.refresh)
            elif field.kind == "table":  # spec 013b: tabular hardening laws
                from .table_field import TableField

                widget = TableField(
                    tr(field.label), field.options, field.stress_columns, field.default,  # i18n: registry
                    lambda: (self._kpa_scale(), self._stress_unit),
                )
                widget.changed.connect(self.refresh)
            else:
                widget = PanelSpinBox()
                widget.setDecimals(6)
                widget.setRange(-1e9, 1e12)
                if field.unit == "kPa":
                    widget.setValue(float(field.default) * self._kpa_scale())
                else:
                    widget.setValue(float(field.default))
                if field.key == "erm":  # spec 028 RF-6: 0 = not given
                    widget.setMinimum(0.0)
                    widget.setSpecialValueText(tr("not given"))
                if field.unit == "deg":
                    widget.setSuffix("°")  # spec 025e
                elif field.unit == "kPa":
                    widget.setSuffix(f" {self._stress_unit}")
                widget.valueChanged.connect(self.refresh)
                widget.editingFinished.connect(self._close_history_group)
            self._widgets[field.key] = widget

            editor: QWidget = widget
            if field.pick:
                editor = QWidget()
                row = QHBoxLayout(editor)
                row.setContentsMargins(0, 0, 0, 0)
                row.addWidget(widget, stretch=1)
                # spec 033 RF-12: a square button with a table icon, as tall as its field (>= 24 px, U12)
                pick_button = QToolButton()
                pick_button.setObjectName("pickButton")
                side = max(24, widget.sizeHint().height())
                pick_button.setFixedSize(side, side)
                pick_button.setIconSize(QSize(16, 16))
                pick_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
                name = tr("Pick {0} from a table…").format(pb.symbol(self._criterion_combo.currentData(), field.key))
                # spec 025f RF-8: which table it opens and where the table comes from
                pick_button.setToolTip(f"{name}\n{_pick_tooltip(field.pick)}")
                pick_button.setAccessibleName(name)
                pick_button.clicked.connect(lambda _=False, f=field, w=widget: self._pick(f, w))
                row.addWidget(pick_button)
                self._pick_buttons[field.key] = pick_button
            if field.key == "define_by":  # spec 028 RF-6b: the deduction sits beside the mode
                editor = QWidget()
                row = QHBoxLayout(editor)
                row.setContentsMargins(0, 0, 0, 0)
                row.addWidget(widget, stretch=1)
                self._deduce_button = QPushButton(tr("Deduce Equivalent GSI"))
                self._deduce_button.setToolTip(tr(
                    "Write the GSI, mi and D that give exactly these mb, s and a (Hoek et al. 2002, eqs. 3-5 "
                    "solved backwards) and switch to GSI, so the Erm methods can be used. Near a = 0.5 the "
                    "GSI is very sensitive to a."
                ))
                self._deduce_button.clicked.connect(self.deduce_equivalent_gsi)
                row.addWidget(self._deduce_button)
            label = QLabel(tr(field.label))  # i18n: registry
            label.setBuddy(widget)  # spec 025f RF-3: the input, not the row holding it
            # spec 025f RF-1: definition, unit, typical range and source
            unit = self._stress_unit if field.unit == "kPa" else field.unit
            tip = parameter_tooltip(self._criterion_combo.currentData(), field.key, tr(field.label), unit)  # i18n: registry
            if not field.used:
                # spec 026 RF-3: nothing reads it yet; kept in the file and the clipboard as it is
                editor.setEnabled(False)
                note = tr("OGR Data does not use this value in any calculation yet; it is kept in the project and the clipboard.")
                tip = f"{tip[:-5]}<br><i>{note}</i></qt>" if tip.endswith("</qt>") else note
            label.setToolTip(tip)
            widget.setToolTip(tip)
            if criterion_key == "generalized_hoek_brown" and field.key in ("mb", "s", "a"):
                if constants_row is None:
                    row_host = QWidget()
                    constants_row = WrapRow(row_host)
                    form.addRow(row_host)
                pair = QWidget()
                pair_layout = QHBoxLayout(pair)
                pair_layout.setContentsMargins(0, 0, 0, 0)
                pair_layout.addWidget(label)
                pair_layout.addWidget(editor, stretch=1)
                constants_row.addWidget(pair)
            else:
                form.addRow(label, editor)
            self._editors[field.key], self._field_labels[field.key], self._base_tips[field.key] = editor, label, tip
            if field.key in NOTE_KEYS and self._criterion_combo.currentData() == "generalized_hoek_brown":
                # specs 028 RF-8, 030 RF-4: the range broken, under its field
                note = QLabel()
                note.setWordWrap(True)
                note.setStyleSheet("font-style: italic;")
                note.setVisible(False)
                form.addRow(note)
                self._field_notes[field.key] = note
            if field.key == "define_by":  # why a deduction was refused (RF-6c), right below it
                self._deduce_note = QLabel()
                self._deduce_note.setWordWrap(True)
                self._deduce_note.setVisible(False)
                form.addRow(self._deduce_note)
        self._update_mode_fields(self._params())
        self._apply_range_tooltips()
        self._apply_tab_order()
        self._update_residual_action()
        self._apply_pick_icons()
        self._register_error_notes()
        if hasattr(self, "_sidebar_scroll"):
            self._sidebar_scroll.updateGeometry()  # spec 029: new rows, new minimum width

    def _define_by_changed(self) -> None:
        """"Define by" changed: the core says what to write (spec 028 RF-4, RF-11); one undo step."""

        combo = self._widgets["define_by"]
        new = combo.currentData()
        old, self._mode = self._mode, new
        if self._loading or new == old:
            return
        params = self._params(mode=old)
        # spec 030 RF-6: GSI, mi or D out of range leave nothing to start from; say why, translated
        problems = hoek_brown.ghb_problems(params) if not hoek_brown.is_direct(params) else {}
        try:
            if problems:
                raise ValueError(" ".join(symbols(tr(r)) for r in dict.fromkeys(problems.values())))  # i18n: registry
            updates = hoek_brown.ghb_mode_change(params, new)
        except ValueError as exc:
            self._mode = old
            combo.blockSignals(True)
            combo.setCurrentIndex(combo.findData(old))
            combo.blockSignals(False)
            self.statusBar().showMessage(tr("Define by not changed: {0}").format(str(exc)), 8000)
            return
        self._typed.update({k: float(v) for k, v in updates.items() if k in TYPED_KEYS})
        if hoek_brown.is_direct(updates):
            self.set_form_values(self._typed, signals=False)  # the typed values, back on screen
        self._close_history_group()  # a step of its own, not merged with a value being typed
        self.refresh()
        self._close_history_group()

    def _update_mode_fields(self, params: dict) -> None:
        """Enable the fields the material's mode uses; the others say why (spec 028 RF-2, RF-3).

        The rule is the core's (``models.inactive_fields``); fields nothing
        reads yet stay disabled as before (spec 026).
        """

        key = self._criterion_combo.currentData()
        inactive = inactive_fields(key, params)
        for field in self._criterion().fields:
            editor = self._editors.get(field.key)
            if editor is None:
                continue
            editor.setEnabled(field.used and field.key not in inactive)
            tip = self._base_tips[field.key]
            if field.key in inactive:
                reason = tr(inactive[field.key])  # i18n: registry (core.hoek_brown.INACTIVE_REASONS)
                tip = f"{tip[:-5]}<br><i>{reason}</i></qt>" if tip.endswith("</qt>") else reason
            self._widgets[field.key].setToolTip(tip)
            self._field_labels[field.key].setToolTip(tip)
        direct = key == "generalized_hoek_brown" and hoek_brown.is_direct(params)
        if hasattr(self, "_deduce_act"):
            self._deduce_act.setEnabled(direct)
        if "define_by" in self._widgets:
            self._deduce_button.setEnabled(direct)
            if not direct:
                self._deduce_note.setVisible(False)
        self._apply_read_only()

    def _apply_read_only(self) -> None:
        """A calibrated material: criterion, parameters, Pick, Fit and Deduce disabled with the reason (spec 041 RF-9).

        The rule is the core's (``Material.read_only``); name, colour,
        range, stiffness and the data stay editable (RF-10).
        """

        if not hasattr(self, "_fit_button") or not self._project.materials:
            return  # the window is still being built
        read_only = self._current_material().read_only
        reason = tr(projects.READ_ONLY_REASON)  # i18n: registry (core.project)
        self._read_only_notice.setVisible(read_only)
        self._read_only_text.setText(reason if read_only else "")
        self._criterion_combo.setEnabled(not read_only)
        self._criterion_combo.setToolTip(reason if read_only else "")
        self._fit_button.setEnabled(not read_only)
        self._fit_button.setToolTip(reason if read_only else "")
        duplicate = tr("Duplicate as Editable") if read_only else tr("Duplicate")
        self._duplicate_button.setText(duplicate)
        if hasattr(self, "_duplicate_act"):
            wanted = tr("Duplicate as Editable") if read_only else tr("Duplicate Material")
            if self._duplicate_act.text().replace("&", "") != wanted:
                self._duplicate_act.setText(wanted)
                accelerators.assign(self._materials_menu)  # the new text gets its Alt letter (spec 025c)
        if not read_only:
            return
        if hasattr(self, "_deduce_act"):
            self._deduce_act.setEnabled(False)
        for key, editor in self._editors.items():
            editor.setEnabled(False)  # Pick and Deduce sit inside their field's editor
            tip = self._base_tips.get(key, "")
            tip = f"{tip[:-5]}<br><i>{reason}</i></qt>" if tip.endswith("</qt>") else reason
            self._widgets[key].setToolTip(tip)
            if key in self._field_labels:
                self._field_labels[key].setToolTip(tip)

    def _refuse_read_only(self) -> bool:
        """True (and the reason in the status bar) when the selected material is calibrated (spec 041 RF-9)."""

        if not self._current_material().read_only:
            return False
        self.statusBar().showMessage(tr(projects.READ_ONLY_REASON), 8000)  # i18n: registry (core.project)
        return True

    def deduce_equivalent_gsi(self) -> None:
        """Write the GSI, mi and D that give the typed mb, s, a and switch to GSI (spec 028 RF-6b, RF-6c)."""

        if "define_by" not in self._widgets or self._refuse_read_only():
            return
        params = self._params()
        try:
            values = hoek_brown.ghb_equivalent_gsi(params)
        except ValueError as exc:
            known = list(hoek_brown.LIMIT_REASONS.values()) + list(hoek_brown.EQUIVALENT_REASONS.values())
            reasons = [tr(text) for text in known if text in str(exc)]  # i18n: registry (core reasons)
            self._deduce_note.setText(" ".join(reasons) or str(exc))
            self._deduce_note.setVisible(True)
            return
        self._deduce_note.setVisible(False)
        self.set_form_values(values, signals=False)
        combo = self._widgets["define_by"]
        combo.setCurrentIndex(combo.findData(hoek_brown.DEFINE_BY[0]))  # -> _define_by_changed: one undo step
        self.statusBar().showMessage(
            tr("Equivalent GSI = {0}, mi = {1}, D = {2}; Define by is now GSI (Ctrl+Z undoes it).").format(
                *(i18n.localize(format_number(values[k])) for k in ("gsi", "mi", "d"))
            ),
            10000,
        )

    def _show_limit_notes(self, params: dict) -> bool:
        """Inputs out of range: the reason under each field, and nothing computed (specs 028 RF-8, 030 RF-4, RF-5)."""

        problems = hoek_brown.ghb_problems(params)
        for key, note in self._field_notes.items():
            reason = problems.get(key)
            note.setText(symbols(tr(reason)) if reason else "")  # i18n: registry (core.hoek_brown reasons); sigci -> σci
            note.setVisible(reason is not None)
        if not problems:
            return True
        self._principal.redraw([], [])
        self._shear.redraw([], [])
        self._update_erm_button(False)
        self._results.set_message(self._results_heading(), tr("Not computed: correct the values marked in the parameters."))
        return False

    def _update_erm_button(self, has_erm: bool) -> None:
        """The stiffness "Erm" button works only when there is an Erm (spec 028 RF-6)."""

        self._use_erm.setEnabled(has_erm)
        self._use_erm.setToolTip(
            tr("Young's modulus = rock mass modulus Erm (Generalized Hoek-Brown)") if has_erm
            else tr("No Erm: with Define by mb, s, a type the rock mass modulus Erm in the parameters.")
        )

    def _show_computed_constants(self, params: dict, result) -> None:
        """In GSI mode the mb, s, a and Erm fields show the computed values (spec 028 RF-3).

        Display only: ``_params`` keeps returning the typed ones (RF-11).
        """

        if hoek_brown.is_direct(params):
            return
        residual = hoek_brown.ghb_constants(params, residual=True)
        shown = {"mb": result.mb, "s": result.s, "a": result.a,
                 "mb_residual": residual.mb, "s_residual": residual.s, "a_residual": residual.a,
                 "erm": (result.erm or 0.0) * 1000.0 * self._kpa_scale()}
        for key, value in shown.items():
            widget = self._widgets.get(key)
            if widget is not None:
                widget.blockSignals(True)
                widget.setValue(value)
                widget.blockSignals(False)

    def _apply_range_tooltips(self) -> None:
        """Help of the stress-range fields for the current criterion (spec 025f RF-1)."""

        criterion = self._criterion_combo.currentData()
        unit = self._stress_unit
        for widget, key, label, field_unit in (
            (self._sig3max, "sig3max", tr("sig3max (envelope range)"), unit),
            (self._application_combo, "application", tr("Application (sigma3max range)"), ""),
            (self._unit_weight, "unit_weight", tr("Unit weight"), "kN/m3"),
            # spec 031: the depth field's help follows the mode (tunnel depth or slope height)
            (self._app_depth, *(("slope_height", tr("Slope height")) if self._application_combo.currentData() == application.SLOPE
                                else ("tunnel_depth", tr("Tunnel depth"))), "m"),
        ):
            widget.setToolTip(parameter_tooltip(criterion, key, label, field_unit))
        # spec 031: the selector adds why some modes are disabled to this help
        self._application_combo.setProperty("base_tooltip", self._application_combo.toolTip())
        self._update_application_availability(criterion)

    def _apply_tab_order(self) -> None:
        """Tab goes down the sidebar as it reads (spec 025f RF-4).

        The widgets are created out of that order (the range fields before
        the materials panel, the form rebuilt per criterion), so Qt's default
        order, which follows creation, jumped around.
        """

        if not hasattr(self, "_tree") or "stiffness" not in getattr(self, "_sections", {}):
            return
        sections = self._sections
        chain = [
            sections["materials"].toggle, self._tree, self._add_button, self._duplicate_button, self._delete_button,
            sections["material"].toggle, self._name_edit, self._criterion_combo, self._classifier_button, self._fit_button,
            sections["stress_range"].toggle, self._application_combo, self._sig3max, self._unit_weight, self._app_depth,
            sections["parameters"].toggle,
        ]
        # spec 033: block after block, as they read (the Residual block with its header)
        for block in pb.blocks(self._criterion_combo.currentData()):
            if block.key == pb.RESIDUAL and self._residual_section is not None:
                chain.append(self._residual_section.toggle)
            for key in block.fields:
                widget = self._widgets.get(key)
                if widget is None:
                    continue
                chain.append(widget)
                if key in self._pick_buttons:
                    chain.append(self._pick_buttons[key])
                if key == "define_by":
                    chain.append(self._deduce_button)
        chain += [sections["stiffness"].toggle, *self._stiffness_box.tab_chain()]
        for first, second in zip(chain, chain[1:]):
            QWidget.setTabOrder(first, second)

    def pick_value(self, key: str) -> float | None:
        """Open the selector of a pick key; the value in registry units (kPa for stresses)."""

        from . import estimation, pickers

        if key == "sigci_grades":
            return pickers.sigci_picker(self)
        if key == "mi_values":
            return estimation.mi_picker(self)
        if key == "gsi_chart":
            return estimation.gsi_dialog(self, self._theme)
        if key == "disturbance":
            return estimation.disturbance_picker(self)
        if key == "modulus_ratio":
            params = self._params()
            sigci = params.get("sigci", params.get("compressive_strength", 0.0))
            return estimation.modulus_ratio_picker(float(sigci), self._stress_unit, self)
        # spec 018
        dialogs = {
            "barton_phi": lambda: estimation.PhiRDialog(self),
            "barton_jrc": lambda: estimation.JrcDialog(float(self._params().get("jrc", 10.0)), self),
            "barton_jcs": lambda: estimation.JcsDialog(float(self._params().get("jrc", 10.0)), self._stress_unit, self),
            "compacted_soil": lambda: estimation.CompactedSoilDialog("", self),
        }
        if key in dialogs:
            dialog = dialogs[key]()
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return None
            try:
                return dialog.value()
            except ValueError as exc:
                QMessageBox.warning(self, tr("Pick"), str(exc))
                return None
        return None

    def _pick(self, field, widget: QDoubleSpinBox) -> None:
        """One-click selectors (spec 022); stresses come in kPa, shown in the display unit."""

        if self._refuse_read_only():  # spec 041 RF-9
            return
        value = self.pick_value(field.pick)
        if isinstance(value, dict):  # several fields at once (e.g. c and phi of a soil)
            self.set_form_values(value)
        elif value is not None:
            if field.unit == "kPa":
                value *= self._kpa_scale()
            widget.setValue(value)

    def set_form_values(self, values: dict, signals: bool = True) -> None:
        """Set form fields from registry values (kPa for stresses); ``signals=False`` sets them quietly."""

        units_by_key = {f.key: f.unit for f in self._criterion().fields}
        for key, value in values.items():
            widget = self._widgets.get(key)
            if isinstance(widget, QDoubleSpinBox):
                widget.blockSignals(not signals)
                widget.setValue(float(value) * (self._kpa_scale() if units_by_key.get(key) == "kPa" else 1.0))
                widget.blockSignals(False)

    def _params(self, mode: str | None = None) -> dict:
        """The form as registry parameters; ``mode`` reads it as if "Define by" were that (spec 028)."""

        params = defaults(self._criterion_combo.currentData())
        for field in self._criterion().fields:
            widget = self._widgets[field.key]
            if field.kind == "bool":
                params[field.key] = widget.isChecked()
            elif field.kind == "enum":
                params[field.key] = widget.currentData()
            elif field.kind == "table":
                params[field.key] = widget.value()
            elif field.unit == "kPa":
                # spinbox shows the display unit; the registry stays in kPa
                params[field.key] = widget.value() / self._kpa_scale()
            else:
                params[field.key] = widget.value()
        if mode is not None and "define_by" in params:
            params["define_by"] = mode
        if params.get("define_by") is not None and self._typed:
            # spec 028 RF-3, RF-11: in GSI mode the spin boxes show computed values;
            # the material keeps (and gets back) the ones typed by hand
            if hoek_brown.is_direct(params):
                self._typed.update({k: params[k] for k in TYPED_KEYS})  # the spin boxes keep every digit (spec 030)
            else:
                params.update(self._typed)
        return params

    # ---------------------------------------------------------- spec 009: sig3max by application

    def _rock_mass_strength_mpa(self, key: str, params: dict) -> float | None:
        """Global rock mass strength sigcm (MPa), for HB-family criteria only."""

        return mr.rock_mass_strength_mpa(key, params, self._sig3max_mpa())

    def _application_sig3max(self) -> float | None:
        """sigma3max from the application mode, or None for manual (custom)."""

        return mr.application_sig3max(
            self._criterion_combo.currentData(), self._params(), self._application_combo.currentData(),
            self._unit_weight_mn(), self._app_depth.value(), self._sig3max_mpa(),
        )

    def _unit_weight_mn(self) -> float:
        """The unit weight of the form in MN/m3 (shown in kN/m3, spec 031 RF-8).

        A value not edited keeps the material's stored number exactly: x * 1000 / 1000
        is not always x, and a changed last digit would be an undo step nobody made.
        """

        shown = self._unit_weight.value()
        stored = self._current_material().application.unit_weight
        return stored if shown == stored * KN_PER_MN else shown / KN_PER_MN

    def _update_application_availability(self, criterion: str) -> None:
        """Modes the criterion cannot use stay listed, disabled, saying why (spec 031 RF-2, RF-3)."""

        combo = self._application_combo
        model = combo.model()
        reasons = []
        for index in range(combo.count()):
            reason = application.unavailable_reason(combo.itemData(index), criterion)
            item = model.item(index)
            item.setEnabled(reason is None)
            text = symbols(tr(reason)) if reason else None  # i18n: registry (core.application reason); sigci -> σci
            combo.setItemData(index, text, Qt.ItemDataRole.ToolTipRole)
            if text:
                reasons.append(text)
        # the reason also on the selector itself: a disabled item's tooltip may never show (keyboard, some styles)
        reason = reasons[0] if reasons else ""
        base = combo.property("base_tooltip") or ""
        combo.setToolTip(f"{base}<p>{reason}</p>" if reason and base else (reason or base))
        combo.setAccessibleDescription(reason)

    def _update_application(self) -> None:
        key = self._criterion_combo.currentData()
        self._update_application_availability(key)
        mode = self._application_combo.currentData()
        new_mode, changed = application.mode_after_criterion_change(mode, key)
        if changed:
            # spec 031 RF-12 (the core's rule): Custom, keeping the last sigma3max; said only when the
            # user changed the criterion (not when a material, a file or an undo step is shown)
            self._application_combo.blockSignals(True)
            self._application_combo.setCurrentIndex(self._application_combo.findData(new_mode))
            self._application_combo.blockSignals(False)
            mode = new_mode
            if not self._loading and not self._history_hold:
                self.statusBar().showMessage(
                    symbols(tr("Application set to Custom: {0} has no sigcm; sig3max stays at {1} (Ctrl+Z undoes it).")).format(
                        tr(CRITERIA[key].label),  # i18n: registry
                        i18n.localize(units.stress_text(self._sig3max_mpa(), self._stress_unit)),
                    ),
                    10000,
                )
        # spec 031 RF-9, RF-10: computed = read only, labelled, with its origin; Custom = typed
        custom = mode == application.CUSTOM
        # read only, not NoButtons: under the themes' spin box sheet (spec 029) a spin box without
        # buttons shrinks its text field to 1 px and the value disappears; read only, the arrows are inert
        self._sig3max.setReadOnly(not custom)
        sources = {
            application.GENERAL: tr("Calculated: sigci/4 (Hoek et al. 2002, range of sigcm)"),
            application.TUNNEL: tr("Calculated: Hoek et al. (2002), eq. 18 (tunnels)"),
            application.SLOPE: tr("Calculated: Hoek et al. (2002), eq. 19 (slopes)"),
        }
        self._sig3max_source.setText(symbols(sources.get(mode, "")))
        self._sig3max_source.setVisible(not custom)
        self._app_fields.setVisible(mode in (application.TUNNEL, application.SLOPE))
        self._depth_label.setText(tr("Tunnel depth") if mode == application.TUNNEL else tr("Slope height"))
        self._apply_range_tooltips()  # spec 031: the depth help follows the mode
        self._apply_application()
        self.refresh()

    def _apply_application(self) -> None:
        # spec 031 RF-16: unit weight / depth not positive -> the reason under the field, sigma3max kept
        uses_inputs = self._application_combo.currentData() in (application.TUNNEL, application.SLOPE)
        problems = application.input_problems(self._unit_weight.value(), self._app_depth.value()) if uses_inputs else {}
        for key, note in (("unit_weight", self._unit_weight_note), ("depth", self._depth_note)):
            note.setText(tr(problems[key]) if key in problems else "")  # i18n: registry (core.application reasons)
            note.setVisible(key in problems)
        value = self._application_sig3max()
        if value is None:
            return
        if abs(value - self._sig3max_mpa()) > 1e-12:
            self._sig3max.blockSignals(True)
            self._sig3max.setValue(units.to_display(value, self._stress_unit))
            self._sig3max.blockSignals(False)

    # ---------------------------------------------------------- spec 008: overlays and samplers

    def _hb_terms(self, key: str, params: dict, sig3max: float) -> tuple[float, float, float, float]:
        """(sigci_mpa, mb, s, a) of a Hoek-Brown criterion for the current inputs."""

        return mr.hb_terms(key, params, sig3max)

    def _overlay_mc_params(self, key: str, params: dict, sig3max: float, normal, shear) -> samplers.InstantaneousMC | None:
        """Equivalent / best-fit MC overlay for curved criteria (as in the earlier reference program)."""

        if not self._overlay_mc_act.isChecked():
            return None
        if key in mr.HB_FAMILY:
            return mr.overlay_mc(key, params, sig3max)
        if key in ("power_curve", "barton_bandis") and normal is not None:
            return mr.overlay_mc(key, params, sig3max, (normal, shear))
        return None

    def _sampler_mode_changed(self) -> None:
        if self._stress_sampler_act.isChecked():
            self._sampler_mode = "stress"
        elif self._mc_sampler_act.isChecked():
            self._sampler_mode = "mc"
        else:
            self._sampler_mode = None
        if self._sampler_mode is None:
            self._clear_sampler_marks()
            self.statusBar().clearMessage()
            self._results.set_sampler_text("")

    def _clear_sampler_marks(self) -> None:
        self._principal.clear_sample()
        self._shear.clear_sample()

    def _on_plot_event(self, space: str, kind: str, x: float) -> None:
        if self._sampler_mode is None:
            return
        if kind == "press":
            self._dragging = True
        elif kind == "release":
            self._dragging = False
            return
        elif kind == "move" and not self._dragging:
            return
        self._sample_at(space, x)

    @staticmethod
    def _mc_line_value(inst: samplers.InstantaneousMC, x: float) -> float:
        return inst.cohesion_mpa + x * math.tan(math.radians(inst.friction_deg))

    def _sample_at(self, space: str, x: float) -> None:
        sig3max = self._sig3max_mpa()
        xr = np.linspace(0.0, sig3max, 2)
        if space == "principal":
            curve = self._curves["principal"]
            if curve is None:
                return
            sig3, sig1 = curve
            if self._sampler_mode == "stress":
                s = samplers.sample(sig3, sig1, x)
                text = f"sigma3 = {units.stress_text(s.x, self._stress_unit)}   sigma1 = {units.stress_text(s.y, self._stress_unit)}"
                if self._overlay_inst is not None:
                    text += f"   [MC] sigma1 = {units.stress_text(self._mc_line_value(self._overlay_inst, s.x), self._stress_unit)}"
                self._principal.show_sample(s.x)
                self._shear.show_sample(s.x)
            else:
                slope = self._d1_func(x) if self._d1_func is not None else None
                inst = samplers.instantaneous_mc(sig3, sig1, x, slope=slope)
                t_principal = samplers.mc_tangent_principal(inst, xr)
                t_shear = samplers.mc_tangent_shear(inst, xr)
                # tangency point of the tangent Mohr circle on the shear plot
                sin_phi = math.sin(math.radians(inst.friction_deg))
                centre = (inst.point_y + inst.point_x) / 2.0
                radius = (inst.point_y - inst.point_x) / 2.0
                n_t = centre - radius * sin_phi
                t_t = radius * math.cos(math.radians(inst.friction_deg))
                self._principal.show_sample(inst.point_x, tangent=t_principal, marker=(inst.point_x, inst.point_y))
                self._shear.show_sample(n_t, tangent=t_shear, marker=(n_t, t_t))
                text = (
                    f"c = {units.stress_text(inst.cohesion_mpa, self._stress_unit)}   phi = {format_number(inst.friction_deg, 'angle')} deg   "
                    f"sigma3 = {units.stress_text(inst.point_x, self._stress_unit)}   sigma1 = {units.stress_text(inst.point_y, self._stress_unit)}   "
                    f"sigma_n = {units.stress_text(n_t, self._stress_unit)}   tau = {units.stress_text(t_t, self._stress_unit)}"
                )
            self._show_sample_text(i18n.localize(text))
            return

        # shear-space click
        curve = self._curves["shear"]
        if curve is None:
            return
        normal, shear = curve
        if self._sampler_mode == "stress":
            s = samplers.sample(normal, shear, x)
            text = f"sigma_n = {units.stress_text(s.x, self._stress_unit)}   tau = {units.stress_text(s.y, self._stress_unit)}"
            if self._overlay_inst is not None:
                text += f"   [MC] tau = {units.stress_text(self._mc_line_value(self._overlay_inst, s.x), self._stress_unit)}"
            self._shear.show_sample(s.x)
            if self._curves["principal"] is not None:
                self._principal.show_sample(s.x)
        else:
            inst = samplers.instantaneous_mc_shear(normal, shear, x)
            t_shear = samplers.mc_tangent_shear(inst, xr)
            self._shear.show_sample(inst.point_x, tangent=t_shear, marker=(inst.point_x, inst.point_y))
            # converted MC line in principal space (also for shear-space criteria)
            t_principal = samplers.mc_tangent_principal(inst, xr)
            self._principal.show_sample(None, tangent=t_principal)
            text = (
                f"c = {units.stress_text(inst.cohesion_mpa, self._stress_unit)}   phi = {format_number(inst.friction_deg, 'angle')} deg   "
                f"sigma_n = {units.stress_text(inst.point_x, self._stress_unit)}   tau = {units.stress_text(inst.point_y, self._stress_unit)}"
            )
        self._show_sample_text(i18n.localize(text))

    def _show_sample_text(self, text: str) -> None:
        """The sampler's reading, in the status bar and the results panel (spec 025b RF-8)."""

        text = symbols(text)  # spec 025e: σ₃, φ, ° on screen
        self.statusBar().showMessage(text)
        self._results.set_sampler_text(text)

    # --------------------------------------------------------------- refresh

    def refresh(self) -> None:
        """Redraw from the form and record the edit that led here (spec 023)."""

        self._redraw()
        self._update_summaries()
        self._checkpoint()

    # ------------------------------------------------- spec 033: what a folded section says

    def _value_text(self, criterion: str, key: str, value) -> str:
        """A parameter as a summary writes it: its symbol, the number of the screen and its unit (spec 025e)."""

        unit = {f.key: f.unit for f in CRITERIA[criterion].fields}.get(key, "")
        number = float(value)
        if unit == "kPa":
            text = f"{i18n.localize(format_number(number * self._kpa_scale()))} {self._stress_unit}"
        elif unit == "deg":
            text = f"{i18n.localize(format_number(number, 'angle'))}°"
        else:
            text = i18n.localize(format_number(number))
        return f"{symbols(pb.symbol(criterion, key))} {text}"

    def _update_summaries(self) -> None:
        """The one-line summary of each section, shown while it is folded (RF-3, RF-17)."""

        if not getattr(self, "_sections", None) or not self._widgets or "stiffness" not in self._sections:
            return
        sections = self._sections
        count = len(self._project.materials)
        materials = tr("1 material") if count == 1 else tr("{0} materials").format(count)
        sections["materials"].set_summary(f"{self._current_material().name} · {materials}")
        criterion = self._criterion_combo.currentData()
        sections["material"].set_summary(tr(CRITERIA[criterion].label))  # i18n: registry
        sig3max = f"{symbols('sig3max')} {i18n.localize(format_number(self._sig3max.value()))} {self._stress_unit}"
        sections["stress_range"].set_summary(f"{self._application_combo.currentText()} · {sig3max}")
        params = self._params()
        sections["parameters"].set_summary(
            " · ".join(self._value_text(criterion, key, params[key]) for key in pb.summary_fields(criterion, params)))
        if self._residual_section is not None:
            keys = pb.residual_summary_fields(criterion, params)
            self._residual_section.set_summary(
                tr("same as peak") if keys is None else " · ".join(self._value_text(criterion, k, params[k]) for k in keys))
        sections["stiffness"].set_summary(self._stiffness_box.summary())

    def _redraw(self) -> None:
        key = self._criterion_combo.currentData()
        if key is None or not self._widgets:
            return
        params = self._params()
        self._update_mode_fields(params)  # spec 028
        if key != "generalized_hoek_brown":
            self._update_erm_button(True)  # other criteria: the button says why it does nothing
        self._apply_application()
        sig3max = self._sig3max_mpa()
        crit = CRITERIA[key]
        self._store_current()
        self._update_equivalent_action(key, params, sig3max)  # spec 032 RF-12

        self._clear_sampler_marks()
        self._curves = {"principal": None, "shear": None}
        self._d1_func = None
        self._overlay_inst = None
        # spec 011: selected material's color/visibility, other materials
        material = self._current_material()
        for canvas in (self._principal, self._shear):
            canvas.set_primary(material.color, material.visible, material.name)
        self._draw_other_materials()
        self._draw_bands()
        self._draw_test_data()

        if crit.envelope == "none":
            self._principal.redraw([], [])
            self._shear.redraw([], [])
            self._results.set_message(self._results_heading(), tr("envelope not available for this criterion yet"))
            return

        if key == "generalized_hoek_brown" and not self._show_limit_notes(params):
            return

        if crit.envelope == "principal":
            curve = ce.principal_curve(key, params, sig3max)
            if curve is None:
                self._results.set_message(self._results_heading(), tr("No envelope for these parameters."))
                return
            sig3, sig1 = curve
            normal, shear = ce.tangent_shear(sig3, sig1)
            self._curves["principal"] = (sig3, sig1)
            self._curves["shear"] = (normal, shear)
            if key in ("generalized_hoek_brown", "hoek_brown"):
                sigci_mpa, mb, s, a = self._hb_terms(key, params, sig3max)
                self._d1_func = lambda v, sc=sigci_mpa, m=mb, sv=s, av=a: samplers.hb_derivative(v, sc, m, sv, av)

            self._overlay_inst = self._overlay_mc_params(key, params, sig3max, normal, shear)
            if self._overlay_inst is not None:
                (p3, p1), (n_mc, s_mc) = ce.mc_line(
                    self._overlay_inst.cohesion_mpa, self._overlay_inst.friction_deg, sig3max
                )
                self._principal.redraw(sig3, sig1, p3, p1)
                self._shear.redraw(normal, shear, n_mc, s_mc)
            else:
                self._principal.redraw(sig3, sig1)
                self._shear.redraw(normal, shear)

            if key == "generalized_hoek_brown":
                result = mr.ghb_result(params, sig3max)  # spec 028: single source
                self._show_computed_constants(params, result)
                self._update_erm_button(result.erm is not None)
            self._show_groups(key, params, sig3max)
        else:
            # shear-space criteria
            curve = ce.shear_curve(key, params, sig3max)
            if curve is None:
                self._results.set_message(self._results_heading(), tr("No envelope for these parameters."))
                return
            normal, shear = curve
            self._curves["shear"] = (normal, shear)
            self._overlay_inst = self._overlay_mc_params(key, params, sig3max, normal, shear)
            if self._overlay_inst is not None:
                (p3, p1), (n_mc, s_mc) = ce.mc_line(
                    self._overlay_inst.cohesion_mpa, self._overlay_inst.friction_deg, sig3max
                )
                # the equivalent MC line is shown in both spaces
                self._principal.redraw([], [], p3, p1)
                self._shear.redraw(normal, shear, n_mc, s_mc)
            else:
                self._principal.redraw([], [])
                self._shear.redraw(normal, shear)
            self._show_groups(key, params, sig3max)

        if self._overlay_mogi_act.isChecked() and self._curves["principal"] is not None:
            self._principal.show_mogi(*samplers.mogi_line(sig3max))
        else:
            self._principal.clear_mogi()
        if not material.visible:
            # a hidden material is still edited, but neither drawn nor sampled
            self._curves = {"principal": None, "shear": None}
            self._overlay_inst = None
