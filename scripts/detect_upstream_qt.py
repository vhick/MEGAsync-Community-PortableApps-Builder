"""Verify the actual tagged MEGAsync CMake/Qt architecture BEFORE downloading Qt.

Source-evidenced support: Qt5 v6.7 branch and Qt6 v7.0 branch only.
Unexpected future toolchain/resource changes fail before expensive dependency builds.
"""
from __future__ import annotations
import argparse,json,re
from pathlib import Path

FIVE=('Resources_common.rcc','Resources_qml.rcc','Resources_light.rcc','Resources_dark.rcc','qml.rcc')
FOUR=FIVE[:-1]


def detect(root:Path)->dict:
    cmake=(root/'src/MEGASync/CMakeLists.txt').read_text(encoding='utf-8-sig')
    gui=(root/'src/MEGASync/gui/gui.cmake').read_text(encoding='utf-8-sig')
    cmake_clean=re.sub(r'(?m)^[ \t]*#.*$', '', cmake)
    if re.search(r'(?m)^\s*find_package\s*\(\s*Qt6\s+6\.8\b',cmake_clean):
        major=6
        expected=('qt_add_executable','qt_add_binary_resources')
        version='6.8.3';arch='win64_msvc2022_64';folder='msvc2022_64'
        if not ('qt_add_qml_module' in gui or 'qml/qml.cmake' in gui):
            raise RuntimeError('Qt6 QML module declarations were not verified')
        qml=(root/'src/MEGASync/gui/qml/qml.cmake')
        if not qml.is_file() or 'qt_add_qml_module' not in qml.read_text(encoding='utf-8-sig'):
            raise RuntimeError('Qt6 embedded QML module source not verified')
    elif re.search(r'(?m)^\s*find_package\s*\(\s*Qt5\s+REQUIRED\b',cmake_clean):
        major=5
        expected=('add_executable','qt5_add_binary_resources')
        version='5.15.2';arch='win64_msvc2019_64';folder='msvc2019_64'
    else:
        raise RuntimeError('Unknown upstream Qt version/build layout. Expected Qt5 or Qt6 >=6.8, manual audit required')
    # Verify the intended source-specific Windows executable declaration (one branch only).
    m=re.search(r'(?ms)^\s*if\s*\(\s*WIN32\s*\)\s*\n\s*(qt_add_executable|add_executable)\s*\(\s*MEGAsync\s+WIN32\s*\)',cmake_clean)
    if not m or m.group(1)!=expected[0]:
        raise RuntimeError(f'Upstream Qt{major} executable declaration changed; expected {expected[0]}(MEGAsync WIN32)')
    names=re.findall(r'(?m)^\s*'+expected[1]+r'\s*\(\s*([A-Za-z][A-Za-z_0-9]*)\b',gui)
    resources=tuple(n+'.rcc' for n in names)
    wanted=FIVE if major==5 else FOUR
    if resources!=wanted:
        raise RuntimeError(f'Upstream Qt{major} Qt resource contract changed: expected {wanted!r}, received {resources!r}')
    if major==6 and re.search(r'(?m)^\s*qt5_add_binary_resources\s*\(',gui):
        raise RuntimeError('Mixed Qt5 and Qt6 resource API')
    return {'qt_major':major,'qt_version':version,'qt_arch':arch,'qt_folder':folder,
            'resource_names':list(resources),'qml_packing':'external-qml.rcc' if major==5 else 'embedded-qt-add-qml-module',
            'qt_components':'qtscxml qtshadertools' if major==6 else '',
            'verification':'SOURCE-INSPECTED;WINDOWS-COMPILATION-NOT-YET-VERIFIED'}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--env',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
    data=detect(a.source)
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    with a.env.open('a',encoding='utf-8',newline='\n') as f:
        for k,v in {'MEGA_QT_MAJOR':data['qt_major'],'MEGA_QT_VERSION':data['qt_version'],
                    'MEGA_QT_ARCH':data['qt_arch'],'MEGA_QT_FOLDER':data['qt_folder']}.items():
            f.write(f'{k}={v}\n')
    print('SOURCE-INSPECTED Qt requirement:',json.dumps(data,ensure_ascii=False))

if __name__=='__main__':main()
