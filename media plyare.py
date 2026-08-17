from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QListWidget, QLabel, QSlider, QCheckBox, QFileDialog, QHBoxLayout, QMessageBox, QLineEdit
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtMultimediaWidgets import QVideoWidget
from PyQt5.QtCore import QUrl, Qt
from PyQt5.QtGui import QPixmap, QIcon
import sys
import os
import random
import json

class MediaPlayer(QMainWindow):
    def __init__(self):
        super(MediaPlayer, self).__init__()

        # ایجاد ویجت‌ها
        self.video_widget = QVideoWidget()
        self.image_label = QLabel()
        self.player = QMediaPlayer(None, QMediaPlayer.VideoSurface)

        # تنظیم پلیر به ویدیو ویجت
        self.player.setVideoOutput(self.video_widget)

        # دکمه‌ها با آیکون
        self.play_button = self.create_button("play.png")
        self.pause_button = self.create_button("pause.png")
        self.stop_button = self.create_button("stop.png")
        self.next_button = self.create_button("next.png")
        self.previous_button = self.create_button("previous.png")
        self.add_button = self.create_button("add.png")
        self.remove_button = self.create_button("remove.png")
        self.repeat_checkbox = QCheckBox("repit.png")
        self.shuffle_checkbox = QCheckBox("random.png")
        self.fullscreen_button = self.create_button("fullscreen.png")
        self.save_playlist_button = self.create_button("save.png")
        self.load_playlist_button = self.create_button("load.png")
        self.subtitles_button = self.create_button("subtitles.png")
        self.search_box = QLineEdit()

        # لیست پخش
        self.playlist = QListWidget()
        self.current_media_label = QLabel("Current Media: None")

        # نوار پیشرفت
        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.setRange(0, 0)
        self.position_slider.sliderMoved.connect(self.set_position)

        # اسلایدر برای حجم صدا
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setValue(50)
        self.player.setVolume(50)

        # اتصال دکمه‌ها به توابع
        self.play_button.clicked.connect(self.play_media)
        self.pause_button.clicked.connect(self.pause_media)
        self.stop_button.clicked.connect(self.stop_media)
        self.next_button.clicked.connect(self.next_media)
        self.previous_button.clicked.connect(self.previous_media)
        self.add_button.clicked.connect(self.add_media)
        self.remove_button.clicked.connect(self.remove_media)
        self.volume_slider.valueChanged.connect(self.set_volume)
        self.fullscreen_button.clicked.connect(self.toggle_fullscreen)
        self.save_playlist_button.clicked.connect(self.save_playlist)
        self.load_playlist_button.clicked.connect(self.load_playlist)
        self.subtitles_button.clicked.connect(self.load_subtitles)
        self.search_box.textChanged.connect(self.search_media)

        # تنظیم لایه بندی
        control_layout = QHBoxLayout()
        control_layout.addWidget(self.play_button)
        control_layout.addWidget(self.pause_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.previous_button)
        control_layout.addWidget(self.next_button)
        control_layout.addWidget(self.add_button)
        control_layout.addWidget(self.remove_button)
        control_layout.addWidget(self.repeat_checkbox)
        control_layout.addWidget(self.shuffle_checkbox)
        control_layout.addWidget(self.fullscreen_button)
        control_layout.addWidget(self.save_playlist_button)
        control_layout.addWidget(self.load_playlist_button)
        control_layout.addWidget(self.subtitles_button)

        layout = QVBoxLayout()
        layout.addWidget(self.video_widget)
        layout.addWidget(self.image_label)
        layout.addWidget(self.current_media_label)
        layout.addWidget(self.position_slider)
        layout.addWidget(self.search_box)
        layout.addLayout(control_layout)
        layout.addWidget(self.volume_slider)
        layout.addWidget(self.playlist)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.media_list = []
        self.current_index = -1

        self.player.stateChanged.connect(self.media_state_changed)
        self.player.positionChanged.connect(self.update_position)
        self.player.durationChanged.connect(self.update_duration)

        # بارگذاری تنظیمات کاربر
        self.load_settings()

        # تنظیمات ظاهری
        self.setStyle()

    def create_button(self, icon_path):
        button = QPushButton(QIcon(icon_path), "")
        button.setFixedSize(50, 50)
        button.setStyleSheet("border: none;")  # Remove border for a cleaner look
        return button

    def setStyle(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #3e1a47;  /* Dark purple background */
            }
            QPushButton {
                background-color: #6a0dad;  /* Purple background */
                border-radius: 15px; /* Rounded corners */
                color: white;
                padding: 10px;
                font-weight: bold;
                transition: background-color 0.3s; /* Smooth transition */
            }
            QPushButton:hover {
                background-color: #9b59b6;  /* Lighter purple on hover */
            }
            QSlider {
                background-color: #5e4b8c;
                height: 10px;
            }
            QSlider::groove:horizontal {
                background: #5e4b8c;
            }
            QSlider::handle:horizontal {
                background: #9b59b6;
                border-radius: 5px;
                width: 15px;
            }
            QLabel {
                color: white;
                font-size: 16px;
                font-family: Arial, sans-serif;  /* Modern font */
            }
            QLineEdit {
                background-color: #5e4b8c;
                color: white;
                padding: 5px;
                border-radius: 5px;
            }
            QListWidget {
                background-color: #5e4b8c;
                color: white;
            }
        """)

    def load_settings(self):
        if os.path.exists('settings.json'):
            with open('settings.json', 'r') as file:
                settings = json.load(file)
                self.volume_slider.setValue(settings.get('volume', 50))
                self.repeat_checkbox.setChecked(settings.get('repeat', False))
                self.shuffle_checkbox.setChecked(settings.get('shuffle', False))

    def save_settings(self):
        settings = {
            'volume': self.volume_slider.value(),
            'repeat': self.repeat_checkbox.isChecked(),
            'shuffle': self.shuffle_checkbox.isChecked()
        }
        with open('settings.json', 'w') as file:
            json.dump(settings, file)

    def play_media(self):
        if self.playlist.count() == 0:
            return

        if self.shuffle_checkbox.isChecked():
            self.current_index = random.randint(0, self.playlist.count() - 1)
        else:
            self.current_index = self.playlist.currentRow()

        media_path = self.media_list[self.current_index]
        self.current_media_label.setText(f"Current Media: {os.path.basename(media_path)}")

        if media_path.endswith(('.mp4', '.avi', '.mov', '.mkv')):
            self.video_widget.show()
            self.image_label.hide()
            url = QUrl.fromLocalFile(media_path)
            content = QMediaContent(url)
            self.player.setMedia(content)
            self.player.play()
        elif media_path.endswith(('.jpg', '.jpeg', '.png', '.gif')):
            self.video_widget.hide()
            self.image_label.show()
            self.image_label.setPixmap(QPixmap(media_path))

    def pause_media(self):
        self.player.pause()

    def stop_media(self):
        self.player.stop()
        self.video_widget.hide()
        self.image_label.hide()
        self.current_media_label.setText("Current Media: None")
        self.position_slider.setValue(0)

    def next_media(self):
        if self.playlist.count() == 0:
            return

        if self.shuffle_checkbox.isChecked():
            self.current_index = random.randint(0, self.playlist.count() - 1)
        else:
            self.current_index = (self.current_index + 1) % self.playlist.count()

        self.playlist.setCurrentRow(self.current_index)
        self.play_media()

    def previous_media(self):
        if self.playlist.count() == 0:
            return

        if self.shuffle_checkbox.isChecked():
            self.current_index = random.randint(0, self.playlist.count() - 1)
        else:
            self.current_index = (self.current_index - 1) % self.playlist.count()

        self.playlist.setCurrentRow(self.current_index)
        self.play_media()

    def add_media(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Add Media", "", "Media Files (*.mp3 *.mp4 *.avi *.mkv *.jpg *.jpeg *.png *.gif)")
        for file in files:
            self.media_list.append(file)
            self.playlist.addItem(os.path.basename(file))

    def remove_media(self):
        if self.playlist.currentRow() >= 0:
            self.media_list.pop(self.playlist.currentRow())
            self.playlist.takeItem(self.playlist.currentRow())
            self.current_media_label.setText("Current Media: None")

    def set_volume(self, value):
        self.player.setVolume(value)
        self.save_settings()  # Save settings after volume change

    def media_state_changed(self, state):
        if state == QMediaPlayer.Stopped:
            if self.repeat_checkbox.isChecked():
                self.play_media()
            else:
                self.current_media_label.setText("Current Media: None")

    def update_position(self, position):
        self.position_slider.setValue(position)

    def update_duration(self, duration):
        self.position_slider.setRange(0, duration)

    def set_position(self, position):
        self.player.setPosition(position)

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def load_subtitles(self):
        subtitle_file, _ = QFileDialog.getOpenFileName(self, "Load Subtitles", "", "Subtitles Files (*.srt *.ass);;All Files (*)")
        if subtitle_file:
            QMessageBox.information(self, "Subtitles Loaded", f"Subtitles loaded from {subtitle_file}")

    def save_playlist(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(self, "Save Playlist", "", "Playlist Files (*.m3u);;All Files (*)", options=options)
        if file_name:
            with open(file_name, 'w') as file:
                for media in self.media_list:
                    file.write(media + '\n')

    def load_playlist(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "Load Playlist", "", "Playlist Files (*.m3u);;All Files (*)", options=options)
        if file_name:
            with open(file_name, 'r') as file:
                self.media_list = [line.strip() for line in file.readlines()]
                self.playlist.clear()
                for media in self.media_list:
                    self.playlist.addItem(os.path.basename(media))

    def search_media(self):
        query = self.search_box.text().lower()
        self.playlist.clear()
        for media in self.media_list:
            if query in os.path.basename(media).lower():
                self.playlist.addItem(os.path.basename(media))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MediaPlayer()
    window.setWindowTitle("Multimedia Player")
    window.resize(800, 600)
    window.show()
    sys.exit(app.exec_())