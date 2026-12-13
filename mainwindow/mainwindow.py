from PyQt5.QtCore import pyqtSlot, Qt
from PyQt5.QtWidgets import QMainWindow
from PyQt5.QtGui import QPixmap
from .uimainwindow import Ui_MainWindow
from .converttocallable import convert_to_callable, ExpressionError
from levelcurves.levelcurves import LevelCurvesDetection
import time
from matplotlib.colors import Normalize, to_hex
from matplotlib import colormaps
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
import io


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.default_x_min = -5.0
        self.default_x_max = 5.0
        self.default_x_step = 0.1

        self.default_y_min = -5.0
        self.default_y_max = 5.0
        self.default_y_step = 0.5

        self.default_level_count = 1
        self.default_z_start = 0.5
        self.default_z_step = 1.5
        self.default_min_radius = 0.7

        self.x_min = self.default_x_min
        self.x_max = self.default_x_max
        self.x_step = self.default_x_step

        self.y_min = self.default_y_min
        self.y_max = self.default_y_max
        self.y_step = self.default_y_step

        self.level_count = self.default_level_count
        self.z_start = self.default_z_start
        self.z_step = self.default_z_step
        self.min_radius = self.default_min_radius

        self.proposed_func_str = ""
        self.proposed_func_callable = None
        self.pixmap = QPixmap()

        self.update_spinbox_values()

        self.level_curves = LevelCurvesDetection()

        ui = self.ui

        ui.xMinDoubleSpinBox.valueChanged.connect(self.on_x_min_changed)
        ui.xMaxDoubleSpinBox.valueChanged.connect(self.on_x_max_changed)
        ui.xStepDoubleSpinBox.valueChanged.connect(self.on_x_step_changed)

        ui.yMinDoubleSpinBox.valueChanged.connect(self.on_y_min_changed)
        ui.yMaxDoubleSpinBox.valueChanged.connect(self.on_y_max_changed)
        ui.yStepDoubleSpinBox.valueChanged.connect(self.on_y_step_changed)

        ui.levelCountSpinBox.valueChanged.connect(self.on_level_count_changed)
        ui.zStartDoubleSpinBox.valueChanged.connect(self.on_z_start_changed)
        ui.zStepDoubleSpinBox.valueChanged.connect(self.on_z_step_changed)

        ui.resetConfigPushButton.clicked.connect(self.on_reset_button_clicked)

        ui.validationMessageLabel.setText("")
        ui.validationMessageLabel.setStyleSheet("color: red;")

        ui.funcLineEdit.returnPressed.connect(self.on_enter_pressed)
        
        ui.drawPushButton.clicked.connect(self.on_enter_pressed)
        ui.minRadiusDoubleSpinBox.valueChanged.connect(self.min_radius_double_spin_box_changed)
        ui.plottedResultsLabel.setText("")

    def set_default_values(self):
        self.x_min = self.default_x_min
        self.x_max = self.default_x_max
        self.x_step = self.default_x_step

        self.y_min = self.default_y_min
        self.y_max = self.default_y_max
        self.y_step = self.default_y_step

        self.level_count = self.default_level_count
        self.z_start = self.default_z_start
        self.z_step = self.default_z_step
        self.min_radius = self.default_min_radius

    def update_x_min_spinbox_value(self):
        self.ui.xMinDoubleSpinBox.setValue(self.x_min)

    def update_x_max_spinbox_value(self):
        self.ui.xMaxDoubleSpinBox.setValue(self.x_max)

    def update_x_step(self):
        self.ui.xStepDoubleSpinBox.setValue(self.x_step)

    def update_y_min_spinbox_value(self):
        self.ui.yMinDoubleSpinBox.setValue(self.y_min)

    def update_y_max_spinbox_value(self):
        self.ui.yMaxDoubleSpinBox.setValue(self.y_max)

    def update_y_step(self):
        self.ui.yStepDoubleSpinBox.setValue(self.y_step)

    def update_spinbox_values(self):
        ui = self.ui

        self.update_x_min_spinbox_value()
        self.update_x_max_spinbox_value()
        self.update_x_step()

        self.update_y_min_spinbox_value()
        self.update_y_max_spinbox_value()
        self.update_y_step()

        ui.levelCountSpinBox.setValue(self.level_count)
        ui.zStartDoubleSpinBox.setValue(self.z_start)
        ui.zStepDoubleSpinBox.setValue(self.z_step)

        ui.minRadiusDoubleSpinBox.setValue(self.min_radius)

    @pyqtSlot(float)
    def on_x_min_changed(self, val):
        final_val = val
        if val >= self.x_max:
            final_val = self.x_max - 1
        self.x_min = final_val
        self.update_x_min_spinbox_value()

    @pyqtSlot(float)
    def on_x_max_changed(self, val):
        final_val = val
        if val <= self.x_min:
            final_val = self.x_min + 1
        self.x_max = final_val
        self.update_x_max_spinbox_value()

    @pyqtSlot(float)
    def on_x_step_changed(self, val):
        self.x_step = val

    @pyqtSlot(float)
    def on_y_min_changed(self, val):
        final_val = val
        if val >= self.y_max:
            final_val = self.y_max - 1
        self.y_min = final_val
        self.update_y_min_spinbox_value()

    @pyqtSlot(float)
    def on_y_max_changed(self, val):
        final_val = val
        if val <= self.y_min:
            final_val = self.y_min + 1
        self.y_max = final_val
        self.update_y_max_spinbox_value()

    @pyqtSlot(float)
    def on_y_step_changed(self, val):
        self.y_step = val

    @pyqtSlot(int)
    def on_level_count_changed(self, val):
        self.level_count = val

    @pyqtSlot(float)
    def on_z_start_changed(self, val):
        self.z_start = val

    @pyqtSlot(float)
    def on_z_step_changed(self, val):
        self.z_step = val

    @pyqtSlot(float)
    def min_radius_double_spin_box_changed(self, val):
        self.min_radius = val

    def on_reset_button_clicked(self):
        self.set_default_values()
        self.update_spinbox_values()

    def draw_point_paths(self, layers, x_min, x_max, y_min, y_max):
        if not (self.proposed_func_callable is None):
            def safe_f(x, y):
                try:
                    return float(self.proposed_func_callable(x, y))
                except (ValueError, ZeroDivisionError, OverflowError, TypeError):
                    return np.nan  # point outside the function's domain -> left blank

            # 3d visualization
            xs = np.linspace(x_min, x_max, 120)
            xy = np.linspace(y_min, y_max, 120)
            X, Y = np.meshgrid(xs, xy)
            Z = np.vectorize(safe_f, otypes=[float])(X, Y)

            width_px, height_px = 1000, 600
            dpi = 100

            fig = plt.figure(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)

            # Left: 3D surface of f(x, y)
            ax1 = fig.add_subplot(1, 3, 1, projection="3d")
            surf = ax1.plot_surface(X, Y, Z, cmap="viridis", edgecolor="none")

            ax1.set_title("3D visualization")
            ax1.set_xlabel("x")
            ax1.set_ylabel("y")

            # plot path
            ax2 = fig.add_subplot(1, 3, 2)

            cmap = colormaps["viridis"]
            vmin = self.z_start
            vmax = self.z_start + self.z_step * self.level_count
            norm = Normalize(vmin=vmin, vmax=vmax)

            levels = list(np.linspace(vmin, vmax, self.level_count))
            i = self.z_start
            for layer_point_path in layers:
                for point_path in layer_point_path:
                    rgba = cmap(norm(i))
                    lc = LineCollection([point_path], color=to_hex(rgba), linewidths=1.2)
                    ax2.add_collection(lc)
                i += self.z_step

            ax2.set_title("Level curves. Proposed Approach")
            # Set limits
            ax2.set_xlim(x_min, x_max)
            ax2.set_ylim(y_min, y_max)

            # Grid
            ax2.grid(True, linestyle="--", color="lightgray")

            # X-axis with arrow
            ax2.annotate("", xy=(x_max, 0), xytext=(x_min, 0), arrowprops=dict(arrowstyle="->",
                                                                               color="black",
                                                                               linewidth=1.5))

            # Y-axis with arrow
            ax2.annotate("", xy=(0, y_max), xytext=(0, y_min), arrowprops=dict(arrowstyle="->",
                                                                               color="black",
                                                                               linewidth=1.5))

            # Axis labels
            ax2.text(x_max - 0.5, 0.4, "X", fontsize=14)
            ax2.text(0.4, y_max - 0.5, "Y", fontsize=14)

            # Ticks
            ax2.set_xticks(range(int(x_min), int(x_max) + 1))
            ax2.set_yticks(range(int(y_min), int(y_max) + 1))

            ax2.set_aspect("equal")

            ax3 = fig.add_subplot(1, 3, 3)
            ax3.contour(X, Y, Z,
                        levels=levels,
                        cmap="viridis",
                        norm=norm,
                        algorithm="threaded",
                        nchunk=32)
            ax3.set_title("Matplotlib ContourPy Level Curves")
            ax3.set_aspect("equal")

            # Ticks
            ax3.set_xticks(range(int(x_min), int(x_max) + 1))
            ax3.set_yticks(range(int(y_min), int(y_max) + 1))
            ax3.grid(True, linestyle="--", color="lightgray")

            # X-axis with arrow
            ax3.annotate("", xy=(x_max, 0), xytext=(x_min, 0), arrowprops=dict(arrowstyle="->",
                                                                               color="black",
                                                                               linewidth=1.5))

            # Y-axis with arrow
            ax3.annotate("", xy=(0, y_max), xytext=(0, y_min), arrowprops=dict(arrowstyle="->",
                                                                               color="black",
                                                                               linewidth=1.5))

            ax3.set_xlim(x_min, x_max)
            ax3.set_ylim(y_min, y_max)
            ax3.text(x_max - 0.5, 0.4, "X", fontsize=14)
            ax3.text(0.4, y_max - 0.5, "Y", fontsize=14)
            fig.subplots_adjust(left=0.05, right=0.97, bottom=0.12, top=0.95, wspace=0.25)

            buf = io.BytesIO()
            fig.savefig(buf, format="png", bbox_inches="tight", dpi=150)
            buf.seek(0)
            plt.close()
            return buf

    def on_enter_pressed(self):
        ui = self.ui
        func_declaration = ui.funcLineEdit.text()
        self.proposed_func_str = func_declaration
        try:
            self.proposed_func_callable = convert_to_callable(func_declaration)
            ui.validationMessageLabel.setText("")
            ui.statusBar.showMessage("Detecting line curves...")
            self.level_curves.set_func(self.proposed_func_callable)
            self.level_curves.set_level_count(self.level_count)
            self.level_curves.set_z_start(self.z_start)
            self.level_curves.set_z_step(self.z_step)

            start = time.time()
            detected_level_curves = self.level_curves.detect_level_curves(self.x_min,
                                                                          self.x_max,
                                                                          self.y_min,
                                                                          self.y_max,
                                                                          self.min_radius,
                                                                          self.x_step,
                                                                          self.y_step)
            end = int((time.time() - start) * 1000)
            status_bar_msg = f"Level curves detection completed using the proposed method in %d ms. " % end
            status_bar_msg += "Drawing output... "
            ui.statusBar.showMessage(status_bar_msg)
            drawn_curves = self.draw_point_paths(detected_level_curves, self.x_min, self.x_max, self.y_min, self.y_max)

            self.pixmap.loadFromData(drawn_curves.getvalue(), "PNG")
            scaled = self.pixmap.scaled(1000, 600,
                                        Qt.AspectRatioMode.KeepAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation)

            ui.plottedResultsLabel.setPixmap(scaled)
            ui.plottedResultsLabel.setFixedSize(scaled.size())
            ui.statusBar.showMessage(status_bar_msg + "Done.")
            detected_level_curves.clear()

        except ExpressionError as exc:
            ui.validationMessageLabel.setText(str(exc))
        except TypeError:
            ui.validationMessageLabel.setText("The proposed function or one of its operations is not supported.")
            ui.statusBar.clearMessage()
