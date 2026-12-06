"""Calibration dialog (spec 014), modelled on the reference program's (capture 33).

Material Model (source) · New Model Settings (material name, strength
type) · Curve Fit Analysis (algorithm, error summation, error type) ·
Failure States (checkable list over the project) and Failure Data Type.
The fit is previewed live; OK creates a new material.

Spec 041: with rock mass data and generalized Hoek-Brown, «Fit» chooses
GSI and mi, mb s a, or mb s (a = 0.5); «Prediction Interval» keeps the
interval at a level (50-99.9 %) with the calibrated, read-only material.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

from ..core import calibration as cal
from ..core import fitting
from ..core import units
from ..core.models import CRITERIA
from ..core.numbers import format_number, symbols
from .i18n import localize, tr
from .number_spin import NumberSpinBox


#: Calibrated parameter key (without its unit suffix) -> the name shown
_SHOWN = {"cohesion": "c", "friction": "phi", "jrc": "JRC", "jcs": "JCS"}


class CalibrationDialog(QDialog):
    def __init__(self, parent, project, current: int, unit: str) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Calibration"))
        self.resize(560, 720)
        self._project = project
        self._unit = unit
        self._kpa_scale = units.stress_factor(unit) / 1000.0
        self.result: cal.CalibrationResult | None = None
        source = project.materials[current]

        layout = QVBoxLayout(self)
        top = QFormLayout()
        criterion = tr(CRITERIA[source.criterion].label)  # i18n: registry
        top.addRow(tr("Material Model:"), QLabel(f"{source.name} ({criterion})"))
        layout.addLayout(top)

        new_box = QGroupBox(tr("New Model Settings"))
        new_form = QFormLayout(new_box)
        self.name = QLineEdit(project.unique_name("Calibrated Material"))
        self.strength = QComboBox()
        for key, label in cal.STRENGTH_TYPES.items():
            self.strength.addItem(tr(label), key)  # i18n: registry
        self.strength.setCurrentIndex(self.strength.findData("generalized_hoek_brown"))  # default of the reference program
        new_form.addRow("Material:", self.name)  # i18n: ignore
        new_form.addRow(tr("Strength type:"), self.strength)
        layout.addWidget(new_box)

        fit_box = QGroupBox(tr("Curve Fit Analysis"))
        fit_form = QFormLayout(fit_box)
        self.algorithm = QComboBox()
        for key, label in cal.ALGORITHMS.items():
            self.algorithm.addItem(tr(label), key)  # i18n: registry
        self.algorithm.setCurrentIndex(self.algorithm.findData(fitting.LEVENBERG_MARQUARDT))
        self.summation = QComboBox()
        self.summation.addItem("Vertical")  # i18n: ignore -- the only summation documented (earlier reference program)
        self.error_type = QComboBox()
        for value in cal.ERROR_TYPES:
            self.error_type.addItem(tr(value), value)  # i18n: registry
        fit_form.addRow(tr("Algorithm:"), self.algorithm)
        fit_form.addRow(tr("Error Summation:"), self.summation)
        fit_form.addRow(tr("Error Type:"), self.error_type)
        # spec 041 RF-4, RF-8: the prediction interval and its level
        self.interval = QCheckBox(tr("Prediction Interval"))
        self.level = NumberSpinBox()
        self.level.setRange(*cal.LEVEL_RANGE)
        self.level.setDecimals(1)
        self.level.setSingleStep(1.0)
        self.level.setSuffix(" %")
        self.level.setValue(95.0)
        self.level.setEnabled(False)
        self.level.setAccessibleName(tr("Prediction interval level"))  # its label is the check box (spec 025f RF-3)
        fit_form.addRow(self.interval, self.level)
        layout.addWidget(fit_box)

        states_box = QGroupBox(tr("Failure States"))
        states_form = QFormLayout(states_box)
        self.states = QListWidget()
        multi = len(project.materials) > 1
        kinds = {"direct_shear": tr("direct shear")}
        for m_index, material in enumerate(project.materials):
            for s_index, state in enumerate(material.failure_states):
                label = f"{material.name}: {state.name}" if multi else state.name
                kind = kinds.get(state.test_type, state.test_type.replace("_", " "))
                item = QListWidgetItem(f"{label}  [{kind}]")
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked if m_index == current else Qt.CheckState.Unchecked)
                item.setData(Qt.ItemDataRole.UserRole, (m_index, s_index))
                self.states.addItem(item)
        self.states.setMaximumHeight(150)
        self.data_type = QComboBox()
        for value in cal.DATA_TYPES:
            self.data_type.addItem(tr(value), value)  # i18n: registry
        self.sigci = NumberSpinBox()
        self.sigci.setRange(0.0, 1e12)
        self.sigci.setDecimals(4)
        self.sigci.setSuffix(f" {unit}")
        params = source.parameters
        self.sigci.setValue(float(params.get("sigci", params.get("compressive_strength", 100000.0))) * self._kpa_scale)
        self.disturbance = NumberSpinBox()
        self.disturbance.setRange(0.0, 1.0)
        self.disturbance.setSingleStep(0.1)
        self.disturbance.setValue(float(params.get("d", 0.0)))
        self.phi_b = NumberSpinBox()
        self.phi_b.setRange(0.0, 89.0)
        self.phi_b.setSuffix("°")
        self.phi_b.setValue(float(params.get("phi_r", 30.0)))
        self.fit = QComboBox()  # spec 041 RF-1: what a rock-mass GHB calibration fits
        for key, label in cal.ROCK_MASS_FITS.items():
            self.fit.addItem(tr(label), key)  # i18n: registry
        states_form.addRow(tr("Failure States:"), self.states)
        states_form.addRow(tr("Failure Data Type:"), self.data_type)
        states_form.addRow(tr("Fit:"), self.fit)
        states_form.addRow(symbols(tr("sigci (rock mass data):")), self.sigci)
        states_form.addRow(tr("D (rock mass data):"), self.disturbance)
        states_form.addRow("φb (Barton-Bandis):", self.phi_b)  # i18n: ignore (symbol)
        self._states_form = states_form
        layout.addWidget(states_box)

        self.output = QLabel()
        self.output.setWordWrap(True)
        self.output.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.output)
        # spec 025a (B4): with nothing to calibrate against, say so and offer
        # the way out instead of an error the user did not cause
        self.wants_failure_states = False
        self.define_states_button = QPushButton(tr("Define Failure States…"))
        self.define_states_button.clicked.connect(self._ask_for_failure_states)
        self.define_states_button.setVisible(
            not any(cal.has_points(s) for m in project.materials for s in m.failure_states)
        )
        layout.addWidget(self.define_states_button, alignment=Qt.AlignmentFlag.AlignLeft)
        self._buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self._buttons.accepted.connect(self.accept)
        self._buttons.rejected.connect(self.reject)
        layout.addWidget(self._buttons)

        for combo in (self.strength, self.algorithm, self.error_type, self.data_type, self.fit):
            combo.currentIndexChanged.connect(self.run)
        for spin in (self.sigci, self.disturbance, self.phi_b, self.level):
            spin.valueChanged.connect(self.run)
        self.interval.toggled.connect(self.run)
        self.states.itemChanged.connect(self.run)
        self.run()

    # ------------------------------------------------------------------

    def selected_states(self) -> list:
        out = []
        for i in range(self.states.count()):
            item = self.states.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                m, s = item.data(Qt.ItemDataRole.UserRole)
                out.append(self._project.materials[m].failure_states[s])
        return out

    def settings(self) -> cal.CalibrationSettings:
        return cal.CalibrationSettings(
            strength_type=self.strength.currentData(),
            algorithm=self.algorithm.currentData(),
            error_type=self.error_type.currentData(),
            data_type=self.data_type.currentData(),
            sigci_kpa=self.sigci.value() / self._kpa_scale,
            disturbance=self.disturbance.value(),
            phi_b_deg=self.phi_b.value(),
            rock_mass_fit=self.fit.currentData() if self._rock_mass() else "gsi_mi",
        )

    def _rock_mass(self) -> bool:
        return self.strength.currentData() == "generalized_hoek_brown" and self.data_type.currentData() == "Rock Mass Data"

    def record(self) -> dict | None:
        """What the calibrated material keeps of the fit (spec 041), or None without a result."""

        if self.result is None:
            return None
        level = self.level.value() if self.interval.isChecked() else None
        return cal.calibration_record(self.result, level, [s.name for s in self.selected_states()],
                                      self.algorithm.currentData(), self.error_type.currentData())

    def run(self) -> None:
        strength = self.strength.currentData()
        ghb = strength == "generalized_hoek_brown"
        if not ghb and self.data_type.currentIndex() != 0:
            self.data_type.blockSignals(True)
            self.data_type.setCurrentIndex(0)
            self.data_type.blockSignals(False)
        self.data_type.setEnabled(ghb)
        mass = ghb and self.data_type.currentData() == "Rock Mass Data"
        self._states_form.setRowVisible(self.sigci, mass)
        self._states_form.setRowVisible(self.disturbance, mass)
        self._states_form.setRowVisible(self.fit, mass)  # spec 041 U10
        # rule 7: with mb, s and a fitted, D enters no calculation
        d_used = not mass or self.fit.currentData() == "gsi_mi"
        self.disturbance.setEnabled(d_used)
        self.disturbance.setToolTip("" if d_used else tr("D is not used when mb, s and a are fitted."))
        self.level.setEnabled(self.interval.isChecked())
        self._states_form.setRowVisible(self.phi_b, strength == "barton_bandis")
        selected = self.selected_states()
        if not any(cal.has_points(s) for s in selected):
            # a hint, not an error: nothing has been tried yet
            self.result = None
            if self.define_states_button.isVisibleTo(self):
                self.output.setText(tr(
                    "There are no failure states with test points yet. Calibration fits a model to "
                    "them: define them in Failure States > Define Failure States…"
                ))
            else:
                self.output.setText(tr("Select at least one failure state with test points."))
            self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
            return
        try:
            self.result = cal.calibrate(selected, self.settings())
        except ValueError as exc:
            self.result = None
            self.output.setText(f'<span style="color:#c0392b">{exc}</span>')  # i18n: ignore -- core message
        else:
            self.output.setText(localize(self._describe(self.result)))
        self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(self.result is not None)

    def _ask_for_failure_states(self) -> None:
        """Close and let the window open Define Failure States (spec 025a)."""

        self.wants_failure_states = True
        self.result = None
        self.reject()

    def _describe(self, r: cal.CalibrationResult) -> str:
        scale = units.stress_factor(self._unit)  # MPa -> display
        lines = []
        for key, value in r.fitted.items():
            # spec 025e RF-8: parameter names and symbols, never the dictionary keys
            if key.endswith("_mpa"):
                name, text = key[:-4], f"{format_number(value * scale)} {self._unit}"
            elif key.endswith("_deg"):
                name, text = key[:-4], f"{format_number(value, 'angle')}°"
            else:
                name, text = key, format_number(value)
            lines.append(f"{symbols(_SHOWN.get(name, name))} = {text}")
        relative = self.error_type.currentData() == "Relative"
        error = tr("relative") if relative else f"{self._unit}²"
        ssr = r.ssr if relative else r.ssr * scale**2
        if r.data_kind == fitting.TRIAXIAL:
            summary = tr("{0} triaxial points · residuals (sum of squares, vertical, {1}) = {2}")
        else:
            summary = tr("{0} direct shear points · residuals (sum of squares, vertical, {1}) = {2}")
        return (
            "<b>" + " · ".join(lines) + "</b><br>"
            + summary.format(r.n_points, error, format_number(ssr))
            + f"<br><i>{r.method_note}</i>"
            + self._interval_text(r)
        )

    def _interval_text(self, r: cal.CalibrationResult) -> str:
        """The interval the material will keep, or why there is none (spec 041 RF-4, RF-7)."""

        if not self.interval.isChecked():
            return ""
        reason = r.statistics.get("reason")
        if reason is not None:
            return f"<br>{tr(reason)}"  # i18n: registry (core.calibration TOO_FEW_POINTS, ILL_CONDITIONED)
        text = tr("Prediction interval {0} % ({1} degrees of freedom), kept with the calibrated material.")
        held = r.statistics.get("at_bound") or []
        out = "<br>" + text.format(format_number(self.level.value()), r.statistics["dof"])
        if held:
            out += "<br>" + tr("A parameter at its limit is held fixed in the interval: {0}").format(", ".join(held))
        return out
