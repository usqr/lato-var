"""Unit tests for android.py. No Android SDK, emulator or LatoVar build necessary."""

import base64
import io
import subprocess
import sys

import pytest
from PIL import Image

import android
from android import AndroidError, Device, Sdk


def touch(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch()


@pytest.fixture
def sdk(tmp_path):
    root, jdk = tmp_path / "sdk", tmp_path / "jdk"
    for name in ("aapt2", "d8", "zipalign", "apksigner"):
        touch(root / "build-tools" / "35.0.0" / name)
    (root / "build-tools" / "9.0.0").mkdir()
    for path in (f"platforms/android-{android.API}/android.jar", "platform-tools/adb"):
        touch(root / path)
    touch(root / "emulator" / "emulator")
    touch(root / android.IMAGE / "system.img")
    touch(jdk / "bin" / "javac")
    (jdk / "release").write_text('JAVA_VERSION="17.0.20.1"\n')
    return Sdk(root, jdk)


def test_complete_sdk_has_no_missing_parts(sdk):
    assert sdk.missing() == []
    assert sdk.build_tools.name == "35.0.0"  # 9.0.0 is older, but sorts last as text


def test_missing_names_each_lost_part(sdk):
    (sdk.root / android.IMAGE / "system.img").unlink()
    lost = Sdk(sdk.root, None).missing()
    assert len(lost) == 2
    assert "system.img" in lost[0] and "JDK" in lost[1]


def test_missing_accepts_an_absent_sdk(tmp_path):
    assert Sdk(tmp_path / "none", None).missing()


def test_sdk_root_obeys_the_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("ANDROID_HOME", str(tmp_path))
    assert android.sdk_root() == tmp_path


def test_sdk_root_has_a_default(monkeypatch):
    for name in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        monkeypatch.delenv(name, raising=False)
    assert android.sdk_root().parts[-3:] == ("Library", "Android", "sdk")


def test_java_home_obeys_the_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("JAVA_HOME", str(tmp_path))
    assert android.java_home() == tmp_path


def test_java_home_is_none_without_a_jdk(monkeypatch):
    def fail(*args, **kwargs):
        raise subprocess.CalledProcessError(1, "java_home")

    monkeypatch.delenv("JAVA_HOME", raising=False)
    monkeypatch.setattr(subprocess, "run", fail)
    assert android.java_home() is None


def test_java_home_does_not_use_failfast(monkeypatch):
    """Regression: with -F, java_home rejects "17+" and all the Android tests skip."""

    def run(cmd, **kwargs):
        assert "-F" not in cmd
        return subprocess.CompletedProcess(cmd, 0, stdout="/jdk\n")

    monkeypatch.delenv("JAVA_HOME", raising=False)
    monkeypatch.setattr(subprocess, "run", run)
    assert str(android.java_home()) == "/jdk"


def test_an_old_jdk_is_a_missing_part(sdk):
    (sdk.jdk / "release").write_text('JAVA_VERSION="11.0.32"')
    assert sdk.missing() == ["JDK 17 or later"]


def test_run_reports_the_output_of_a_failed_command(sdk):
    with pytest.raises(AndroidError, match="bad font"):
        sdk.run(sys.executable, "-c", "import sys; sys.exit('bad font')")


def test_run_reports_a_timeout(sdk):
    with pytest.raises(AndroidError, match="did not finish"):
        sdk.run(sys.executable, "-c", "import time; time.sleep(9)", timeout=0.1)


def test_write_avd_uses_the_fixed_image(tmp_path):
    android.write_avd(tmp_path)
    config = (tmp_path / "latovar.avd" / "config.ini").read_text()
    assert f"image.sysdir.1={android.IMAGE}/" in config
    assert str(tmp_path / "latovar.avd") in (tmp_path / "latovar.ini").read_text()


def test_free_port_skips_a_pair_in_use(monkeypatch):
    monkeypatch.setattr(android, "port_is_free", lambda port: port not in (5584, 5583))
    assert android.free_port() == 5580
    monkeypatch.setattr(android, "port_is_free", lambda port: False)
    with pytest.raises(AndroidError, match="no free"):
        android.free_port()


def test_encode_lines_keeps_unicode():
    decoded = base64.b64decode(android.encode_lines([(100, "Zażółć"), (900, "Ξ")])).decode()
    assert decoded == "100\tZażółć\n900\tΞ"


def test_check_result_reports_a_probe_error():
    android.check_result("INSTRUMENTATION_RESULT: result=OK\nINSTRUMENTATION_CODE: -1")
    with pytest.raises(AndroidError, match="rejected"):
        android.check_result("INSTRUMENTATION_RESULT: result=Android rejected the font")


def test_wait_for_boot_stops_when_the_emulator_stops(sdk):
    proc = subprocess.Popen([sys.executable, "-c", ""])
    proc.wait()
    with pytest.raises(AndroidError, match="emulator stopped"):
        android.wait_for_boot(Device(sdk, "emulator-0"), proc)


@pytest.mark.parametrize(("error", "calls"), (("device offline", 3), ("INSTALL_FAILED", 1)))
def test_adb_tries_again_only_after_a_lost_connection(sdk, monkeypatch, error, calls):
    """Regression: adb lost the emulator, and the Android tests failed."""
    seen = []

    def run(self, *args, **kwargs):
        seen.append(args)
        raise AndroidError(error)

    monkeypatch.setattr(Sdk, "run", run)
    monkeypatch.setattr(android, "PAUSE", 0)
    with pytest.raises(AndroidError, match=error):
        Device(sdk, "emulator-0").adb("push", attempts=3)
    assert len(seen) == calls


def test_pull_image_gets_a_truncated_image_again(sdk, monkeypatch):
    buffer = io.BytesIO()
    Image.effect_noise((50, 50), 90).save(buffer, "PNG")
    png = buffer.getvalue()
    answers = [png[:500], png]
    monkeypatch.setattr(Device, "adb", lambda self, *args: answers.pop(0))
    monkeypatch.setattr(android, "PAUSE", 0)
    assert Device(sdk, "emulator-0").pull_image().size == (50, 50)
    assert answers == []


def test_env_uses_the_private_adb_server(sdk):
    assert sdk.env()["ANDROID_ADB_SERVER_PORT"] == android.ADB_PORT
