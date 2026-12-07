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

            # Đo Peak, RMS & Crest Factor của Vocal
            peak_amp = np.max(np.abs(y_voc_trimmed)) + 1e-9
            rms_amp = np.sqrt(np.mean(y_voc_trimmed**2)) + 1e-9
            peak_db = 20 * np.log10(peak_amp)
            rms_db = 20 * np.log10(rms_amp)
            crest_factor = peak_db - rms_db

            # Tìm Tần số cơ bản (F0) để đặt Low-Cut
            f0, voiced_flag, _ = librosa.pyin(y_voc_trimmed, fmin=70, fmax=500, sr=sr)
            valid_f0 = f0[~np.isnan(f0)]
            median_f0 = float(np.median(valid_f0)) if len(valid_f0) > 0 else 140.0
            low_cut_freq = int(np.clip(median_f0 * 0.72, 70, 125))

            # Phân tích phổ tần FFT của Vocal
            S_voc = np.abs(librosa.stft(y_voc_trimmed, n_fft=4096))
            freqs = librosa.fft_frequencies(sr=sr, n_fft=4096)
            mean_spec = np.mean(S_voc, axis=1)

            # Đo mức ồn nền thực tế (Noise Floor)
            noise_floor_db = 20 * np.log10(np.percentile(librosa.feature.rms(y=y_voc_trimmed)[0], 10) + 1e-9)

            # Tính các thông số cho NS1, Clarity Vx & Gate
            ns1_fade = int(np.clip((noise_floor_db + 75) * 1.1, 8, 45))
            clarity_pct = int(np.clip((noise_floor_db + 75) * 1.4, 10, 50))
            gate_thresh = round(noise_floor_db + 4.5, 1)

            # Tính động tần số và EQ
            body_freq = int(round(median_f0 * 1.35))

            mud_mask = (freqs >= 180) & (freqs <= 420)
            mud_freqs = freqs[mud_mask]
            mud_vals = mean_spec[mud_mask]

            mud_mean = np.mean(mud_vals)
            peaks_idx, _ = signal.find_peaks(mud_vals, distance=8)

            mud1_gain, mud2_gain = None, None
            if len(peaks_idx) >= 2:
                top2 = peaks_idx[np.argsort(mud_vals[peaks_idx])[-2:]]
                mud1_freq = int(mud_freqs[top2[0]])
                mud2_freq = int(mud_freqs[top2[1]])

                prominence_db_mud1 = 20 * np.log10(mean_spec[mud1_freq] / mud_mean)
                prominence_db_mud2 = 20 * np.log10(mean_spec[mud2_freq] / mud_mean)

                mud1_gain = -round(np.clip(prominence_db_mud1 * 0.6, 1.0, 6.0), 1)
                mud2_gain = -round(np.clip(prominence_db_mud2 * 0.6, 1.0, 6.0), 1)

                mud_q_mud1 = round(3 + (prominence_db_mud1 / 5), 1)
                mud_q_mud2 = round(3 + (prominence_db_mud2 / 5), 1)
            elif len(peaks_idx) == 1:
                mud1_freq = int(mud_freqs[peaks_idx[0]])
                mud2_freq = 320

                prominence_db_mud1 = 20 * np.log10(mean_spec[mud1_freq] / mud_mean)

                mud1_gain = -round(np.clip(prominence_db_mud1 * 0.6, 1.0, 6.0), 1)
                mud_q_mud1 = round(3 + (prominence_db_mud1 / 5), 1)

            harsh_mask = (freqs >= 2500) & (freqs <= 4200)
            harsh_freqs = freqs[harsh_mask]
            harsh_vals = mean_spec[harsh_mask]

            if len(harsh_vals) > 0:
                max_harsh_val = np.max(harsh_vals)
                avg_mid_val = np.mean(mean_spec[(freqs >= 500) & (freqs <= 2000)])
                harsh_prominence_db = 20 * np.log10(max_harsh_val / avg_mid_val)

                harsh_gain = -round(np.clip(harsh_prominence_db, 0.5, 4.5), 1)
            else:
                harsh_gain = -3

            air_mask = (freqs >= 9000) & (freqs <= 14000)
            air_vals = mean_spec[air_mask]

            if len(air_vals) > 0:
                avg_air_val = np.mean(air_vals)
                avg_mid_val = np.mean(mean_spec[(freqs >= 500) & (freqs <= 2000)])
                air_ratio = avg_air_val / avg_mid_val

                air_boost = round(np.clip((1 - air_ratio) * 4.5, 0.5, 4.5), 1)
            else:
                air_boost = 1

            # Tính động Reverb & Delay
            silence_intervals = librosa.effects.split(y_voc_trimmed, top_db=35)
            if len(silence_intervals) > 1:
                avg_silence_duration = np.mean([silence_intervals[i+1][0] - silence_intervals[i][1] for i in range(len(silence_intervals)-1)])
                rev_decay = round(avg_silence_duration / sr, 2)
            else:
                rev_decay = 2.4

            feedback_pct = round(np.clip((rev_decay * 35), 0, 100))

            # Tính các thông số cho Compressor
            onset_env = librosa.onset.onset_strength(y=y_voc_trimmed, sr=sr)
            attack_ms = int(round(2 + (np.mean(onset_env) / 1000), 1))
            release_ms = int(round(40 + (np.mean(onset_env) * 3.5), 1))

            comp_count = len([p for p in self.plugin_list if "comp" in p.lower()])
            serial_factor = 0.65 if comp_count >= 2 else 1.0

            cla76_input = round(np.clip((rms_db + (crest_factor * serial_factor)), 18, 34), 1)
            cla2a_pr = int(round(np.clip((crest_factor * serial_factor), 28, 72)))

            comp_ratio = round(np.clip(crest_factor / 3.8, 2.0, 6.0), 1)

            # Tính các thông số cho DeEsser
            deess_mask = (freqs >= 5500) & (freqs <= 8500)
            deess_freqs = freqs[deess_mask]
            deess_vals = mean_spec[deess_mask]

            if len(deess_vals) > 0:
                max_deess_val = np.max(deess_vals)
                avg_mid_val = np.mean(mean_spec[(freqs >= 500) & (freqs <= 2000)])
                deess_prominence_db = 20 * np.log10(max_deess_val / avg_mid_val)

                deess_thresh = round(np.clip(deess_prominence_db, -8.0, -2.5), 1)
            else:
                deess_thresh = -6

            # Tính các thông số cho Reverb & Delay
            quarter_ms = int(round(60000 / bpm))
            eighth_ms = int(round(quarter_ms / 2))

            metrics = {
                "genre": self.genre_var.get(),
              
                "peak_db": round(peak_db, 1),
                "rms_db": round(rms_db, 1),
                "crest": round(crest_factor, 1),
                "f0": int(round(median_f0)),
                "low_cut": low_cut_freq,
                "mud1": mud1_freq if mud1_gain is not None else None,
                "mud2": mud2_freq if mud2_gain is not None else None,
                "body_freq": body_freq,
                "body_gain": round(np.clip((rms_db - noise_floor_db) * 0.5, 0.5, 3.0), 1),
                "harsh_freq": harsh_freqs[0] if len(harsh_vals) > 0 else None,
                "harsh_gain": harsh_gain,
                "air_boost": air_boost,
                "ns1_fade": ns1_fade,
                "clarity_pct": clarity_pct,
                "gate_thresh": gate_thresh,
                "attack_ms": attack_ms,
                "release_ms": release_ms,
                "comp_ratio": f"{comp_ratio}:1",
                "cla76_input": cla76_input,
                "cla2a_pr": cla2a_pr,
                "deess_freq": deess_freqs[0] if len(deess_vals) > 0 else None,
                "deess_thresh": deess_thresh,
                "rev_decay": rev_decay,
                "feedback_pct": feedback_pct,
                "quarter_ms": quarter_ms,
                "eighth_ms": eighth_ms
            }

            report = self.generate_report(metrics)
            self.root.after(0, self.display_result, report)

        except Exception as e:
            self.root.after(0, self.display_error, str(e))

    def generate_report(self, m):
        lines = []
        lines.append("=" * 68)
        lines.append("BÁO CÁO PHÂN TÍCH TÍN HIỆU ÂM THANH GỐC")
        lines.append("=" * 68)
        lines.append(f"• Tần số giọng cơ bản (Pitch F0) : ~{m['f0']} Hz ({'Giọng Trầm/Nam' if m['f0'] < 155 else 'Giọng Cao/Nữ'})")
        lines.append(f"• Mức âm lượng Vocal            : Peak = {m['peak_db']} dBFS | RMS = {m['rms_db']} dBFS")
        lines.append(f"• Độ động (Dynamic Range)       : {m['crest']} dB ({'Biên độ rộng, cần nén kỹ' if m['crest'] > 14 else 'Độ động vừa phải'})")

        lines.append("\n" + "=" * 68)
        lines.append("THÔNG SỐ CHI TIẾT CHO TỪNG PLUGIN TRÊN CUBASE")
        lines.append("=" * 68 + "\n")

        for idx, raw_name in enumerate(self.plugin_list, 1):
            p = raw_name.lower()
            lines.append(f"[{idx}] {raw_name.upper()}")
            
            # Nhóm Lọc Ồn
            if "ns1" in p:
                lines.append(f"    -> Fade: {m['ns1_fade']} (Nếu đã bật NS1 trước khi xuất file thì giữ nguyên thông số cũ)")
            elif "clarity" in p:
                lines.append(f"    -> Main Knob (Broad 1 & 2): {m['clarity_pct']}% (Khử ồn nền AI giữ nguyên chi tiết giọng)")
            elif "pro-g" in p or "gate" in p:
                lines.append(f"    -> Threshold: {round(m['rms_db'] - 3.5, 1)} dB | Range: -20 dB | Attack: {m['attack_ms']} ms | Release: {m['release_ms']} ms")

            # Nhóm EQ & Xử lý âm sắc
            elif "silk vocal" in p:
                low_val = 35 if m['f0'] < 150 else 25
                high_val = int(np.clip(m['air_boost'] * 12, 20, 50))
                lines.append(f"    -> HPF: {m['low_cut']} Hz | Low: {low_val} | Mid: 30 | High: {high_val}")
                lines.append(f"    -> Dynamics: {35 if m['crest'] > 14 else 25} | Mix: 100%")
            elif "pro-q" in p:
                mud_q = round(3 + (mud_prominence_db / 5), 1)
                lines.append(f"    -> Band 1 (Low Cut)   : Freq = {m['low_cut']} Hz | Slope = 24 dB/oct")
                if m['mud1'] is not None:
                    lines.append(f"    -> Band 2 (Cắt ù 1)   : Freq = {m['mud1']} Hz | Gain = {m['mud1_gain']} dB | Q = {mud_q} (Bell)")
                if m['mud2'] is not None:
                    lines.append(f"    -> Band 3 (Cắt ù 2)   : Freq = {m['mud2']} Hz | Gain = {m['mud2_gain']} dB | Q = {mud_q} (Bell)")
                if m['harsh_freq'] is not None:
                    lines.append(f"    -> Band 4 (Chói gắt): Freq = {m['harsh_freq']} Hz | Gain = {m['harsh_gain']} dB | Q = 3.5")
                lines.append(f"    -> Band 5 (Tăng sáng) : Freq = 10500 Hz | Gain = +{m['air_boost']} dB | Q = 0.7 (High Shelf)")
            elif "f6" in p:
                mud_q = round(3 + (mud_prominence_db / 5), 1)
                lines.append(f"    -> Band 1 (Low Cut)   : Freq = {m['low_cut']} Hz | Slope = 24 dB/oct")
                if m['mud1'] is not None:
                    lines.append(f"    -> Band 2 (Cắt ù 1)   : Freq = {m['mud1']} Hz | Gain = {m['mud1_gain']} dB | Q = {mud_q} (Bell)")
                if m['mud2'] is not None:
                    lines.append(f"    -> Band 3 (Cắt ù 2)   : Freq = {m['mud2']} Hz | Gain = {m['mud2_gain']} dB | Q = {mud_q} (Bell)")
                if m['harsh_freq'] is not None:
                    lines.append(f"    -> Band 4 (Chói gắt): Freq = {m['harsh_freq']} Hz | Gain = {m['harsh_gain']} dB | Q = 3.5")
                lines.append(f"    -> Band 5 (Tăng sáng) : Freq = 10500 Hz | Gain = +{m['air_boost']} dB | Q = 0.7 (High Shelf)")
            elif "scheps" in p:
                mud_q = round(3 + (mud_prominence_db / 5), 1)
                lines.append(f"    -> Band 1 (Low Cut)   : Freq = {m['low_cut']} Hz | Slope = 24 dB/oct")
                if m['mud1'] is not None:
                    lines.append(f"    -> Band 2 (Cắt ù 1)   : Freq = {m['mud1']} Hz | Gain = {m['mud1_gain']} dB | Q = {mud_q} (Bell)")
                if m['mud2'] is not None:
                    lines.append(f"    -> Band 3 (Cắt ù 2)   : Freq = {m['mud2']} Hz | Gain = {m['mud2_gain']} dB | Q = {mud_q} (Bell)")
                if m['harsh_freq'] is not None:
                    lines.append(f"    -> Band 4 (Chói gắt): Freq = {m['harsh_freq']} Hz | Gain = {m['harsh_gain']} dB | Q = 3.5")
                lines.append(f"    -> Band 5 (Tăng sáng) : Freq = 10500 Hz | Gain = +{m['air_boost']} dB | Q = 0.7 (High Shelf)")
            elif "cla vocal" in p:
                bass_db = 1.5 if m['f0'] > 160 else -1.0
                treble_db = round(np.clip(m['air_boost'] * 0.8, 1.0, 3.5), 1)
                rev_fader = -12.0 if m['genre'] in ["Ballad", "Bolero/Trữ tình"] else -18.0
                del_fader = -15.0 if m['genre'] in ["Ballad", "Bolero/Trữ tình"] else -22.0
                lines.append(f"    -> Bass: {bass_db} dB (Sub/Lower) | Treble: +{treble_db} dB (Roof) | Compress: -4.0 dB (Wall)")
                lines.append(f"    -> Reverb: {rev_fader} dB (Chamber) | Delay: {del_fader} dB (Eighth) | Pitch: Off")
            elif "c4" in p:
                mud_q = round(3 + (mud_prominence_db / 5), 1)
                lines.append(f"    -> Band 1 (Low < 130Hz)    : Thresh = {round(m['rms_db']-4,1)} dB | Range = -3.0 dB | Gain = 0.0 dB")
                if m['mud1'] is not None:
                    lines.append(f"    -> Band 2 (Mud 130-450Hz)  : Thresh = {round(m['rms_db']-3,1)} dB | Range = -3.5 dB | Gain = {m['mud1_gain']} dB")
                if m['harsh_freq'] is not None:
                    lines.append(f"    -> Band 4 (Air > 4.5kHz)   : Thresh = {m['deess_thresh']} dB | Range = -3.5 dB | Gain = +{round(m['air_boost']*0.5, 1)} dB")
            elif "l3" in p or "ultramaximizer" in p:
                lines.append(f"    -> Threshold: {round(m['peak_db'] - 2.5, 1)} dB | Out Ceiling: -1.0 dBFS | Release: 50 ms (ARC)")
                lines.append("    -> Profile: Basic / Vocal | Priority: Giữ nguyên ở dải Mid (1kHz - 4kHz) để giọng không bị bẹp")

            # Fallback
            else:
                lines.append("    -> Tham số không được hỗ trợ")

        return "\n".join(lines)

    def display_result(self, report):
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, report)
        self.analyze_btn.config(state=tk.NORMAL, text="PHÂN TÍCH ÂM THANH & XUẤT THÔNG SỐ")

    def display_error(self, error_message):
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, f"Lỗi: {error_message}")
        self.analyze_btn.config(state=tk.NORMAL, text="PHÂN TÍCH ÂM THANH & XUẤT THÔNG SỐ")

if __name__ == "__main__":
    root = tk.Tk()
    app = VocalAnalyzerApp(root)
    root.mainloop()
