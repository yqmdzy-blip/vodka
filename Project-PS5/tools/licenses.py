from pathlib import Path as P
from importlib.metadata import distribution
import shutil,sys
dest=P('resources/Licenses');dest.mkdir(exist_ok=True)
for lib in ['pyqt6','pyqt6-qt6','pyqt6-sip','psutil','pyinstaller']:
 d=distribution(lib)
 for f in d.files or []:
  if str(f).split('/')[-1] in ('LICENSE','COPYING.txt','LICENSE.txt'):
   shutil.copyfile(d.locate_file(f),dest/(lib+'-'+d.version+'.txt'));break
shutil.copyfile(P(sys.base_prefix)/'LICENSE.txt',dest/'Python.txt')
(dest/'NOTICE.txt').write_text("""Project PS5 is an independent, local shell. Not affiliated with Sony Interactive Entertainment.
PyQt6 GPL v3, Qt6, Python, psutil and PyInstaller notices accompany this build.
Qt Multimedia uses FFmpeg 7.1.5, LGPL 2.1 or later. https://ffmpeg.org/download.html
Qt source: https://download.qt.io/archive/qt/6.11/
PyQt: https://www.riverbankcomputing.com/software/pyqt/download
SDL3 is loaded from the existing Vodka installation. No Sony firmware, audio, fonts, game data or Vodka binary is included.
Local font and artwork lookup is for personal use. Do not distribute third-party assets without authorization.
Build-only: NumPy https://numpy.org/
Corresponding source and license information:
https://www.python.org/downloads/source/
https://pypi.org/project/PyQt6/6.11.0/#files
https://pypi.org/project/PyQt6-sip/13.12.0/#files
https://download.qt.io/archive/qt/6.11/6.11.2/single/
https://github.com/giampaolo/psutil/releases/tag/release-7.2.2
https://github.com/pyinstaller/pyinstaller/releases/tag/v6.22.3
https://ffmpeg.org/releases/ffmpeg-7.1.5.tar.xz
The project source archive and build scripts are provided alongside the binary release.
""",encoding="utf8")
