import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QComboBox,
                             QSpinBox, QFileDialog, QColorDialog)
from pyvistaqt import QtInteractor
import pyvista as pv

# Import from our package
from neurospark.parser import load_morphology
from neurospark.sampler import sample_neuron
from neurospark.utils import generate_mock_neuron

class NeurosparkViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Neurospark 3D Interactive Viewer")
        self.resize(1000, 800)

        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QHBoxLayout(self.central_widget)

        # Left panel (controls)
        self.control_panel = QWidget()
        self.control_layout = QVBoxLayout(self.control_panel)
        self.control_panel.setFixedWidth(250)

        # Right panel (pyvista QtInteractor)
        self.plotter = QtInteractor(self)

        self.layout.addWidget(self.control_panel)
        self.layout.addWidget(self.plotter.interactor)

        # State
        self.morph_data = None
        self.current_color = "aqua"

        self._setup_ui()
        self._setup_plotter()

    def _setup_ui(self):
        # Load File button
        self.btn_load = QPushButton("Load Morphology (.swc / .asc)")
        self.btn_load.clicked.connect(self.load_file)
        self.control_layout.addWidget(self.btn_load)

        # Generate Mock Neuron button
        self.btn_mock = QPushButton("Generate Mock Neuron")
        self.btn_mock.clicked.connect(self.generate_mock)
        self.control_layout.addWidget(self.btn_mock)

        # Sampling Strategy
        self.control_layout.addWidget(QLabel("Sampling Strategy:"))
        self.combo_strategy = QComboBox()
        self.combo_strategy.addItems(["uniform", "distance", "branch_point_focus"])
        self.control_layout.addWidget(self.combo_strategy)

        # Resolution
        self.control_layout.addWidget(QLabel("Resolution:"))
        self.spin_resolution = QSpinBox()
        self.spin_resolution.setMinimum(2)
        self.spin_resolution.setMaximum(1000)
        self.spin_resolution.setValue(10)
        self.control_layout.addWidget(self.spin_resolution)

        # Color picker
        self.btn_color = QPushButton("Choose Color")
        self.btn_color.clicked.connect(self.choose_color)
        self.control_layout.addWidget(self.btn_color)

        # Update Plot button
        self.btn_update = QPushButton("Update Visualization")
        self.btn_update.clicked.connect(self.update_plot)
        self.control_layout.addWidget(self.btn_update)

        self.control_layout.addStretch()

    def _setup_plotter(self):
        self.plotter.add_axes()
        self.plotter.set_background('white')

    def load_file(self):
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Morphology File", "",
            "Morphology Files (*.swc *.asc);;All Files (*)", options=options)

        if file_path:
            try:
                self.morph_data = load_morphology(file_path)
                self.update_plot()
            except Exception as e:
                print(f"Error loading file: {e}")

    def generate_mock(self):
        self.morph_data = generate_mock_neuron(branches=5, points_per_branch=30, noise=0.15)
        self.update_plot()

    def choose_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.current_color = color.name()
            self.btn_color.setStyleSheet(f"background-color: {self.current_color}")
            if self.morph_data is not None:
                self.update_plot()

    def update_plot(self):
        if self.morph_data is None:
            return

        strategy = self.combo_strategy.currentText()
        resolution = self.spin_resolution.value()

        try:
            sampled_points = sample_neuron(self.morph_data, strategy=strategy, resolution=resolution)

            self.plotter.clear()
            self.plotter.add_axes()
            cloud = pv.PolyData(sampled_points)
            self.plotter.add_points(cloud, color=self.current_color, point_size=8, render_points_as_spheres=True)
            self.plotter.reset_camera()
        except Exception as e:
            print(f"Error updating plot: {e}")

    def closeEvent(self, event):
        self.plotter.close()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    viewer = NeurosparkViewer()
    viewer.show()
    sys.exit(app.exec_())
