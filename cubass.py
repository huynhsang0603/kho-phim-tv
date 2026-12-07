import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import json
import os
import numpy as np
import librosa
import scipy.signal as signal

# Danh sách gợi ý nhanh các plugin Waves V14 & FabFilter và Valhalla DSP
SUGGESTED_PLUGINS = [
    # Waves V14
    "Waves NS1", "Clarity Vx", "Silk Vocal", "Vocal Rider",
    "CLA Vocals", "Waves C4", "Waves L3-LL Ultramaximizer",

    "Scheps Omni Channel 2", "CLA-76", "CLA-2A", "R-Vox",
    "R-Comp", "Waves F6", "Waves REQ 6", "Waves Sibilance",
    "Waves DeEsser", "H-Delay", "Space Rider", "R-Verb", "H-Reverb", "Waves L2",
    # FabFilter
    "FabFilter Pro-Q 4", "FabFilter Pro-Q 3", "FabFilter Pro-C 3", "FabFilter Pro-C 2",
    "FabFilter Pro-MB", "FabFilter Pro-DS", "FabFilter Pro-G",
    "FabFilter Timeless 3", "FabFilter Pro-R 2", "FabFilter Saturn 2", "FabFilter Pro-L 2",
    # Valhalla DSP
    "Valhalla VintageVerb", "Valhalla Room", "Valhalla Delay", "Valhalla Plate", "Valhalla Supermassive", "Valhalla Shimmer"
]

class VocalAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Trợ Lý Phân Tích Giọng Hát & Tinh Chỉnh Plugin Cubase (Waves V14 / FabFilter / Valhalla DSP)")
        self.root.geometry("950x720")
        self.root.configure(bg="#1e1e2e")

        self.vocal_path = tk.StringVar()
        self.beat_path = tk.StringVar()
        self.genre_var = tk.StringVar(value="Ballad")
        self.plugin_list = [
            "Waves NS1", "FabFilter Pro-Q 4", "CLA-76", "CLA-2A",
            "FabFilter Pro-DS", "FabFilter Pro-R 2", "H-Delay"
        ]

        self.setup_styles()
        self.build_ui()
        self.refresh_plugin_listbox()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#1e1e2e")
        style.configure("TLabel", background="#1e1e2e", foreground="#cdd6f4", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 13, "bold"), foreground="#89b4fa")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
        style.configure("Accent.TButton", background="#89b4fa", foreground="#11111b", font=("Segoe UI", 11, "bold"))

    def build_ui(self):
        main_frame = ttk.Frame(self.root, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        ttk.Label(main_frame, text="PHÂN TÍCH GIỌNG HÁT & GỢI Ý THÔNG SỐ WAVES V14 / FABFILTER / VALHALLA DSP", style="Header.TLabel").pack(anchor="w", pady=(0, 10))

        # --- KHUNG CHỌN FILE ---
        file_frame = ttk.Frame(main_frame)
        file_frame.pack(fill=tk.X, pady=5)

        # File 1: Vocal
        ttk.Label(file_frame, text="1. Giọng hát thô đã lọc ồn (Bắt buộc .wav):").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(file_frame, textvariable=self.vocal_path, width=55).grid(row=0, column=1, padx=8)
        ttk.Button(file_frame, text="Chọn Vocal...", command=self.browse_vocal).grid(row=0, column=2)

        # File 2: Beat
        ttk.Label(file_frame, text="2. Nhạc nền / Beat (Tùy chọn - Tăng độ chuẩn):").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Entry(file_frame, textvariable=self.beat_path, width=55).grid(row=1, column=1, padx=8)
        ttk.Button(file_frame, text="Chọn Beat...", command=self.browse_beat).grid(row=1, column=2)

        # Thể loại nhạc
        ttk.Label(file_frame, text="3. Thể loại bài hát:").grid(row=2, column=0, sticky="w", pady=3)
        genre_cb = ttk.Combobox(file_frame, textvariable=self.genre_var, values=["Ballad", "Pop/R&B", "Rap/Hip-hop", "Bolero/Trữ tình"], state="readonly", width=25)
        genre_cb.grid(row=2, column=1, sticky="w", padx=8, pady=3)

        # --- KHUNG CHIA 2 CỘT: QUẢN LÝ PLUGIN & KẾT QUẢ ---
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # Cột trái: Danh sách Plugin
        left_frame = ttk.Frame(content_frame, width=320)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        ttk.Label(left_frame, text="Danh sách Plugin trên Project:", font=("Segoe UI", 10, "bold"), foreground="#a6e3a1").pack(anchor="w")

        add_frame = ttk.Frame(left_frame)
        add_frame.pack(fill=tk.X, pady=5)
        self.plugin_entry = ttk.Combobox(add_frame, values=SUGGESTED_PLUGINS, width=24)
        self.plugin_entry.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(add_frame, text="+ Thêm", command=self.add_plugin).pack(side=tk.LEFT)

        self.plugin_listbox = tk.Listbox(left_frame, bg="#313244", fg="#cdd6f4", selectbackground="#89b4fa", selectforeground="#11111b", font=("Segoe UI", 10), height=16, borderwidth=0)
        self.plugin_listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        btn_row1 = ttk.Frame(left_frame)
        btn_row1.pack(fill=tk.X, pady=2)
        ttk.Button(btn_row1, text="Xóa dòng chọn", command=self.remove_plugin).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 2))
        ttk.Button(btn_row1, text="Xóa tất cả", command=self.clear_plugins).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(2, 0))

        btn_row2 = ttk.Frame(left_frame)
        btn_row2.pack(fill=tk.X, pady=4)
        ttk.Button(btn_row2, text="Lưu Preset", command=self.save_preset).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 2))
        ttk.Button(btn_row2, text="Tải Preset", command=self.load_preset).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(2, 0))

        # Cột phải: Kết quả thông số
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        top_right = ttk.Frame(right_frame)
        top_right.pack(fill=tk.X)
        ttk.Label(top_right, text="Thông số gợi ý chi tiết:", font=("Segoe UI", 10, "bold"), foreground="#f9e2af").pack(side=tk.LEFT)
        ttk.Button(top_right, text="Copy Kết Quả", command=self.copy_result).pack(side=tk.RIGHT)

        self.result_text = tk.Text(right_frame, bg="#11111b", fg="#cdd6f4", font=("Consolas", 10), wrap=tk.WORD, padx=10, pady=10, borderwidth=0)
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=5)

        # Nút phân tích dưới cùng
        self.analyze_btn = ttk.Button(main_frame, text="PHÂN TÍCH ÂM THANH & XUẤT THÔNG SỐ", style="Accent.TButton", command=self.start_analysis)
        self.analyze_btn.pack(fill=tk.X, pady=(5, 0))

    # --- CÁC HÀM TIỆN ÍCH UI ---
    def browse_vocal(self):
        path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav *.mp3 *.flac")])
        if path:
            self.vocal_path.set(path)

    def browse_beat(self):
        path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav *.mp3 *.flac")])
        if path:
            self.beat_path.set(path)

    def add_plugin(self):
        name = self.plugin_entry.get().strip()
        if name:
            self.plugin_list.append(name)
            self.plugin_entry.set("")
            self.refresh_plugin_listbox()

    def remove_plugin(self):
        sel = self.plugin_listbox.curselection()
        if sel:
            del self.plugin_list[sel[0]]
            self.refresh_plugin_listbox()

    def clear_plugins(self):
        self.plugin_list.clear()
        self.refresh_plugin_listbox()

    def refresh_plugin_listbox(self):
        self.plugin_listbox.delete(0, tk.END)
        for idx, p in enumerate(self.plugin_list, 1):
            self.plugin_listbox.insert(tk.END, f"{idx}. {p}")

    def save_preset(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON Preset", "*.json")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"genre": self.genre_var.get(), "plugins": self.plugin_list}, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Thành công", "Đã lưu danh sách Plugin thành Preset!")

    def load_preset(self):
        path = filedialog.askopenfilename(filetypes=[("JSON Preset", "*.json")])
        if path:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.genre_var.set(data.get("genre", "Ballad"))
                self.plugin_list = data.get("plugins", [])
                self.refresh_plugin_listbox()

    def copy_result(self):
        content = self.result_text.get("1.0", tk.END).strip()
        if content:
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            messagebox.showinfo("Đã Copy", "Đã copy toàn bộ thông số vào bộ nhớ tạm!")

    # --- LUỒNG PHÂN TÍCH ÂM THANH ---
    def start_analysis(self):
        if not self.vocal_path.get() or not os.path.exists(self.vocal_path.get()):
            messagebox.showerror("Thiếu file", "Vui lòng chọn file Giọng hát thô (Vocal) hợp lệ!")
            return
        if not self.plugin_list:
            messagebox.showwarning("Chưa có plugin", "Vui lòng thêm ít nhất 1 plugin vào danh sách!")
            return

        self.analyze_btn.config(state=tk.DISABLED, text="ĐANG PHÂN TÍCH ÂM THANH (VUI LÒNG ĐỢI)...")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, "Đang quét phổ tần, đo độ động và tính toán thông số...\n")

        threading.Thread(target=self.run_analysis, daemon=True).start()

    def load_middle_segment(self, file_path, max_sec=60):
        duration = librosa.get_duration(path=file_path)
        offset = max(0.0, (duration - max_sec) / 2.0) if duration > max_sec else 0.0
        y, sr = librosa.load(file_path, sr=44100, mono=True, offset=offset, duration=max_sec)
        return y, sr

    def run_analysis(self):
        try:
            y_voc, sr = self.load_middle_segment(self.vocal_path.get(), 60)
            y_voc_trimmed, _ = librosa.effects.trim(y_voc, top_db=35)
            if len(y_voc_trimmed) < sr:
                y_voc_trimmed = y_voc

            # Đo mức ồn nền
            rms_frames = librosa.feature.rms(y=y_voc, frame_length=2048, hop_length=1024)[0]
            noise_floor_db = 20 * np.log10(np.percentile(rms_frames, 10) + 1e-9)
            ns1_fade = round(max(8, min(45, (noise_floor_db - rms_db) / 3)), 1)
            clarity_pct = max(10, min(50, (rms_db - noise_floor_db)))
            gate_thresh_db = round(noise_floor_db + 4.5, 1)

            # Đo cao độ f0 -> tính low_cut và body_freq
            f0, voiced_flag, _ = librosa.pyin(y_voc_trimmed, fmin=70, fmax=500, sr=sr)
            valid_f0 = f0[~np.isnan(f0)]
            median_f0 = float(np.median(valid_f0)) if len(valid_f0) > 0 else 140.0
            low_cut_freq = int(round(0.72 * median_f0))
            body_freq = int(round(1.35 * median_f0))

            # Đo năng lượng trầm để tính mức tăng body_gain
            S_voc = np.abs(librosa.stft(y_voc_trimmed, n_fft=4096))
            freqs = librosa.fft_frequencies(sr=sr, n_fft=4096)
            bass_mask = (freqs >= 20) & (freqs <= 150)
            bass_energy = np.mean(S_voc[bass_mask], axis=0)

            # Tính body_gain dựa trên năng lượng trầm
            if len(bass_energy) > 0:
                bass_db = 20 * np.log10(np.mean(bass_energy) + 1e-9)
                body_gain = max(0.0, min(3.0, (bass_db - noise_floor_db)))
            else:
                body_gain = 0.0

            # Quét phổ tần FFT tìm 2 đỉnh ù mud1, mud2
            mud_mask = (freqs >= 180) & (freqs <= 420)
            mud_freqs = freqs[mud_mask]
            mud_vals = np.mean(S_voc[mud_mask], axis=0)

            # Tìm 2 đỉnh ù có độ nhô cao nhất
            peaks_idx, _ = signal.find_peaks(mud_vals, distance=8)
            if len(peaks_idx) >= 2:
                top2 = peaks_idx[np.argsort(mud_vals[peaks_idx])[-2:]]
                mud1_freq = int(round(mud_freqs[top2[0]]))
                mud2_freq = int(round(mud_freqs[top2[1]]))
            elif len(peaks_idx) == 1:
                mud1_freq = int(round(mud_freqs[peaks_idx[0]]))
                mud2_freq = 340
            else:
                mud1_freq, mud2_freq = 260, 380

            # Tính mức cắt động mud_gain và độ rộng mud_q
            mud_prominence = signal.peak_prominence(mud_vals[peaks_idx], peaks_idx)[0]
            mud_mean_val = np.mean(mud_vals)
            mud1_gain = round(max(-6.0, min(-1.0, (mud_prominence / mud_mean_val) * -3)), 2)
            mud2_gain = round(max(-6.0, min(-1.0, (mud_prominence / mud_mean_val) * -4)), 2)
            mud_q = max(2.5, min(5.5, (mud_prominence / mud_mean_val) + 3))

            # Quét vùng gắt 2500-4200Hz tìm đỉnh harsh_freq
            harsh_mask = (freqs >= 2500) & (freqs <= 4200)
            harsh_vals = np.mean(S_voc[harsh_mask], axis=0)

            # Tìm đỉnh có độ nhô cao nhất trong vùng gắt
            peaks_idx, _ = signal.find_peaks(harsh_vals, distance=8)
            if len(peaks_idx) > 0:
                harsh_freq = int(round(freqs[peaks_idx[np.argmax(harsh_vals[peaks_idx])]]))
            else:
                harsh_freq = 3200

            # Tính mức cắt động harsh_gain
            harsh_prominence = signal.peak_prominence(harsh_vals[peaks_idx], peaks_idx)[0]
            harsh_mean_val = np.mean(harsh_vals)
            harsh_gain = round(max(-4.5, min(-0.5, (harsh_prominence / harsh_mean_val) * -2)), 2)

            # Quét vùng sáng 9000-14000Hz tính mức tăng air_boost
            air_mask = (freqs >= 9000) & (freqs <= 14000)
            air_vals = np.mean(S_voc[air_mask], axis=0)

            # Tính mức tăng air_boost dựa trên năng lượng trong vùng sáng
            if len(air_vals) > 0:
                air_db = 20 * np.log10(np.mean(air_vals) + 1e-9)
                air_boost = max(0.5, min(4.5, (air_db - rms_db)))
            else:
                air_boost = 0.0

            # Quét vùng âm gió 5500-8500Hz tìm deess_freq
            sib_mask = (freqs >= 5500) & (freqs <= 8500)
            sib_vals = np.mean(S_voc[sib_mask], axis=0)

            # Tìm đỉnh có độ nhô cao nhất trong vùng âm gió
            peaks_idx, _ = signal.find_peaks(sib_vals, distance=8)
            if len(peaks_idx) > 0:
                deess_freq = int(round(freqs[peaks_idx[np.argmax(sib_vals[peaks_idx])]]))
            else:
                deess_freq = 7000

            # Tính ngưỡng deess_thresh và lực giảm deess_range
            sib_prominence = signal.peak_prominence(sib_vals[peaks_idx], peaks_idx)[0]
            sib_mean_val = np.mean(sib_vals)
            deess_thresh_db = round(max(-8.0, min(-2.5, (sib_prominence / sib_mean_val) * -4)), 1)

            # Đo độ động crest_factor và tốc độ chuyển biến onset_strength
            peak_amp = np.max(np.abs(y_voc_trimmed)) + 1e-9
            rms_amp = np.sqrt(np.mean(y_voc_trimmed**2)) + 1e-9
            peak_db = 20 * np.log10(peak_amp)
            rms_db = 20 * np.log10(rms_amp)
            crest_factor = round(max(1.0, min(35.0, (peak_db - rms_db))), 1)

            onset_env = librosa.onset.onset_strength(y=y_voc_trimmed, sr=sr)
            attack_ms = int(round(librosa.time_to_samples(np.argmax(onset_env) / sr, sr) * 1000))
            release_ms = int(round(librosa.time_to_samples((len(onset_env) - np.argmax(onset_env[::-1])) / sr, sr) * 1000))

            # Tính comp_ratio và comp_thresh
            comp_ratio = round(max(3.0, min(6.0, crest_factor / 3.8)), 2)
            comp_thresh_db = round(rms_db - (comp_ratio * 4), 1)

            # Đếm số lượng plugin nén trong danh sách
            compressors = [p for p in self.plugin_list if "Comp" in p or "Rider" in p]
            serial_factor = 0.65 if len(compressors) >= 2 else 1.0

            cla76_input_db = round(max(18, min(34, (rms_db - noise_floor_db * serial_factor))), 1)
            cla2a_pr = round(max(28, min(72, ((peak_db - rms_db) / 5 + 28) * serial_factor)), 1)

            # Đo khoảng nghỉ giữa các câu hát
            intervals = librosa.effects.split(y_voc_trimmed, top_db=30)
            if len(intervals) > 1:
                pause_times = [intervals[i+1][0] - intervals[i][1] for i in range(len(intervals)-1)]
                rev_decay_sec = round(max(1.5, min(4.0, np.mean(pause_times) / sr)), 2)
                feedback_pct = round(min(95.0, max(50.0, (rev_decay_sec * 30))), 1)
            else:
                rev_decay_sec = 2.0
                feedback_pct = 75.0

            # Đọc file Beat (nếu có)
            has_beat = False
            bpm = 120
            beat_mask_freq = 280
            gain_offset_db = 0.0

            if self.beat_path.get() and os.path.exists(self.beat_path.get()):
                has_beat = True
                y_beat, _ = self.load_middle_segment(self.beat_path.get(), 60)
                tempo, _ = librosa.beat.beat_track(y=y_beat, sr=sr)
                bpm_val = float(tempo[0]) if isinstance(tempo, (np.ndarray, list)) else float(tempo)
                bpm = int(round(bpm_val))
                if bpm < 65:
                    bpm *= 2
                beat_rms_db = 20 * np.log10(np.sqrt(np.mean(y_beat**2)) + 1e-9)
                gain_offset_db = round(max(-4.0, min(8.0, (beat_rms_db - rms_db) + 2.0)), 1)

                S_beat = np.abs(librosa.stft(y_beat, n_fft=4096))
                beat_mask_freqs = freqs[(freqs >= 200) & (freqs <= 600)]
                beat_vals = np.mean(S_beat[(freqs >= 200) & (freqs <= 600)], axis=1)
                if len(beat_vals) > 0:
                    beat_mask_freq = int(round(freqs[np.argmax(beat_vals)]))

            # Tính thông số theo thể loại
            genre = self.genre_var.get()
            if genre == "Ballad":
                rev_decay, rev_mix, delay_note = 2.4, 22, "1/4"
            elif genre == "Bolero/Trữ tình":
                rev_decay, rev_mix, delay_note = 2.8, 26, "1/4"
            elif genre == "Rap/Hip-hop":
                rev_decay, rev_mix, delay_note = 1.1, 12, "1/8"
            else:  # Pop/R&B
                rev_decay, rev_mix, delay_note = 1.7, 18, "1/8"

            quarter_ms = int(round(60000 / bpm))
            eighth_ms = int(round(quarter_ms / 2))
            predelay_ms = int(np.clip(quarter_ms / 16, 15, 45))

            metrics = {
                "genre": genre,
                "noise_floor_db": noise_floor_db,
                "ns1_fade": ns1_fade,
                "clarity_pct": clarity_pct,
                "gate_thresh_db": gate_thresh_db,
                "peak_db": peak_db,
                "rms_db": rms_db,
                "crest_factor": crest_factor,
                "f0": int(round(median_f0)),
                "low_cut_freq": low_cut_freq,
                "body_freq": body_freq,
                "body_gain": round(body_gain, 1),
                "mud1_freq": mud1_freq,
                "mud2_freq": mud2_freq,
                "mud1_gain": mud1_gain,
                "mud2_gain": mud2_gain,
                "mud_q": mud_q,
                "harsh_freq": harsh_freq,
                "harsh_gain": harsh_gain,
                "air_boost": air_boost,
                "deess_freq": deess_freq,
                "deess_thresh_db": deess_thresh_db,
                "has_beat": has_beat,
                "bpm": bpm,
                "gain_offset_db": gain_offset_db,
                "rev_decay_sec": rev_decay_sec,
                "feedback_pct": feedback_pct,
                "predelay_ms": predelay_ms,
                "quarter_ms": quarter_ms,
                "eighth_ms": eighth_ms,
                "delay_note": delay_note,
                "comp_ratio": comp_ratio,
                "comp_thresh_db": comp_thresh_db,
                "cla76_input_db": cla76_input_db,
                "cla2a_pr": cla2a_pr,
                "beat_mask_freq": beat_mask_freq
            }

            report = self.generate_report(metrics)
            self.root.after(0, self.display_result, report)

        except Exception as e:
            self.root.after(0, self.display_error, str(e))
