import subprocess
import sys
import shutil
import os
import glob
import json
import datetime
from tkinter import messagebox, filedialog

# Automatická instalace CustomTkinter, pokud v systému chybí
try:
    import customtkinter as ctk
except ImportError:
    print("[*] Knihovna customtkinter chybí. Instaluji automaticky...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter", "--break-system-packages"])
    import customtkinter as ctk

ctk.set_appearance_mode("Dark")

BG_MAIN = "#0d1117"
BG_SIDEBAR = "#161b22"
BG_CARD = "#1f242d"
ACCENT_GREEN = "#00e676"
ACCENT_HOVER = "#00b359"
TEXT_MUTED = "#8b949e"

class CyberDeckApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PARROT CYBERDECK v4.0 // All-In-One Tactical Suite")
        self.geometry("1150x760")
        self.resizable(False, False)
        self.configure(fg_color=BG_MAIN)

        self.scripts_file = os.path.expanduser("~/MultitoolApp/custom_scripts.json")
        self.custom_scripts = self.load_scripts()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.sidebar = ctk.CTkFrame(self, width=265, corner_radius=0, fg_color=BG_SIDEBAR, border_width=1, border_color="#30363d")
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.grid_rowconfigure(9, weight=1)

        ctk.CTkLabel(self.sidebar, text="⚡ CYBERDECK v4", font=ctk.CTkFont(family="monospace", size=22, weight="bold"), text_color=ACCENT_GREEN).grid(row=0, column=0, padx=20, pady=(18, 2))
        ctk.CTkLabel(self.sidebar, text="PARROT OS TACTICAL SUITE", font=ctk.CTkFont(size=11, weight="bold"), text_color=TEXT_MUTED).grid(row=1, column=0, padx=20, pady=(0, 12))

        self.btn_wifi = self.create_nav_btn("📡  Wi-Fi & Pineapple", self.show_wifi, 2)
        self.btn_net = self.create_nav_btn("🌐  Síť, MitM & Sniffing", self.show_net, 3)
        self.btn_exp = self.create_nav_btn("💀  Exploity & Cracking", self.show_exploits, 4)
        self.btn_sdr = self.create_nav_btn("🛰️  Satelity & SDR Rádio", self.show_sdr, 5)
        self.btn_esp = self.create_nav_btn("⚡  ESP32 & Mikrokontroléry", self.show_esp32, 6)
        self.btn_hw = self.create_nav_btn("🔌  RFID, NFC & Hardware", self.show_hw, 7)
        self.btn_custom = self.create_nav_btn("📜  Moje Skripty (+ Nový)", self.show_custom_scripts, 8)
                self.hw_box = ctk.CTkFrame(self.sidebar, fg_color=BG_CARD, corner_radius=10, border_width=1, border_color="#30363d")
        self.hw_box.grid(row=10, column=0, padx=14, pady=8, sticky="ew")

        ctk.CTkLabel(self.hw_box, text="AKTIVNÍ ADAPTÉRY", font=ctk.CTkFont(size=11, weight="bold"), text_color=ACCENT_GREEN).pack(pady=(6, 2))

        ctk.CTkLabel(self.hw_box, text="Wi-Fi karta:", font=ctk.CTkFont(size=11), text_color=TEXT_MUTED, anchor="w").pack(fill="x", padx=12)
        self.wifi_menu = ctk.CTkOptionMenu(self.hw_box, values=self.get_wifi_interfaces(), fg_color="#2d333b", button_color="#373e47", height=26)
        self.wifi_menu.pack(fill="x", padx=12, pady=(2, 4))

        ctk.CTkLabel(self.hw_box, text="USB / ESP32 / Serial port:", font=ctk.CTkFont(size=11), text_color=TEXT_MUTED, anchor="w").pack(fill="x", padx=12)
        self.serial_menu = ctk.CTkOptionMenu(self.hw_box, values=self.get_serial_ports(), fg_color="#2d333b", button_color="#373e47", height=26)
        self.serial_menu.pack(fill="x", padx=12, pady=(2, 6))

        self.lbl_sdr_status = ctk.CTkLabel(self.hw_box, text="● SDR Rádio: Hledám...", font=ctk.CTkFont(size=11), anchor="w")
        self.lbl_sdr_status.pack(fill="x", padx=12, pady=1)

        self.lbl_esp_status = ctk.CTkLabel(self.hw_box, text="● ESP32/UART: Hledám...", font=ctk.CTkFont(size=11), anchor="w")
        self.lbl_esp_status.pack(fill="x", padx=12, pady=(1, 6))

        self.btn_refresh = ctk.CTkButton(self.sidebar, text="↻ Obnovit připojený HW", height=28, fg_color="#21262d", hover_color="#30363d", border_width=1, border_color="#30363d", command=self.refresh_hardware)
        self.btn_refresh.grid(row=11, column=0, padx=14, pady=(0, 6), sticky="ew")

        self.btn_install_all = ctk.CTkButton(self.sidebar, text="⬇️ Instalovat chybějící apky", height=32, fg_color="#1f6feb", hover_color="#388bfd", font=ctk.CTkFont(weight="bold"), command=self.install_all_tools)
        self.btn_install_all.grid(row=12, column=0, padx=14, pady=(0, 14), sticky="ew")

        self.main_frame = ctk.CTkScrollableFrame(self, corner_radius=12, fg_color=BG_SIDEBAR, border_width=1, border_color="#30363d")
        self.main_frame.grid(row=0, column=1, padx=18, pady=(18, 10), sticky="nsew")

        self.log_box = ctk.CTkTextbox(self, height=130, corner_radius=10, fg_color="#090c10", text_color="#00e676", border_width=1, border_color="#30363d", font=ctk.CTkFont(family="monospace", size=12))
        self.log_box.grid(row=1, column=1, padx=18, pady=(0, 15), sticky="ew")
        self.log("CyberDeck v4.0 spuštěn. Klikněte vlevo dole na 'Instalovat chybějící apky', pokud je ještě nemáte.")

        self.update_hardware_radar()
        self.show_wifi()
            def log(self, message):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_box.insert("end", f"[{now}] {message}\n")
        self.log_box.see("end")

    def create_nav_btn(self, text, command, row):
        btn = ctk.CTkButton(
            self.sidebar, text=text, command=command, height=36, corner_radius=8,
            fg_color="transparent", text_color="#c9d1d9",
            hover_color="#21262d", anchor="w", font=ctk.CTkFont(size=13, weight="bold")
        )
        btn.grid(row=row, column=0, padx=12, pady=2, sticky="ew")
        return btn

    def install_all_tools(self):
        self.log("Spouštím automatický instalátor všech nástrojů...")
        installer_script = """#!/bin/bash
echo "====================================================="
echo "  AUTOMATICKÁ INSTALACE NÁSTROJŮ PRO CYBERDECK v4.0"
echo "====================================================="
sudo apt update && sudo apt install -y \\
    wifiphisher hcxdumptool hcxtools airgeddon wifite mdk4 hostapd dnsmasq macchanger \\
    armitage routersploit zaproxy nikto hashcat john hydra \\
    gpredict dump1090-mutability rtl-433 \\
    proxmark3 picocom i2c-tools flashrom esptool ubertooth \\
    pipx python3-dev libssl-dev libffi-dev build-essential curl wget jq

echo "[*] Instaluji WiFi-Pumpkin3..."
pipx ensurepath
pipx install wifipumpkin3
sudo ln -sf ~/.local/bin/wifipumpkin3 /usr/local/bin/wifipumpkin3

echo "[*] Stahuji a instaluji SatDump..."
SAT_URL=$(curl -s https://github.com | jq -r '.assets[] | select(.name | test("ubuntu.*amd64.deb|debian.*amd64.deb")) | .browser_download_url' | head -n 1)
[ -n "$SAT_URL" ] && wget -O /tmp/satdump.deb "$SAT_URL" && sudo apt install -y /tmp/satdump.deb && rm -f /tmp/satdump.deb

echo "[*] Stahuji a instaluji SDR++..."
SDR_URL=$(curl -s https://github.com | jq -r '.assets[] | select(.name | test("debian_bookworm_amd64.deb|ubuntu_jammy_amd64.deb")) | .browser_download_url' | head -n 1)
[ -n "$SDR_URL" ] && wget -O /tmp/sdrpp.deb "$SDR_URL" && sudo apt install -y /tmp/sdrpp.deb && rm -f /tmp/sdrpp.deb

echo "====================================================="
echo "  INSTALACE DOKONČENA! Zavřete okno a obnovte záložku."
echo "====================================================="
"""
        path = "/tmp/cyberdeck_auto_install.sh"
        with open(path, "w", encoding="utf-8") as f:
            f.write(installer_script)
        os.chmod(path, 0o755)
        self.run_term_tool(path, "Automatická instalace všeho", need_root=False, check_bin=False)

    def get_wifi_interfaces(self):
        try:
            out = subprocess.check_output("iw dev | awk '$1==\"Interface\"{print $2}'", shell=True).decode().splitlines()
            return out if out else ["wlan0 (pouze interní)"]
        except Exception:
            return ["wlan1"]

    def get_serial_ports(self):
        ports = glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*")
        return sorted(ports) if ports else ["/dev/ttyUSB0 (nepřipojeno)"]

    def refresh_hardware(self):
        wifis = self.get_wifi_interfaces()
        self.wifi_menu.configure(values=wifis)
        self.wifi_menu.set(wifis)
        serials = self.get_serial_ports()
        self.serial_menu.configure(values=serials)
        self.serial_menu.set(serials)
        self.update_hardware_radar(loop=False)
        self.log(f"Obnoveno | Wi-Fi: {', '.join(wifis)} | Porty: {', '.join(serials)}")

    def update_hardware_radar(self, loop=True):
        try:
            lsusb_out = subprocess.check_output("lsusb", shell=True).decode().lower()
            if any(x in lsusb_out for x in ["rtl2838", "rtl2832", "hackrf", "sdrplay"]):
                self.lbl_sdr_status.configure(text="● SDR Rádio: PŘIPOJENO", text_color=ACCENT_GREEN)
            else:
                self.lbl_sdr_status.configure(text="● SDR Rádio: Odpojeno", text_color="#f85149")

            ports = glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*")
            if ports or any(x in lsusb_out for x in ["cp210", "ch340", "ch341", "ft232", "espressif"]):
                port_name = ports if ports else "USB"
                self.lbl_esp_status.configure(text=f"● ESP32/UART: {port_name}", text_color=ACCENT_GREEN)
            else:
                self.lbl_esp_status.configure(text="● ESP32/UART: Odpojeno", text_color="#f85149")
        except Exception:
            pass
        if loop:
            self.after(5000, self.update_hardware_radar)

    def clear_main(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def run_bg_command(self, cmd, desc):
        self.log(f"Spouštím: {desc}...")
        try:
            out = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode().strip()
            for line in out.splitlines()[:6]:
                self.log(f"  -> {line}")
            self.log(f"Hotovo: {desc}")
        except subprocess.CalledProcessError as e:
            self.log(f"CHYBA ({desc}): {e.output.decode().strip()}")

    def run_gui_tool(self, cmd, name):
        binary = cmd.split()
        if not shutil.which(binary):
            messagebox.showerror("Chybí program", f"Nástroj '{binary}' není nainstalovaný. Klikněte vlevo dole na 'Instalovat chybějící apky'.")
            return
        self.log(f"Otevírám GUI: {name}")
        subprocess.Popen(cmd, shell=True)

    def run_term_tool(self, cmd, name, need_root=True, prep_wifi=False, check_bin=True):
        if check_bin:
            binary = cmd.split()
            if not shutil.which(binary):
                messagebox.showerror("Chybí program", f"Nástroj '{binary}' není nainstalovaný. Klikněte vlevo dole na 'Instalovat chybějící apky'.")
                return

        iface = self.wifi_menu.get().split()
        full_cmd = ""
        if prep_wifi and iface:
            full_cmd += f"sudo nmcli device set {iface} managed no; "

        full_cmd += f"sudo {cmd}" if need_root else cmd
        self.log(f"Terminál: {name} -> {full_cmd}")
        term_cmd = f"x-terminal-emulator -e bash -c '{full_cmd}; echo; read -p \"Stiskněte Enter pro zavření okna...\"'"
        subprocess.Popen(term_cmd, shell=True)
            def add_tool_card(self, title, desc, binary_check, btn_text, action, btn_color=ACCENT_GREEN, text_col="#0d1117", delete_action=None):
        card = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color=BG_CARD, border_width=1, border_color="#30363d")
        card.pack(fill="x", padx=10, pady=5)

        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(side="left", padx=15, pady=10, fill="x", expand=True)

        header_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        header_frame.pack(anchor="w", fill="x")
        ctk.CTkLabel(header_frame, text=title, font=ctk.CTkFont(size=15, weight="bold"), text_color="#f0f6fc").pack(side="left")

        if binary_check:
            is_installed = shutil.which(binary_check) is not None
            status_txt = "  ● Připraveno" if is_installed else "  ● Chybí v systému"
            status_col = ACCENT_GREEN if is_installed else "#f85149"
            ctk.CTkLabel(header_frame, text=status_txt, font=ctk.CTkFont(size=11, weight="bold"), text_color=status_col).pack(side="left", padx=8)

        ctk.CTkLabel(info_frame, text=desc, font=ctk.CTkFont(size=12), text_color=TEXT_MUTED).pack(anchor="w", pady=(2, 0))

        if delete_action:
            ctk.CTkButton(card, text="🗑️", width=36, height=34, fg_color="#da3633", hover_color="#b62324", command=delete_action).pack(side="right", padx=(0, 12))

        ctk.CTkButton(card, text=btn_text, width=125, height=34, fg_color=btn_color, hover_color=ACCENT_HOVER, text_color=text_col, font=ctk.CTkFont(weight="bold"), command=action).pack(side="right", padx=12)

    def show_wifi(self):
        self.clear_main()
        iface = self.wifi_menu.get().split()
        ctk.CTkLabel(self.main_frame, text="📡 Wi-Fi Audit, MDK4 & WiFi Pineapple", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 8), padx=12, anchor="w")

        quick = ctk.CTkFrame(self.main_frame, fg_color=BG_CARD, border_width=1, border_color="#30363d")
        quick.pack(fill="x", padx=10, pady=(0, 8))
        ctk.CTkLabel(quick, text=f"Karta [{iface}]:", font=ctk.CTkFont(size=12, weight="bold"), text_color=ACCENT_GREEN).pack(side="left", padx=12, pady=8)
        
        ctk.CTkButton(quick, text="🎭 Změnit MAC", width=115, height=28, fg_color="#8957e5", text_color="white",
                      command=lambda: self.run_bg_command(f"sudo ip link set {iface} down && sudo macchanger -r {iface} && sudo ip link set {iface} up", f"Změna MAC ({iface})")).pack(side="left", padx=4)
        ctk.CTkButton(quick, text="👁️ Monitor ON", width=115, height=28, fg_color="#d29922", text_color="black",
                      command=lambda: self.run_bg_command(f"sudo nmcli device set {iface} managed no && sudo airmon-ng start {iface}", f"Monitor mode ({iface})")).pack(side="left", padx=4)
        ctk.CTkButton(quick, text="🔄 Obnovit síť", width=115, height=28, fg_color="#1f6feb", text_color="white",
                      command=lambda: self.run_bg_command(f"sudo airmon-ng stop {iface}mon; sudo nmcli device set {iface} managed yes", f"Obnova ({iface})")).pack(side="left", padx=4)

        self.add_tool_card("Wifite2 (Auto-Audit)", "Plně automatizovaný útok na Wi-Fi sítě (WPS, PMKID, Handshake)", "wifite", "Spustit Wifite",
                           lambda: self.run_term_tool(f"wifite -i {iface}", "Wifite2", True, True))
        self.add_tool_card("Wifiphisher", "Automatický Evil Twin útok a falešný Captive Portal", "wifiphisher", "Spustit",
                           lambda: self.run_term_tool(f"wifiphisher -i {iface}", "Wifiphisher", True, True))
        self.add_tool_card("WiFi-Pumpkin3", "Kompletní náhrada za WiFi Pineapple (Rogue AP & MitM)", "wifipumpkin3", "Spustit",
                           lambda: self.run_term_tool("wifipumpkin3", "WiFi-Pumpkin3", True, True))
        self.add_tool_card("Airgeddon", "Interaktivní skript vše v jednom (Handshake, WPS, Evil Twin)", "airgeddon", "Spustit",
                           lambda: self.run_term_tool("airgeddon", "Airgeddon", True, False))
        self.add_tool_card("MDK4: Beacon Flood (Spam Wi-Fi)", "Vytvoří v okolí stovky falešných náhodných Wi-Fi sítí", "mdk4", "Spustit Spam",
                           lambda: self.run_term_tool(f"mdk4 {iface} b -s 100", "MDK4 Beacon Flood", True, True), btn_color="#d29922", text_col="black")
        self.add_tool_card("MDK4: Masivní Deauth (Rušení)", "Odpojí všechny klienty ze všech okolních Wi-Fi sítí v dosahu", "mdk4", "Spustit Deauth",
                           lambda: self.run_term_tool(f"mdk4 {iface} d", "MDK4 Deauth", True, True), btn_color="#da3633", text_col="white")
        self.add_tool_card("HCX DumpTool", "Moderní zachytávání WPA2/WPA3 hashů bez odpojování", "hcxdumptool", "Zachytávat",
                           lambda: self.run_term_tool(f"hcxdumptool -i {iface} -o ~/capture_$(date +%s).pcapng --enable_status=1", "HCX DumpTool", True, True))

    def show_net(self):
        self.clear_main()
        ctk.CTkLabel(self.main_frame, text="🌐 Síťová analýza, MitM & Sniffing", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 8), padx=12, anchor="w")

        self.add_tool_card("Bettercap", "ARP/DNS spoofing, zachytávání hesel a BLE průzkum", "bettercap", "Spustit",
                           lambda: self.run_term_tool("bettercap", "Bettercap"))
        self.add_tool_card("Wireshark", "Detailní grafická analýza síťového provozu", "wireshark", "Otevřít GUI",
                           lambda: self.run_gui_tool("wireshark", "Wireshark"))
        self.add_tool_card("Mitmproxy", "Odposlech a úprava HTTP/HTTPS provozu v reálném čase", "mitmproxy", "Spustit",
                           lambda: self.run_term_tool("mitmproxy", "Mitmproxy", False))
        self.add_tool_card("ARP Scan", "Najde všechna skrytá zařízení v lokální síti", "arp-scan", "Skenovat",
                           lambda: self.run_term_tool("arp-scan --localnet", "ARP Scan"))
        self.add_tool_card("Nmap", "Sken portů a detekce operačních systémů v síti", "nmap", "Spustit sken",
                           lambda: self.run_term_tool("nmap -sn 192.168.1.0/24", "Nmap Ping Sweep"))
            def show_exploits(self):
        self.clear_main()
        ctk.CTkLabel(self.main_frame, text="💀 Exploity & Lámání hesel (GPU/CPU)", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 8), padx=12, anchor="w")

        self.add_tool_card("Hashcat (GPU Lámání hesel)", "Vyberte soubor s hashem (.hc22000) a slovník (rockyou.txt) pro prolomení", "hashcat", "Vybrat & Lámat",
                           self.run_hashcat_gui, btn_color="#da3633", text_col="white")
        self.add_tool_card("Metasploit Framework", "Hlavní konzole pro spouštění exploitů a payloadů (msfconsole)", "msfconsole", "Spustit MSF",
                           lambda: self.run_term_tool("msfconsole", "Metasploit", False))
        self.add_tool_card("Armitage (Grafický Metasploit)", "Vizuální klikací rozhraní pro Metasploit s automatickým skenem cílů", "armitage", "Spustit GUI",
                           lambda: self.run_term_tool("systemctl start postgresql && armitage", "Armitage GUI", True))
        self.add_tool_card("RouterSploit (Exploity na routery)", "Automatické testování zranitelností routerů, kamer a IoT", "rsf", "Spustit RSF",
                           lambda: self.run_term_tool("rsf", "RouterSploit", False))
        self.add_tool_card("SearchSploit (Offline Exploit-DB)", "Vyhledávání veřejných exploitů pro konkrétní software nebo router", "searchsploit", "Hledat Exploit",
                           self.run_searchsploit_prompt)
        self.add_tool_card("OWASP ZAP (Web Exploity)", "Grafický skener zranitelností webových stránek a aplikací", "zaproxy", "Otevřít GUI",
                           lambda: self.run_gui_tool("zaproxy", "OWASP ZAP"))
        self.add_tool_card("John the Ripper", "Univerzální CPU lámač hesel (ZIP, RAR, PDF, Linux shadow)", "john", "Spustit John",
                           lambda: self.run_term_tool("john --help", "John the Ripper", False))

    def run_hashcat_gui(self):
        hash_file = filedialog.askopenfilename(title="1. Vyberte soubor s hashem (např. .hc22000 nebo .pcapng)")
        if not hash_file:
            return
        wordlist = filedialog.askopenfilename(title="2. Vyberte slovník hesel (/usr/share/wordlists/)", initialdir="/usr/share/wordlists")
        if not wordlist:
            return
        self.run_term_tool(f"hashcat -m 22000 '{hash_file}' '{wordlist}'", "Hashcat GPU Cracking", False)

    def run_searchsploit_prompt(self):
        dialog = ctk.CTkInputDialog(text="Zadejte název zařízení nebo programu (např. TP-Link, Apache):", title="SearchSploit")
        query = dialog.get_input()
        if query:
            self.run_term_tool(f"searchsploit {query}", f"SearchSploit: {query}", False)

    def show_sdr(self):
        self.clear_main()
        ctk.CTkLabel(self.main_frame, text="🛰️ Satelity, Letadla & Rádiové spektrum (SDR)", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 8), padx=12, anchor="w")

        self.add_tool_card("SatDump", "Dekódování satelitů a živých fotek Země (NOAA/Meteor)", "satdump-ui", "Otevřít GUI",
                           lambda: self.run_gui_tool("satdump-ui", "SatDump"))
        self.add_tool_card("Gpredict", "Sledování oběžných drah satelitů v reálném čase", "gpredict", "Otevřít GUI",
                           lambda: self.run_gui_tool("gpredict", "Gpredict"))
        self.add_tool_card("SDR++", "Moderní přijímač rádiového spektra s vodopádem", "sdrpp", "Otevřít GUI",
                           lambda: self.run_gui_tool("sdrpp", "SDR++"))
        self.add_tool_card("rtl_433", "Odposlech senzorů, meteostanic a klíčenek (433/868 MHz)", "rtl_433", "Poslouchat",
                           lambda: self.run_term_tool("rtl_433", "rtl_433", False))
        self.add_tool_card("Dump1090 (Letecký radar ADS-B)", "Offline Flightradar24 – sledování letadel v okolí", "dump1090-mutability", "Spustit radar",
                           lambda: self.run_term_tool("dump1090-mutability --interactive", "Letecký radar ADS-B", False))
         def show_esp32(self):
        self.clear_main()
        port = self.serial_menu.get().split()
        ctk.CTkLabel(self.main_frame, text=f"⚡ ESP32 & Mikrokontroléry (Port: {port})", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 8), padx=12, anchor="w")

        self.add_tool_card("ESP32 Sériová konzole / Marauder CLI", "Živá komunikace s ESP32 rychlostí 115200 baud (ukončíte Ctrl+A pak Ctrl+X)", "picocom", "Připojit ESP32",
                           lambda: self.run_term_tool(f"picocom -b 115200 {port}", "ESP32 Konzole", True))
        self.add_tool_card("Detekce čipu ESP32 (esptool)", "Zjistí přesný typ čipu (ESP32, S3, C3), velikost flash a MAC adresu", "esptool", "Identifikovat",
                           lambda: self.run_term_tool(f"esptool --port {port} chip_id", "ESP32 Info", True))
        self.add_tool_card("Nahrát Firmware (.bin) do ESP32", "Vyberte stažený firmware (např. Marauder, Meshtastic) a nahrajte do desky", "esptool", "Vybrat & Nahrát",
                           lambda: self.flash_esp32_firmware(port), btn_color="#1f6feb", text_col="white")
        self.add_tool_card("Vymazat Flash paměť ESP32", "Kompletně vyčistí paměť ESP32 před nahráním nového projektu", "esptool", "Vymazat čip",
                           lambda: self.run_term_tool(f"esptool --port {port} erase_flash", "ESP32 Erase", True), btn_color="#da3633", text_col="white")

    def flash_esp32_firmware(self, port):
        bin_path = filedialog.askopenfilename(title="Vyberte soubor firmwaru (.bin)", filetypes=[("Binary files", "*.bin"), ("All files", "*.*")])
        if bin_path:
            self.run_term_tool(f"esptool --port {port} --baud 460800 write_flash -z 0x1000 '{bin_path}'", "Flashování ESP32", True)

    def show_hw(self):
        self.clear_main()
        port = self.serial_menu.get().split()
        ctk.CTkLabel(self.main_frame, text="🔌 RFID, NFC & Hardware Hacking", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 8), padx=12, anchor="w")

        self.add_tool_card("Proxmark3", "Čtení, klonování a lámání šifrovaných RFID / NFC karet", "pm3", "Spustit konzoli",
                           lambda: self.run_term_tool("pm3", "Proxmark3"))
        self.add_tool_card("Flashrom (CH341A)", "Čtení a zápis BIOS / SPI paměťových čipů", "flashrom", "Detekovat čip",
                           lambda: self.run_term_tool("flashrom -p ch341a_spi", "Flashrom CH341A"))
        self.add_tool_card("Ubertooth (Bluetooth LE Sniffer)", "Sledování komunikace chytrých hodinek a zámků", "ubertooth-btle", "Sledovat BLE",
                           lambda: self.run_term_tool("ubertooth-btle -f", "Ubertooth BLE"))
        self.add_tool_card("UART Terminál (9600 baud)", f"Pomalá sériová konzole pro starší routery a GPS moduly na {port}", "picocom", "Připojit (9600)",
                           lambda: self.run_term_tool(f"picocom -b 9600 {port}", "UART 9600"))

    def load_scripts(self):
        if os.path.exists(self.scripts_file):
            try:
                with open(self.scripts_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_scripts(self):
        os.makedirs(os.path.dirname(self.scripts_file), exist_ok=True)
        with open(self.scripts_file, "w", encoding="utf-8") as f:
            json.dump(self.custom_scripts, f, indent=4, ensure_ascii=False)

    def show_custom_scripts(self):
        self.clear_main()
        ctk.CTkLabel(self.main_frame, text="📜 Vlastní skripty & Automatizace", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 8), padx=12, anchor="w")

        form = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color=BG_CARD, border_width=1, border_color=ACCENT_GREEN)
        form.pack(fill="x", padx=10, pady=(0, 12))

        ctk.CTkLabel(form, text="➕ Vytvořit nový vlastní skript / příkaz", font=ctk.CTkFont(size=14, weight="bold"), text_color=ACCENT_GREEN).pack(anchor="w", padx=15, pady=(10, 5))

        name_entry = ctk.CTkEntry(form, placeholder_text="Název skriptu (např. Můj Nmap Sken sítě)", fg_color=BG_MAIN)
        name_entry.pack(fill="x", padx=15, pady=4)

        desc_entry = ctk.CTkEntry(form, placeholder_text="Krátký popis, co skript dělá...", fg_color=BG_MAIN)
        desc_entry.pack(fill="x", padx=15, pady=4)

        cmd_box = ctk.CTkTextbox(form, height=65, fg_color=BG_MAIN, font=ctk.CTkFont(family="monospace", size=12))
        cmd_box.pack(fill="x", padx=15, pady=4)
        cmd_box.insert("1.0", "echo 'Spouštím vlastní skript...'\nnmap -sV 192.168.1.1")

        def save_new():
            n = name_entry.get().strip()
            d = desc_entry.get().strip() or "Vlastní uživatelský skript"
            c = cmd_box.get("1.0", "end").strip()
            if not n or not c:
                messagebox.showwarning("Chybí údaje", "Vyplňte prosím název i příkaz skriptu.")
                return
            self.custom_scripts.append({"name": n, "desc": d, "cmd": c})
            self.save_scripts()
            self.log(f"Uložen nový vlastní skript: {n}")
            self.show_custom_scripts()

        ctk.CTkButton(form, text="💾 Uložit skript do menu", fg_color=ACCENT_GREEN, hover_color=ACCENT_HOVER, text_color="#0d1117", font=ctk.CTkFont(weight="bold"), command=save_new).pack(anchor="e", padx=15, pady=(5, 10))

        for idx, sc in enumerate(self.custom_scripts):
            def make_run(script_code, script_name):
                return lambda: self.run_custom_bash(script_code, script_name)

            def make_del(i):
                return lambda: self.delete_custom_script(i)

            self.add_tool_card(sc["name"], sc["desc"], None, "▶ Spustit", make_run(sc["cmd"], sc["name"]), delete_action=make_del(idx))

    def run_custom_bash(self, code, name):
        script_path = "/tmp/cyberdeck_custom_run.sh"
        with open(script_path, "w", encoding="utf-8") as f:
            f.write("#!/bin/bash\n" + code + "\n")
        os.chmod(script_path, 0o755)
        self.run_term_tool(script_path, name, need_root=True, check_bin=False)

    def delete_custom_script(self, index):
        removed = self.custom_scripts.pop(index)
        self.save_scripts()
        self.log(f"Smazán vlastní skript: {removed['name']}")
        self.show_custom_scripts()

if __name__ == "__main__":
    app = CyberDeckApp()
    app.mainloop()
 
