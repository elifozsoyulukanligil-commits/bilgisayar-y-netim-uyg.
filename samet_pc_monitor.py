import socket, os, sys, platform, subprocess, uuid, threading, ctypes, zlib, shutil
import tkinter as tk
from tkinter import messagebox

SISTEM = platform.system()
if SISTEM == "Windows":
    SISTEM_ADI = "Windows"
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    user32.SetProcessDPIAware()
elif SISTEM == "Darwin":
    SISTEM_ADI = "macOS"
else:
    SISTEM_ADI = "Linux / Pardus"

def ip_bul():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def mac_bul():
    return ':'.join(['{:02x}'.format((uuid.getnode() >> e) & 0xff) for e in range(0, 48, 8)][::-1]).upper()

def oto_baslatmaya_ekle():
    try:
        yol = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
        if SISTEM == "Windows":
            hedef = os.path.join(os.getenv("APPDATA"), r"Microsoft\Windows\Start Menu\Programs\Startup", os.path.basename(yol))
            shutil.copy2(yol, hedef)
        elif SISTEM == "Darwin":
            dizin = os.path.expanduser("~/Library/LaunchAgents")
            os.makedirs(dizin, exist_ok=True)
            plist = f"<?xml version='1.0' encoding='UTF-8'?><plist version='1.0'><dict><key>Label</key><string>com.asstudio.istemci</string><key>ProgramArguments</key><array><string>{sys.executable}</string><string>{yol}</string></array><key>RunAtLoad</key><true/></dict></plist>"
            with open(os.path.join(dizin, "com.asstudio.istemci.plist"), "w") as f:
                f.write(plist)
        else:
            dizin = os.path.expanduser("~/.config/autostart")
            os.makedirs(dizin, exist_ok=True)
            desktop = f"[Desktop Entry]\nName=AS Studio Istemci\nExec={sys.executable} {yol}\nType=Application\n"
            with open(os.path.join(dizin, "asstudio.desktop"), "w") as f:
                f.write(desktop)
    except Exception:
        pass

def izin_penceresi_goster():
    p = tk.Tk()
    p.title("AS Studio - Sınıf İstemci")
    p.geometry("480x330")
    p.configure(bg="#1e272e")
    p.resizable(False, False)
    p.attributes("-topmost", True)

    tk.Label(p, text="AS STUDIO", bg="#1e272e", fg="#00a8ff", font=("Segoe UI", 15, "bold")).pack(pady=(12, 4))

    bf = tk.Frame(p, bg="#2f3640", bd=1, relief="solid")
    bf.pack(fill="x", padx=25, pady=6)
    tk.Label(bf, text=f"IP Adresi  : {ip_bul()}", bg="#2f3640", fg="#4cd137", font=("Consolas", 10, "bold"), anchor="w").pack(fill="x", padx=10, pady=(6, 2))
    tk.Label(bf, text=f"MAC Adresi : {mac_bul()}", bg="#2f3640", fg="#fbc531", font=("Consolas", 10, "bold"), anchor="w").pack(fill="x", padx=10, pady=2)
    tk.Label(bf, text=f"Sistem     : {SISTEM_ADI}", bg="#2f3640", fg="#dcdde1", font=("Consolas", 10), anchor="w").pack(fill="x", padx=10, pady=(2, 6))

    metin = f"Bu uygulama AS Studio tarafından geliştirilmiştir.\nBu uygulamada {SISTEM_ADI} açılınca uygulamanın\notomatik olarak açılacaktır."
    tk.Label(p, text=metin, bg="#1e272e", fg="white", font=("Segoe UI", 9), justify="center").pack(pady=10)

    btn_f = tk.Frame(p, bg="#1e272e")
    btn_f.pack(pady=8)
    tk.Button(btn_f, text="İzin Ver", command=lambda: [oto_baslatmaya_ekle(), p.destroy()], bg="#44bd32", fg="white", font=("Segoe UI", 10, "bold"), width=14, pady=5, bd=0).pack(side="left", padx=10)
    tk.Button(btn_f, text="İzin Verme", command=p.destroy, bg="#c23616", fg="white", font=("Segoe UI", 10, "bold"), width=14, pady=5, bd=0).pack(side="left", padx=10)
    p.mainloop()

izin_penceresi_goster()
def ekran_yakala_rgb(hedef_w=640, hedef_h=360):
    if SISTEM != "Windows":
        ppm = f"P6\n{hedef_w} {hedef_h}\n255\n".encode() + (b"\x1e\x27\x2e" * (hedef_w * hedef_h))
        return zlib.compress(ppm, level=6)
    w, h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    hdc_ekran = user32.GetDC(0)
    hdc_bellek = gdi32.CreateCompatibleDC(hdc_ekran)
    hbmp = gdi32.CreateCompatibleBitmap(hdc_ekran, hedef_w, hedef_h)
    gdi32.SelectObject(hdc_bellek, hbmp)
    gdi32.SetStretchBltMode(hdc_bellek, 3)
    gdi32.StretchBlt(hdc_bellek, 0, 0, hedef_w, hedef_h, hdc_ekran, 0, 0, w, h, 0x00CC0020)

    class BIH(ctypes.Structure):
        _fields_ = [('biSize', ctypes.c_uint32), ('biWidth', ctypes.c_int32), ('biHeight', ctypes.c_int32), ('biPlanes', ctypes.c_uint16), ('biBitCount', ctypes.c_uint16), ('biCompression', ctypes.c_uint32), ('biSizeImage', ctypes.c_uint32), ('biXPelsPerMeter', ctypes.c_int32), ('biYPelsPerMeter', ctypes.c_int32), ('biClrUsed', ctypes.c_uint32), ('biClrImportant', ctypes.c_uint32)]

    bmi = BIH(ctypes.sizeof(BIH), hedef_w, -hedef_h, 1, 24, 0, 0, 0, 0, 0, 0)
    tampon = ctypes.create_string_buffer(hedef_w * hedef_h * 3)
    gdi32.GetDIBits(hdc_bellek, hbmp, 0, hedef_h, tampon, ctypes.byref(bmi), 0)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(hdc_bellek)
    user32.ReleaseDC(0, hdc_ekran)

    ham = bytearray(tampon.raw)
    ham[0::3], ham[2::3] = ham[2::3], ham[0::3]
    return zlib.compress(f"P6\n{hedef_w} {hedef_h}\n255\n".encode() + bytes(ham), level=6)

