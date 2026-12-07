
import subprocess
import sys

from pathlib import Path
from tools.workspace import IOSAWorkspace


class TesterAgent:

    def __init__(self):

        self.workspace = IOSAWorkspace()
        self.role = "Software Testing Agent"
        self.runtime_timeout = 5

    # ==========================================
    # RESOLVE WORKSPACE FILE
    # ==========================================

    def _resolve_file(self, filename):

        relative_path = Path(filename)

        if relative_path.is_absolute():

            raise ValueError(
                "Path absolut tidak diizinkan."
            )

        root = self.workspace.root.resolve()
        target = (root / relative_path).resolve()

        try:

            target.relative_to(root)

        except ValueError:

            raise ValueError(
                "File berada di luar workspace IOSA."
            )

        if not target.exists() or not target.is_file():

            raise FileNotFoundError(
                f"File tidak ditemukan: {filename}"
            )

        return target

    # ==========================================
    # SYNTAX TESTING
    # ==========================================

    def test_file(self, filename):

        print("\n[IOSA Tester] Memulai pengujian...")
        print("[IOSA Tester] Memeriksa file...")

        content = self.workspace.read_file(filename)

        if content is None:

            return (
                "PENGUJIAN GAGAL\n\n"
                f"File tidak ditemukan: {filename}"
            )

        print("[IOSA Tester] Memeriksa syntax Python...")

        try:

            compile(
                content,
                filename,
                "exec"
            )

            print("[IOSA Tester] Syntax valid.")

            return (
                "HASIL PENGUJIAN\n\n"
                f"File: {filename}\n"
                "Status: LULUS\n"
                "Pemeriksaan: Syntax Python\n"
                "Hasil: Tidak ditemukan kesalahan syntax.\n\n"
                "Catatan: Pengujian ini hanya memeriksa "
                "syntax. Runtime Testing belum dijalankan."
            )

        except SyntaxError as error:

            return (
                "HASIL PENGUJIAN\n\n"
                f"File: {filename}\n"
                "Status: GAGAL\n"
                "Jenis: Syntax Error\n"
                f"Baris: {error.lineno}\n"
                f"Pesan: {error.msg}"
            )

        except Exception as error:

            return (
                "PENGUJIAN GAGAL\n\n"
                f"Error: {str(error)}"
            )

    # ==========================================
    # RUNTIME TESTING
    # ==========================================

    def test_runtime(
        self,
        filename,
        input_data=None,
        timeout=None
    ):

        print("\n[IOSA Tester] Memulai Runtime Testing...")
        print("[IOSA Tester] Menyiapkan proses program...")

        try:

            target = self._resolve_file(filename)

        except Exception as error:

            return (
                "RUNTIME TESTING GAGAL\n\n"
                f"Error: {str(error)}"
            )

        timeout = (
            self.runtime_timeout
            if timeout is None
            else timeout
        )

        if (
            not isinstance(timeout, (int, float))
            or isinstance(timeout, bool)
            or not 1 <= timeout <= 30
        ):

            return (
                "RUNTIME TESTING GAGAL\n\n"
                "Timeout harus berada antara 1 sampai 30 detik."
            )

        print(
            f"[IOSA Tester] Batas waktu: {timeout} detik."
        )

        try:

            command = [
                sys.executable,
                "-I",
                str(target)
            ]

            options = {
                "args": command,
                "cwd": str(self.workspace.root),
                "capture_output": True,
                "text": True,
                "errors": "replace",
                "timeout": timeout,
                "check": False
            }

            if input_data is not None:

                options["input"] = str(input_data)

            else:

                options["stdin"] = subprocess.DEVNULL

            result = subprocess.run(**options)

            stdout = result.stdout.strip()
            stderr = result.stderr.strip()

            if result.returncode == 0:

                print(
                    "[IOSA Tester] Runtime berhasil."
                )

                return (
                    "HASIL RUNTIME TESTING\n\n"
                    f"File: {filename}\n"
                    "Status: LULUS\n"
                    "Proses: Selesai\n"
                    f"Exit Code: {result.returncode}\n\n"
                    "OUTPUT PROG RAM:\n"
                    f"{stdout[:5000] or '(Tidak ada output)'}"
                )

            # Program meminta input tetapi tidak
            # mendapatkan data masukan.

            if (
                "EOFError" in stderr
                or "EOF when reading" in stderr
            ):

                return (
                    "HASIL RUNTIME TESTING\n\n"
                    f"File: {filename}\n"
                    "Status: PERLU INPUT\n"
                    "Penyebab: Program membutuhkan input pengguna.\n\n"
                    "Runtime belum dapat dinyatakan lulus "
                    "atau gagal secara fungsional.\n\n"
                    "Gunakan input_data untuk memberikan "
                    "masukan pengujian."
                )

            print(
                "[IOSA Tester] Runtime Error ditemukan."
            )

            return (
                "HASIL RUNTIME TESTING\n\n"
                f"File: {filename}\n"
                "Status: GAGAL\n"
                f"Exit Code: {result.returncode}\n\n"
                "ERROR PROGRAM:\n"
                f"{stderr[:5000] or '(Tidak ada detail error)'}\n\n"
                "OUTPUT PROGRAM:\n"
                f"{stdout[:3000] or '(Tidak ada output)'}"
            )

        except subprocess.TimeoutExpired as error:

            stdout = error.stdout or ""
            stderr = error.stderr or ""

            if isinstance(stdout, bytes):
                stdout = stdout.decode(
                    "utf-8",
                    errors="replace"
                )

            if isinstance(stderr, bytes):
                stderr = stderr.decode(
                    "utf-8",
                    errors="replace"
                )

            return (
                "HASIL RUNTIME TESTING\n\n"
                f"File: {filename}\n"
                "Status: TIMEOUT\n"
                f"Batas waktu: {timeout} detik\n\n"
                "Program tidak selesai dalam batas waktu.\n\n"
                f"OUTPUT:\n{stdout[:3000]}\n\n"
                f"ERROR:\n{stderr[:3000]}"
            )

        except Exception as error:

            return (
                "RUNTIME TESTING GAGAL\n\n"
                f"Error: {str(error)}"
            )
