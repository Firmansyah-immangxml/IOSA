
import json
import re
import shutil
import tempfile
import uuid

from datetime import datetime
from pathlib import Path


class IOSAMemory:

    STOPWORDS = {
        "dan", "yang", "untuk", "dari", "dengan",
        "pada", "adalah", "atau", "dalam", "ini",
        "itu", "saya", "kamu", "buat", "membuat",
        "agar", "bisa", "akan", "sudah", "belum",
        "ke", "di", "ada", "sebagai", "secara",
        "ingin", "tolong", "aplikasi", "sistem"
    }

    FAILURE_MARKERS = (
        "iosa tidak berhasil mendapatkan respons",
        "iosa mengalami kesalahan",
        "503 unavailable",
        "404 not_found",
        "429 resource_exhausted",
        "resource_exhausted",
        "api key not valid",
        "invalid api key",
        "permission denied"
    )

    PROJECT_CATEGORIES = {

        "kalkulator": [
            "kalkulator", "calculator",
            "hitung angka", "operasi matematika"
        ],

        "perpustakaan": [
            "perpustakaan", "library",
            "peminjaman buku", "pengembalian buku",
            "koleksi buku"
        ],

        "inventaris": [
            "inventaris", "stok barang",
            "persediaan barang", "manajemen barang",
            "gudang"
        ],

        "ecommerce": [
            "ecommerce", "e-commerce",
            "toko online", "penjualan online",
            "belanja online", "keranjang belanja"
        ],

        "keuangan": [
            "keuangan", "akuntansi",
            "laporan keuangan", "laba rugi",
            "transaksi keuangan"
        ],

        "pendidikan": [
            "pendidikan", "sekolah", "kampus",
            "mahasiswa", "siswa", "pembelajaran",
            "learning management"
        ],

        "kesehatan": [
            "kesehatan", "rumah sakit",
            "klinik", "pasien", "rekam medis"
        ],

        "ticketing": [
            "ticketing", "pemesanan tiket",
            "tiket pesawat", "tiket konser",
            "reservasi tiket"
        ],

        "food_ordering": [
            "food ordering", "pemesanan makanan",
            "pesan makanan", "restoran",
            "menu makanan", "keranjang makanan"
        ],

        "company_profile": [
            "company profile", "profil perusahaan",
            "profil organisasi"
        ],

        "chat_application": [
            "aplikasi chat", "aplikasi pesan",
            "messaging", "percakapan online"
        ],

        "portfolio": [
            "portfolio", "portofolio",
            "personal branding"
        ]
    }

    PROGRAMMING_LANGUAGES = {

        "python": ["python", ".py", "py "],
        "dart": ["dart", ".dart"],
        "php": ["php", ".php"],
        "javascript": [
            "javascript", "java script",
            "node.js", "nodejs", ".js"
        ],
        "typescript": ["typescript", ".ts", ".tsx"],
        "java": ["java", ".java"],
        "csharp": ["c#", "csharp", ".cs"],
        "cpp": ["c++", "cpp", ".cpp"],
        "go": ["golang", "go language", ".go"],
        "ruby": ["ruby", ".rb"],
        "kotlin": ["kotlin", ".kt"],
        "swift": ["swift", ".swift"],
        "sql": ["sql", "mysql", "postgresql", "sqlite"],
        "html_css": ["html", "css", ".html", ".css"]
    }

    PROGRAMMING_TECHNOLOGIES = {

        "flutter": ["flutter"],
        "laravel": ["laravel"],
        "react": ["react", "react.js", "reactjs"],
        "nextjs": ["next.js", "nextjs"],
        "vue": ["vue", "vue.js", "vuejs"],
        "angular": ["angular"],
        "django": ["django"],
        "flask": ["flask"],
        "fastapi": ["fastapi"],
        "express": ["express.js", "expressjs"],
        "bootstrap": ["bootstrap"],
        "tailwind": ["tailwind", "tailwind css"],
        "wordpress": ["wordpress"],
        "filament": ["filament"]
    }

    def __init__(self):

        self.project_root = Path(__file__).resolve().parents[1]
        self.memory_dir = self.project_root / "memory"

        self.memory_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.memory_file = self.memory_dir / "data.json"
        self.backup_file = self.memory_dir / "data_backup.json"

        if not self.memory_file.exists():

            self.memory_file.write_text(
                "[]",
                encoding="utf-8"
            )

    # ==========================================
    # LOAD MEMORY
    # ==========================================

    def load(self):

        try:

            content = self.memory_file.read_text(
                encoding="utf-8"
            )

            data = json.loads(content)

            if not isinstance(data, list):
                raise ValueError(
                    "Format memory harus berupa JSON list."
                )

            for index, record in enumerate(data):

                if not isinstance(record, dict):
                    raise ValueError(
                        f"Data memory ke-{index + 1} tidak valid."
                    )

                if "instruction" not in record:
                    raise ValueError(
                        f"Data memory ke-{index + 1} tidak memiliki instruction."
                    )

                if "response" not in record:
                    raise ValueError(
                        f"Data memory ke-{index + 1} tidak memiliki response."
                    )

            return data

        except json.JSONDecodeError as error:

            raise RuntimeError(
                "File memory rusak atau format JSON tidak valid. "
                "Data asli tidak diubah. Periksa file backup."
            ) from error

        except FileNotFoundError:

            return []

    # ==========================================
    # BACKUP MEMORY
    # ==========================================

    def create_backup(self):

        if not self.memory_file.exists():
            return False

        try:

            shutil.copy2(
                self.memory_file,
                self.backup_file
            )

            return True

        except OSError as error:

            raise RuntimeError(
                f"Gagal membuat backup memory: {error}"
            ) from error

    # ==========================================
    # SAVE MEMORY
    # ==========================================

    def save(
        self,
        instruction,
        response,
        project="default",
        status="completed"
    ):

        data = self.load()

        analysis_text = (
            str(instruction) + " " + str(project)
        )

        record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            "project": str(project),
            "status": str(status),
            "category": self.detect_category(analysis_text),
            "language": self.detect_languages(analysis_text),
            "technology": self.detect_technologies(analysis_text),
            "instruction": str(instruction),
            "response": str(response)
        }

        data.append(record)

        self.create_backup()

        temporary_file = None

        try:

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                suffix=".tmp",
                prefix="iosa_memory_",
                dir=self.memory_dir,
                delete=False
            ) as file:

                temporary_file = Path(file.name)

                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            temporary_file.replace(
                self.memory_file
            )

            return record

        except OSError as error:

            if temporary_file and temporary_file.exists():
                temporary_file.unlink()

            raise RuntimeError(
                f"Gagal menyimpan memory IOSA: {error}"
            ) from error

    # ==========================================
    # PROJECT INTELLIGENCE
    # ==========================================

    def detect_category(self, text):

        text = str(text).lower()

        for category, keywords in self.PROJECT_CATEGORIES.items():

            for keyword in keywords:

                pattern = (
                    r"(?<![a-z0-9])"
                    + re.escape(keyword)
                    + r"(?![a-z0-9])"
                )

                if re.search(pattern, text):
                    return category

        return "general"

    # ==========================================
    # DETECT PROGRAMMING LANGUAGES
    # ==========================================

    def detect_languages(self, text):

        text = str(text).lower()
        detected = []

        for language, keywords in self.PROGRAMMING_LANGUAGES.items():

            for keyword in keywords:

                pattern = (
                    r"(?<![a-z0-9])"
                    + re.escape(keyword.lower())
                    + r"(?![a-z0-9])"
                )

                if re.search(pattern, text):
                    detected.append(language)
                    break

        return detected

    # ==========================================
    # DETECT PROGRAMMING TECHNOLOGIES
    # ==========================================

    def detect_technologies(self, text):

        text = str(text).lower()
        detected = []

        for technology, keywords in self.PROGRAMMING_TECHNOLOGIES.items():

            for keyword in keywords:

                pattern = (
                    r"(?<![a-z0-9])"
                    + re.escape(keyword.lower())
                    + r"(?![a-z0-9])"
                )

                if re.search(pattern, text):
                    detected.append(technology)
                    break

        return detected

    # ==========================================
    # SHOW HISTORY
    # ==========================================

    def show_history(self):

        history = self.load()

        if not history:
            return "Belum ada riwayat."

        return history

    # ==========================================
    # GET RECENT HISTORY
    # ==========================================

    def get_recent(self, limit=10):

        history = self.load()

        if not isinstance(limit, int) or limit < 1:
            return []

        return history[-limit:]

    # ==========================================
    # SEARCH HISTORY
    # ==========================================

    def search(self, keyword):

        if not keyword:
            return []

        history = self.load()
        keyword = str(keyword).lower()

        results = []

        for record in history:

            searchable_text = " ".join([
                str(record.get("instruction", "")),
                str(record.get("response", "")),
                str(record.get("project", "")),
                str(record.get("category", "")),
                str(record.get("language", "")),
                str(record.get("technology", ""))
            ]).lower()

            if keyword in searchable_text:
                results.append(record)

        return results

    # ==========================================
    # MEMORY FILTERING
    # ==========================================

    def _is_failed_record(self, record):

        status = str(
            record.get("status", "")
        ).strip().lower()

        failed_statuses = {
            "failed",
            "error",
            "failure"
        }

        if status in failed_statuses:
            return True

        response = str(
            record.get("response", "")
        ).lower()

        instruction = str(
            record.get("instruction", "")
        ).lower()

        combined_text = response + "\n" + instruction

        for marker in self.FAILURE_MARKERS:

            if marker in combined_text:
                return True

        return False

    def _is_usable_experience(self, record):

        if not isinstance(record, dict):
            return False

        if self._is_failed_record(record):
            return False

        response = str(
            record.get("response", "")
        ).strip()

        return bool(response)

    # ==========================================
    # TOKENIZE TEXT
    # ==========================================

    def _tokenize(self, text):

        words = re.findall(
            r"[a-zA-Z0-9_]+",
            str(text).lower()
        )

        return {
            word for word in words
            if len(word) >= 3
            and word not in self.STOPWORDS
        }

    # ==========================================
    # NORMALIZE METADATA
    # ==========================================

    def _normalize_metadata(self, value):

        if isinstance(value, str):
            return {value.lower()} if value.strip() else set()

        if isinstance(value, (list, tuple, set)):
            return {
                str(item).lower()
                for item in value
                if str(item).strip()
            }

        return set()

    # ==========================================
    # GET RELEVANT MEMORY
    # ==========================================

    def get_relevant(self, query, limit=5):

        if not isinstance(limit, int) or limit < 1:
            return []

        query = str(query)

        query_words = self._tokenize(query)

        if not query_words:
            return []

        target_category = self.detect_category(query)
        target_languages = set(self.detect_languages(query))
        target_technologies = set(self.detect_technologies(query))

        history = self.load()
        scored_records = []

        for index, record in enumerate(history):

            if not self._is_usable_experience(record):
                continue

            instruction = str(
                record.get("instruction", "")
            )

            response = str(
                record.get("response", "")
            )

            project = str(
                record.get("project", "")
            )

            source_text = instruction + " " + project

            record_category = (
                record.get("category")
                or self.detect_category(source_text)
            )

            record_languages = self._normalize_metadata(
                record.get("language")
            )

            record_technologies = self._normalize_metadata(
                record.get("technology")
            )

            # Deteksi ulang untuk riwayat lama
            # yang belum memiliki metadata.

            if not record_languages:
                record_languages = set(
                    self.detect_languages(source_text)
                )

            if not record_technologies:
                record_technologies = set(
                    self.detect_technologies(source_text)
                )

            # ----------------------------------
            # TECHNOLOGY-AWARE FILTERING
            # ----------------------------------

            if target_technologies:

                if not (
                    target_technologies & record_technologies
                ):
                    continue

            # ----------------------------------
            # LANGUAGE-AWARE FILTERING
            # ----------------------------------

            if target_languages:

                if not (
                    target_languages & record_languages
                ):
                    continue

            instruction_words = self._tokenize(instruction)
            response_words = self._tokenize(response)
            project_words = self._tokenize(project)

            score = (
                len(query_words & instruction_words) * 3
                + len(query_words & project_words) * 2
                + len(query_words & response_words)
            )

            # Prioritas kategori proyek.

            if (
                target_category != "general"
                and record_category == target_category
            ):
                score += 15

            # Prioritas bahasa yang sama.

            if target_languages:

                matching_languages = (
                    target_languages & record_languages
                )

                score += len(matching_languages) * 20

            # Prioritas teknologi yang sama.

            if target_technologies:

                matching_technologies = (
                    target_technologies & record_technologies
                )

                score += len(matching_technologies) * 30

            # Pengalaman yang sudah lolos filter
            # tetap dapat digunakan sebagai referensi.

            if score <= 0:
                score = 1

            scored_records.append({
                "score": score,
                "index": index,
                "record": record
            })

        scored_records.sort(
            key=lambda item: (
                item["score"],
                item["index"]
            ),
            reverse=True
        )

        return [
            item["record"]
            for item in scored_records[:limit]
        ]

    # ==========================================
    # BUILD MEMORY CONTEXT
    # ==========================================

    def build_context(self, query, limit=5):

        target_category = self.detect_category(query)
        target_languages = self.detect_languages(query)
        target_technologies = self.detect_technologies(query)

        relevant = self.get_relevant(
            query,
            limit=limit
        )

        if not relevant:

            return (
                "Tidak ditemukan riwayat pekerjaan "
                "yang relevan dengan instruksi ini. "
                "IOSA belum memiliki pengalaman terdahulu "
                "yang cocok dan tidak boleh menganggap "
                "pengalaman teknologi lain sebagai pengalaman "
                "teknologi yang diminta."
            )

        context = [
            "RIWAYAT PENGALAMAN IOSA:",
            "",
            f"Kategori proyek saat ini: {target_category}",
            f"Bahasa pemrograman: {', '.join(target_languages) or 'Belum ditentukan'}",
            f"Teknologi: {', '.join(target_technologies) or 'Belum ditentukan'}",
            "",
            "Berikut riwayat pekerjaan terdahulu "
            "yang relevan dan lolos penyaringan."
        ]

        for number, record in enumerate(relevant, start=1):

            source_text = (
                str(record.get("instruction", ""))
                + " "
                + str(record.get("project", ""))
            )

            category = (
                record.get("category")
                or self.detect_category(source_text)
            )

            languages = (
                self._normalize_metadata(record.get("language"))
                or set(self.detect_languages(source_text))
            )

            technologies = (
                self._normalize_metadata(record.get("technology"))
                or set(self.detect_technologies(source_text))
            )

            context.append(f"\nRIWAYAT {number}")
            context.append(f"Kategori: {category}")
            context.append(
                f"Bahasa: {', '.join(sorted(languages)) or 'Tidak diketahui'}"
            )
            context.append(
                f"Teknologi: {', '.join(sorted(technologies)) or 'Tidak diketahui'}"
            )
            context.append(
                f"Project: {record.get('project') or 'Tidak diketahui'}"
            )
            context.append(
                f"Status: {record.get('status') or 'Riwayat lama'}"
            )
            context.append(
                f"Instruksi: {record.get('instruction', '')}"
            )

            response = str(record.get("response", ""))

            if len(response) > 1200:
                response = response[:1200] + "..."

            context.append(f"Hasil: {response}")

        context.append(
            "\nCATATAN: Riwayat ini adalah pengalaman "
            "sebelumnya, bukan bukti bahwa tugas baru "
            "sudah dikerjakan."
        )

        return "\n".join(context)