kilit_penceresi = None
kilit_aktif = False

def ekrani_kilitle():
    global kilit_penceresi, kilit_aktif
    if kilit_aktif:
        return
    kilit_aktif = True
    def ui():
        global kilit_penceresi, kilit_aktif
        kilit_penceresi = tk.Tk()
        kilit_penceresi.attributes("-fullscreen", True, "-topmost", True)
        kilit_penceresi.overrideredirect(True)
        kilit_penceresi.protocol("WM_DELETE_WINDOW", lambda: None)
        kilit_penceresi.bind("<Alt-F4>", lambda e: "break")
        kilit_penceresi.bind("<Escape>", lambda e: "break")

        w, h = kilit_penceresi.winfo_screenwidth(), kilit_penceresi.winfo_screenheight()
        cv = tk.Canvas(kilit_penceresi, width=w, height=h, highlightthickness=0)
        cv.pack(fill="both", expand=True)

        for i in range(h):
            r, g, b = int(235 - (i / h) * 85), int(240 - (i / h) * 50), int(245 - (i / h) * 10)
            cv.create_line(0, i, w, i, fill=f"#{r:02x}{g:02x}{b:02x}")

        cx, cy = w // 2, h // 2
        cv.create_arc(cx - 45, cy - 110, cx + 45, cy - 20, start=0, extent=180, style="arc", outline="#e6a800", width=18)
        cv.create_line(cx - 45, cy - 65, cx - 45, cy - 20, fill="#e6a800", width=18)
        cv.create_line(cx + 45, cy - 65, cx + 45, cy - 20, fill="#e6a800", width=18)
        cv.create_rectangle(cx - 75, cy - 20, cx + 75, cy + 110, fill="#fff6d0", outline="#e6a800", width=18)
        cv.create_oval(cx - 14, cy + 30, cx + 14, cy + 58, fill="#e6a800", outline="")

        cv.create_text(20, h - 25, text="AS Studio Copyright 2026", anchor="sw", fill="#2f3640", font=("Segoe UI", 11, "bold"))
        cv.create_text(w - 20, h - 25, text="AS Studio Sınıf Yönetim", anchor="se", fill="#00549e", font=("Segoe UI", 16, "bold"))

        def koru():
            if kilit_aktif and kilit_penceresi:
                try:
                    kilit_penceresi.attributes("-topmost", True)
                    kilit_penceresi.focus_force()
                    if SISTEM == "Windows":
                        user32.SetCursorPos(cx, cy)
                except Exception:
                    pass
                kilit_penceresi.after(100, koru)
        koru()
        kilit_penceresi.mainloop()
    threading.Thread(target=ui, daemon=True).start()

def ekran_kilidini_ac():
    global kilit_penceresi, kilit_aktif
    kilit_aktif = False
    if kilit_penceresi:
        try:
            kilit_penceresi.after(0, kilit_penceresi.destroy)
        except Exception:
            pass
        kilit_penceresi = None

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('0.0.0.0', 5555))
server.listen(10)

while True:
    try:
        cs, _ = server.accept()
        komut = cs.recv(1024).decode('utf-8')
        if komut == "KIMLIK_SOR":
            cs.send(f"{socket.gethostname()} ({SISTEM_ADI})|{mac_bul()}".encode('utf-8'))
        elif komut == "EKRAN_AL":
            veri = ekran_yakala_rgb(640, 360)
            cs.sendall(len(veri).to_bytes(4, 'big') + veri)
        elif komut.startswith("TIKLA:") and SISTEM == "Windows":
            _, ox, oy = komut.split(":")
            w, h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
            user32.SetCursorPos(int(float(ox) * w), int(float(oy) * h))
            user32.mouse_event(2, 0, 0, 0, 0)
            user32.mouse_event(4, 0, 0, 0, 0)
            cs.send(b"Tiklandi")
        elif komut == "KILITLE":
            ekrani_kilitle()
            cs.send(b"Kilitlendi")
        elif komut == "KILIT_AC":
            ekran_kilidini_ac()
            cs.send(b"Acildi")
        elif komut == "KAPAT":
            cs.send(b"Kapatiliyor")
            os.system("shutdown /s /t 3" if SISTEM == "Windows" else "shutdown -h now")
        elif komut == "YENIDEN_BASLAT":
            cs.send(b"Yeniden baslatiliyor")
            os.system("shutdown /r /t 3" if SISTEM == "Windows" else "reboot")
        elif komut.startswith("AC:"):
            subprocess.Popen(komut.split(":", 1)[1], shell=True)
            cs.send(b"Acildi")
        elif komut.startswith("MESAJ:"):
            msg = komut.split(":", 1)[1]
            threading.Thread(target=lambda: messagebox.showinfo("AS Studio Yonetici", msg), daemon=True).start()
            cs.send(b"Iletildi")
        cs.close()
    except Exception:
        pass
