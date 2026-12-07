"""Source-derived regression fixtures for MEGAsync v6.7 -> v7.0 migration.

These fixtures do not claim Windows compilation. Their text is modeled after
v6.7.1.0_Win and v7.0.0.3_Win source-inspected CMake declarations.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import importlib.util
import json
import re
import sys
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from detect_upstream_qt import detect,FIVE,FOUR
import stage
from patch_winrt_link import WIN_TARGET

OLD='''if (WIN32)
    add_executable(MEGAsync WIN32)
elseif (APPLE)
    add_executable(MEGAsync MACOSX_BUNDLE)
endif()
find_package(Qt5 REQUIRED COMPONENTS Widgets Core Gui Network Qml Quick QuickWidgets LinguistTools)
'''
NEW='''find_package(Qt6 6.8 REQUIRED COMPONENTS Widgets Core Gui Network Qml Quick QuickControls2 QuickWidgets Svg LinguistTools StateMachine)
if(Qt6_VERSION VERSION_GREATER_EQUAL 6.9)
    find_package(Qt6 REQUIRED COMPONENTS GuiPrivate)
endif()
if (WIN32)
    qt_add_executable(MEGAsync WIN32)
elseif (APPLE)
    qt_add_executable(MEGAsync MACOSX_BUNDLE)
else()
    qt_add_executable(MEGAsync)
endif()
'''

def make_source(root,major):
    base=Path(root)/'src/MEGASync'
    (base/'gui/qml').mkdir(parents=True)
    (base/'CMakeLists.txt').write_text(NEW if major==6 else OLD,encoding='utf8')
    names=FOUR if major==6 else FIVE
    command='qt_add_binary_resources' if major==6 else 'qt5_add_binary_resources'
    (base/'gui/gui.cmake').write_text(''.join(f'{command}({n[:-4]} "${{CMAKE_CURRENT_LIST_DIR}}/{n[:-4]}.qrc")\n' for n in names),encoding='utf8')
    if major==6:
        (base/'gui/gui.cmake').write_text((base/'gui/gui.cmake').read_text() + 'include(${CMAKE_CURRENT_LIST_DIR}/qml/qml.cmake)\n',encoding='utf8')
        (base/'gui/qml/qml.cmake').write_text('qt_add_qml_module(megacommon URI common STATIC QML_FILES Foo.qml)\n',encoding='utf8')
    return base

class Qt6UpgradeContract(unittest.TestCase):
    def test_detect_v7_qt6_and_embedded_qml(self):
        with TemporaryDirectory() as d:
            make_source(d,6)
            info=detect(Path(d))
            self.assertEqual(info['qt_major'],6)
            self.assertEqual(info['qt_version'],'6.8.3')
            self.assertEqual(info['qt_arch'],'win64_msvc2022_64')
            self.assertEqual(info['resource_names'],list(FOUR))
            self.assertEqual(info['qml_packing'],'embedded-qt-add-qml-module')
            self.assertEqual(stage.required_rcc_from_upstream(d),FOUR)
    def test_detect_v6_qt5_and_legacy_external_qml(self):
        with TemporaryDirectory() as d:
            make_source(d,5)
            info=detect(Path(d))
            self.assertEqual(info['qt_major'],5)
            self.assertEqual(info['qt_version'],'5.15.2')
            self.assertEqual(info['resource_names'],list(FIVE))
            self.assertEqual(stage.required_rcc_from_upstream(d),FIVE)
    def test_mismatched_qt_major_api_rejected(self):
        with TemporaryDirectory() as d:
            base=make_source(d,6)
            p=base/'CMakeLists.txt'
            p.write_text(p.read_text().replace('qt_add_executable','add_executable'),encoding='utf8')
            with self.assertRaisesRegex(RuntimeError,'declaration changed'):detect(Path(d))
    def test_missing_qt6_qml_module_implementation_rejected(self):
        with TemporaryDirectory() as d:
            base=make_source(d,6)
            (base/'gui/qml/qml.cmake').unlink()
            with self.assertRaisesRegex(RuntimeError,'embedded QML'):detect(Path(d))
    def test_qt6_winrt_source_anchor_accepts_new_command(self):
        self.assertEqual(len(list(WIN_TARGET.finditer(NEW))),1)
        self.assertEqual(len(list(WIN_TARGET.finditer(OLD))),1)
    def test_qt_major_specific_zip_verification(self):
        from test_runtime_resources_and_launcher_icon import create_test_archive
        # Older test fixture creates Qt5 package; Qt6 validation must not require qml.rcc.
        with TemporaryDirectory() as d:
            p=Path(d)/'package.zip'
            create_test_archive(p,missing=('qml.rcc',))
            with zipfile.ZipFile(p) as z:
                entries={n:z.read(n) for n in z.namelist()}
            manifest=json.loads(entries[stage.RESOURCE_MANIFEST].decode())
            manifest['qt_major']=6
            manifest['qml_packing']='embedded-qt-add-qml-module'
            entries[stage.RESOURCE_MANIFEST]=json.dumps(manifest).encode()
            with zipfile.ZipFile(p,'w') as z:
                for n,b in entries.items():z.writestr(n,b)
            stage.validate_zip(p)
    def test_qt6_workflow_selects_verified_addons_and_new_check(self):
        s=(ROOT/'.github/workflows/build-portableapps.yml').read_text()
        self.assertIn('python scripts/detect_upstream_qt.py',s)
        self.assertLess(s.index('python scripts/detect_upstream_qt.py'),s.index('python -m aqt install-qt windows desktop 6.8.3'))
        self.assertIn('-m qtscxml qtshadertools',s)
        self.assertIn('-QtMajor "$env:MEGA_QT_MAJOR"',s)
        check=(ROOT/'scripts/check_build.ps1').read_text()
        self.assertIn('[ValidateSet("5","6")][string]$QtMajor',check)
        self.assertIn("if ($QtMajor -eq '5') { $resources += 'qml.rcc' }",check)
        self.assertIn('Qt6StateMachineConfig.cmake',s)
    def test_qt6_cmake_probe_uses_required_version_and_warnings_as_errors(self):
        text=(ROOT/'scripts/qt_msvc_probe/CMakeLists.txt').read_text()
        self.assertIn('find_package(Qt6 6.8 REQUIRED',text)
        self.assertIn('Qt6::Core',text)
        self.assertIn('/WX',text)
        self.assertNotIn('/WX-',text)
    def test_qt6_msbuild_probe_compiles_without_legacy_workaround(self):
        import detect_msvc_qt_compat as detector
        with TemporaryDirectory() as d:
            make_source(d,6)
            root=Path(d)
            qt=root/'qt'/'6.8.3'/'msvc2022_64'
            (qt/'bin').mkdir(parents=True)
            (qt/'bin/windeployqt.exe').write_bytes(b'fixture')
            work=root/'work'
            calls=[]
            def fake(args):
                calls.append(args)
                if '-S' in args:
                    b=Path(args[args.index('-B')+1]); b.mkdir(parents=True,exist_ok=True)
                    (b/'probe-environment.txt').write_text('compiler=MSVC\ncompiler_version=19.44\nqt_version=6.8.3\n')
                return 0,'success'
            report=detector.detect(qt,root,work,root/'result.json',executor=fake)
            self.assertEqual(report['mode'],'unchanged')
            self.assertEqual(report['qt_major'],6)
            self.assertEqual(report['targeted'],'not-run')
            self.assertEqual(len(calls),2)
            self.assertIn('-DMEGA_QT_MAJOR:STRING=6',calls[0])
            self.assertNotIn('_SILENCE_STDEXT_ARR_ITERS_DEPRECATION_WARNING',(root/'src/MEGASync/CMakeLists.txt').read_text())

    def test_qt6_source_is_not_misclassified_as_qt5(self):
        with TemporaryDirectory() as d:
            make_source(d,6)
            f=Path(d)/'src/MEGASync/CMakeLists.txt'
            f.write_text(f.read_text().replace('6.8','6.4'),encoding='utf8')
            with self.assertRaisesRegex(RuntimeError,'Unknown upstream Qt'):detect(Path(d))

if __name__=='__main__':unittest.main()
