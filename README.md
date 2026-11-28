Installation:
  git clone https://github.com/Zori44/Cyberdeck-3.0.git ~/MultitoolApp
chmod +x ~/MultitoolApp/parrot_multitool.py
python3 ~/MultitoolApp/parrot_multitool.py










cat << 'EOF' > ~/.local/share/applications/cyberdeck.desktop
[Desktop Entry]
Version=1.0
Type=Application
Name=CyberDeck v4.0
Comment=Tactical Hardware & Wireless Suite
Exec=python3 /home/$USER/MultitoolApp/parrot_multitool.py
Icon=utilities-terminal
Terminal=false
Categories=Security;System;
EOF
sed -i "s|\$USER|$USER|g" ~/.local/share/applications/cyberdeck.desktop
